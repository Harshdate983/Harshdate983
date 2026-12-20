#!/usr/bin/env python3
"""Fetch Harsh Date's public GitHub contribution calendar and store it as JSON.

Source: https://github.com/users/Harshdate983/contributions (public HTML page).
The page renders one <td data-date="..."> per day and a <tool-tip> with the exact
count ("No contributions on ..." or "N contributions on ..."). We parse those
pairs so the numbers are the real calendar values, not estimates from levels.

Writes build/contrib/contributions.json in the format expected by city_route.py.
"""
import argparse
import datetime
import html as htmllib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "build" / "contrib" / "contributions.json"
USER = "Harshdate983"
SOURCE = f"https://github.com/users/{USER}/contributions"


def fetch_html(url=SOURCE, attempts=4):
    last = None
    for i in range(attempts):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; Harshdate983-profile-city/1.0)",
                "Accept": "text/html,application/xhtml+xml",
                "Cache-Control": "no-cache",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError) as e:
            last = e
            if i + 1 < attempts:
                time.sleep(3 * (i + 1))
    raise RuntimeError(f"could not fetch {url}: {last}")


def parse_page(page):
    """Return (days_dict, total_from_header)."""
    dates_by_id = {}
    for m in re.finditer(r"<td\b[^>]*>", page):
        tag = m.group(0)
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        if not dm:
            continue
        im = re.search(r'\bid="([^"]+)"', tag)
        if not im:
            raise ValueError("contribution cell without id")
        dates_by_id[im.group(1)] = dm.group(1)

    tips = {}
    for m in re.finditer(r"<tool-tip\b[^>]*\bfor=\"([^\"]+)\"[^>]*>(.*?)</tool-tip>", page, re.S):
        txt = re.sub(r"<[^>]+>", "", m.group(2))
        tips[m.group(1)] = htmllib.unescape(txt).strip()

    days = {}
    for cid, ds in dates_by_id.items():
        tip = tips.get(cid)
        if tip is None:
            raise ValueError(f"no tooltip for {ds} ({cid})")
        if tip.startswith("No contributions"):
            n = 0
        else:
            cm = re.match(r"(\d+)\s+contributions?\b", tip)
            if not cm:
                raise ValueError(f"unexpected tooltip for {ds}: {tip!r}")
            n = int(cm.group(1))
        if ds in days:
            raise ValueError(f"duplicate date {ds}")
        days[ds] = n

    if not days:
        raise ValueError("no contribution days parsed (page layout changed?)")

    hm = re.search(r"<h2[^>]*>\s*([\d,]+)\s+contributions?", page, re.S)
    total_header = int(hm.group(1).replace(",", "")) if hm else None
    return dict(sorted(days.items())), total_header


def build_payload(days, total_header=None):
    keys = list(days)
    start = datetime.date.fromisoformat(keys[0])
    end = datetime.date.fromisoformat(keys[-1])
    # every calendar day in range must be present, starting on Sunday
    expected = []
    d = start
    while d <= end:
        expected.append(d.isoformat())
        d += datetime.timedelta(days=1)
    if keys != expected:
        raise ValueError(f"calendar is not contiguous: {len(keys)} days for {len(expected)} dates")
    if start.weekday() != 6:
        raise ValueError(f"calendar should start on a Sunday, got {start} ({start.strftime('%A')})")
    total = sum(days.values())
    if total_header is not None and total != total_header:
        raise ValueError(f"sum of daily counts {total} != page header {total_header}")
    if total <= 0:
        raise ValueError("calendar has zero contributions")
    weeks = (len(keys) - 1) // 7 + 1
    return {
        "source": SOURCE,
        "fetched": end.isoformat(),
        "start": start.isoformat(),
        "end": end.isoformat(),
        "weeks": weeks,
        "total": total,
        "days": days,
    }


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", help="parse a saved HTML file instead of fetching (for tests)")
    ap.add_argument("--out", default=str(DATA))
    args = ap.parse_args()

    page = Path(args.html).read_text(encoding="utf-8", errors="replace") if args.html else fetch_html()
    days, total_header = parse_page(page)
    payload = build_payload(days, total_header)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    active = sum(1 for n in days.values() if n > 0)
    empty = len(days) - active
    peak_day, peak_n = max(days.items(), key=lambda kv: kv[1])
    print(f"start={payload['start']} end={payload['end']} days={len(days)} weeks={payload['weeks']}")
    print(f"total={payload['total']} active={active} empty={empty} peak={peak_n} on {peak_day}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
