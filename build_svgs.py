"""
Ultramarine Almanac — handcrafted editorial profile SVGs for magardeyash.

Design philosophy inspired by `frontend-design` and Anthropic's `canvas-design`:
  - Tactile cotton-rag paper (light) & moonlit bookcloth indigo (dark)
  - Ultramarine ink + warm marigold brass accent
  - Expressive editorial serif (Palatino Linotype / Georgia) paired with airy humanist sans
  - Zero SaaS dashboard boxes: hairline rules, generous negative space, Roman numerals
  - Bespoke organic illustrations: horizon waves, celestial arcs, paper birds,
    risograph ink-dot contribution garden, smooth monthly swell curve, sinuous river timeline

Outputs 28 responsive dark/light SVGs into assets/:
  hero-{dark,light}.svg, hero-m-{dark,light}.svg
  metrics-{dark,light}.svg, metrics-m-{dark,light}.svg
  telemetry-{dark,light}.svg, telemetry-m-{dark,light}.svg
  projects-{dark,light}.svg, projects-m-{dark,light}.svg
  stack-{dark,light}.svg, stack-m-{dark,light}.svg
  timeline-{dark,light}.svg, timeline-m-{dark,light}.svg
  quote-{dark,light}.svg, quote-m-{dark,light}.svg
"""

import datetime as dt
import json
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(ROOT, "data", "profile_data.json")
ASSETS_DIR = os.path.join(ROOT, "assets")

SERIF = "Palatino Linotype, Book Antiqua, Palatino, Georgia, Times New Roman, serif"
SANS = "Gill Sans MT, Optima, Segoe UI, Helvetica Neue, Arial, sans-serif"

THEMES = {
    "light": {
        "paper": "#FAF7F0",
        "paper_wash": "#F1ECE0",
        "ink": "#162033",
        "ink_soft": "#4A566E",
        "ink_muted": "#7C869A",
        "rule": "#D5CEBF",
        "rule_soft": "#E6E0D2",
        "blue": "#1B448F",        # deep ultramarine ink
        "blue_mid": "#3E6CC4",
        "blue_soft": "#9AB6E5",
        "blue_wash": "#DCE7F7",
        "gold": "#C87D28",        # warm marigold / ochre brass
        "gold_soft": "#EBCFA6",
        "wave1": "#1B448F",
        "wave2": "#3561B0",
        "wave3": "#6D93D4",
        "wave4": "#CBD8EF",
        "dot_empty": "#E7E1D3",
        "heat": ["#E6E0D3", "#B9CDE9", "#6E96D1", "#2454A6", "#C87D28"],
        "lang": {
            "TypeScript": "#1B448F",
            "Java": "#3E6CC4",
            "C++": "#C87D28",
            "Python": "#6E96D1",
            "JavaScript": "#9BB3D9",
            "Other": "#D5CEBF",
        },
        "grain_opacity": "0.032",
        "btn_bg": "#1B448F",
        "btn_fg": "#FAF7F0",
    },
    "dark": {
        "paper": "#121726",       # moonlit bookcloth indigo
        "paper_wash": "#182036",
        "ink": "#F2ECE1",         # warm chalk cream
        "ink_soft": "#B3B8C8",
        "ink_muted": "#7A8299",
        "rule": "#2D3652",
        "rule_soft": "#222A42",
        "blue": "#7FA8F5",        # luminous cerulean ink
        "blue_mid": "#4F7BD4",
        "blue_soft": "#2E4A85",
        "blue_wash": "#1B294A",
        "gold": "#E6A84E",        # candlelit marigold brass
        "gold_soft": "#4A3A26",
        "wave1": "#1C2E57",
        "wave2": "#284580",
        "wave3": "#3F67B5",
        "wave4": "#7FA8F5",
        "dot_empty": "#1E263D",
        "heat": ["#1E263D", "#253D6E", "#3860AD", "#7FA8F5", "#E6A84E"],
        "lang": {
            "TypeScript": "#7FA8F5",
            "Java": "#4F7BD4",
            "C++": "#E6A84E",
            "Python": "#9AB9F2",
            "JavaScript": "#395694",
            "Other": "#2D3652",
        },
        "grain_opacity": "0.045",
        "btn_bg": "#E6A84E",
        "btn_fg": "#121726",
    },
}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def e(text):
    return escape(str(text))


def fmt_date_short(iso):
    if not iso:
        return ""
    y, m, d = iso.split("-")
    return f"{MONTHS[int(m)-1]} {int(d)}"


def fmt_date_full(iso):
    if not iso:
        return ""
    y, m, d = iso.split("-")
    return f"{MONTHS[int(m)-1]} {int(d)}, {y}"


def fmt_range_human(start, end):
    if not start or not end:
        return "quiet for now"
    sy, sm, sd = start.split("-")
    ey, em, ed = end.split("-")
    if sy == ey and sm == em:
        return f"{MONTHS[int(sm)-1]} {int(sd)}–{int(ed)}, {ey}"
    if sy == ey:
        return f"{MONTHS[int(sm)-1]} {int(sd)} – {MONTHS[int(em)-1]} {int(ed)}, {ey}"
    return f"{fmt_date_full(start)} – {fmt_date_full(end)}"


def paper_defs(uid, t, w, h, r=14):
    return (
        f'    <filter id="grain-{uid}" x="0%" y="0%" width="100%" height="100%">\n'
        f'      <feTurbulence type="fractalNoise" baseFrequency="0.72" numOctaves="2" stitchTiles="stitch" result="n"/>\n'
        f'      <feColorMatrix type="saturate" values="0" in="n" result="g"/>\n'
        f'      <feComponentTransfer in="g" result="a">\n'
        f'        <feFuncA type="linear" slope="{t["grain_opacity"]}"/>\n'
        f'      </feComponentTransfer>\n'
        f'    </filter>\n'
        f'    <clipPath id="clip-{uid}">\n'
        f'      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{r}"/>\n'
        f'    </clipPath>\n'
    )


def paper_bg(uid, t, w, h, r=14):
    return (
        f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{r}" fill="{t["paper"]}" stroke="{t["rule"]}" stroke-width="1"/>\n'
        f'  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{max(0, r-1)}" filter="url(#grain-{uid})" opacity="0.9"/>\n'
    )


def fleuron(cx, cy, color, size=4):
    """Tiny classic printer's diamond ornament."""
    return f'  <path d="M{cx},{cy-size} L{cx+size},{cy} L{cx},{cy+size} L{cx-size},{cy} Z" fill="{color}"/>\n'


def chapter_rule(x1, x2, y, t, label, right_label=""):
    """Classic editorial chapter header: thin rule + small caps + delicate diamond."""
    s = []
    s.append(f'  <text x="{x1}" y="{y}" font-family="{SANS}" font-size="10.5" font-weight="600" letter-spacing="2.4" fill="{t["gold"]}">{e(label.upper())}</text>')
    if right_label:
        s.append(f'  <text x="{x2}" y="{y}" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="12" fill="{t["ink_muted"]}">{e(right_label)}</text>')
    s.append(f'  <line x1="{x1}" y1="{y+11}" x2="{x2}" y2="{y+11}" stroke="{t["rule"]}" stroke-width="0.9"/>')
    s.append(fleuron(x1 + 3, y + 11, t["gold"], 2.8))
    return "\n".join(s)


def svg_wrap(w, h, body, defs="", style="", label=""):
    aria = f' role="img" aria-label="{e(label)}"' if label else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none"{aria}>\n'
        f'  <defs>\n{defs}  </defs>\n'
        f'{style}'
        f'{body}\n'
        f'</svg>\n'
    )


def save_svg(name, content):
    os.makedirs(ASSETS_DIR, exist_ok=True)
    p = os.path.join(ASSETS_DIR, name)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    return p


# ---------------------------------------------------------------------------
# 1. HERO — Ultramarine Almanac Masthead + Bespoke Bookplate Illustration
# ---------------------------------------------------------------------------
def origami_bird(x, y, scale, rot, fill, wing_fill):
    return (
        f'    <g transform="translate({x},{y}) rotate({rot}) scale({scale})">\n'
        f'      <path d="M-18,4 L-2,-6 L18,-2 L2,5 Z" fill="{fill}"/>\n'
        f'      <path d="M-2,-6 L-6,-17 L7,-3 Z" fill="{wing_fill}" opacity="0.88"/>\n'
        f'    </g>\n'
    )


def build_hero(t, mode, data, mobile=False):
    u = data["user"]
    name = u.get("name") or "Yash Magarde"
    parts_name = name.split(" ", 1)
    first_n = parts_name[0]
    last_n = parts_name[1] if len(parts_name) > 1 else ""
    joined = u.get("created_at", "2023-12-21")
    est_txt = f"Edition IV  ·  Since {MONTHS_FULL[int(joined[5:7])-1]} {joined[:4]}"

    style = """  <style>
    @keyframes driftSlow { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
    @keyframes driftAlt  { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(3px); } }
    @keyframes shimmer   { 0%, 100% { opacity: 0.92; } 50% { opacity: 0.55; } }
    .drift1 { animation: driftSlow 6.5s ease-in-out infinite; }
    .drift2 { animation: driftAlt  7.8s ease-in-out infinite; }
    .twink  { animation: shimmer   4.2s ease-in-out infinite; }
  </style>
"""

    if not mobile:
        w, h = 1000, 388
        uid = f"hero-d-{mode}"
        defs = paper_defs(uid, t, w, h, 14) + (
            f'    <clipPath id="arch-{uid}">\n'
            f'      <path d="M636,336 L636,158 A144,132 0 0,1 924,158 L924,336 Z"/>\n'
            f'    </clipPath>\n'
            f'    <linearGradient id="sky-{uid}" x1="0%" y1="0%" x2="0%" y2="100%">\n'
            f'      <stop offset="0%" stop-color="{t["blue_wash"]}" stop-opacity="0.95"/>\n'
            f'      <stop offset="100%" stop-color="{t["paper_wash"]}" stop-opacity="0.8"/>\n'
            f'    </linearGradient>\n'
            f'    <radialGradient id="sun-{uid}" cx="50%" cy="50%" r="50%">\n'
            f'      <stop offset="0%" stop-color="{t["gold"]}" stop-opacity="1"/>\n'
            f'      <stop offset="100%" stop-color="{t["gold"]}" stop-opacity="0.82"/>\n'
            f'    </radialGradient>\n'
        )
        # Right bookplate arch illustration — horizon waves, rising sun, delicate arcs, paper birds, stars
        art = [
            f'  <!-- Arch bookplate frame -->',
            f'  <path d="M628,342 L628,156 A152,140 0 0,1 932,156 L932,342 Z" fill="none" stroke="{t["rule"]}" stroke-width="1"/>',
            f'  <g clip-path="url(#arch-{uid})">',
            f'    <rect x="630" y="20" width="300" height="320" fill="url(#sky-{uid})"/>',
            # Concentric celestial compass arcs
            f'    <circle cx="808" cy="148" r="78" fill="none" stroke="{t["blue"]}" stroke-width="0.65" stroke-dasharray="2 5" opacity="0.45"/>',
            f'    <circle cx="808" cy="148" r="112" fill="none" stroke="{t["blue"]}" stroke-width="0.55" opacity="0.25"/>',
            f'    <circle cx="808" cy="148" r="146" fill="none" stroke="{t["gold"]}" stroke-width="0.6" stroke-dasharray="1 6" opacity="0.5"/>',
            # Tiny constellation stars (connecting Yash's 5 craft stars)
            f'    <g class="twink">',
            f'      <path d="M686,120 L728,96 L758,128 L718,162" fill="none" stroke="{t["blue"]}" stroke-width="0.7" opacity="0.35"/>',
            f'      <circle cx="686" cy="120" r="2.2" fill="{t["blue"]}" opacity="0.7"/>',
            f'      <circle cx="728" cy="96" r="2.8" fill="{t["gold"]}" opacity="0.9"/>',
            f'      <circle cx="758" cy="128" r="2" fill="{t["blue"]}" opacity="0.65"/>',
            f'      <circle cx="718" cy="162" r="1.8" fill="{t["blue"]}" opacity="0.5"/>',
            f'      <path d="M874,90 L880,90 M877,87 L877,93" stroke="{t["gold"]}" stroke-width="1.2" opacity="0.85"/>',
            f'      <path d="M674,174 L680,174 M677,171 L677,177" stroke="{t["blue"]}" stroke-width="1" opacity="0.6"/>',
            f'    </g>',
            # Warm marigold sun
            f'    <circle cx="808" cy="148" r="36" fill="url(#sun-{uid})"/>',
            f'    <circle cx="808" cy="148" r="46" fill="{t["gold"]}" opacity="0.12"/>',
            # Paper birds in gentle flight (warm cream wings in both themes for crisp contrast)
            f'    <g class="drift1">',
            origami_bird(730, 146, 0.95, -14, "#FAF6EE", t["gold"]),
            f'    </g>',
            f'    <g class="drift2">',
            origami_bird(864, 178, 0.72, -8, "#FAF6EE", t["blue_mid"]),
            origami_bird(692, 198, 0.56, -20, "#FAF6EE", t["blue"]),
            f'    </g>',
            # Layered woodblock / risograph ocean waves
            f'    <path d="M620,248 C685,214 755,264 820,236 C875,212 910,240 940,224 L940,348 L620,348 Z" fill="{t["wave4"]}" opacity="0.82"/>',
            f'    <path d="M620,264 C695,296 760,232 838,266 C885,286 915,252 940,262 L940,348 L620,348 Z" fill="{t["wave3"]}"/>',
            f'    <path d="M620,286 C678,262 748,308 818,280 C872,258 912,286 940,278 L940,348 L620,348 Z" fill="{t["wave2"]}"/>',
            f'    <path d="M620,310 C705,288 765,326 845,302 C895,288 920,308 940,302 L940,348 L620,348 Z" fill="{t["wave1"]}"/>',
            # Delicate cream wave-crest linework
            f'    <path d="M640,270 C700,294 762,242 836,272" fill="none" stroke="{t["paper"]}" stroke-width="0.9" opacity="0.45"/>',
            f'    <path d="M668,298 C725,278 785,316 862,292" fill="none" stroke="{t["paper"]}" stroke-width="0.9" opacity="0.38"/>',
            f'  </g>',
            # Clean baseline beneath arch
            f'  <line x1="628" y1="342" x2="932" y2="342" stroke="{t["rule"]}" stroke-width="1"/>',
            f'  <text x="780" y="360" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_muted"]}">fig. i — quiet systems under open water</text>',
        ]

        body = (
            paper_bg(uid, t, w, h, 14)
            + f'  <!-- Delicate outer margin frame (double hairline masthead) -->\n'
            + f'  <line x1="56" y1="48" x2="574" y2="48" stroke="{t["rule"]}" stroke-width="0.9"/>\n'
            + f'  <text x="56" y="38" font-family="{SANS}" font-size="10.2" font-weight="600" letter-spacing="2.4" fill="{t["blue"]}">FIELD NOTES &amp; CODE  ·  MAGARDEYASH</text>\n'
            + f'  <text x="574" y="38" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_muted"]}">{e(est_txt)}</text>\n'
            # Monumental editorial serif name
            + f'  <text x="56" y="138" font-family="{SERIF}" font-size="68" font-weight="700" letter-spacing="-1.2" fill="{t["ink"]}">{e(first_n)}</text>\n'
            + f'  <text x="58" y="198" font-family="{SERIF}" font-style="italic" font-size="56" font-weight="400" letter-spacing="-0.6" fill="{t["blue"]}">{e(last_n)}</text>\n'
            # Marigold book-ribbon flourish
            + f'  <line x1="58" y1="224" x2="124" y2="224" stroke="{t["gold"]}" stroke-width="2.2" stroke-linecap="round"/>\n'
            + fleuron(136, 224, t["gold"], 3.2)
            # Warm human bio (not buzzword soup!)
            + f'  <text x="58" y="256" font-family="{SANS}" font-size="16" font-weight="600" fill="{t["ink"]}">Backend engineer &amp; curious builder of unusual things.</text>\n'
            + f'  <text x="58" y="282" font-family="{SERIF}" font-size="14.5" fill="{t["ink_soft"]}">From C++ storage engines and offline payment meshes to on-call</text>\n'
            + f'  <text x="58" y="303" font-family="{SERIF}" font-size="14.5" fill="{t["ink_soft"]}">AI agents that refuse to guess — written mostly in Java, TypeScript &amp; Python.</text>\n'
            # Quiet editorial colophon strip
            + f'  <line x1="56" y1="330" x2="574" y2="330" stroke="{t["rule_soft"]}" stroke-width="0.9"/>\n'
            + f'  <circle cx="62" cy="350" r="3.5" fill="{t["gold"]}"/>\n'
            + f'  <text x="74" y="354" font-family="{SANS}" font-size="11.5" letter-spacing="0.4" fill="{t["ink_soft"]}">Open to thoughtful backend, distributed systems &amp; AI roles</text>\n'
            + "\n".join(art)
        )
    else:
        w, h = 440, 548
        uid = f"hero-m-{mode}"
        defs = paper_defs(uid, t, w, h, 14) + (
            f'    <clipPath id="arch-{uid}">\n'
            f'      <path d="M90,506 L90,388 A130,88 0 0,1 350,388 L350,506 Z"/>\n'
            f'    </clipPath>\n'
            f'    <linearGradient id="sky-{uid}" x1="0%" y1="0%" x2="0%" y2="100%">\n'
            f'      <stop offset="0%" stop-color="{t["blue_wash"]}"/>\n'
            f'      <stop offset="100%" stop-color="{t["paper_wash"]}"/>\n'
            f'    </linearGradient>\n'
        )
        body = (
            paper_bg(uid, t, w, h, 14)
            + f'  <text x="26" y="34" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="2" fill="{t["blue"]}">FIELD NOTES  ·  MAGARDEYASH</text>\n'
            + f'  <line x1="26" y1="45" x2="414" y2="45" stroke="{t["rule"]}" stroke-width="0.9"/>\n'
            + f'  <text x="26" y="106" font-family="{SERIF}" font-size="50" font-weight="700" letter-spacing="-0.8" fill="{t["ink"]}">{e(first_n)}</text>\n'
            + f'  <text x="28" y="152" font-family="{SERIF}" font-style="italic" font-size="44" fill="{t["blue"]}">{e(last_n)}</text>\n'
            + f'  <line x1="28" y1="173" x2="82" y2="173" stroke="{t["gold"]}" stroke-width="2" stroke-linecap="round"/>\n'
            + fleuron(94, 173, t["gold"], 3)
            + f'  <text x="28" y="200" font-family="{SANS}" font-size="14" font-weight="600" fill="{t["ink"]}">Backend engineer &amp; curious builder.</text>\n'
            + f'  <text x="28" y="222" font-family="{SERIF}" font-size="13" fill="{t["ink_soft"]}">Storage engines, offline meshes, and on-call</text>\n'
            + f'  <text x="28" y="241" font-family="{SERIF}" font-size="13" fill="{t["ink_soft"]}">AI agents that refuse to guess.</text>\n'
            + f'  <circle cx="32" cy="268" r="3" fill="{t["gold"]}"/>\n'
            + f'  <text x="42" y="272" font-family="{SANS}" font-size="10.8" fill="{t["ink_soft"]}">Open to backend, systems &amp; AI roles</text>\n'
            # Centered arch illustration cleanly below text (apex y=294)
            + f'  <path d="M84,510 L84,386 A136,94 0 0,1 356,386 L356,510 Z" fill="none" stroke="{t["rule"]}" stroke-width="0.9"/>\n'
            + f'  <g clip-path="url(#arch-{uid})">\n'
            + f'    <rect x="86" y="294" width="268" height="216" fill="url(#sky-{uid})"/>\n'
            + f'    <circle cx="238" cy="390" r="52" fill="none" stroke="{t["blue"]}" stroke-width="0.6" stroke-dasharray="2 4" opacity="0.4"/>\n'
            + f'    <circle cx="238" cy="390" r="36" fill="{t["gold"]}" opacity="0.14"/>\n'
            + f'    <circle cx="238" cy="390" r="27" fill="{t["gold"]}"/>\n'
            + origami_bird(168, 386, 0.72, -14, "#FAF6EE", t["gold"])
            + origami_bird(292, 410, 0.56, -10, "#FAF6EE", t["blue_mid"])
            + f'    <path d="M80,452 C145,428 215,464 280,444 C320,432 345,448 362,440 L362,516 L80,516 Z" fill="{t["wave4"]}" opacity="0.82"/>\n'
            + f'    <path d="M80,468 C155,490 218,444 292,468 C328,480 346,462 362,468 L362,516 L80,516 Z" fill="{t["wave3"]}"/>\n'
            + f'    <path d="M80,488 C150,472 212,500 290,482 C326,474 348,488 362,484 L362,516 L80,516 Z" fill="{t["wave1"]}"/>\n'
            + f'  </g>\n'
            + f'  <text x="220" y="529" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="10.5" fill="{t["ink_muted"]}">fig. i — {e(est_txt)}</text>'
        )

    return svg_wrap(w, h, body, defs, style, f"{name} — Backend engineer & curious builder of unusual things.")


# ---------------------------------------------------------------------------
# 2. METRICS — Unboxed Editorial Margin Figures (floating on cotton paper)
# ---------------------------------------------------------------------------
def build_metrics(t, mode, data, mobile=False):
    u = data["user"]
    c = data["contributions"]
    best = c["best_day"]
    streak_sub = fmt_range_human(c["longest_streak_start"], c["longest_streak_end"])
    items = [
        (str(u["owned_repos"]), "owned repositories", f"plus {u['fork_repos']} open-source forks"),
        (str(u["live_deployments"]), "live deployments", "shipped & reachable on Vercel"),
        (str(c["total_last_year"]), "contributions", f"across {c['active_days']} active days"),
        (str(c["longest_streak"]), "day longest streak", f"{streak_sub}"),
    ]

    if not mobile:
        w, h = 1000, 146
        uid = f"met-d-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [paper_bg(uid, t, w, h, 14)]
        col_w = (w - 88) / 4.0
        for i, (num, title, sub) in enumerate(items):
            cx = 44 + col_w * i + col_w / 2
            num_col = t["gold"] if i == 3 else (t["blue"] if i in (0, 2) else t["ink"])
            parts.append(f'  <text x="{cx:.1f}" y="70" text-anchor="middle" font-family="{SERIF}" font-size="52" font-weight="400" letter-spacing="-1" fill="{num_col}">{e(num)}</text>')
            parts.append(f'  <text x="{cx:.1f}" y="98" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="600" letter-spacing="1.1" fill="{t["ink"]}">{e(title.upper())}</text>')
            parts.append(f'  <text x="{cx:.1f}" y="118" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="12" fill="{t["ink_muted"]}">{e(sub)}</text>')
            if i < 3:
                dx = 44 + col_w * (i + 1)
                parts.append(f'  <line x1="{dx:.1f}" y1="30" x2="{dx:.1f}" y2="118" stroke="{t["rule"]}" stroke-width="0.9"/>')
                parts.append(fleuron(dx, 74, t["gold"], 2.4))
    else:
        w, h = 440, 236
        uid = f"met-m-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [paper_bg(uid, t, w, h, 14)]
        parts.append(f'  <line x1="220" y1="26" x2="220" y2="210" stroke="{t["rule"]}" stroke-width="0.9"/>')
        parts.append(f'  <line x1="30" y1="118" x2="410" y2="118" stroke="{t["rule"]}" stroke-width="0.9"/>')
        parts.append(fleuron(220, 118, t["gold"], 3.2))
        for i, (num, title, sub) in enumerate(items):
            row, col = divmod(i, 2)
            cx = 114 if col == 0 else 326
            ry = 20 if row == 0 else 128
            num_col = t["gold"] if i == 3 else (t["blue"] if i in (0, 2) else t["ink"])
            parts.append(f'  <text x="{cx}" y="{ry+48}" text-anchor="middle" font-family="{SERIF}" font-size="40" fill="{num_col}">{e(num)}</text>')
            parts.append(f'  <text x="{cx}" y="{ry+70}" text-anchor="middle" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="0.9" fill="{t["ink"]}">{e(title.upper())}</text>')
            parts.append(f'  <text x="{cx}" y="{ry+86}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="10.5" fill="{t["ink_muted"]}">{e(sub)}</text>')

    return svg_wrap(
        w, h, "\n".join(parts), defs, "",
        f"{u['owned_repos']} owned repositories, {u['live_deployments']} live deployments, {c['total_last_year']} contributions, {c['longest_streak']} day longest streak. Peak day {best['count']}."
    )


# ---------------------------------------------------------------------------
# 3. CONTRIBUTION GARDEN — Risograph Ink-Dot Field + Organic Monthly Swell
# ---------------------------------------------------------------------------
def smooth_area_path(pts, base_y):
    """Build smooth cubic Bezier curve through points [(x, y), ...]."""
    if not pts:
        return "", ""
    line = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
        line.append(f"C{cp1x:.1f},{cp1y:.1f} {cp2x:.1f},{cp2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    lstr = " ".join(line)
    astr = f"{lstr} L{pts[-1][0]:.1f},{base_y:.1f} L{pts[0][0]:.1f},{base_y:.1f} Z"
    return lstr, astr


def build_telemetry(t, mode, data, mobile=False):
    c = data["contributions"]
    days = c["days"]
    monthly = c["monthly_2026"]
    best = c["best_day"]
    heat = t["heat"]

    weeks = []
    cur_week = []
    if days:
        first_dt = dt.date.fromisoformat(days[0]["date"])
        pad = (first_dt.weekday() + 1) % 7
        for _ in range(pad):
            cur_week.append(None)
    for d in days:
        cur_week.append(d)
        if len(cur_week) == 7:
            weeks.append(cur_week)
            cur_week = []
    if cur_week:
        while len(cur_week) < 7:
            cur_week.append(None)
        weeks.append(cur_week)

    max_m = max((m["count"] for m in monthly), default=1) or 1
    dot_r_map = [2.2, 3.2, 4.0, 4.6, 5.2]  # ink drops bloom with activity!

    if not mobile:
        w, h = 1000, 356
        uid = f"gar-d-{mode}"
        defs = paper_defs(uid, t, w, h, 14) + (
            f'    <linearGradient id="swell-{uid}" x1="0%" y1="0%" x2="0%" y2="100%">\n'
            f'      <stop offset="0%" stop-color="{t["blue"]}" stop-opacity="0.34"/>\n'
            f'      <stop offset="100%" stop-color="{t["blue"]}" stop-opacity="0.02"/>\n'
            f'    </linearGradient>\n'
        )
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(44, 956, 38, t, "I.  The Year in Ink", f"{fmt_date_full(c['range_start'])} – {fmt_date_full(c['range_end'])}"),
        ]

        # Risograph circular ink-dot calendar (directly on cotton paper!)
        gx, gy, step = 68, 92, 12.1
        shown = weeks[-53:]
        last_month = None
        for wi, wk in enumerate(shown):
            first_real = next((d for d in wk if d is not None), None)
            if first_real:
                m_idx = int(first_real["date"][5:7]) - 1
                if m_idx != last_month and wi < len(shown) - 1:
                    parts.append(f'  <text x="{gx + wi*step:.1f}" y="{gy - 16}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="10.5" fill="{t["ink_muted"]}">{MONTHS[m_idx]}</text>')
                    last_month = m_idx
            for di, cd in enumerate(wk):
                if cd is None:
                    continue
                lvl = max(0, min(4, cd["level"]))
                cx = gx + wi * step
                cy = gy + di * step
                r = dot_r_map[lvl]
                if lvl == 4:
                    # Subtle marigold halo around peak ink drops
                    parts.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r+2.4:.1f}" fill="{t["gold"]}" opacity="0.22"/>')
                parts.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{heat[lvl]}"/>')

        for di, lbl in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            parts.append(f'  <text x="44" y="{gy + di*step + 3.5:.1f}" font-family="{SERIF}" font-style="italic" font-size="10" fill="{t["ink_muted"]}">{lbl}</text>')

        # Right margin field-guide annotation (unboxed!)
        ax = 738
        parts.append(f'  <line x1="718" y1="74" x2="718" y2="188" stroke="{t["rule"]}" stroke-width="0.9"/>')
        cur_txt = f"{c['current_streak']} days" if c["current_streak"] > 0 else "Resting — 0d"
        parts.append(f'  <text x="{ax}" y="88" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="1.6" fill="{t["ink_muted"]}">FIELD NOTES</text>')
        parts.append(f'  <text x="{ax}" y="114" font-family="{SERIF}" font-style="italic" font-size="15.5" fill="{t["ink"]}">Current run: <tspan fill="{t["blue"]}" font-style="normal" font-weight="700">{e(cur_txt)}</tspan></text>')
        parts.append(f'  <text x="{ax}" y="139" font-family="{SERIF}" font-style="italic" font-size="14" fill="{t["ink_soft"]}">Longest streak: <tspan fill="{t["gold"]}" font-style="normal" font-weight="700">{c["longest_streak"]} days</tspan></text>')
        parts.append(f'  <text x="{ax}" y="160" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_muted"]}">{e(fmt_range_human(c["longest_streak_start"], c["longest_streak_end"]))}</text>')
        parts.append(f'  <text x="{ax}" y="185" font-family="{SERIF}" font-style="italic" font-size="12.5" fill="{t["ink_soft"]}">Peak: {best["count"]} commits on {fmt_date_short(best["date"])}.</text>')

        # Bottom legend (quiet ink drops)
        lx = 738
        parts.append(f'  <text x="{lx}" y="216" font-family="{SERIF}" font-style="italic" font-size="10.5" fill="{t["ink_muted"]}">quiet</text>')
        for li in range(5):
            parts.append(f'  <circle cx="{lx + 40 + li*16}" cy="212" r="{dot_r_map[li]:.1f}" fill="{heat[li]}"/>')
        parts.append(f'  <text x="{lx + 118}" y="216" font-family="{SERIF}" font-style="italic" font-size="10.5" fill="{t["ink_muted"]}">bloom</text>')

        # Divider + Smooth organic 2026 monthly swell curve
        parts.append(f'  <line x1="44" y1="226" x2="698" y2="226" stroke="{t["rule_soft"]}" stroke-width="0.9"/>')
        parts.append(f'  <text x="44" y="246" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="1.6" fill="{t["ink_muted"]}">2026 MONTHLY RHYTHM</text>')
        parts.append(f'  <text x="698" y="246" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_muted"]}">from {c["total_2025"]} commits in 2025 to {c["total_2026"]} in 2026</text>')

        pts = []
        base_y = 316
        top_y = 264
        x0, x1 = 64, 678
        for mi, m in enumerate(monthly):
            px = x0 + (x1 - x0) * (mi / 11.0)
            py = base_y - (m["count"] / max_m) * (base_y - top_y)
            pts.append((px, py))
        lstr, astr = smooth_area_path(pts, base_y)
        parts.append(f'  <path d="{astr}" fill="url(#swell-{uid})"/>')
        parts.append(f'  <path d="{lstr}" fill="none" stroke="{t["blue"]}" stroke-width="2" stroke-linecap="round"/>')
        parts.append(f'  <line x1="48" y1="{base_y}" x2="694" y2="{base_y}" stroke="{t["rule"]}" stroke-width="0.8"/>')
        for mi, (px, py) in enumerate(pts):
            cnt = monthly[mi]["count"]
            is_peak = cnt == max_m and cnt > 0
            parts.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="{4.5 if is_peak else 2.6}" fill="{t["gold"] if is_peak else t["blue"]}"/>')
            parts.append(f'  <text x="{px:.1f}" y="{base_y + 18}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="10.5" fill="{t["ink_muted"]}">{MONTHS[mi]}</text>')
            if is_peak or cnt >= 46:
                parts.append(f'  <text x="{px:.1f}" y="{py - 9:.1f}" text-anchor="middle" font-family="{SANS}" font-size="9.5" font-weight="600" fill="{t["gold"] if is_peak else t["blue"]}">{cnt}</text>')
        parts.append(f'  <text x="738" y="302" font-family="{SERIF}" font-style="italic" font-size="12" fill="{t["ink_muted"]}">fig. ii — ink-drop density</text>')
        parts.append(f'  <text x="738" y="319" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_muted"]}">updated daily from GitHub</text>')
    else:
        w, h = 440, 368
        uid = f"gar-m-{mode}"
        defs = paper_defs(uid, t, w, h, 14) + (
            f'    <linearGradient id="swell-{uid}" x1="0%" y1="0%" x2="0%" y2="100%">\n'
            f'      <stop offset="0%" stop-color="{t["blue"]}" stop-opacity="0.34"/>\n'
            f'      <stop offset="100%" stop-color="{t["blue"]}" stop-opacity="0.02"/>\n'
            f'    </linearGradient>\n'
        )
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(24, 416, 32, t, "I.  The Year in Ink", f"{c['total_2026']} in 2026"),
        ]
        # Compact 26-week circular ink garden
        shown = weeks[-26:]
        gx, gy, step_x, step_y = 30, 74, 15.1, 14.2
        for wi, wk in enumerate(shown):
            for di, cd in enumerate(wk):
                if cd is None:
                    continue
                lvl = max(0, min(4, cd["level"]))
                cx = gx + wi * step_x
                cy = gy + di * step_y
                r = dot_r_map[lvl] * 0.95
                if lvl == 4:
                    parts.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r+2:.1f}" fill="{t["gold"]}" opacity="0.24"/>')
                parts.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{heat[lvl]}"/>')
        parts.append(f'  <text x="24" y="196" font-family="{SERIF}" font-style="italic" font-size="13" fill="{t["ink_soft"]}">Longest streak: <tspan fill="{t["gold"]}" font-style="normal" font-weight="700">{c["longest_streak"]} days</tspan>  ·  Best day: <tspan fill="{t["blue"]}" font-style="normal" font-weight="700">{best["count"]}</tspan></text>')
        parts.append(f'  <text x="24" y="216" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_muted"]}">Current run: {c["current_streak"]}d  ·  {c["total_2025"]} in 2025 → {c["total_2026"]} in 2026</text>')
        parts.append(f'  <line x1="24" y1="234" x2="416" y2="234" stroke="{t["rule_soft"]}" stroke-width="0.9"/>')

        pts = []
        base_y, top_y = 322, 258
        for mi, m in enumerate(monthly):
            px = 36 + 368 * (mi / 11.0)
            py = base_y - (m["count"] / max_m) * (base_y - top_y)
            pts.append((px, py))
        lstr, astr = smooth_area_path(pts, base_y)
        parts.append(f'  <path d="{astr}" fill="url(#swell-{uid})"/>')
        parts.append(f'  <path d="{lstr}" fill="none" stroke="{t["blue"]}" stroke-width="1.9"/>')
        parts.append(f'  <line x1="24" y1="{base_y}" x2="416" y2="{base_y}" stroke="{t["rule"]}" stroke-width="0.8"/>')
        for mi, (px, py) in enumerate(pts):
            cnt = monthly[mi]["count"]
            is_peak = cnt == max_m and cnt > 0
            parts.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="{4 if is_peak else 2.2}" fill="{t["gold"] if is_peak else t["blue"]}"/>')
            parts.append(f'  <text x="{px:.1f}" y="{base_y + 17}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="9.5" fill="{t["ink_muted"]}">{MONTHS[mi][0]}</text>')
            if is_peak:
                parts.append(f'  <text x="{px:.1f}" y="{py - 8:.1f}" text-anchor="middle" font-family="{SANS}" font-size="9" font-weight="600" fill="{t["gold"]}">{cnt}</text>')

    return svg_wrap(
        w, h, "\n".join(parts), defs, "",
        f"Contribution garden: {c['total_last_year']} contributions, longest streak {c['longest_streak']} days, peak day {best['count']} on {best['date']}."
    )


# ---------------------------------------------------------------------------
# 4. SELECTED WORKS — Magazine Table of Contents (NO boxes!)
# ---------------------------------------------------------------------------
WORKS = [
    ("I.", "Incident-Triage-Agent", "LIVE", True,
     "An on-call AI copilot that reads logs, metrics & runbooks",
     "and refuses to cite evidence it can’t actually prove.",
     "Java 21 · Spring AI · pgvector · Gemini"),
    ("II.", "FinSight-AI", "LIVE", True,
     "Invoice automation built like a cautious accountant:",
     "distributed locks, retries & human checkpoints.",
     "Python · FastAPI · LangGraph · Redis"),
    ("III.", "PulseTrace", "LIVE", True,
     "Real-time error observability with live SSE feeds,",
     "webhook sync & root-cause hints when things break.",
     "Next.js 16 · TypeScript · Prisma · Gemini"),
    ("IV.", "lsm_engine", "SYSTEMS", False,
     "A LevelDB-inspired key-value store written from scratch",
     "with SkipList MemTable, write-ahead log & compaction.",
     "C++17 · CMake · WAL · SSTable"),
    ("V.", "WorkQueue", "PINNED", False,
     "Decoupled Spring Boot producer & worker services",
     "passing background jobs cleanly through Redis.",
     "Java · Spring Boot · Redis · Docker"),
    ("VI.", "offlineupi", "SYSTEMS", False,
     "A mesh payment simulator where encrypted packets hop",
     "peer-to-peer until a bridge device finds signal.",
     "Java 21 · Spring Boot · TypeScript · RSA"),
]


def build_projects(t, mode, data, mobile=False):
    if not mobile:
        w, h = 1000, 488
        uid = f"wrk-d-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(44, 956, 38, t, "II.  Selected Works", f"Six chapters chosen from {data['user']['owned_repos']} repositories"),
            # Delicate vertical center column divider
            f'  <line x1="500" y1="74" x2="500" y2="452" stroke="{t["rule"]}" stroke-width="0.9"/>',
        ]
        for i, (roman, title, stamp, is_live, l1, l2, craft) in enumerate(WORKS):
            row, col = divmod(i, 2)
            x = 44 if col == 0 else 530
            col_end = 472 if col == 0 else 956
            y = 92 + row * 128
            parts.append(f'  <text x="{x}" y="{y+2}" font-family="{SERIF}" font-style="italic" font-size="14" fill="{t["gold"]}">{roman}</text>')
            parts.append(f'  <text x="{x+32}" y="{y+2}" font-family="{SERIF}" font-size="22.5" font-weight="700" letter-spacing="-0.3" fill="{t["ink"]}">{e(title)}</text>')
            st_col = t["gold"] if is_live else t["blue"]
            st_txt = f"↗ {stamp}" if is_live else stamp
            parts.append(f'  <text x="{col_end}" y="{y}" text-anchor="end" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="1.4" fill="{st_col}">{e(st_txt)}</text>')
            parts.append(f'  <text x="{x+32}" y="{y+30}" font-family="{SERIF}" font-size="13.5" fill="{t["ink_soft"]}">{e(l1)}</text>')
            parts.append(f'  <text x="{x+32}" y="{y+50}" font-family="{SERIF}" font-size="13.5" fill="{t["ink_soft"]}">{e(l2)}</text>')
            parts.append(f'  <text x="{x+32}" y="{y+75}" font-family="{SANS}" font-size="10.8" letter-spacing="0.5" fill="{t["blue"]}">{e(craft)}</text>')
            if row < 2:
                parts.append(f'  <line x1="{x}" y1="{y+98}" x2="{col_end}" y2="{y+98}" stroke="{t["rule_soft"]}" stroke-width="0.9"/>')
    else:
        w, h = 440, 742
        uid = f"wrk-m-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(24, 416, 32, t, "II.  Selected Works", f"6 of {data['user']['owned_repos']} repos"),
        ]
        for i, (roman, title, stamp, is_live, l1, l2, craft) in enumerate(WORKS):
            y = 80 + i * 108
            parts.append(f'  <text x="24" y="{y}" font-family="{SERIF}" font-style="italic" font-size="13" fill="{t["gold"]}">{roman}</text>')
            parts.append(f'  <text x="50" y="{y}" font-family="{SERIF}" font-size="19.5" font-weight="700" fill="{t["ink"]}">{e(title)}</text>')
            st_col = t["gold"] if is_live else t["blue"]
            parts.append(f'  <text x="416" y="{y-1}" text-anchor="end" font-family="{SANS}" font-size="8.8" font-weight="600" letter-spacing="1.2" fill="{st_col}">{e("↗ " + stamp if is_live else stamp)}</text>')
            parts.append(f'  <text x="50" y="{y+23}" font-family="{SERIF}" font-size="12.2" fill="{t["ink_soft"]}">{e(l1)}</text>')
            parts.append(f'  <text x="50" y="{y+40}" font-family="{SERIF}" font-size="12.2" fill="{t["ink_soft"]}">{e(l2)}</text>')
            parts.append(f'  <text x="50" y="{y+62}" font-family="{SANS}" font-size="9.8" letter-spacing="0.4" fill="{t["blue"]}">{e(craft)}</text>')
            if i < 5:
                parts.append(f'  <line x1="24" y1="{y+80}" x2="416" y2="{y+80}" stroke="{t["rule_soft"]}" stroke-width="0.9"/>')

    return svg_wrap(
        w, h, "\n".join(parts), defs, "",
        "Selected works: Incident-Triage-Agent, FinSight-AI, PulseTrace, lsm_engine, WorkQueue, and offlineupi."
    )


# ---------------------------------------------------------------------------
# 5. CRAFT & NOTEBOOK — Language Ink-Wash Bar + Editorial Columns
# ---------------------------------------------------------------------------
def prepare_langs(raw_langs):
    main = ["TypeScript", "Java", "C++", "Python", "JavaScript"]
    by_name = {l["name"]: l["bytes"] for l in raw_langs}
    tot = sum(by_name.values()) or 1
    out = [{"name": m, "pct": round(by_name[m] * 100.0 / tot, 1)} for m in main if m in by_name]
    other = sum(v for k, v in by_name.items() if k not in main)
    if other:
        out.append({"name": "Other", "pct": round(other * 100.0 / tot, 1)})
    return out


def build_stack(t, mode, data, mobile=False):
    langs = prepare_langs(data["languages"])
    forks = data["user"].get("forks", ["strimzi-kafka-operator", "plugin-debezium", "kestra"])
    lc = t["lang"]

    cols = [
        ("Languages", ["Java 21", "TypeScript", "Python", "C++17", "JavaScript"]),
        ("Systems & Web", ["Spring Boot 3", "FastAPI", "Next.js 16", "React 19", "Docker"]),
        ("AI & Retrieval", ["Spring AI", "LangGraph", "Gemini", "Groq", "pgvector"]),
        ("Data & Queues", ["PostgreSQL", "Redis", "MongoDB", "MySQL", "Prisma", "Celery"]),
    ]

    if not mobile:
        w, h = 1000, 326
        uid = f"stk-d-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(44, 956, 38, t, "III.  Tools of the Trade", f"Measured across {data['user']['owned_repos']} owned repositories"),
        ]
        # Clean unboxed ink-wash proportion bar
        bar_x, bar_y, bar_w, bar_h = 44, 78, 912, 10
        cur_x = bar_x
        tot_p = sum(l["pct"] for l in langs) or 100
        for i, l in enumerate(langs):
            sw = (l["pct"] / tot_p) * bar_w
            if i == len(langs) - 1:
                sw = (bar_x + bar_w) - cur_x
            rx = 5 if i in (0, len(langs) - 1) else 0
            parts.append(f'  <rect x="{cur_x:.1f}" y="{bar_y}" width="{max(2, sw - 2):.1f}" height="{bar_h}" rx="{rx}" fill="{lc.get(l["name"], lc["Other"])}"/>')
            cur_x += sw
        lx = bar_x
        for l in langs:
            col = lc.get(l["name"], lc["Other"])
            parts.append(f'  <circle cx="{lx+4}" cy="108" r="3.4" fill="{col}"/>')
            lbl = f"{l['name']}  {l['pct']:.1f}%"
            parts.append(f'  <text x="{lx+13}" y="112" font-family="{SERIF}" font-style="italic" font-size="12" fill="{t["ink_soft"]}">{e(lbl)}</text>')
            lx += len(lbl) * 6.4 + 34

        parts.append(f'  <line x1="44" y1="130" x2="956" y2="130" stroke="{t["rule_soft"]}" stroke-width="0.9"/>')

        # 4 airy editorial columns + 1 margin column for CP & Forks
        c_starts = [44, 214, 384, 554]
        for ci, (heading, vals) in enumerate(cols):
            cx = c_starts[ci]
            parts.append(f'  <text x="{cx}" y="158" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="1.6" fill="{t["gold"]}">{e(heading.upper())}</text>')
            for vi, v in enumerate(vals):
                parts.append(f'  <text x="{cx}" y="{182 + vi*21.5:.1f}" font-family="{SERIF}" font-size="13.5" fill="{t["ink"]}">{e(v)}</text>')

        # Margin notes: Problem solving + Open-source forks
        mx = 740
        parts.append(f'  <line x1="714" y1="146" x2="714" y2="298" stroke="{t["rule"]}" stroke-width="0.9"/>')
        parts.append(f'  <text x="{mx}" y="158" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="1.6" fill="{t["gold"]}">PROBLEM SOLVING</text>')
        parts.append(f'  <text x="{mx}" y="186" font-family="{SERIF}" font-size="14" fill="{t["ink"]}">LeetCode  <tspan font-style="italic" font-weight="700" fill="{t["blue"]}">1800+</tspan></text>')
        parts.append(f'  <text x="{mx}" y="208" font-family="{SERIF}" font-size="14" fill="{t["ink"]}">CodeChef  <tspan font-style="italic" font-weight="700" fill="{t["gold"]}">3★</tspan> <tspan font-size="11.5" font-style="italic" fill="{t["ink_muted"]}">· yash_magarde</tspan></text>')
        parts.append(f'  <text x="{mx}" y="242" font-family="{SANS}" font-size="9.5" font-weight="600" letter-spacing="1.6" fill="{t["gold"]}">OPEN-SOURCE FORKS ({len(forks)})</text>')
        for fi, fk in enumerate(forks[:3]):
            parts.append(f'  <text x="{mx}" y="{264 + fi*18}" font-family="{SERIF}" font-style="italic" font-size="12.5" fill="{t["ink_soft"]}">{e(fk)}</text>')
    else:
        w, h = 440, 444
        uid = f"stk-m-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(24, 416, 32, t, "III.  Tools of the Trade"),
        ]
        bar_x, bar_w = 24, 392
        cur_x = bar_x
        tot_p = sum(l["pct"] for l in langs) or 100
        for i, l in enumerate(langs):
            sw = (l["pct"] / tot_p) * bar_w
            if i == len(langs) - 1:
                sw = (bar_x + bar_w) - cur_x
            rx = 4 if i in (0, len(langs) - 1) else 0
            parts.append(f'  <rect x="{cur_x:.1f}" y="62" width="{max(2, sw - 1.5):.1f}" height="8" rx="{rx}" fill="{lc.get(l["name"], lc["Other"])}"/>')
            cur_x += sw
        for i, l in enumerate(langs[:6]):
            r_i, c_i = divmod(i, 3)
            lx = 24 + c_i * 134
            ly = 88 + r_i * 18
            parts.append(f'  <circle cx="{lx+3}" cy="{ly-3}" r="2.8" fill="{lc.get(l["name"], lc["Other"])}"/>')
            parts.append(f'  <text x="{lx+10}" y="{ly}" font-family="{SERIF}" font-style="italic" font-size="11" fill="{t["ink_soft"]}">{e(l["name"])} {l["pct"]:.1f}%</text>')
        parts.append(f'  <line x1="24" y1="120" x2="416" y2="120" stroke="{t["rule_soft"]}" stroke-width="0.9"/>')

        for ci, (heading, vals) in enumerate(cols):
            r_i, c_i = divmod(ci, 2)
            cx = 24 if c_i == 0 else 232
            ry = 148 + r_i * 108
            parts.append(f'  <text x="{cx}" y="{ry}" font-family="{SANS}" font-size="9" font-weight="600" letter-spacing="1.4" fill="{t["gold"]}">{e(heading.upper())}</text>')
            parts.append(f'  <text x="{cx}" y="{ry+22}" font-family="{SERIF}" font-size="12.2" fill="{t["ink"]}">{e(" · ".join(vals[:3]))}</text>')
            if len(vals) > 3:
                parts.append(f'  <text x="{cx}" y="{ry+42}" font-family="{SERIF}" font-size="12.2" fill="{t["ink"]}">{e(" · ".join(vals[3:]))}</text>')
        parts.append(f'  <line x1="24" y1="342" x2="416" y2="342" stroke="{t["rule_soft"]}" stroke-width="0.9"/>')
        parts.append(f'  <text x="24" y="368" font-family="{SERIF}" font-size="13" fill="{t["ink"]}">LeetCode <tspan font-weight="700" fill="{t["blue"]}">1800+</tspan>  ·  CodeChef <tspan font-weight="700" fill="{t["gold"]}">3★</tspan></text>')
        parts.append(f'  <text x="24" y="394" font-family="{SANS}" font-size="8.8" font-weight="600" letter-spacing="1.2" fill="{t["gold"]}">OPEN-SOURCE FORKS ({len(forks)})</text>')
        parts.append(f'  <text x="24" y="416" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_soft"]}">{e(" · ".join(forks[:3]))}</text>')

    return svg_wrap(w, h, "\n".join(parts), defs, "", "Languages, tools, competitive programming ratings, and open-source forks.")


# ---------------------------------------------------------------------------
# 6. 2026 CHAPTERS — Sinuous Ink-River Timeline
# ---------------------------------------------------------------------------
CHAPTERS = [
    ("Dec 2023", "First commit", "Joined GitHub", "magardeyash"),
    ("Jan – Mar ’26", "Foundations", "contesthub · booksafe", "lsm_engine"),
    ("Apr – Jul ’26", "Offline craft", "VentureLens · devnotes", "offlineupi · Loom"),
    ("Sep – Oct ’26", "Distributed & AI", "IncidentOps · WorkQueue", "RescueLink · Triage Agent"),
    ("Nov – Dec ’26", "Agentic sprint", "FinSight-AI · PulseTrace", "EduNexus · Resume-JD · TDD"),
]


def build_timeline(t, mode, data, mobile=False):
    if not mobile:
        w, h = 1000, 256
        uid = f"riv-d-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(44, 956, 38, t, "IV.  How 2026 Unfolded", "real repository dates from GitHub"),
        ]
        # Graceful meandering ink river
        river = "M70,126 C180,92 260,158 370,122 C475,88 560,156 665,120 C760,88 855,146 930,118"
        parts.append(f'  <path d="{river}" fill="none" stroke="{t["blue_wash"]}" stroke-width="11" stroke-linecap="round"/>')
        parts.append(f'  <path d="{river}" fill="none" stroke="{t["blue"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.88"/>')

        pts = [(118, 114), (308, 134), (498, 114), (688, 118), (878, 124)]
        for i, ((px, py), (date, title, l1, l2)) in enumerate(zip(pts, CHAPTERS)):
            is_last = i == len(CHAPTERS) - 1
            col = t["gold"] if is_last else t["blue"]
            parts.append(f'  <circle cx="{px}" cy="{py}" r="8" fill="{t["paper"]}" stroke="{col}" stroke-width="1.6"/>')
            parts.append(f'  <circle cx="{px}" cy="{py}" r="3.4" fill="{col}"/>')
            parts.append(f'  <text x="{px}" y="{py - 18}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{col}">{e(date)}</text>')
            parts.append(f'  <text x="{px}" y="176" text-anchor="middle" font-family="{SERIF}" font-size="16" font-weight="700" fill="{t["ink"]}">{e(title)}</text>')
            parts.append(f'  <text x="{px}" y="198" text-anchor="middle" font-family="{SANS}" font-size="10.5" fill="{t["ink_soft"]}">{e(l1)}</text>')
            parts.append(f'  <text x="{px}" y="216" text-anchor="middle" font-family="{SANS}" font-size="10.5" fill="{t["ink_muted"]}">{e(l2)}</text>')
    else:
        w, h = 440, 398
        uid = f"riv-m-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        parts = [
            paper_bg(uid, t, w, h, 14),
            chapter_rule(24, 416, 32, t, "IV.  How 2026 Unfolded"),
            f'  <path d="M40,86 Q48,119 42,152 Q36,185 40,218 Q44,251 40,284 Q36,317 40,352" fill="none" stroke="{t["blue_wash"]}" stroke-width="8" stroke-linecap="round"/>',
            f'  <path d="M40,86 Q48,119 42,152 Q36,185 40,218 Q44,251 40,284 Q36,317 40,352" fill="none" stroke="{t["blue"]}" stroke-width="1.6" stroke-linecap="round"/>',
        ]
        xs = [40, 42, 40, 40, 40]
        for i, (date, title, l1, l2) in enumerate(CHAPTERS):
            y = 86 + i * 66
            px = xs[i]
            is_last = i == len(CHAPTERS) - 1
            col = t["gold"] if is_last else t["blue"]
            parts.append(f'  <circle cx="{px}" cy="{y+2}" r="6.5" fill="{t["paper"]}" stroke="{col}" stroke-width="1.5"/>')
            parts.append(f'  <circle cx="{px}" cy="{y+2}" r="2.8" fill="{col}"/>')
            parts.append(f'  <text x="68" y="{y-4}" font-family="{SERIF}" font-style="italic" font-size="11" fill="{col}">{e(date)}</text>')
            parts.append(f'  <text x="164" y="{y-4}" font-family="{SERIF}" font-size="15" font-weight="700" fill="{t["ink"]}">{e(title)}</text>')
            parts.append(f'  <text x="68" y="{y+16}" font-family="{SANS}" font-size="10.5" fill="{t["ink_soft"]}">{e(l1)}  ·  {e(l2)}</text>')
            if i < 4:
                parts.append(f'  <line x1="68" y1="{y+34}" x2="414" y2="{y+34}" stroke="{t["rule_soft"]}" stroke-width="0.8"/>')

    return svg_wrap(w, h, "\n".join(parts), defs, "", "Chronological GitHub timeline from December 2023 through December 2026.")


# ---------------------------------------------------------------------------
# 7. COLOPHON & PULL QUOTE
# ---------------------------------------------------------------------------
def build_quote(t, mode, data, mobile=False):
    if not mobile:
        w, h = 1000, 214
        uid = f"col-d-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        body = (
            paper_bg(uid, t, w, h, 14)
            + f'  <line x1="44" y1="30" x2="956" y2="30" stroke="{t["rule"]}" stroke-width="0.9"/>\n'
            + f'  <line x1="44" y1="34" x2="956" y2="34" stroke="{t["rule_soft"]}" stroke-width="0.7"/>\n'
            + fleuron(500, 32, t["gold"], 4)
            + f'  <text x="500" y="82" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="24.5" fill="{t["ink"]}">“Build the system like the network will drop, the logs will lie,</text>\n'
            + f'  <text x="500" y="114" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="24.5" fill="{t["ink"]}">and someone still has to read your code at 3 AM.”</text>\n'
            + f'  <rect x="386" y="138" width="228" height="40" rx="20" fill="{t["btn_bg"]}"/>\n'
            + f'  <text x="500" y="162.5" text-anchor="middle" font-family="{SANS}" font-size="12.5" font-weight="600" letter-spacing="1.1" fill="{t["btn_fg"]}">SAY HELLO ON LINKEDIN  ↗</text>\n'
            + f'  <text x="500" y="198" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="11.5" fill="{t["ink_muted"]}">Colophon — set in ultramarine &amp; warm paper  ·  Yash Magarde</text>'
        )
    else:
        w, h = 440, 232
        uid = f"col-m-{mode}"
        defs = paper_defs(uid, t, w, h, 14)
        body = (
            paper_bg(uid, t, w, h, 14)
            + f'  <line x1="24" y1="26" x2="416" y2="26" stroke="{t["rule"]}" stroke-width="0.9"/>\n'
            + fleuron(220, 26, t["gold"], 3.5)
            + f'  <text x="220" y="66" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="18.5" fill="{t["ink"]}">“Build the system like the network</text>\n'
            + f'  <text x="220" y="92" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="18.5" fill="{t["ink"]}">will drop, the logs will lie, and someone</text>\n'
            + f'  <text x="220" y="118" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="18.5" fill="{t["ink"]}">still has to read your code at 3 AM.”</text>\n'
            + f'  <rect x="76" y="146" width="288" height="42" rx="21" fill="{t["btn_bg"]}"/>\n'
            + f'  <text x="220" y="171.5" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="600" letter-spacing="1" fill="{t["btn_fg"]}">SAY HELLO ON LINKEDIN  ↗</text>\n'
            + f'  <text x="220" y="210" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="10.8" fill="{t["ink_muted"]}">Yash Magarde  ·  magardeyash</text>'
        )

    return svg_wrap(w, h, body, defs, "", "Build the system like the network will drop, the logs will lie, and someone still has to read your code at 3 AM. Say hello on LinkedIn.")


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)

    builders = [
        ("hero", build_hero),
        ("metrics", build_metrics),
        ("telemetry", build_telemetry),
        ("projects", build_projects),
        ("stack", build_stack),
        ("timeline", build_timeline),
        ("quote", build_quote),
    ]

    total = 0
    count = 0
    for name, fn in builders:
        for mode in ("dark", "light"):
            t = THEMES[mode]
            for mobile in (False, True):
                fname = f"{name}-m-{mode}.svg" if mobile else f"{name}-{mode}.svg"
                p = save_svg(fname, fn(t, mode, data, mobile=mobile))
                total += os.path.getsize(p)
                count += 1
    print(f"Generated {count} Ultramarine Almanac SVGs ({total/1024:.1f} KB total)")


if __name__ == "__main__":
    main()
