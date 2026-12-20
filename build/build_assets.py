#!/usr/bin/env python3
"""Builds the self-contained animated SVG assets for Harsh Vinod Date's GitHub profile."""
import base64, json, os, random, re
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)


def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


SG = b64(os.path.join(BUILD, "fonts", "SpaceGrotesk.woff2"))
JB = b64(os.path.join(BUILD, "fonts", "JetBrainsMono.woff2"))

# The ID/hero/connect builders need the embedded portraits; the contribution-city
# builder only needs the fonts, so keep these optional for `--city-only` in CI.
IMG = {}
_embed = os.path.join(BUILD, "embed")
if os.path.isdir(_embed):
    IMG = {
        "hero": "data:image/png;base64," + b64(os.path.join(_embed, "id_hero.png")),
        "card": "data:image/png;base64," + b64(os.path.join(_embed, "id_card.png")),
        "point": "data:image/png;base64," + b64(os.path.join(_embed, "rp_connect.png")),
    }

# ---- Simple Icons (v13.21.0; Java mark from v6.9.0) ----
ICONS = {}
_icons = os.path.join(BUILD, "icons")
if os.path.isdir(_icons):
    for slug in ["java", "python", "javascript", "nodedotjs", "c", "html5", "css3", "tailwindcss",
                 "bootstrap", "flask", "mysql", "postgresql", "mongodb", "git", "github", "linux",
                 "jenkins", "docker", "react", "express", "gmail", "linkedin"]:
        txt = open(os.path.join(_icons, slug + ".svg"), encoding="utf-8").read()
        m = re.search(r'<path d="([^"]+)"', txt)
        ICONS[slug] = m.group(1)

# Display colours: brand hues, lifted where the official hex is too dark for navy.
COL = {
    "java": "#58bfe0", "python": "#5aa7e8", "javascript": "#f7df1e", "nodedotjs": "#7ed957",
    "c": "#b8c7dc", "html5": "#ff7a59", "css3": "#a98bff", "tailwindcss": "#38bdf8",
    "bootstrap": "#a684ff", "express": "#f5f2ff", "flask": "#f5f2ff", "mysql": "#6aa9e8",
    "postgresql": "#6aa7f5", "mongodb": "#5fcf7a", "git": "#ff7a5c", "github": "#f5f2ff",
    "linux": "#fcc624", "jenkins": "#e86a5c", "docker": "#4aa8ff", "react": "#61dafb",
    "gmail": "#ea4335", "linkedin": "#5b9dff",
}

BLUE, PINK, VIOLET, WHITE, MUTED, DIM = "#2bd9ff", "#ff4f8b", "#8d84ff", "#f5f2ff", "#a9a4c7", "#7f7aa2"

BASE_CSS = """
@font-face{font-family:'Space Grotesk';font-style:normal;font-weight:300 700;font-display:swap;src:url(data:font/woff2;base64,__SG__) format('woff2');}
@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:400 700;font-display:swap;src:url(data:font/woff2;base64,__JB__) format('woff2');}
.sans{font-family:'Space Grotesk','Segoe UI',system-ui,-apple-system,sans-serif;}
.mono{font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
text{font-family:'Space Grotesk','Segoe UI',system-ui,-apple-system,sans-serif;text-rendering:geometricPrecision;}
@keyframes rise{from{opacity:0;transform:translateY(26px);}to{opacity:1;transform:translateY(0);}}
@keyframes riseSm{from{opacity:0;transform:translateY(12px);}to{opacity:1;transform:translateY(0);}}
@keyframes pop{from{opacity:0;transform:translateY(18px) scale(.97);}to{opacity:1;transform:translateY(0) scale(1);}}
@keyframes fade{from{opacity:0;}to{opacity:1;}}
@keyframes maskRise{from{transform:translateY(134px);}to{transform:translateY(0);}}
@keyframes maskRise2{from{transform:translateY(122px);}to{transform:translateY(0);}}
.rise{animation:rise .95s cubic-bezier(.16,1,.3,1) both;}
.riseSm{animation:riseSm .8s cubic-bezier(.16,1,.3,1) both;}
.pop{animation:pop 1s cubic-bezier(.16,1,.3,1) both;}
.fade{animation:fade 1.1s ease both;}
.maskRise{animation:maskRise 1.05s cubic-bezier(.16,1,.3,1) both;}
.maskRise2{animation:maskRise2 1.05s cubic-bezier(.16,1,.3,1) both;}
@media (prefers-reduced-motion: reduce){*{animation:none !important;}}
""".replace("__SG__", SG).replace("__JB__", JB)

META = escape(
    "Harsh Vinod Date - GitHub profile asset. Fonts: Space Grotesk (Copyright 2020 The Space Grotesk "
    "Project Authors) and JetBrains Mono (Copyright 2020 The JetBrains Mono Project Authors), both "
    "licensed under the SIL Open Font License 1.1 - full license texts in assets/LICENSES.txt. "
    "Tech icons: Simple Icons v13.21.0 (https://simpleicons.org, CC0 1.0); Java mark from Simple Icons "
    "v6.9.0 (source: https://www.oracle.com/legal/logos.html). All animations are CSS + SMIL only."
)


def common_defs(p, extra=""):
    return f'''<defs>
<linearGradient id="{p}-bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#110f26"/><stop offset=".55" stop-color="#0b0a17"/><stop offset="1" stop-color="#090813"/></linearGradient>
<linearGradient id="{p}-grad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2bd9ff"/><stop offset=".52" stop-color="#8a86ff"/><stop offset="1" stop-color="#ff4f8b"/></linearGradient>
<linearGradient id="{p}-hair" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2bd9ff" stop-opacity=".62"/><stop offset=".5" stop-color="#f5f2ff" stop-opacity=".16"/><stop offset="1" stop-color="#ff4f8b" stop-opacity=".55"/></linearGradient>
<linearGradient id="{p}-hairSoft" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2bd9ff" stop-opacity=".4"/><stop offset=".55" stop-color="#f5f2ff" stop-opacity=".1"/><stop offset="1" stop-color="#ff4f8b" stop-opacity=".32"/></linearGradient>
<pattern id="{p}-dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.15" fill="#9a95cf" opacity=".15"/></pattern>
<radialGradient id="{p}-glowBlue" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#2bd9ff" stop-opacity=".34"/><stop offset=".6" stop-color="#2bd9ff" stop-opacity=".08"/><stop offset="1" stop-color="#2bd9ff" stop-opacity="0"/></radialGradient>
<radialGradient id="{p}-glowPink" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff4f8b" stop-opacity=".32"/><stop offset=".6" stop-color="#ff4f8b" stop-opacity=".07"/><stop offset="1" stop-color="#ff4f8b" stop-opacity="0"/></radialGradient>
{extra}
</defs>'''


def bg_chrome(p, W, H, glows=""):
    return f'''<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="35" fill="url(#{p}-bg)"/>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="35" fill="url(#{p}-dots)"/>
{glows}
<rect x="1.25" y="1.25" width="{W-2.5}" height="{H-2.5}" rx="34.5" fill="none" stroke="url(#{p}-hair)" stroke-width="1.5"/>'''


def header(p, num, label):
    return f'''<g class="mono">
  <rect x="56" y="39" width="14" height="14" rx="4" fill="url(#{p}-grad)"/>
  <text x="82" y="52" font-size="17" font-weight="600" letter-spacing="2.2" fill="#d6d2ee">HARSH DATE <tspan fill="#7f7aa2">/ GITHUB PROFILE</tspan></text>
  <text x="1144" y="52" text-anchor="end" font-size="16" font-weight="500" letter-spacing="2.6" fill="#8f8ab0">{num} &#8212; {label}</text>
</g>
<line x1="56" y1="72" x2="1144" y2="72" stroke="url(#{p}-hair)" stroke-width="1.2"/>'''


def icon(slug, cx, cy, size, fill):
    s = size / 24.0
    return (f'<g transform="translate({cx - size/2:.2f} {cy - size/2:.2f}) scale({s:.4f})">'
            f'<path d="{ICONS[slug]}" fill="{fill}"/></g>')


def svg_doc(p, W, H, title, desc, defs, body):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="{p}-title {p}-desc" fill="none">
<title id="{p}-title">{escape(title)}</title>
<desc id="{p}-desc">{escape(desc)}</desc>
<metadata id="{p}-meta">{META}</metadata>
<style><![CDATA[{BASE_CSS}]]></style>
{defs}
{body}
</svg>
'''


def write_asset(name, content):
    path = os.path.join(ASSETS, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"{name}: {os.path.getsize(path)/1024:.0f} KB")


# =====================================================================
# 01 - HERO
# =====================================================================
def build_hero():
    p = "hero"
    W, H = 1200, 660

    # typed greeting clip: 10 chars of JetBrains Mono 26px = 156px, + 6 pad
    n = 10
    adv = 26 * 0.6
    # widths: 0, then one char at a time (10 chars), then +6 px padding = 12 values / 12 keyTimes
    widths = [0] + [round(adv * i, 1) for i in range(1, n + 1)] + [162]
    kt = [round(i / (n + 1), 4) for i in range(n + 2)]
    kt[-1] = 1
    vals = ";".join(str(w) for w in widths)
    kt_s = ";".join(f"{k:g}" for k in kt)
    # caret x: before typing, after each revealed char, then resting after the last char
    xs = [64] + [round(64 + adv * i + 2, 1) for i in range(1, n + 1)] + [226]
    xvals = ";".join(str(x) for x in xs)

    clip_extra = f'''<clipPath id="{p}-clip1"><rect x="54" y="168" width="640" height="116"/></clipPath>
<clipPath id="{p}-clip2"><rect x="54" y="288" width="640" height="116"/></clipPath>
<clipPath id="{p}-greetClip"><rect x="64" y="112" width="162" height="40"><animate attributeName="width" values="{vals}" keyTimes="{kt_s}" dur="1.05s" begin="0s" fill="freeze" calcMode="discrete"/></rect></clipPath>
<linearGradient id="{p}-nameGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2bd9ff"/><stop offset=".5" stop-color="#8a86ff"/><stop offset="1" stop-color="#ff4f8b"/></linearGradient>
<linearGradient id="{p}-frame" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#171536"/><stop offset=".6" stop-color="#100f24"/><stop offset="1" stop-color="#0c0b1b"/></linearGradient>
<clipPath id="{p}-frameClip"><rect x="746" y="114" width="392" height="484" rx="34"/></clipPath>
<radialGradient id="{p}-halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#8a86ff" stop-opacity=".3"/><stop offset=".55" stop-color="#2bd9ff" stop-opacity=".1"/><stop offset="1" stop-color="#2bd9ff" stop-opacity="0"/></radialGradient>'''

    defs = common_defs(p, clip_extra)

    roles = ["Full-Stack Developer", "Backend Engineer", "AI/ML Enthusiast", "IT Student"]
    # 16s loop, each role 4s, 0.25s crossfades
    fade_in, fade_out = 0.25 / 16, 0.25 / 16
    step = 4 / 16
    roles_svg = []
    for i, r in enumerate(roles):
        if i == 0:
            kts = [0, step - fade_in, step, 1 - fade_in, 1]
            ops = [1, 1, 0, 0, 1]
            tys = ["0 0", "0 0", "0 -10", "0 -10", "0 0"]
        elif i == 3:
            kts = [0, i * step, i * step + fade_in, 1 - fade_out, 1]
            ops = [0, 0, 1, 1, 0]
            tys = ["0 10", "0 10", "0 0", "0 0", "0 -10"]
        else:
            kts = [0, i * step, i * step + fade_in, (i + 1) * step - fade_out, (i + 1) * step, 1]
            ops = [0, 0, 1, 1, 0, 0]
            tys = ["0 10", "0 10", "0 0", "0 0", "0 -10", "0 -10"]
        role_kt_s = ";".join(f"{k:.6f}" for k in kts)
        op_s = ";".join(str(o) for o in ops)
        ty_s = ";".join(tys)
        base_op = 1 if i == 0 else 0
        roles_svg.append(f'''<g opacity="{base_op}">
  <animate attributeName="opacity" values="{op_s}" keyTimes="{role_kt_s}" dur="16s" begin="0s" repeatCount="indefinite"/>
  <animateTransform attributeName="transform" type="translate" values="{ty_s}" keyTimes="{role_kt_s}" dur="16s" begin="0s" repeatCount="indefinite" additive="sum"/>
  <text x="88" y="452" font-size="32" font-weight="600" fill="#f3f0ff" letter-spacing="-.2">{r}</text>
</g>''')

    body = f'''{bg_chrome(p, W, H, f"""<ellipse cx="210" cy="40" rx="520" ry="360" fill="url(#{p}-glowBlue)" opacity=".8"/>
<ellipse cx="1060" cy="650" rx="520" ry="380" fill="url(#{p}-glowPink)" opacity=".85"/>""")}
{header(p, "01", "HELLO")}

<!-- LEFT: copy -->
<g class="mono" clip-path="url(#{p}-greetClip)">
  <text x="64" y="142" font-size="26" font-weight="500" fill="#2bd9ff">Hello, I&#8217;m</text>
</g>
<rect x="226" y="118" width="12" height="28" rx="2" fill="#2bd9ff">
  <animate attributeName="x" values="{xvals}" keyTimes="{kt_s}" dur="1.05s" begin="0s" fill="freeze" calcMode="discrete"/>
  <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.45;.5;.95;1" dur="1.05s" begin="0s" repeatCount="indefinite"/>
</rect>

<g clip-path="url(#{p}-clip1)">
  <g class="maskRise" style="animation-delay:.16s">
    <text x="58" y="270" font-size="126" font-weight="700" letter-spacing="-3" fill="#f6f3ff">HARSH</text>
  </g>
</g>
<g clip-path="url(#{p}-clip2)">
  <g class="maskRise2" style="animation-delay:.30s">
    <text x="58" y="386" font-size="126" font-weight="700" letter-spacing="-3" fill="url(#{p}-nameGrad)">DATE</text>
  </g>
</g>

<!-- cycling roles -->
<g class="rise" style="animation-delay:.55s">
  <rect x="64" y="424" width="8" height="32" rx="4" fill="url(#{p}-grad)"/>
  {"".join(roles_svg)}
</g>

<!-- pitch -->
<text x="64" y="504" font-size="25" font-weight="400" fill="#c8c3e3" class="sans rise" style="animation-delay:.72s">
  <tspan x="64" y="504">I turn ideas into secure, practical full-stack</tspan>
  <tspan x="64" y="538">and AI-powered applications.</tspan>
</text>

<line x1="64" y1="572" x2="660" y2="572" stroke="url(#{p}-hair)" stroke-width="1.2" class="fade" style="animation-delay:.85s"/>

<!-- location / college row -->
<g class="riseSm" style="animation-delay:.92s">
  <g transform="translate(64 584)">
    <path d="M11 1.5c-4.4 0-8 3.5-8 7.9 0 5.9 8 13.1 8 13.1s8-7.2 8-13.1c0-4.4-3.6-7.9-8-7.9zm0 10.8a3 3 0 110-6 3 3 0 010 6z" fill="#2bd9ff"/>
  </g>
  <text x="96" y="604" class="mono" font-size="19" font-weight="500" letter-spacing=".4" fill="#dedaf4">MUMBAI, IN</text>
  <circle cx="224" cy="597" r="2.4" fill="#5d5982"/>
  <g transform="translate(242 582)">
    <path d="M12 1L0 6.4l12 5.4 10-4.5V16h3V6.4L12 1zM5 12.4v4.1c0 1.8 3.1 3.3 7 3.3s7-1.5 7-3.3v-4.1l-7 3.2-7-3.2z" fill="#ff4f8b"/>
  </g>
  <text x="274" y="604" class="mono" font-size="18.5" font-weight="500" letter-spacing=".2" fill="#cfcbe8">DON BOSCO INSTITUTE OF TECHNOLOGY</text>
</g>

<!-- RIGHT: portrait panel -->
<g class="pop" style="animation-delay:.22s">
  <rect x="746" y="114" width="392" height="484" rx="34" fill="url(#{p}-frame)" stroke="url(#{p}-hair)" stroke-width="1.4"/>
  <g clip-path="url(#{p}-frameClip)">
    <rect x="746" y="114" width="392" height="484" fill="url(#{p}-dots)" opacity=".7"/>
    <ellipse cx="820" cy="330" rx="200" ry="250" fill="url(#{p}-glowBlue)"/>
    <ellipse cx="1080" cy="470" rx="210" ry="240" fill="url(#{p}-glowPink)" opacity=".8"/>
    <circle cx="942" cy="356" r="210" fill="url(#{p}-halo)"/>
    <circle cx="942" cy="356" r="192" fill="none" stroke="url(#{p}-grad)" stroke-width="1.4" opacity=".38"/>
    <circle cx="942" cy="356" r="158" fill="none" stroke="#f5f2ff" stroke-width="1" opacity=".1" stroke-dasharray="3 10"/>
    <g transform="translate(942 356)">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="64s" begin="0s" repeatCount="indefinite"/>
        <circle cx="0" cy="0" r="192" fill="none" stroke="url(#{p}-grad)" stroke-width="2.6" stroke-dasharray="86 620" stroke-linecap="round" opacity=".95"/>
      </g>
    </g>
  </g>
  <image href="{IMG['hero']}" x="702" y="168" width="480" height="466" preserveAspectRatio="xMidYMid meet"/>

  <!-- floating tags -->
  <g>
    <rect x="766" y="94" width="138" height="34" rx="17" fill="#12112a" stroke="url(#{p}-hairSoft)" stroke-width="1.2"/>
    <circle cx="785" cy="111" r="4" fill="#2bd9ff"/>
    <text x="797" y="116" class="mono" font-size="14.5" font-weight="600" letter-spacing="1.4" fill="#e2def6">FULL-STACK</text>
  </g>
  <g>
    <rect x="1006" y="580" width="132" height="34" rx="17" fill="#12112a" stroke="url(#{p}-hairSoft)" stroke-width="1.2"/>
    <circle cx="1025" cy="597" r="4" fill="#ff4f8b"/>
    <text x="1037" y="602" class="mono" font-size="14.5" font-weight="600" letter-spacing="1.4" fill="#e2def6">AI / ML</text>
  </g>
</g>'''

    doc = svg_doc(
        p, W, H,
        "Harsh Vinod Date - Full-Stack Developer, Backend Engineer, AI/ML Enthusiast and IT Student in Mumbai",
        "Animated intro card: Hello, I'm Harsh Date. Four cycling roles, a one-line pitch, location "
        "Mumbai, India, Don Bosco Institute of Technology, and an illustrated portrait.",
        defs, body,
    )
    write_asset("hero.svg", doc)


# =====================================================================
# 02 - ABOUT & LIFE
# =====================================================================
def build_about():
    p = "life"
    W, H = 1200, 640

    extra = f'''<linearGradient id="{p}-panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#151334"/><stop offset=".6" stop-color="#100f24"/><stop offset="1" stop-color="#0c0b1b"/></linearGradient>
<linearGradient id="{p}-illus" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1840"/><stop offset=".55" stop-color="#111028"/><stop offset="1" stop-color="#0c0b1c"/></linearGradient>
<linearGradient id="{p}-pad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#211e4a"/><stop offset="1" stop-color="#12112b"/></linearGradient>
<radialGradient id="{p}-halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#8d84ff" stop-opacity=".35"/><stop offset="1" stop-color="#8d84ff" stop-opacity="0"/></radialGradient>'''
    defs = common_defs(p, extra)

    rows = [
        ("01", "Full-Stack Development", "React, Node.js, Express, Flask, Tailwind and Bootstrap."),
        ("02", "Backend &amp; APIs", "REST services backed by PostgreSQL, MySQL and MongoDB."),
        ("03", "DevSecOps &amp; CI/CD", "Python secret scanning, Jenkins gates and Docker checks."),
        ("04", "AI &amp; Machine Learning", "Generative AI training and applied ML prediction projects."),
    ]
    rows_svg = []
    for i, (num, title, desc) in enumerate(rows):
        top = 316 + i * 70
        rows_svg.append(f'''<g class="rise" style="animation-delay:{0.22 + i * 0.09:.2f}s">
  <text x="64" y="{top+25}" class="mono" font-size="15" font-weight="600" letter-spacing="1.2" fill="#2bd9ff">{num}</text>
  <text x="104" y="{top+25}" font-size="23.5" font-weight="600" fill="#f3f0ff" letter-spacing="-.2">{title}</text>
  <text x="104" y="{top+52}" font-size="17.5" font-weight="400" fill="#a9a4c7">{desc}</text>
  <line x1="64" y1="{top+69}" x2="640" y2="{top+69}" stroke="#f5f2ff" stroke-opacity=".07" stroke-width="1"/>
</g>''')

    # --- carousel slides ---
    seg_w = 130.5
    seg_x = [692, 834.5, 977]
    bars_svg = []
    for i, x in enumerate(seg_x):
        bars_svg.append(f'<rect x="{x}" y="126" width="{seg_w}" height="5" rx="2.5" fill="#262448"/>')
    bar_anims = [
        (692, "0;130.5;130.5", "0;0.3333;1", 130.5),
        (834.5, "0;0;130.5;130.5", "0;0.3333;0.6667;1", 0),
        (977, "0;0;130.5", "0;0.6667;1", 0),
    ]
    for x, vals, kts, base in bar_anims:
        bars_svg.append(f'''<rect x="{x}" y="126" width="{base}" height="5" rx="2.5" fill="url(#{p}-grad)"><animate attributeName="width" values="{vals}" keyTimes="{kts}" dur="12s" begin="0s" repeatCount="indefinite"/></rect>''')

    def sparkle(cx, cy, s, fill, dur, begin_phase=0.0):
        # 4-point star, twinkle delay encoded with keyTimes (all begin at 0s)
        kt = f"{0};{0.25+begin_phase:.2f};{0.5+begin_phase:.2f};{0.75+begin_phase:.2f};1"
        return f'''<g transform="translate({cx} {cy})">
  <path d="M0 {-s} Q0 0 {s} 0 Q0 0 0 {s} Q0 0 {-s} 0 Q0 0 0 {-s} Z" fill="{fill}">
    <animate attributeName="opacity" values=".35;1;.35;.35;.35" keyTimes="0;.25;.5;.75;1" dur="{dur}s" begin="0s" repeatCount="indefinite"/>
  </path>
</g>'''

    # slide 1: code editor
    code_lines = f'''<g transform="translate(692 148)">
  <rect x="0" y="0" width="416" height="232" rx="20" fill="url(#{p}-illus)"/>
  <rect x="0" y="0" width="416" height="232" rx="20" fill="url(#{p}-dots)" opacity=".6"/>
  <rect x="22" y="20" width="372" height="192" rx="14" fill="#0a0918" stroke="#2b2954" stroke-width="1.2"/>
  <circle cx="42" cy="40" r="4" fill="#ff4f8b"/><circle cx="60" cy="40" r="4" fill="#ffd166"/><circle cx="78" cy="40" r="4" fill="#2bd9ff"/>
  <line x1="22" y1="54" x2="394" y2="54" stroke="#f5f2ff" stroke-opacity=".08" stroke-width="1"/>
  <text x="42" y="86" class="mono" font-size="14" font-weight="500" fill="#e8e4fb"><tspan fill="#8d84ff" font-weight="600">const</tspan> stack = [<tspan fill="#2bd9ff">"Java"</tspan>, <tspan fill="#2bd9ff">"Python"</tspan>, <tspan fill="#2bd9ff">"JS"</tspan>];</text>
  <text x="42" y="112" class="mono" font-size="14" font-weight="500" fill="#e8e4fb"><tspan fill="#ff7fa8" font-weight="600">function</tspan> build(idea) {{</text>
  <text x="58" y="138" class="mono" font-size="14" font-weight="500" fill="#e8e4fb"><tspan fill="#ff7fa8" font-weight="600">return</tspan> ship(idea) <tspan fill="#7ee787">&amp;&amp;</tspan> learn();</text>
  <text x="58" y="164" class="mono" font-size="14" font-weight="500" fill="#e8e4fb">}}}}</text>
  <rect x="74" y="150" width="8" height="17" rx="1.5" fill="#2bd9ff"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.45;.5;.95;1" dur="1.05s" begin="0s" repeatCount="indefinite"/></rect>
  <text x="42" y="192" class="mono" font-size="13" fill="#77739a">// ship, measure, learn</text>
</g>'''

    # slide 2: AI node graph
    in_nodes = [(94, 78), (94, 116), (94, 154)]
    mid_nodes = [(208, 88), (208, 142)]
    out_node = (322, 115)
    lines = []
    for ix, iy in in_nodes:
        for mx, my in mid_nodes:
            lines.append(f'<line x1="{ix}" y1="{iy}" x2="{mx}" y2="{my}" stroke="#2bd9ff" stroke-opacity=".22" stroke-width="1.5"/>')
    for mx, my in mid_nodes:
        lines.append(f'<line x1="{mx}" y1="{my}" x2="{out_node[0]}" y2="{out_node[1]}" stroke="#ff4f8b" stroke-opacity=".45" stroke-width="1.6"/>')
    nodes = []
    for ix, iy in in_nodes:
        nodes.append(f'<circle cx="{ix}" cy="{iy}" r="9" fill="#0e0d22" stroke="#2bd9ff" stroke-width="2"/><circle cx="{ix}" cy="{iy}" r="3" fill="#2bd9ff"/>')
    for mx, my in mid_nodes:
        nodes.append(f'<circle cx="{mx}" cy="{my}" r="11" fill="#0e0d22" stroke="#8d84ff" stroke-width="2"/><circle cx="{mx}" cy="{my}" r="3.6" fill="#8d84ff"/>')
    nodes.append(f'<circle cx="322" cy="115" r="22" fill="#ff4f8b" opacity=".16"/><circle cx="322" cy="115" r="14" fill="url(#{p}-grad)"/><circle cx="322" cy="115" r="5" fill="#0b0a17"/>')
    ai_slide = f'''<g transform="translate(692 148)">
  <rect x="0" y="0" width="416" height="232" rx="20" fill="url(#{p}-illus)"/>
  <rect x="0" y="0" width="416" height="232" rx="20" fill="url(#{p}-dots)" opacity=".6"/>
  <ellipse cx="208" cy="116" rx="180" ry="106" fill="url(#{p}-halo)" opacity=".55"/>
  {"".join(lines)}
  {"".join(nodes)}
  <text x="94" y="42" text-anchor="middle" class="mono" font-size="12" letter-spacing="1.8" fill="#8f8ab0">INPUT</text>
  <text x="208" y="42" text-anchor="middle" class="mono" font-size="12" letter-spacing="1.8" fill="#8f8ab0">MODEL</text>
  <text x="322" y="42" text-anchor="middle" class="mono" font-size="12" letter-spacing="1.8" fill="#8f8ab0">OUTPUT</text>
  {sparkle(52, 74, 10, "#2bd9ff", 2.8)}
  {sparkle(360, 70, 8, "#ff4f8b", 3.2)}
  {sparkle(286, 186, 7, "#ffd166", 2.4)}
  <rect x="24" y="188" width="212" height="32" rx="16" fill="#13122b" stroke="#2b2954" stroke-width="1.2"/>
  <text x="40" y="209" class="mono" font-size="13.5" font-weight="500" fill="#cfcbe8"><tspan fill="#2bd9ff">&gt;</tspan> prompt.optimize()</text>
</g>'''

    # slide 3: gamepad
    game_slide = f'''<g transform="translate(692 148)">
  <rect x="0" y="0" width="416" height="232" rx="20" fill="url(#{p}-illus)"/>
  <rect x="0" y="0" width="416" height="232" rx="20" fill="url(#{p}-dots)" opacity=".6"/>
  <ellipse cx="208" cy="120" rx="150" ry="104" fill="url(#{p}-halo)" opacity=".6"/>
  <circle cx="208" cy="112" r="92" fill="none" stroke="url(#{p}-grad)" stroke-opacity=".25" stroke-width="1.4" stroke-dasharray="4 10"/>
  <path d="M140 94 C144 72 162 66 180 72 L236 72 C254 66 272 72 276 94 C286 124 288 156 272 168 C258 178 242 164 232 148 L184 148 C174 164 158 178 144 168 C128 156 130 124 140 94 Z" fill="url(#{p}-pad)" stroke="url(#{p}-hair)" stroke-width="1.8"/>
  <rect x="164" y="100" width="12" height="38" rx="3" fill="#e8e4fb"/><rect x="151" y="113" width="38" height="12" rx="3" fill="#e8e4fb"/>
  <circle cx="242" cy="102" r="8" fill="#ff4f8b"/><circle cx="258" cy="118" r="8" fill="#2bd9ff"/><circle cx="242" cy="134" r="8" fill="#ffd166"/><circle cx="226" cy="118" r="8" fill="#8d84ff"/>
  <rect x="196" y="112" width="24" height="8" rx="4" fill="#6f6b95"/>
  <rect x="38" y="34" width="108" height="30" rx="15" fill="#13122b" stroke="#2b2954" stroke-width="1.2"/>
  <circle cx="56" cy="49" r="4" fill="#7ee787"/>
  <text x="68" y="54" class="mono" font-size="12.5" font-weight="500" letter-spacing="1.2" fill="#cfcbe8">PLAYER 1</text>
  {sparkle(338, 56, 9, "#2bd9ff", 3.0)}
  {sparkle(350, 180, 7, "#ff4f8b", 2.6)}
</g>'''

    slides = [
        {"name": "Coding", "title": "Coding", "desc": ("Side projects, DSA in Java and turning", "ideas into things that ship."),
         "art": code_lines, "opacity": ("1;1;0;0;1", "0;0.3125;0.3333;0.9792;1"), "base": 1},
        {"name": "AI tools", "title": "AI tools", "desc": ("Hands-on with generative AI and ML —", "from model training to real workflows."),
         "art": ai_slide, "opacity": ("0;0;1;1;0;0", "0;0.3333;0.3542;0.6458;0.6667;1"), "base": 0},
        {"name": "Gaming", "title": "Gaming", "desc": ("A good game clears the head and resets", "focus for the next build."),
         "art": game_slide, "opacity": ("0;0;1;1;0", "0;0.6667;0.6875;0.9792;1"), "base": 0},
    ]
    slides_svg = []
    for i, s in enumerate(slides):
        vals, kts = s["opacity"]
        slides_svg.append(f'''<g opacity="{s['base']}">
  <animate attributeName="opacity" values="{vals}" keyTimes="{kts}" dur="12s" begin="0s" repeatCount="indefinite"/>
  {s["art"]}
  <text x="692" y="416" class="mono" font-size="14.5" font-weight="600" letter-spacing="2.2" fill="#2bd9ff">0{i+1} / 03</text>
  <text x="1108" y="416" text-anchor="end" class="mono" font-size="12.5" font-weight="500" letter-spacing="1.8" fill="#7f7aa2">INTEREST</text>
  <text x="692" y="458" font-size="34" font-weight="600" fill="#f5f2ff" letter-spacing="-.3">{s["title"]}</text>
  <text x="692" y="492" font-size="19.5" font-weight="400" fill="#b3aed0">{s["desc"][0]}</text>
  <text x="692" y="518" font-size="19.5" font-weight="400" fill="#b3aed0">{s["desc"][1]}</text>
</g>''')

    body = f'''{bg_chrome(p, W, H, f"""<ellipse cx="230" cy="40" rx="520" ry="340" fill="url(#{p}-glowBlue)" opacity=".75"/>
<ellipse cx="1080" cy="620" rx="440" ry="340" fill="url(#{p}-glowPink)" opacity=".8"/>""")}
{header(p, "02", "ABOUT &amp; LIFE")}

<!-- LEFT: about + capabilities -->
<text x="64" y="112" class="mono riseSm" font-size="16" font-weight="600" letter-spacing="2.6" fill="#2bd9ff" style="animation-delay:.02s">WHO I AM</text>
<text x="62" y="178" class="rise" font-size="58" font-weight="700" letter-spacing="-1.6" fill="#f6f3ff" style="animation-delay:.06s">Beyond the code.</text>
<text x="64" y="216" class="riseSm" font-size="21" font-weight="400" fill="#b9b4d6" style="animation-delay:.14s">
  <tspan x="64" y="216">IT student in Mumbai who learns by shipping — from</tspan>
  <tspan x="64" y="244">full-stack apps and security tools to applied AI.</tspan>
</text>
<rect x="64" y="276" width="12" height="12" rx="4" fill="url(#{p}-grad)"/>
<text x="86" y="287" class="mono" font-size="14.5" font-weight="600" letter-spacing="2.4" fill="#8f8ab0">CAPABILITIES</text>
<line x1="64" y1="300" x2="640" y2="300" stroke="#f5f2ff" stroke-opacity=".08" stroke-width="1"/>
{"".join(rows_svg)}

<!-- RIGHT: interests carousel -->
<g class="pop" style="animation-delay:.18s">
  <rect x="664" y="96" width="472" height="500" rx="32" fill="url(#{p}-panel)" stroke="url(#{p}-hair)" stroke-width="1.4"/>
  {"".join(bars_svg)}
  {"".join(slides_svg)}
</g>'''

    doc = svg_doc(
        p, W, H,
        "About Harsh Date - capabilities and life beyond code",
        "Capabilities beside a three-slide interests carousel (Coding, AI tools, Gaming) that advances "
        "every four seconds with segment progress bars.",
        defs, body,
    )
    write_asset("about-life.svg", doc)


# =====================================================================
# 03 - STACK
# =====================================================================
def build_stack():
    p = "stack"
    W, H = 1200, 650

    extra = f'''<radialGradient id="{p}-core" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#8d84ff" stop-opacity=".4"/><stop offset=".55" stop-color="#2bd9ff" stop-opacity=".14"/><stop offset="1" stop-color="#2bd9ff" stop-opacity="0"/></radialGradient>
<linearGradient id="{p}-o1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2bd9ff" stop-opacity=".7"/><stop offset="1" stop-color="#2bd9ff" stop-opacity=".12"/></linearGradient>
<linearGradient id="{p}-o2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff4f8b" stop-opacity=".65"/><stop offset="1" stop-color="#ff4f8b" stop-opacity=".12"/></linearGradient>
<linearGradient id="{p}-o3" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8d84ff" stop-opacity=".7"/><stop offset="1" stop-color="#8d84ff" stop-opacity=".14"/></linearGradient>
<linearGradient id="{p}-chip" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17153a"/><stop offset="1" stop-color="#111027"/></linearGradient>'''
    defs = common_defs(p, extra)

    # ---- grouped stack chips ----
    groups = [
        ("LANGUAGES", [("Java", "java"), ("Python", "python"), ("JavaScript", "javascript"), ("C", "c")]),
        ("WEB &amp; BACKEND", [("HTML", "html5"), ("CSS", "css3"), ("Tailwind CSS", "tailwindcss"), ("Bootstrap", "bootstrap"),
                                ("Node.js", "nodedotjs"), ("Express", "express"), ("Flask", "flask")]),
        ("DATA &amp; STORAGE", [("MySQL", "mysql"), ("PostgreSQL", "postgresql"), ("MongoDB", "mongodb")]),
        ("TOOLS &amp; DEVOPS", [("Git", "git"), ("GitHub", "github"), ("Linux", "linux"), ("Jenkins", "jenkins"), ("Docker", "docker")]),
    ]
    x0, xmax, gap, ch = 64, 640, 10, 40
    label_y = 260
    chips_svg = []
    chip_index = 0
    for gi, (gname, items) in enumerate(groups):
        g = f'''<g class="riseSm" style="animation-delay:{0.08 + gi * 0.06:.2f}s">
  <rect x="64" y="{label_y-12}" width="11" height="11" rx="3.5" fill="url(#{p}-grad)"/>
  <text x="84" y="{label_y}" class="mono" font-size="14.5" font-weight="600" letter-spacing="2.3" fill="#8f8ab0">{gname}</text>
</g>'''
        chips_svg.append(g)
        cx, top = x0, label_y + 12
        for label, slug in items:
            w = 46 + len(label) * 10.8
            if cx + w > xmax + 0.5:
                cx = x0
                top += ch + 10
            d = 0.12 + chip_index * 0.025
            chips_svg.append(f'''<g class="riseSm" style="animation-delay:{d:.3f}s">
  <rect x="{cx:.1f}" y="{top}" width="{w:.1f}" height="{ch}" rx="12" fill="url(#{p}-chip)" stroke="#2d2b58" stroke-width="1.1"/>
  <circle cx="{cx+18.5:.1f}" cy="{top+20}" r="3.5" fill="{COL[slug]}"/>
  <text x="{cx+30:.1f}" y="{top+26}" class="mono" font-size="18" font-weight="500" fill="#ece9fb">{label}</text>
</g>''')
            cx += w + gap
            chip_index += 1
        last_top = top
        label_y = last_top + ch + 30

    # ---- orbital diagram: three boldly tilted elliptical orbits ----
    # The rings keep their fixed tilts (so they can cross like an atom), while every icon
    # gently drifts along its own ring (+/-7 deg, +/-6 deg on the inner ring). Home angles
    # were collision-tested over the full 2145 s motion cycle (see build/stack_check.py):
    # tiles, labels, the centre badge, the chip column and the SVG edges always stay clear.
    # Small "electron" dots make complete laps on each ring for continuous orbital motion.
    cx0, cy0 = 900, 356
    orbital = [
        {"tilt": -28, "R": 214, "K": 0.46, "dur": 11, "amp": 7, "grad": "o1", "dot_dur": 19, "dot_a": 68,
         "icons": [("Python", 318), ("Java", 352), ("JavaScript", 140), ("Node.js", 183)]},
        {"tilt": 28, "R": 214, "K": 0.46, "dur": 13, "amp": 7, "grad": "o2", "dot_dur": 24, "dot_a": 200,
         "icons": [("React", 158), ("Flask", 211), ("MongoDB", 328), ("PostgreSQL", 16)]},
        {"tilt": 80, "R": 195, "K": 0.45, "dur": 15, "amp": 6, "grad": "o3", "dot_dur": 16, "dot_a": 292,
         "icons": [("Git", 160), ("Docker", 206), ("Jenkins", 28), ("Linux", 336)]},
    ]
    SLUG = {"Python": "python", "Java": "java", "JavaScript": "javascript", "Node.js": "nodedotjs",
            "React": "react", "Flask": "flask", "MongoDB": "mongodb", "PostgreSQL": "postgresql",
            "Git": "git", "Docker": "docker", "Jenkins": "jenkins", "Linux": "linux"}
    RING_COL = {"o1": "#2bd9ff", "o2": "#ff4f8b", "o3": "#8d84ff"}

    orbits = []
    dots_svg = []
    for o in orbital:
        tilt, R, K, grad = o["tilt"], o["R"], o["K"], o["grad"]
        orbits.append(f'''<g transform="translate({cx0} {cy0}) rotate({tilt})">
  <ellipse rx="{R + 12}" ry="{R*K + 7:.1f}" fill="none" stroke="#f5f2ff" stroke-width="1" stroke-opacity=".07" stroke-dasharray="2 10"/>
  <ellipse rx="{R}" ry="{R*K:.1f}" fill="none" stroke="url(#{p}-{grad})" stroke-width="2" opacity=".9"/>
</g>''')
        a0, ddur, col = o["dot_a"], o["dot_dur"], RING_COL[grad]
        dots_svg.append(f'''<g transform="translate({cx0} {cy0}) rotate({tilt})">
  <g transform="scale(1 {K})">
    <g transform="rotate({a0})">
      <animateTransform attributeName="transform" type="rotate" from="{a0}" to="{a0+360}" dur="{ddur}s" begin="0s" repeatCount="indefinite"/>
      <g transform="translate({R} 0)">
        <g transform="rotate({-a0})">
          <animateTransform attributeName="transform" type="rotate" from="{-a0}" to="{-(a0+360)}" dur="{ddur}s" begin="0s" repeatCount="indefinite"/>
          <g transform="scale(1 {1/K:.4f})">
            <g transform="rotate({-tilt})">
              <circle r="10" fill="{col}" opacity=".16"/>
              <circle r="4.2" fill="{col}"/>
              <circle r="2" fill="#ffffff" opacity=".9"/>
            </g>
          </g>
        </g>
      </g>
    </g>
  </g>
</g>''')

    icons_svg = []
    for o in orbital:
        tilt, R, K, dur, amp = o["tilt"], o["R"], o["K"], o["dur"], o["amp"]
        kmid = f"0;0.25;0.75;1"
        kspl = "0.37 0 0.63 1;0.37 0 0.63 1;0.37 0 0.63 1"
        for label, phi in o["icons"]:
            color = COL[SLUG[label]]
            fwd = f"{phi};{phi+amp};{phi-amp};{phi}"
            bwd = f"{-phi};{-(phi+amp)};{-(phi-amp)};{-phi}"
            icons_svg.append(f'''<g transform="translate({cx0} {cy0}) rotate({tilt})">
  <g transform="scale(1 {K})">
    <g transform="rotate({phi})">
      <animateTransform attributeName="transform" type="rotate" values="{fwd}" keyTimes="{kmid}" dur="{dur}s" begin="0s" repeatCount="indefinite" calcMode="spline" keySplines="{kspl}"/>
      <g transform="translate({R} 0)">
        <g transform="rotate({-phi})">
          <animateTransform attributeName="transform" type="rotate" values="{bwd}" keyTimes="{kmid}" dur="{dur}s" begin="0s" repeatCount="indefinite" calcMode="spline" keySplines="{kspl}"/>
          <g transform="scale(1 {1/K:.3f})">
            <g transform="rotate({-tilt})">
              <circle r="30" fill="{color}" opacity=".09"/>
              <rect x="-21" y="-21" width="42" height="42" rx="13" fill="#100f24" stroke="{color}" stroke-opacity=".62" stroke-width="1.4"/>
              {icon(SLUG[label], 0, 0, 25, color)}
              <text x="0" y="38" text-anchor="middle" class="mono" font-size="15.5" font-weight="500" letter-spacing=".2" fill="#e9e5fb" stroke="#0b0a17" stroke-width="4.5" stroke-linejoin="round" paint-order="stroke">{label}</text>
            </g>
          </g>
        </g>
      </g>
    </g>
  </g>
</g>''')
    orbit_core = f'''<circle cx="{cx0}" cy="{cy0}" r="108" fill="url(#{p}-core)"/>
<circle cx="{cx0}" cy="{cy0}" r="54" fill="#100f24" stroke="url(#{p}-grad)" stroke-width="2"/>
<circle cx="{cx0}" cy="{cy0}" r="45" fill="none" stroke="#f5f2ff" stroke-opacity=".1" stroke-width="1"/>
<text x="{cx0}" y="{cy0+10}" text-anchor="middle" class="mono" font-size="27" font-weight="700" fill="url(#{p}-grad)">&lt;/&gt;</text>'''

    body = f'''{bg_chrome(p, W, H, f"""<ellipse cx="200" cy="40" rx="500" ry="340" fill="url(#{p}-glowBlue)" opacity=".7"/>
<ellipse cx="1080" cy="640" rx="460" ry="340" fill="url(#{p}-glowPink)" opacity=".8"/>""")}
{header(p, "03", "STACK")}

<!-- LEFT: heading + grouped chips -->
<text x="64" y="114" class="mono riseSm" font-size="16" font-weight="600" letter-spacing="2.6" fill="#2bd9ff" style="animation-delay:.02s">WHAT I BUILD WITH</text>
<text x="62" y="176" class="rise" font-size="56" font-weight="700" letter-spacing="-1.5" fill="#f6f3ff" style="animation-delay:.06s">Tools I build with.</text>
<text x="64" y="212" class="riseSm" font-size="21" fill="#b9b4d6" style="animation-delay:.12s">From first commit to CI/CD pipeline.</text>
{"".join(chips_svg)}

<!-- RIGHT: orbiting stack -->
<g class="fade" style="animation-delay:.15s">
  {"".join(orbits)}
  {"".join(dots_svg)}
  {"".join(icons_svg)}
  {orbit_core}
</g>'''

    doc = svg_doc(
        p, W, H,
        "Harsh Date's tech stack - labelled tool icons drifting along three tilted elliptical orbits and grouped chips",
        "Labelled tool icons drift gently along three tilted elliptical orbits that cross around a centre "
        "code badge, with small dots making full laps; beside them are grouped stack chips: languages, "
        "web and backend, data and storage, tools and DevOps.",
        defs, body,
    )
    write_asset("stack.svg", doc)


# =====================================================================
# 04 - CONTRIBUTION CITY
# =====================================================================
def build_city():
    import datetime, math, sys
    sys.path.insert(0, BUILD)
    import city_route as CR

    p = "city"
    W, H = 1200, 700
    data, active = CR.load_contributions()
    st = CR.stats(data, active)
    SX, SY, OX, OY = CR.SX, CR.SY, CR.OX, CR.OY
    HW, HD = CR.HW, CR.HD
    start_d = datetime.date.fromisoformat(st["start"])
    end_d = datetime.date.fromisoformat(st["end"])
    # cell -> contribution count for every real day in the rolling calendar
    # (the last week can be partial, so not every u/v slot exists on every day)
    day_cells = {}
    for ds, n in data["days"].items():
        d = (datetime.date.fromisoformat(ds) - start_d).days
        day_cells[(d // 7, d % 7)] = n
    water_wave_cells = [(1, 5), (4, 1), (7, 3), (11, 2), (15, 6), (18, 1), (21, 0), (26, 1),
                        (31, 0), (33, 5), (36, 1), (40, 0), (46, 5), (48, 2), (50, 6)]

    def ground(u, v):
        return (OX + (u - v) * SX, OY + (u + v) * SY)

    def gpts(points):
        return " ".join(f"{x:.2f},{y:.2f}" for x, y in points)

    def diamond(u, v, half):
        cx, cy = ground(u, v)
        return [(cx, cy - 2 * half * SY), (cx + 2 * half * SX, cy),
                (cx, cy + 2 * half * SY), (cx - 2 * half * SX, cy)]

    def fmt_day(d):
        return f"{d.day} {d.strftime('%b')} {d.year}"

    COLS = {
        "blue":   dict(base="#2bd9ff", light="#b3f3ff", mid="#1b83ad", dark="#0e486d"),
        "violet": dict(base="#8d84ff", light="#d0ccff", mid="#6057c8", dark="#372f8d"),
        "pink":   dict(base="#ff4f8b", light="#ffb6cd", mid="#c73a6d", dark="#771d42"),
        "gold":   dict(base="#ffd166", light="#fff1c0", mid="#c28e2e", dark="#775415"),
    }

    # ---- route / fish geometry (relative to the route's start point) ----
    # Fit the fish loop around the current towers so that as the rolling
    # contribution calendar scrolls, the fish stays in open water.
    route = CR.plan_route(data, active)
    route_d = CR.route_path_d(route)
    p0x, p0y = ground(*route[0])
    snacks = CR.snack_schedule(CR.choose_snacks(data, wps=route), wps=route, data=data, active=active)
    if snacks:
        last_bite = max(s["frac"] for s in snacks)
        r0 = min(0.955, max(CR.RESPAWN, last_bite + 0.045))
    else:
        r0 = CR.RESPAWN
    r1 = min(0.985, r0 + 0.028)

    extra = f'''<linearGradient id="{p}-tile" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#171538"/><stop offset="1" stop-color="#100f24"/></linearGradient>
<linearGradient id="{p}-panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16143b"/><stop offset=".55" stop-color="#0e1029"/><stop offset="1" stop-color="#09162a"/></linearGradient>
<linearGradient id="{p}-board" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14375c"/><stop offset=".5" stop-color="#0c2542"/><stop offset="1" stop-color="#08192f"/></linearGradient>
<radialGradient id="{p}-waterGlow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#2bd9ff" stop-opacity=".3"/><stop offset=".55" stop-color="#2bd9ff" stop-opacity=".08"/><stop offset="1" stop-color="#2bd9ff" stop-opacity="0"/></radialGradient>
<radialGradient id="{p}-orbGrad" cx=".38" cy=".3" r=".75"><stop offset="0" stop-color="#fff8dc"/><stop offset=".45" stop-color="#ffd166"/><stop offset="1" stop-color="#ee8a2e"/></radialGradient>
<radialGradient id="{p}-orbGlow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd166" stop-opacity=".58"/><stop offset=".55" stop-color="#ffd166" stop-opacity=".16"/><stop offset="1" stop-color="#ffd166" stop-opacity="0"/></radialGradient>
<linearGradient id="{p}-fishGrad" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff5cf"/><stop offset=".42" stop-color="#ffc34d"/><stop offset="1" stop-color="#ff754f"/></linearGradient>
<linearGradient id="{p}-finGrad" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#ffd166"/><stop offset=".55" stop-color="#ff9a4d"/><stop offset="1" stop-color="#ff5f8a"/></linearGradient>
<filter id="{p}-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="11"/></filter>
<path id="{p}-route" d="{route_d}"/>'''
    for b, c in COLS.items():
        extra += (f'\n<linearGradient id="{p}-roof-{b}" x1="0" y1="0" x2="1" y2="1">'
                  f'<stop offset="0" stop-color="{c["light"]}"/><stop offset=".55" stop-color="{c["base"]}"/>'
                  f'<stop offset="1" stop-color="{c["base"]}"/></linearGradient>')
    defs = common_defs(p, extra)

    # ---- LEFT: headline, dated stats, legends ----
    tiles = [
        (64, 276, f'{st["total"]}', "CONTRIBUTIONS",
         f'{fmt_day(datetime.date.fromisoformat(st["start"]))} \u2013 {fmt_day(datetime.date.fromisoformat(st["end"]))}', 0.24),
        (278, 276, f'{st["active_days"]}', "ACTIVE DAYS", "days with a contribution", 0.32),
        (64, 408, f'{st["empty_days"]}', "EMPTY DAYS", "days the fish gets to eat", 0.40),
        (278, 408, f'{st["weeks"]}', "WEEKS TRACKED", f'{st["days"]} days in {st["weeks"]} columns', 0.48),
    ]
    tiles_svg = []
    for x, y, value, label, meta, delay in tiles:
        tiles_svg.append(f'''<g class="pop" style="animation-delay:{delay}s">
  <rect x="{x}" y="{y}" width="200" height="122" rx="22" fill="url(#{p}-tile)" stroke="url(#{p}-hairSoft)" stroke-width="1.2"/>
  <rect x="{x+22}" y="{y+17}" width="22" height="4" rx="2" fill="url(#{p}-grad)"/>
  <text x="{x+22}" y="{y+64}" font-size="43" font-weight="700" letter-spacing="-1.2" fill="#f6f3ff">{value}</text>
  <text x="{x+22}" y="{y+86}" class="mono" font-size="13.5" font-weight="600" letter-spacing="1.5" fill="#8f8ab0">{label}</text>
  <text x="{x+22}" y="{y+107}" font-size="12.5" font-weight="400" fill="#b9b4d6">{meta}</text>
</g>''')

    swatches = [("blue", "1\u20132"), ("violet", "3\u20135"), ("pink", "6\u20138"), ("gold", "9+")]
    swatch_svg = []
    for i, (b, label) in enumerate(swatches):
        sx_ = 64 + i * 102
        swatch_svg.append(f'''<rect x="{sx_}" y="567" width="13" height="13" rx="4" fill="url(#{p}-roof-{b})" stroke="{COLS[b]["light"]}" stroke-opacity=".7" stroke-width=".8"/>
  <text x="{sx_+20}" y="579" font-size="15.5" font-weight="500" fill="#d6d2ee">{label}</text>''')

    left_svg = f'''<text x="64" y="114" class="mono riseSm" font-size="16" font-weight="600" letter-spacing="2.6" fill="#2bd9ff" style="animation-delay:.02s">CONTRIBUTION CITY</text>
<text x="62" y="178" class="rise" font-size="60" font-weight="700" letter-spacing="-1.7" fill="#f6f3ff" style="animation-delay:.06s">A year in 3D.</text>
<text x="64" y="214" class="riseSm" font-size="21" fill="#b9b4d6" style="animation-delay:.12s">Every day I shipped became a tower.</text>
<text x="64" y="242" class="riseSm" font-size="21" fill="#b9b4d6" style="animation-delay:.16s">The fish only eats the empty ones.</text>
{"".join(tiles_svg)}
<g class="fade" style="animation-delay:.5s">
  <text x="64" y="556" class="mono" font-size="12" font-weight="600" letter-spacing="1.2" fill="#8f8ab0">TOWER HEIGHT = DAILY CONTRIBUTIONS</text>
  {"".join(swatch_svg)}
  <line x1="64" y1="594" x2="478" y2="594" stroke="url(#{p}-hair)" stroke-width="1"/>
  <circle cx="71" cy="615" r="9" fill="url(#{p}-orbGlow)"/>
  <circle cx="71" cy="615" r="4.2" fill="url(#{p}-orbGrad)" stroke="#fff3c4" stroke-width=".7"/>
  <text x="86" y="620" font-size="15" font-weight="400" fill="#d6d2ee">Fish = empty-day eater \u00b7 orb = one empty day</text>
  <text x="64" y="646" font-size="12.5" fill="#9b96b8">Source: github.com/Harshdate983 \u00b7 public contribution calendar</text>
  <text x="64" y="663" font-size="12" fill="#7f7aa2">Snapshot {fmt_day(datetime.date.fromisoformat(st["fetched"]))} \u00b7 {fmt_day(datetime.date.fromisoformat(st["start"]))} \u2013 {fmt_day(datetime.date.fromisoformat(st["end"]))}</text>
</g>'''

    # ---- RIGHT PANEL: city board, water, towers, fish ----
    board_pts = gpts(CR.board_poly())
    water_palette = ["#0d2742", "#0f2c4a", "#0c233e", "#102f4e"]
    water_tiles = []
    for (u, v), n in sorted(day_cells.items()):
        if n != 0:
            continue
        pts = gpts(diamond(u, v, 0.455))
        col = water_palette[(u * 7 + v * 3 + u * v) % 4]
        water_tiles.append(f'<polygon data-empty="1" points="{pts}" fill="{col}" stroke="#2a5a84" stroke-opacity=".34" stroke-width=".55"/>')

    waves = []
    for i, (u, v) in enumerate(water_wave_cells):
        if (u, v) in active or day_cells.get((u, v)) != 0:
            continue
        cx, cy = ground(u, v)
        dur = 3.2 + (i % 4) * 0.8
        waves.append(f'''<path d="M {cx-4.5:.1f} {cy+1.6:.1f} q 2.2 -1.7 4.5 0 t 4.5 0" fill="none" stroke="#79c4ef" stroke-width="1" stroke-linecap="round" opacity=".38">
  <animate attributeName="opacity" values=".12;.58;.12" keyTimes="0;.5;1" dur="{dur:.1f}s" begin="0s" repeatCount="indefinite"/>
</path>''')

    bld_svg = []
    peak_cell = max(active.items(), key=lambda kv: kv[1])[0]
    peak_tip = None
    for (u, v), n in sorted(active.items(), key=lambda kv: (kv[0][0] + kv[0][1], kv[0][0])):
        b = CR.bucket(n)
        c = COLS[b]
        cx, cy = ground(u, v)
        z = CR.z_of(n)
        A = (cx, cy - 2 * HD)
        B = (cx + 2 * HW, cy)
        C = (cx, cy + 2 * HD)
        D = (cx - 2 * HW, cy)
        Az = (cx, cy - 2 * HD - z)
        Bz = (cx + 2 * HW, cy - z)
        Cz = (cx, cy + 2 * HD - z)
        Dz = (cx - 2 * HW, cy - z)
        parts = []
        parts.append(f'<polygon points="{gpts([(p_[0] + 2.6, p_[1] + 3.6) for p_ in (A, B, C, D)])}" fill="#03101e" fill-opacity=".46"/>')
        parts.append(f'<polygon points="{gpts([A, B, C, D])}" fill="#091b31" stroke="{c["base"]}" stroke-opacity=".42" stroke-width=".9"/>')
        parts.append(f'<polygon points="{gpts([D, C, Cz, Dz])}" fill="{c["mid"]}" stroke="#081326" stroke-opacity=".55" stroke-width=".7" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="{gpts([B, C, Cz, Bz])}" fill="{c["dark"]}" stroke="#081326" stroke-opacity=".55" stroke-width=".7" stroke-linejoin="round"/>')
        # floor seams + sparse lit windows
        levels = max(0, int((z - 14) // 11))
        for k in range(1, levels + 1):
            h = k * 11.0
            parts.append(f'<path d="M {cx-2*HW:.2f} {cy-h:.2f} L {cx:.2f} {cy+2*HD-h:.2f} L {cx+2*HW:.2f} {cy-h:.2f}" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width=".7"/>')
        for k in range(1, levels + 1):
            hm = (k - 0.5) * 11.0
            for side in (0, 1):
                for j, s in enumerate((0.32, 0.68)):
                    if (u * 3 + v * 5 + k * 7 + side * 2 + j * 3) % 3 == 0:
                        continue
                    if side == 0:
                        wx = cx - 2 * HW * (1 - s)
                        wy = cy + 2 * HD * s - hm
                    else:
                        wx = cx + 2 * HW * s
                        wy = cy + 2 * HD * (1 - s) - hm
                    parts.append(f'<line x1="{wx:.2f}" y1="{wy-1.55:.2f}" x2="{wx:.2f}" y2="{wy+1.55:.2f}" stroke="{c["light"]}" stroke-opacity=".58" stroke-width="1.25" stroke-linecap="round"/>')
        # roof + inset highlight + lit left edge
        parts.append(f'<polygon points="{gpts([Az, Bz, Cz, Dz])}" fill="url(#{p}-roof-{b})" stroke="{c["light"]}" stroke-opacity=".8" stroke-width=".9" stroke-linejoin="round"/>')
        rr = 0.52
        inner = [(cx, cy - z - 2 * HD * rr), (cx + 2 * HW * rr, cy - z),
                 (cx, cy - z + 2 * HD * rr), (cx - 2 * HW * rr, cy - z)]
        parts.append(f'<polygon points="{gpts(inner)}" fill="#ffffff" fill-opacity=".16" stroke="#ffffff" stroke-opacity=".34" stroke-width=".6"/>')
        parts.append(f'<line x1="{D[0]:.2f}" y1="{D[1]:.2f}" x2="{Dz[0]:.2f}" y2="{Dz[1]:.2f}" stroke="{c["light"]}" stroke-opacity=".5" stroke-width="1"/>')
        if n >= 9:
            tip_y = cy - z - 25
            if (u, v) == peak_cell:
                peak_tip = (cx, tip_y, cy - z)
            parts.append(f'<line x1="{cx:.2f}" y1="{cy-z-1:.2f}" x2="{cx:.2f}" y2="{tip_y:.2f}" stroke="{c["light"]}" stroke-width="1.5" stroke-linecap="round"/>')
            parts.append(f'<line x1="{cx-4.2:.2f}" y1="{cy-z-15:.2f}" x2="{cx+4.2:.2f}" y2="{cy-z-15:.2f}" stroke="{c["light"]}" stroke-opacity=".7" stroke-width="1" stroke-linecap="round"/>')
            parts.append(f'<circle cx="{cx:.2f}" cy="{tip_y:.2f}" r="6.5" fill="{c["base"]}" opacity=".2"><animate attributeName="opacity" values=".1;.4;.1" keyTimes="0;.5;1" dur="2.4s" begin="0s" repeatCount="indefinite"/></circle>')
            parts.append(f'<circle cx="{cx:.2f}" cy="{tip_y:.2f}" r="2.5" fill="#fff4cc" stroke="{c["base"]}" stroke-width="1"/>')
        bdate = (start_d + datetime.timedelta(days=u * 7 + v)).isoformat()
        bday = fmt_day(datetime.date.fromisoformat(bdate))
        unit = "contribution" if n == 1 else "contributions"
        bld_svg.append(f'<g data-date="{bdate}" data-count="{n}"><title>{bday} \u00b7 {n} {unit}</title>{"".join(parts)}</g>')

    if peak_tip is None:
        pcx, pcy = ground(*peak_cell)
        pz = CR.z_of(active[peak_cell])
        peak_tip = (pcx, pcy - pz - 25, pcy - pz)

    # ---- month ticks along the front (Saturday) edge of the board ----
    cur = (start_d.replace(day=1) + datetime.timedelta(days=32)).replace(day=1)
    month_svg = []
    while cur <= end_d:
        t = (cur - start_d).days / 7.0
        ex, ey = ground(t, 6.5)
        month_svg.append(f'''<line x1="{ex:.2f}" y1="{ey:.2f}" x2="{ex-3.6:.2f}" y2="{ey+6.2:.2f}" stroke="#65a7d3" stroke-opacity=".75" stroke-width="1.1" stroke-linecap="round"/>
  <text x="{ex-9:.2f}" y="{ey+21:.2f}" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" letter-spacing=".7" fill="#8fb4d2">{cur.strftime("%b").upper()}</text>''')
        cur = (cur + datetime.timedelta(days=32)).replace(day=1)

    # ---- peak callout ----
    peak_d = datetime.date.fromisoformat(st["peak_day"])
    peak_line = f'{st["peak_n"]} contributions \u00b7 {fmt_day(peak_d)}'
    ptx, pty, _ = peak_tip
    peak_svg = f'''<g class="fade" style="animation-delay:.74s">
  <path d="M 900 276 C 884 298 870 338 {ptx+8:.2f} {pty+1:.2f}" fill="none" stroke="#ffd166" stroke-opacity=".55" stroke-width="1.1" stroke-dasharray="2 5" stroke-linecap="round"/>
  <circle cx="{ptx:.2f}" cy="{pty:.2f}" r="3.4" fill="none" stroke="#ffd166" stroke-opacity=".8" stroke-width="1.1"/>
  <text x="1112" y="264" text-anchor="end" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.8" fill="#ffd166">PEAK DAY</text>
  <text x="1112" y="288" text-anchor="end" font-size="16" font-weight="600" fill="#ffe9ad">{peak_line}</text>
</g>'''

    # ---- snack orbs on empty days ----
    snack_svg = []
    for s_ in snacks:
        ox, oy = s_["x"], s_["y"]
        f = s_["frac"]
        e0 = max(0.0, f - 0.005)
        e1 = min(r0 - 0.01, f + 0.032)
        orb_kt = f"0;{e0:.4f};{f:.4f};{r0:.3f};{r1:.3f};1"
        ring_kt = f"0;{e0:.4f};{f:.4f};{e1:.4f};1"
        snack_svg.append(f'''<g id="{p}-snack-{s_["cell"][0]}-{s_["cell"][1]}" data-cell="{s_["cell"][0]},{s_["cell"][1]}" transform="translate({ox:.2f} {oy:.2f})">
  <g>
    <animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="{orb_kt}" dur="{CR.DUR:.0f}s" begin="0s" repeatCount="indefinite"/>
    <ellipse cx="0" cy="1.4" rx="5.2" ry="2.4" fill="#07162a" opacity=".6"/>
    <circle cy="-3" r="10.5" fill="url(#{p}-orbGlow)"/>
    <circle cy="-3" r="4.2" fill="url(#{p}-orbGrad)" stroke="#fff3c4" stroke-width=".8"/>
    <circle cx="-1.3" cy="-4.6" r="1.15" fill="#ffffff" opacity=".9"/>
  </g>
  <circle cy="-3" r="4.2" fill="none" stroke="#ffd166" stroke-width="1.4" opacity="0">
    <animate attributeName="opacity" values="0;0;.85;0;0" keyTimes="{ring_kt}" dur="{CR.DUR:.0f}s" begin="0s" repeatCount="indefinite"/>
    <animate attributeName="r" values="4.2;4.2;4.2;18;18" keyTimes="{ring_kt}" dur="{CR.DUR:.0f}s" begin="0s" repeatCount="indefinite"/>
  </circle>
</g>''')

    # ---- golden fish (local nose points +x; scaled by CR.FISH_SCALE) ----
    body_d = "M 21 0 C 19.5 -4.2 16.5 -7.5 11.5 -9.3 C 6 -11.2 0.5 -11.2 -4.5 -9.5 C -9 -7.9 -12.5 -4.8 -15.5 0 C -12.5 4.8 -9 7.9 -4.5 9.5 C 0.5 11.2 6 11.2 11.5 9.3 C 16.5 7.5 19.5 4.2 21 0 Z"
    tail_d = "M -14 0 C -20 -5.5 -27 -11 -35 -13 C -31 -7 -28 -2 -25 -0.5 C -28 2 -31 7 -35 13 C -27 11 -20 5.5 -14 0 Z"
    dorsal_d = "M -8 -8 C -9 -13 -8.5 -17 -6.5 -19.5 C -2 -16 2 -13 5 -10.5 Z"
    belly_d = "M 10 6.5 C 13 10 14.5 14.5 13.5 18.5 C 9 15.5 4.5 12.5 1 9.8 Z"
    pect_d = "M 6 4.5 C 2.5 7.5 -1.5 10.5 -5.5 11.5 C -3.5 7.5 -1 4.5 1 3 Z"
    fish_shadow = f'''<g transform="translate(7.5 11)" opacity=".36" fill="#03101d">
  <path d="{tail_d}"/><path d="{dorsal_d}"/><path d="{belly_d}"/><path d="{body_d}"/><path d="{pect_d}"/>
</g>'''
    fish_shape = f'''<g stroke-linejoin="round">
  <path d="{tail_d}" fill="url(#{p}-finGrad)" stroke="#7a2f2f" stroke-opacity=".5" stroke-width="1.2"/>
  <path d="{dorsal_d}" fill="url(#{p}-finGrad)" stroke="#7a2f2f" stroke-opacity=".45" stroke-width="1.1"/>
  <path d="{belly_d}" fill="url(#{p}-finGrad)" stroke="#7a2f2f" stroke-opacity=".45" stroke-width="1.1"/>
  <path d="{body_d}" fill="url(#{p}-fishGrad)" stroke="#7a2f2f" stroke-opacity=".55" stroke-width="1.3"/>
  <path d="M 2 -8.8 C 6 -10.5 10.5 -9.5 12.5 -7 C 10 -4.5 6.5 -3.5 3 -4.5 C 1.5 -5.5 1.2 -7.2 2 -8.8 Z" fill="#fff3d1" opacity=".88"/>
  <path d="M 9 -6.7 C 5 -8.2 0 -8.2 -4 -6.8" fill="none" stroke="#ffffff" stroke-opacity=".55" stroke-width="1.25" stroke-linecap="round"/>
  <path d="M 12.2 -4.6 C 10.8 -2.2 10.8 2.2 12.2 4.6" fill="none" stroke="#9a4a28" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"/>
  <path d="M -2 -4 q 3 2 0 5 M 2.5 -3 q 3 2 0 5" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="1" stroke-linecap="round"/>
  <path d="{pect_d}" fill="#ffe6a6" stroke="#b15a30" stroke-opacity=".5" stroke-width="1"/>
  <circle cx="15.6" cy="-2.6" r="2.5" fill="#171126"/>
  <circle cx="16.3" cy="-3.2" r=".85" fill="#ffffff"/>
  <path d="M 20.6 0.8 C 19.5 0.4 18.8 -0.2 18.4 -1" fill="none" stroke="#7a2f2f" stroke-opacity=".65" stroke-width="1.2" stroke-linecap="round"/>
</g>'''

    panel_svg = f'''<g class="pop" style="animation-delay:.10s">
  <rect x="516" y="104" width="620" height="560" rx="34" fill="url(#{p}-panel)" stroke="url(#{p}-hair)" stroke-width="1.4"/>
  <ellipse cx="830" cy="484" rx="292" ry="168" fill="url(#{p}-waterGlow)"/>
  <g class="riseSm" style="animation-delay:.18s">
    <rect x="548" y="132" width="10" height="10" rx="3" fill="url(#{p}-grad)"/>
    <text x="567" y="142" class="mono" font-size="12.5" font-weight="600" letter-spacing="2.1" fill="#2bd9ff">LIVE SKYLINE</text>
    <text x="1112" y="142" text-anchor="end" class="mono" font-size="12.5" font-weight="500" letter-spacing="1.4" fill="#8f8ab0">{start_d.year} \u2013 {end_d.year}</text>
  </g>
  <text x="548" y="190" class="rise" font-size="34" font-weight="700" letter-spacing="-.9" fill="#f6f3ff" style="animation-delay:.2s">The skyline of shipped days.</text>
  <text x="548" y="220" class="riseSm" font-size="16.5" fill="#b9b4d6" style="animation-delay:.26s">Towers rise with daily contributions; empty days stay as water.</text>
  {peak_svg}

  <!-- board shadow + board -->
  <polygon points="{board_pts}" fill="#020712" opacity=".65" filter="url(#{p}-soft)" transform="translate(8 13)"/>
  <polygon points="{board_pts}" fill="url(#{p}-board)" stroke="#4f9dcd" stroke-opacity=".58" stroke-width="1.2"/>

  <!-- water tiles ({st["empty_days"]} empty days) -->
  <g class="fade" style="animation-delay:.22s">
    {"".join(water_tiles)}
  </g>
  <!-- animated wave glints -->
  <g class="fade" style="animation-delay:.38s">
    {"".join(waves)}
  </g>
  <!-- dotted fish lane -->
  <g class="fade" style="animation-delay:.44s">
    <path d="{route_d}" transform="translate({p0x:.2f} {p0y:.2f})" fill="none" stroke="#a9ecff" stroke-opacity=".28" stroke-width="1.15" stroke-dasharray=".6 7.4" stroke-linecap="round">
      <animate attributeName="stroke-dashoffset" from="0" to="-8" dur="2.4s" begin="0s" repeatCount="indefinite"/>
    </path>
  </g>
  <!-- fish: outer translate keeps the static fallback at the route start, pointing +x.
       It is drawn before the towers so any tower on the lane naturally hides it. -->
  <g class="fade" style="animation-delay:.46s">
    <g transform="translate({p0x:.2f} {p0y:.2f})">
      <g id="{p}-fish-motion">
        <animateMotion dur="{CR.DUR:.0f}s" begin="0s" repeatCount="indefinite" rotate="auto" calcMode="paced">
          <mpath href="#{p}-route"/>
        </animateMotion>
        <g transform="scale({CR.FISH_SCALE})">
          {fish_shadow}
          {fish_shape}
        </g>
      </g>
    </g>
  </g>
  <!-- {st["active_days"]} towers, one per active day -->
  <g class="fade" style="animation-delay:.24s">
    {"".join(bld_svg)}
  </g>
  <!-- month ticks + labels -->
  <g class="fade" style="animation-delay:.48s">
    {"".join(month_svg)}
  </g>
  <!-- snack orbs on empty days -->
  <g class="fade" style="animation-delay:.52s">
    {"".join(snack_svg)}
  </g>
</g>'''

    body = f'''{bg_chrome(p, W, H, f"""<ellipse cx="170" cy="40" rx="510" ry="340" fill="url(#{p}-glowBlue)" opacity=".65"/>
<ellipse cx="1080" cy="660" rx="470" ry="350" fill="url(#{p}-glowPink)" opacity=".7"/>""")}
{header(p, "04", "CONTRIBUTION CITY")}

<!-- LEFT: headline, dated stats and legends -->
{left_svg}

<!-- RIGHT: 3D contribution city with a fish that eats empty days -->
{panel_svg}'''

    peak_d = datetime.date.fromisoformat(st["peak_day"])
    city_desc = (
        f"A 3D isometric city of Harsh Date's public GitHub contribution calendar from {fmt_day(start_d)} to {fmt_day(end_d)}: "
        f"{st['active_days']} extruded towers over {st['weeks']} weekly columns and 7 weekday rows, every tower's height and colour set by that day's "
        f"contribution count ({st['total']} contributions, peak {st['peak_n']} on {fmt_day(peak_d)}). The {st['empty_days']} empty days are water tiles; a golden fish "
        f"loops through the water along a curved path eating golden snack orbs on empty days, which vanish as its mouth "
        f"arrives and respawn near the end of each {CR.DUR:.0f}-second lap. Left: stats, tower-height legend and colour key. "
        f"Pure SVG, CSS and SMIL; no scripts, no external requests. Rebuilt daily from the public calendar by GitHub Actions."
    )
    doc = svg_doc(
        p, W, H,
        "Contribution city for Harsh Date - a 3D isometric year of GitHub contributions with a fish eating empty days",
        city_desc,
        defs, body,
    )
    write_asset("contribution-city.svg", doc)


# =====================================================================
# 05 - ID DASHBOARD
# =====================================================================
def build_id():
    p = "id"
    W, H = 1200, 700

    extra = f'''<linearGradient id="{p}-card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1840"/><stop offset=".55" stop-color="#12112b"/><stop offset="1" stop-color="#0d0c1e"/></linearGradient>
<linearGradient id="{p}-tile" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#161436"/><stop offset="1" stop-color="#100f23"/></linearGradient>
<linearGradient id="{p}-photoBg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c3a6e"/><stop offset=".5" stop-color="#231a4a"/><stop offset="1" stop-color="#4a1738"/></linearGradient>
<linearGradient id="{p}-metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f6f8ff"/><stop offset=".28" stop-color="#9aa4c4"/><stop offset=".55" stop-color="#e9edff"/><stop offset=".8" stop-color="#7b84a3"/><stop offset="1" stop-color="#d6dcf1"/></linearGradient>
<linearGradient id="{p}-strap" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0f0e22"/><stop offset=".35" stop-color="#1b1940"/><stop offset=".7" stop-color="#14132c"/><stop offset="1" stop-color="#0f0e22"/></linearGradient>
<linearGradient id="{p}-chipGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe6a8"/><stop offset=".5" stop-color="#c9a24a"/><stop offset="1" stop-color="#f7d78a"/></linearGradient>
<linearGradient id="{p}-foil" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".45" stop-color="#ffffff" stop-opacity=".15"/><stop offset=".55" stop-color="#f5f2ff" stop-opacity=".06"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="{p}-barcodeFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f5f2ff"/><stop offset="1" stop-color="#cfcbe8"/></linearGradient>
<clipPath id="{p}-cardClip"><rect x="706" y="142" width="388" height="498" rx="28"/></clipPath>
<clipPath id="{p}-photoClip"><rect x="730" y="180" width="340" height="268" rx="18"/></clipPath>'''
    defs = common_defs(p, extra)

    # ---- metric tiles ----
    tiles = [
        (64, 282, "12", "PUBLIC REPOSITORIES", ["GitHub API · 19 Dec 2026"], 0.24),
        (360, 282, "Jul 2025", "ON GITHUB SINCE", ["joined 17 Jul 2025"], 0.32),
        (64, 442, "2028", "EXPECTED GRADUATION", ["B.E. IT · Don Bosco", "Institute of Technology"], 0.40),
        (360, 442, "Dec 2026", "LATEST PUBLIC REPO", ["taskflow-pro · 17 Dec 2026"], 0.48),
    ]
    tiles_svg = []
    for x, y, value, label, metas, delay in tiles:
        meta_svg = f'<text x="{x+26}" y="{y+114}" font-size="15" font-weight="400" fill="#b9b4d6">{metas[0]}</text>'
        if len(metas) > 1:
            meta_svg += f'<text x="{x+26}" y="{y+133}" font-size="14.5" font-weight="400" fill="#b9b4d6">{metas[1]}</text>'
        tiles_svg.append(f'''<g class="pop" style="animation-delay:{delay}s">
  <rect x="{x}" y="{y}" width="280" height="144" rx="24" fill="url(#{p}-tile)" stroke="url(#{p}-hairSoft)" stroke-width="1.2"/>
  <rect x="{x+26}" y="{y+20}" width="22" height="4" rx="2" fill="url(#{p}-grad)"/>
  <text x="{x+26}" y="{y+66}" font-size="44" font-weight="700" letter-spacing="-1.2" fill="#f6f3ff">{value}</text>
  <text x="{x+26}" y="{y+91}" class="mono" font-size="13.5" font-weight="600" letter-spacing="1.6" fill="#8f8ab0">{label}</text>
  {meta_svg}
</g>''')

    # ---- barcode ----
    rnd = random.Random(983)
    bars = []
    bx = 734.0
    while bx < 930:
        bw = rnd.choice([1.6, 2.2, 3.0, 3.8, 4.6])
        if bx + bw > 942:
            break
        bars.append(f'<rect x="{bx:.1f}" y="548" width="{bw:.1f}" height="44" rx="0.8" fill="#f5f2ff" opacity=".94"/>')
        bx += bw + rnd.choice([1.8, 2.4, 3.0, 3.6])
    barcode = "".join(bars)

    card = f'''<g clip-path="url(#{p}-cardClip)">
  <rect x="706" y="142" width="388" height="498" fill="url(#{p}-card)"/>
  <rect x="706" y="142" width="388" height="498" fill="url(#{p}-dots)" opacity=".6"/>
  <ellipse cx="760" cy="170" rx="190" ry="140" fill="url(#{p}-glowBlue)" opacity=".75"/>
  <ellipse cx="1080" cy="620" rx="200" ry="180" fill="url(#{p}-glowPink)" opacity=".75"/>
  <!-- photo window -->
  <rect x="730" y="180" width="340" height="268" rx="18" fill="url(#{p}-photoBg)"/>
  <g clip-path="url(#{p}-photoClip)">
    <ellipse cx="790" cy="240" rx="160" ry="160" fill="url(#{p}-glowBlue)"/>
    <ellipse cx="1030" cy="420" rx="160" ry="150" fill="url(#{p}-glowPink)"/>
    <image href="{IMG['card']}" x="728" y="164" width="344" height="333" preserveAspectRatio="xMidYMid meet"/>
  </g>
  <rect x="730" y="180" width="340" height="268" rx="18" fill="none" stroke="url(#{p}-hairSoft)" stroke-width="1.3"/>
  <!-- slot -->
  <rect x="878" y="160" width="44" height="12" rx="6" fill="#05050d"/>
  <!-- name + role -->
  <text x="900" y="490" text-anchor="middle" font-size="33" font-weight="700" letter-spacing=".4" fill="#f6f3ff">HARSH DATE</text>
  <text x="900" y="515" text-anchor="middle" class="mono" font-size="13.5" font-weight="600" letter-spacing="1.8" fill="#2bd9ff">FULL-STACK DEVELOPER · B.E. IT &#8217;28</text>
  <line x1="734" y1="531" x2="1066" y2="531" stroke="url(#{p}-hairSoft)" stroke-width="1"/>
  <!-- barcode -->
  {barcode}
  <text x="734" y="611" class="mono" font-size="12" font-weight="500" letter-spacing="2" fill="#cfcbe8">HD · 0717 · 983 · 2028</text>
  <!-- chip + handle -->
  <rect x="1016" y="546" width="50" height="36" rx="7" fill="url(#{p}-chipGrad)" stroke="#ffffff" stroke-opacity=".25" stroke-width="1"/>
  <path d="M1032 546 V582 M1050 546 V582 M1016 564 H1066" stroke="#8a6a22" stroke-opacity=".55" stroke-width="1.2"/>
  <rect x="1024" y="552" width="34" height="24" rx="4" fill="none" stroke="#8a6a22" stroke-opacity=".35" stroke-width="1"/>
  <text x="1066" y="604" text-anchor="end" class="mono" font-size="13.5" font-weight="600" letter-spacing=".4" fill="#2bd9ff">Harshdate983</text>
  <text x="1066" y="622" text-anchor="end" class="mono" font-size="12.5" font-weight="500" letter-spacing="1.2" fill="#8f8ab0">MUMBAI, IN</text>
  <!-- foil sweep -->
  <g transform="skewX(-18)">
    <rect x="-700" y="120" width="170" height="560" fill="url(#{p}-foil)">
      <animate attributeName="x" values="-700;1450;1450" keyTimes="0;0.3;1" dur="7.5s" begin="0s" repeatCount="indefinite"/>
    </rect>
  </g>
</g>
<rect x="706" y="142" width="388" height="498" rx="28" fill="none" stroke="url(#{p}-hair)" stroke-width="1.6"/>'''

    pendulum = f'''<g transform="translate(0 0)">
  <animateTransform attributeName="transform" type="translate" values="0 -60;0 10;0 -4;0 2;0 0" keyTimes="0;0.44;0.68;0.86;1" dur="1.25s" begin="0s" fill="freeze"/>
  <g transform="rotate(0 900 0)">
    <animateTransform attributeName="transform" type="rotate" values="10 900 0;-7.5 900 0;5.6 900 0;-4.1 900 0;2.9 900 0;-2 900 0;1.2 900 0;-0.6 900 0;0.2 900 0;0 900 0" keyTimes="0;0.12;0.25;0.38;0.5;0.62;0.74;0.84;0.92;1" dur="2.6s" begin="0s" fill="freeze"/>
    <animateTransform attributeName="transform" type="rotate" values="0 900 0;1.7 900 0;0 900 0;-1.7 900 0;0 900 0" keyTimes="0;0.25;0.5;0.75;1" dur="4.8s" begin="2.6s" repeatCount="indefinite" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1"/>
    <!-- strap -->
    <rect x="871" y="-30" width="58" height="138" rx="5" fill="url(#{p}-strap)"/>
    <rect x="875" y="-30" width="3" height="138" fill="#2bd9ff" opacity=".78"/>
    <rect x="922" y="-30" width="3" height="138" fill="#ff4f8b" opacity=".78"/>
    <line x1="881" y1="-30" x2="881" y2="108" stroke="#ffffff" stroke-opacity=".08" stroke-width="1"/>
    <text x="900" y="46" transform="rotate(90 900 46)" text-anchor="middle" class="mono" font-size="10" font-weight="500" letter-spacing="1.2" fill="#cfcbe8" opacity=".85">HARSH DATE</text>
    <!-- clasp body -->
    <rect x="877" y="86" width="46" height="28" rx="9" fill="url(#{p}-metal)" stroke="#ffffff" stroke-opacity=".4" stroke-width="1"/>
    <rect x="884" y="90" width="32" height="4" rx="2" fill="#ffffff" opacity=".55"/>
    {card}
    <!-- hook through slot -->
    <rect x="887" y="106" width="26" height="62" rx="9" fill="url(#{p}-metal)" stroke="#0b0a17" stroke-opacity=".4" stroke-width="1"/>
    <rect x="893" y="110" width="5" height="46" rx="2.5" fill="#ffffff" opacity=".45"/>
    <circle cx="900" cy="100" r="3.6" fill="#69728f"/>
  </g>
</g>'''

    body = f'''{bg_chrome(p, W, H, f"""<ellipse cx="190" cy="60" rx="500" ry="360" fill="url(#{p}-glowBlue)" opacity=".7"/>
<ellipse cx="1080" cy="650" rx="460" ry="360" fill="url(#{p}-glowPink)" opacity=".8"/>""")}
{header(p, "05", "VERIFIED ID")}

<!-- LEFT: verified metrics -->
<text x="64" y="114" class="mono riseSm" font-size="16" font-weight="600" letter-spacing="2.6" fill="#2bd9ff" style="animation-delay:.02s">VERIFIED SNAPSHOT</text>
<text x="62" y="180" class="rise" font-size="58" font-weight="700" letter-spacing="-1.6" fill="#f6f3ff" style="animation-delay:.06s">The receipts.</text>
<text x="64" y="216" class="riseSm" font-size="21" fill="#b9b4d6" style="animation-delay:.12s">
  <tspan x="64" y="216">A dated snapshot pulled from GitHub and my resume —</tspan>
  <tspan x="64" y="244">nothing guessed, nothing inflated.</tspan>
</text>
{"".join(tiles_svg)}
<g class="fade" style="animation-delay:.62s">
  <g transform="translate(62 612)">
    <path d="M12 2l8 3v6c0 5-3.4 8.4-8 10-4.6-1.6-8-5-8-10V5l8-3z" fill="none" stroke="#2bd9ff" stroke-width="1.8" stroke-linejoin="round"/>
    <path d="M8.2 12.2l2.6 2.6 5-5.4" fill="none" stroke="#2bd9ff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <text x="98" y="632" class="mono" font-size="14" font-weight="500" letter-spacing=".3" fill="#8f8ab0">Only dated, verifiable facts — no unverified counts.</text>
</g>

<!-- RIGHT: hanging lanyard ID -->
<circle cx="900" cy="396" r="296" fill="none" stroke="#f5f2ff" stroke-opacity=".07" stroke-width="1.2" stroke-dasharray="4 14"/>
<circle cx="900" cy="396" r="262" fill="none" stroke="url(#{p}-grad)" stroke-opacity=".22" stroke-width="1.4"/>
{pendulum}'''

    doc = svg_doc(
        p, W, H,
        "Verified ID dashboard for Harsh Date - dated GitHub and resume facts",
        "A hanging lanyard ID card with metal clasp, portrait, barcode and a subtle foil sweep, beside "
        "dated metrics: 12 public repositories, on GitHub since July 2025, expected graduation 2028, "
        "latest public repo taskflow-pro pushed 17 Dec 2026 (verified 19 Dec 2026).",
        defs, body,
    )
    write_asset("id-dashboard.svg", doc)


# =====================================================================
# 06 - CONNECT
# =====================================================================
def build_connect():
    p = "cn"
    W, H = 1200, 600

    extra = f'''<linearGradient id="{p}-card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#171538"/><stop offset=".6" stop-color="#111027"/><stop offset="1" stop-color="#0d0c1e"/></linearGradient>
<radialGradient id="{p}-halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#8d84ff" stop-opacity=".35"/><stop offset=".6" stop-color="#2bd9ff" stop-opacity=".1"/><stop offset="1" stop-color="#2bd9ff" stop-opacity="0"/></radialGradient>'''
    defs = common_defs(p, extra)

    cards = [
        ("GITHUB", "github.com/Harshdate983", "github", COL["github"], 0.32,
         "0 0;5 0;0 0;0 0;0 0", "0;0.2;0.45;0.65;1"),
        ("LINKEDIN", "linkedin.com/in/harshdate", "linkedin", COL["linkedin"], 0.44,
         "0 0;0 0;5 0;0 0;0 0;0 0", "0;0.2;0.4;0.6;0.85;1"),
        ("EMAIL", "Dateharsh61@gmail.com", "mail", "#ff9fb2", 0.56,
         "0 0;0 0;5 0;0 0;0 0", "0;0.4;0.6;0.8;1"),
    ]
    cards_svg = []
    for i, (label, value, kind, color, delay, vals, kts) in enumerate(cards):
        y = 254 + i * 96
        cy = y + 43
        if kind == "mail":
            ic = f'''<rect x="557" y="{cy-10}" width="28" height="20" rx="4" fill="none" stroke="{color}" stroke-width="2.2"/>
      <path d="M558 {cy-8} L571 {cy+2} L584 {cy-8}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'''
            icon_bg = color
        else:
            ic = icon(kind, 571, cy, 28, color)
            icon_bg = color
        # spline sampling for smooth nudge
        nseg = len(vals.split(";")) - 1
        spl = ";".join(["0.4 0 0.6 1"] * nseg)
        cards_svg.append(f'''<g class="rise" style="animation-delay:{delay}s">
  <rect x="520" y="{y}" width="616" height="86" rx="24" fill="url(#{p}-card)" stroke="url(#{p}-hairSoft)" stroke-width="1.2"/>
  <rect x="544" y="{y+16}" width="54" height="54" rx="16" fill="#171537" stroke="{color}" stroke-opacity=".5" stroke-width="1.2"/>
  {ic}
  <text x="620" y="{y+33}" class="mono" font-size="13.5" font-weight="600" letter-spacing="2.2" fill="#8f8ab0">{label}</text>
  <text x="620" y="{y+64}" font-size="24" font-weight="600" fill="#f5f2ff" letter-spacing="-.2">{value}</text>
  <circle cx="1094" cy="{cy}" r="22" fill="url(#{p}-grad)"/>
  <g transform="translate(1094 {cy})">
    <g transform="translate(0 0)">
      <animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kts}" dur="1.8s" begin="0s" repeatCount="indefinite" calcMode="spline" keySplines="{spl}"/>
      <path d="M-7 0 H6 M0 -6.5 L6.5 0 L0 6.5" fill="none" stroke="#0b0a17" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
  </g>
</g>''')

    body = f'''{bg_chrome(p, W, H, f"""<ellipse cx="1060" cy="40" rx="480" ry="320" fill="url(#{p}-glowBlue)" opacity=".75"/>
<ellipse cx="180" cy="600" rx="420" ry="340" fill="url(#{p}-glowPink)" opacity=".85"/>""")}
{header(p, "06", "CONNECT")}

<!-- LEFT: pointing character -->
<g class="fade" style="animation-delay:.08s">
  <circle cx="262" cy="366" r="244" fill="url(#{p}-halo)"/>
  <circle cx="262" cy="366" r="224" fill="none" stroke="url(#{p}-grad)" stroke-opacity=".38" stroke-width="1.4"/>
  <circle cx="262" cy="366" r="238" fill="none" stroke="#f5f2ff" stroke-opacity=".08" stroke-width="1.2" stroke-dasharray="3 12"/>
</g>
<g class="pop" style="animation-delay:.14s">
  <image href="{IMG['point']}" x="70" y="84" width="369" height="505" preserveAspectRatio="xMidYMid meet"/>
</g>

<!-- nudging chevrons toward the cards -->
<g transform="translate(462 301)">
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;7 0;0 0;0 0;0 0" keyTimes="0;0.22;0.44;0.72;1" dur="1.8s" begin="0s" repeatCount="indefinite" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1"/>
    <path d="M0 -9 L9 0 L0 9" fill="none" stroke="#2bd9ff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</g>
<g transform="translate(480 301)" opacity=".6">
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 0;7 0;0 0;0 0" keyTimes="0;0.2;0.42;0.62;1" dur="1.8s" begin="0s" repeatCount="indefinite" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1"/>
    <path d="M0 -9 L9 0 L0 9" fill="none" stroke="#ff4f8b" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</g>

<!-- RIGHT: heading + social cards -->
<text x="520" y="116" class="mono riseSm" font-size="16" font-weight="600" letter-spacing="2.6" fill="#2bd9ff" style="animation-delay:.04s">SAY HELLO</text>
<text x="518" y="180" class="rise" font-size="48" font-weight="700" letter-spacing="-1.3" fill="#f6f3ff" style="animation-delay:.08s">Let&#8217;s build something.</text>
<text x="520" y="216" class="riseSm" font-size="20.5" fill="#b9b4d6" style="animation-delay:.14s">Say hi about code, AI, or a project idea.</text>
{"".join(cards_svg)}'''

    doc = svg_doc(
        p, W, H,
        "Connect with Harsh Date on GitHub, LinkedIn and email",
        "Pointing character on the left, three generously spaced social cards on the right with platform "
        "icons and nudging arrows: GitHub github.com/Harshdate983, LinkedIn linkedin.com/in/harshdate, "
        "email Dateharsh61@gmail.com. Links are repeated clickable in the README below this image.",
        defs, body,
    )
    write_asset("connect.svg", doc)


def _main():
    import argparse
    ap = argparse.ArgumentParser(description="Build the profile SVG assets.")
    ap.add_argument("--city-only", action="store_true", help="rebuild only assets/contribution-city.svg (used by the daily GitHub Action)")
    args = ap.parse_args()
    if args.city_only:
        build_city()
    else:
        build_hero()
        build_about()
        build_stack()
        build_city()
        build_id()
        build_connect()
    print("done")


if __name__ == "__main__":
    _main()
