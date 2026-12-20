#!/usr/bin/env python3
"""Geometry, fish route and timing for the contribution-city SVG.

All contribution counts come from build/contrib/contributions.json, parsed from
https://github.com/users/Harshdate983/contributions (refreshed daily by the GitHub Action, or manually via fetch_contributions.py).
"""
import datetime
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "build" / "contrib" / "contributions.json"

# Isometric grid (screen px): cell (u, v) is centred on ground(u, v).
# u = week 0..52 of the rolling public calendar, v = weekday 0..6 (Sun -> Sat).
SX, SY = 9.0, 5.2
OX, OY = 617.0, 325.2
HW, HD = SX * 0.62, SY * 0.62
Z0, ZK = 10.0, 14.5

DUR = 28.0            # seconds per fish lap
FISH_SCALE = 0.70
MOUTH_LOCAL = 21.0    # x of the mouth in unscaled fish coordinates

# Fish loop waypoints (week, weekday). Waypoint 0 starts in the top-left bay with a
# horizontal (+x) tangent: y(prev) == y(next) == y(start), so the static fallback
# (SMIL removed) shows the fish pointing right at the start of its route.
WPS = [
    (1.8, 1.4),   # 0  start, top-left bay, moving right
    (2.8, 0.4),   # 1
    (3.6, 1.2),   # 2
    (4.0, 2.8),   # 3
    (5.0, 4.3),   # 4
    (6.5, 5.6),   # 5
    (9.0, 6.0),   # 6  around the tower at (9,3)
    (11.8, 5.85), # 7
    (13.8, 4.8),  # 8
    (14.0, 3.4),  # 9  left of the small tower at (18,4)
    (14.8, 4.4),  # 10
    (15.6, 5.2),  # 11
    (17.0, 5.7),  # 12
    (18.3, 6.3),  # 13 under the small tower
    (20.0, 6.3),  # 14
    (21.6, 6.15), # 15
    (22.4, 4.8),  # 16 into the right pond
    (23.2, 3.0),  # 17
    (23.2, 1.8),  # 18
    (24.0, 2.0),  # 19
    (24.1, 3.2),  # 20
    (23.6, 4.5),  # 21
    (22.6, 5.75), # 22
    (20.5, 6.28), # 23 back under the small tower
    (16.5, 6.28), # 24
    (12.5, 6.15), # 25
    (8.5, 6.05),  # 26
    (5.0, 5.8),   # 27
    (2.3, 5.2),   # 28
    (0.9, 4.0),   # 29
    (0.8, 2.4),   # 30 previous of start (same u+v as waypoint 1)
]

# Golden snack orbs on empty days (u, v), in first-bite order. Each is eaten on the
# first pass of the fish's mouth; none lies on the double-passed narrow lanes.
SNACKS = [(4, 3), (9, 6), (14, 5), (18, 6), (23, 4), (25, 2), (5, 6)]
RESPAWN = 0.93  # fraction of the loop when eaten orbs reappear, after the last bite


def load_contributions(path=DATA):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    start = datetime.date.fromisoformat(data["start"])
    active = {}
    for ds, n in data["days"].items():
        if n > 0:
            dt = datetime.date.fromisoformat(ds)
            d = (dt - start).days
            active[(d // 7, d % 7)] = n
    return data, active


def stats(data, active):
    days = data["days"]
    out = dict(
        total=int(sum(days.values())),
        active_days=len(active),
        empty_days=sum(1 for n in days.values() if n == 0),
        days=len(days),
        weeks=int(data["weeks"]),
        start=data["start"],
        end=data["end"],
        fetched=data["fetched"],
        source=data["source"],
    )
    peak_day, peak_n = max(days.items(), key=lambda kv: kv[1])
    out["peak_day"], out["peak_n"] = peak_day, int(peak_n)
    # contribution buckets
    b = {"blue": 0, "violet": 0, "pink": 0, "gold": 0}
    for n in active.values():
        b[bucket(n)] += 1
    out["buckets"] = b
    return out


def bucket(n):
    if n <= 2:
        return "blue"
    if n <= 5:
        return "violet"
    if n <= 8:
        return "pink"
    return "gold"


def z_of(n):
    return 0.0 if n <= 0 else Z0 + ZK * math.sqrt(n)


def ground(u, v):
    return (OX + (u - v) * SX, OY + (u + v) * SY)


def cell_poly(u, v, half=0.5):
    return [
        ground(u - half, v - half),  # top
        ground(u + half, v - half),  # right
        ground(u + half, v + half),  # bottom
        ground(u - half, v + half),  # left
    ]


def building_poly(u, v, n):
    """Hexagonal silhouette of the extruded rhombus prism at cell (u, v)."""
    cx, cy = ground(u, v)
    z = z_of(n)
    return [
        (cx, cy - z - HD),       # roof apex
        (cx + HW, cy - z),       # roof right
        (cx + HW, cy),           # base right
        (cx, cy + HD),           # base bottom
        (cx - HW, cy),           # base left
        (cx - HW, cy - z),       # roof left
    ]


def board_poly():
    return [ground(-0.5, -0.5), ground(52.5, -0.5), ground(52.5, 6.5), ground(-0.5, 6.5)]


def cubic(p0, c1, c2, p1, t):
    mt = 1 - t
    return (
        mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p1[0],
        mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p1[1],
    )


def catmull_segments(wps):
    pts = [ground(u, v) for u, v in wps]
    n = len(pts)
    segs = []
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        segs.append((p1, c1, c2, p2))
    return segs


def route_path_d(wps=WPS, origin=None):
    """Closed Catmull-Rom route as an SVG path relative to the start point."""
    p0 = ground(*wps[0]) if origin is None else origin
    segs = catmull_segments(wps)

    def f(pt):
        return f"{pt[0] - p0[0]:.2f} {pt[1] - p0[1]:.2f}"

    out = [f"M {f(segs[0][0])}"]
    for p0_, c1, c2, p1 in segs:
        out.append(f"C {f(c1)} {f(c2)} {f(p1)}")
    out.append("Z")
    return " ".join(out)


def sample_route(wps=WPS, per_seg=160):
    """Return (samples, total_length, segs); sample = (x, y, angle_deg, s, fraction)."""
    segs = catmull_segments(wps)
    raw = []
    prev = None
    total = 0.0
    for si, (p0, c1, c2, p1) in enumerate(segs):
        for k in range(per_seg):
            t = k / per_seg
            x, y = cubic(p0, c1, c2, p1, t)
            if prev is not None:
                total += math.hypot(x - prev[0], y - prev[1])
            raw.append((x, y, si, t, total))
            prev = (x, y)
    x0, y0 = ground(*wps[0])
    if raw and (abs(prev[0] - x0) > 1e-9 or abs(prev[1] - y0) > 1e-9):
        total += math.hypot(x0 - prev[0], y0 - prev[1])
    m = len(raw)
    samples = []
    for i, (x, y, si, t, s) in enumerate(raw):
        xa, ya = raw[(i - 2) % m][0], raw[(i - 2) % m][1]
        xb, yb = raw[(i + 2) % m][0], raw[(i + 2) % m][1]
        ang = math.degrees(math.atan2(yb - ya, xb - xa))
        samples.append((x, y, ang, s, s / total))
    return samples, total, segs


def fish_local_points():
    """Silhouette samples in local coords (nose +x, tail -x), before FISH_SCALE."""
    return [
        (21.0, 0.0), (19.0, -4.5), (15.0, -8.3), (9.0, -10.6), (2.0, -10.8), (-5.0, -9.6), (-12.0, -6.5), (-16.5, -2.0),
        (19.0, 4.5), (15.0, 8.3), (9.0, 10.6), (2.0, 10.8), (-5.0, 9.6), (-12.0, 6.5), (-16.5, 2.0),
        (-14.5, 0.0), (-35.0, -13.0), (-25.0, -3.5), (-22.0, 0.0), (-25.0, 3.5), (-35.0, 13.0),
        (-8.0, -19.5), (3.0, -9.5),
        (13.0, 18.0), (2.0, 9.5),
        (7.0, 5.0), (0.0, 12.5), (-5.0, 10.0),
    ]


def convex_hull(points):
    pts = sorted(set(points))
    if len(pts) <= 1:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


FISH_HULL = convex_hull(fish_local_points())


def hull_at(x, y, ang_deg, scale=FISH_SCALE):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for lx, ly in FISH_HULL:
        lx *= scale
        ly *= scale
        out.append((x + lx * ca - ly * sa, y + lx * sa + ly * ca))
    return out


def sat_gap(A, B):
    """Signed separation of convex polygons: >0 gap, <=0 overlap (max gap over edge normals)."""
    best = -1e9
    for P in (A, B):
        n = len(P)
        for i in range(n):
            ax, ay = P[i]
            bx, by = P[(i + 1) % n]
            nx, ny = ay - by, bx - ax
            ln = math.hypot(nx, ny)
            if ln == 0:
                continue
            nx, ny = nx / ln, ny / ln
            pa = [v[0] * nx + v[1] * ny for v in A]
            pb = [v[0] * nx + v[1] * ny for v in B]
            gap = max(min(pb) - max(pa), min(pa) - max(pb))
            if gap > best:
                best = gap
    return best


def check_route(wps=WPS, scale=FISH_SCALE, verbose=True):
    """Worst clearance between the rotating fish hull and every building silhouette."""
    _, active = load_contributions()
    bpolys = {k: building_poly(*k, n) for k, n in active.items()}
    samples, total, _ = sample_route(wps)
    worst = (1e9, None, None, None, None)
    for (x, y, ang, s, frac) in samples:
        hull = hull_at(x, y, ang, scale)
        for k, bp in bpolys.items():
            g = sat_gap(hull, bp)
            if g < worst[0]:
                worst = (g, k, frac, ang, (x, y))
    if verbose:
        print(f"route length {total:.1f}px, samples {len(samples)}, hull {len(FISH_HULL)} pts, scale {scale}")
        print(f"worst hull clearance {worst[0]:.2f}px at frac={worst[2]:.4f} near building {worst[1]} "
              f"ang={worst[3]:.1f} xy=({worst[4][0]:.1f},{worst[4][1]:.1f})")
    return worst, total, active, samples


def first_nose_hits(cell, samples):
    """Local minima of fish-nose distance to an empty cell centre: [(fraction, dist_px)]."""
    tx, ty = ground(*cell)
    mouth = MOUTH_LOCAL * FISH_SCALE
    ds = []
    for (x, y, ang, s, frac) in samples:
        a = math.radians(ang)
        nx, ny = x + mouth * math.cos(a), y + mouth * math.sin(a)
        ds.append(math.hypot(nx - tx, ny - ty))
    n = len(ds)
    mins = []
    for i in range(n):
        if ds[i] <= ds[(i - 1) % n] and ds[i] <= ds[(i + 1) % n] and ds[i] < 10:
            f = samples[i][4]
            if not mins or abs(f - mins[-1][0]) > 0.025:
                mins.append([f, ds[i]])
            elif ds[i] < mins[-1][1]:
                mins[-1] = [f, ds[i]]
    return mins




# ---------------------------------------------------------------------------
# Route planning
# ---------------------------------------------------------------------------
# The hand-tuned loop above (WPS) was designed for one exact layout of towers.
# The contribution calendar rolls forward one column every Sunday, so towers
# slide left over time and new ones appear.  To keep the fish swimming in open
# water, fit a translated (and, only if necessary, uniformly scaled) copy of
# that loop around the current towers.  Scale 1.0 / normal placement is used
# whenever it has clearance, so the route keeps its original shape in normal
# weeks; a smaller copy of the same loop is only chosen when the calendar has
# scrolled into a tighter pocket of water.

ROUTE_UMIN = min(u for u, _ in WPS)
ROUTE_UMAX = max(u for u, _ in WPS)
ROUTE_VMIN = min(v for _, v in WPS)
ROUTE_VMAX = max(v for _, v in WPS)


def _prep_towers(active):
    towers = []
    for (u, v), n in active.items():
        poly = building_poly(u, v, n)
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        towers.append(((u, v), poly, (min(xs), min(ys), max(xs), max(ys))))
    return towers


def _clearance_from_samples(samples, towers, early=None):
    """Signed clearance of rotating fish hull samples (x, y, hull_pts, bbox)."""
    if not towers:
        return 1e9
    worst = 1e9
    for (hull, (hx0, hx1, hy0, hy1)) in samples:
        for _k, poly, (px0, py0, px1, py1) in towers:
            # cheap axis-aligned reject: keeps the planner fast
            if hx1 < px0 - 4 or px1 < hx0 - 4 or hy1 < py0 - 4 or py1 < hy0 - 4:
                continue
            g = sat_gap(hull, poly)
            if g < worst:
                worst = g
                if early is not None and worst < early:
                    return worst
    return worst


def route_clearance(wps, active, per_seg=10, early=None):
    """Signed clearance of the rotating fish hull against every tower."""
    towers = _prep_towers(active)
    if not towers:
        return 1e9
    samples, _, _ = sample_route(wps, per_seg=per_seg)
    hulls = []
    for (x, y, ang, _s, _frac) in samples:
        hull = hull_at(x, y, ang, FISH_SCALE)
        hxs = [p[0] for p in hull]
        hys = [p[1] for p in hull]
        hulls.append((hull, (min(hxs), max(hxs), min(hys), max(hys))))
    return _clearance_from_samples(hulls, towers, early=early)


def _place_loop(scale, u0, v0):
    return [
        (u0 + scale * (u - ROUTE_UMIN), v0 + scale * (v - ROUTE_VMIN))
        for u, v in WPS
    ]


class _TemplateRoute:
    """Pre-sampled template loop so translations/scales can be scored quickly."""

    def __init__(self, per_seg=9):
        self.samples, self.total, _ = sample_route(WPS, per_seg=per_seg)
        # Fish hull offsets relative to the route sample point (does not scale).
        self.hulls = []
        for (x, y, ang, _s, frac) in self.samples:
            a = math.radians(ang)
            ca, sa = math.cos(a), math.sin(a)
            pts = []
            for lx, ly in FISH_HULL:
                lx *= FISH_SCALE
                ly *= FISH_SCALE
                pts.append((lx * ca - ly * sa, lx * sa + ly * ca))
            hxs = [p[0] for p in pts]
            hys = [p[1] for p in pts]
            self.hulls.append((pts, (min(hxs), max(hxs), min(hys), max(hys)), frac))

    def clearance(self, scale, u0, v0, towers, early=None):
        # Uniform (u, v) scaling is a uniform screen scaling about (OX, OY);
        # translations in (u, v) are screen translations.
        tx = OX + SX * (u0 - v0) - scale * SX * (ROUTE_UMIN - ROUTE_VMIN)
        ty = OY + SY * (u0 + v0) - scale * SY * (ROUTE_UMIN + ROUTE_VMIN)
        xs = [tx + scale * (x - OX) for (x, _y, _ang, _s, _f) in self.samples]
        ys = [ty + scale * (y - OY) for (_x, y, _ang, _s, _f) in self.samples]
        worst = 1e9
        for (pts, (hx0, hx1, hy0, hy1), _frac), sx, sy in zip(self.hulls, xs, ys):
            bx0, bx1, by0, by1 = hx0 + sx, hx1 + sx, hy0 + sy, hy1 + sy
            for _k, poly, (px0, py0, px1, py1) in towers:
                if bx1 < px0 - 4 or px1 < bx0 - 4 or by1 < py0 - 4 or py1 < by0 - 4:
                    continue
                hull = [(sx + px, sy + py) for px, py in pts]
                g = sat_gap(hull, poly)
                if g < worst:
                    worst = g
                    if early is not None and worst < early:
                        return worst
        return worst


def plan_route(data=None, active=None):
    """Choose a clear copy of the fish loop for the current contribution grid.

    Deterministic, so a day without new contributions rebuilds byte-identical
    SVG and the GitHub Action makes no commit.  Returns a list of (week, day)
    waypoints; the first waypoint always has a horizontal (+x) start tangent.
    """
    if data is None or active is None:
        data, active = load_contributions()
    if not active:
        return _place_loop(1.0, ROUTE_UMIN, ROUTE_VMIN)

    towers = _prep_towers(active)
    template = _TemplateRoute(per_seg=9)
    best_cl = -1e9
    best_wps = _place_loop(1.0, ROUTE_UMIN, ROUTE_VMIN)
    for scale in (1.0, 0.84, 0.7, 0.58, 0.48, 0.4, 0.33, 0.27, 0.22):
        wu = scale * (ROUTE_UMAX - ROUTE_UMIN)
        wv = scale * (ROUTE_VMAX - ROUTE_VMIN)
        lo_u, hi_u = -0.4, 52.4 - wu
        lo_v, hi_v = -0.4, 6.4 - wv
        if hi_u < lo_u or hi_v < lo_v:
            continue
        step_u = 0.2 if scale >= 0.58 else 0.4
        step_v = 0.2 if scale >= 0.58 else 0.3
        # anchor on -0.4 so 0.4 (the old v0) and -0.2 / 0.8 (old u0 +/- 1)
        # are all exact grid points at scale 1.0.
        nu = int((hi_u - lo_u) / step_u + 1e-9) + 1
        nv = int((hi_v - lo_v) / step_v + 1e-9) + 1
        scale_best_cl = -1e9
        scale_best_pos = None
        for iu in range(nu):
            u0 = lo_u + iu * step_u
            for iv in range(nv):
                v0 = lo_v + iv * step_v
                cl = template.clearance(scale, u0, v0, towers, early=-2.0)
                if cl > scale_best_cl:
                    scale_best_cl = cl
                    scale_best_pos = (u0, v0)
                if scale_best_cl >= 4.0:
                    break
            if scale_best_cl >= 4.0:
                break
        if scale_best_pos is not None and scale_best_cl > best_cl:
            best_cl = scale_best_cl
            best_wps = _place_loop(scale, *scale_best_pos)
        # Prefer the original-size loop as soon as it is comfortably clear.
        if best_cl >= 0.9:
            break
    return best_wps


def choose_snacks(data=None, limit=7, wps=WPS):
    """Pick up to `limit` empty days near the fish route.

    The preferred SNACKS cells are kept while they still exist in the rolling
    calendar and have zero contributions. If one becomes an active day (or drops
    off the left edge of the window), it is replaced by another empty cell that
    the route passes within a couple of pixels of.
    """
    if data is None:
        data, _ = load_contributions()
    days = data["days"]
    start = datetime.date.fromisoformat(data["start"])
    samples, _, _ = sample_route(wps)

    def cell_status(cell):
        ds = (start + datetime.timedelta(days=cell[0] * 7 + cell[1])).isoformat()
        if ds not in days or days[ds] != 0:
            return None
        hits = first_nose_hits(cell, samples)
        if not hits:
            return None
        frac, dist = hits[0]
        if dist >= 3.0 or not (0.03 < frac < 0.90):
            return None
        return frac, dist

    # Keep orbs spread around the lap (about 1.8s apart), not bunched together.
    min_gap = 0.065
    chosen = []
    fracs = []
    for cell in SNACKS:
        st = cell_status(cell)
        if st and all(abs(st[0] - f) > min_gap for f in fracs):
            chosen.append(cell)
            fracs.append(st[0])
    if len(chosen) < limit:
        candidates = []
        for u in range(int(data.get("weeks", 53))):
            for v in range(7):
                cell = (u, v)
                if cell in chosen:
                    continue
                st = cell_status(cell)
                if st and st[1] < 2.5 and all(abs(st[0] - f) > min_gap for f in fracs):
                    candidates.append((st[0], cell))
        candidates.sort()
        for frac, cell in candidates:
            if all(abs(frac - f) > min_gap for f in fracs):
                chosen.append(cell)
                fracs.append(frac)
                if len(chosen) >= limit:
                    break
    return sorted(chosen, key=lambda c: first_nose_hits(c, samples)[0][0])


def snack_schedule(snacks=None, wps=WPS, data=None, active=None):
    if data is None or active is None:
        data, active = load_contributions()
    if snacks is None:
        snacks = choose_snacks(data, wps=wps)
    samples, total, _ = sample_route(wps)
    out = []
    for cell in snacks:
        assert active.get(cell, 0) == 0, f"snack cell {cell} is not an empty day"
        hits = first_nose_hits(cell, samples)
        assert hits, f"no route pass for snack cell {cell}"
        frac, dist = hits[0]
        assert dist < 3.0, f"snack cell {cell} first bite is {dist:.1f}px off the mouth"
        out.append(dict(cell=cell, x=ground(*cell)[0], y=ground(*cell)[1], frac=frac, dist=dist,
                        hits=hits, time=frac * DUR))
    if not out:
        return out
    # respawn window must come after the last bite
    assert max(s["frac"] for s in out) + 0.035 < 0.96
    assert min(s["frac"] for s in out) > 0.03
    return out


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("FISH_HULL:", [tuple(round(c, 2) for c in p) for p in FISH_HULL])
    worst, total, active, samples = check_route()
    print("start tangent angle:", round(samples[0][2], 4), "start xy:", tuple(round(v, 2) for v in samples[0][:2]))
    data, active = load_contributions()
    print("stats:", stats(data, active))
    print("snacks:")
    for s in snack_schedule():
        print(f"  cell {s['cell']} frac={s['frac']:.4f} t={s['time']:.2f}s dist={s['dist']:.2f} hits={[(round(f,3),round(d,1)) for f,d in s['hits']]}")
    print("path d (first 160 chars):", route_path_d()[:160])
