"""
Generate all bespoke responsive light/dark profile SVGs for magardeyash.

Theme: Systems Telemetry & Architecture Console
Palette: Electric Cobalt x Glacier Cyan (not default GitHub blue)

Outputs into assets/:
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

SANS = "Segoe UI, -apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif"
MONO = "Cascadia Code, JetBrains Mono, SFMono-Regular, Consolas, Liberation Mono, Menlo, monospace"

THEMES = {
    "dark": {
        "bg": "#0A1120",
        "bg_deep": "#060B16",
        "card": "#0F1A2E",
        "card_alt": "#0C1526",
        "chip": "#14223B",
        "border": "#1E3050",
        "border_hi": "#2F5491",
        "grid_dot": "#1C2E4C",
        "accent": "#2F7BFF",
        "accent_2": "#38D1F2",
        "accent_soft": "#12294F",
        "accent_text": "#7CB4FF",
        "live_dot": "#38D1F2",
        "live_bg": "#0D2A3A",
        "live_border": "#1B6380",
        "text": "#EEF4FF",
        "text_2": "#9CB1D1",
        "text_3": "#6780A3",
        "heat": ["#142138", "#13376E", "#1A5BC4", "#2F7BFF", "#5CE1FF"],
        "lang_colors": {
            "TypeScript": "#2F7BFF",
            "Java": "#38D1F2",
            "C++": "#6C8CFF",
            "Python": "#1BA8D8",
            "JavaScript": "#8AB8FF",
            "Other": "#334A6E",
        },
        "glow_opacity": "0.24",
        "glow2_opacity": "0.14",
    },
    "light": {
        "bg": "#F5F8FE",
        "bg_deep": "#EBF1FC",
        "card": "#FFFFFF",
        "card_alt": "#EFF4FC",
        "chip": "#E9F0FC",
        "border": "#D2DFEF",
        "border_hi": "#9AB6E0",
        "grid_dot": "#C7D6EC",
        "accent": "#1546C7",
        "accent_2": "#027DA8",
        "accent_soft": "#E2EBFF",
        "accent_text": "#1546C7",
        "live_dot": "#0284A8",
        "live_bg": "#E1F3FA",
        "live_border": "#9AD1E6",
        "text": "#0B1528",
        "text_2": "#425573",
        "text_3": "#687C9C",
        "heat": ["#E3EBF6", "#B6D0FF", "#689DFF", "#1D58E8", "#0A3096"],
        "lang_colors": {
            "TypeScript": "#1546C7",
            "Java": "#027DA8",
            "C++": "#4B6EE8",
            "Python": "#0B9EC2",
            "JavaScript": "#7097E6",
            "Other": "#B0C2DC",
        },
        "glow_opacity": "0.11",
        "glow2_opacity": "0.09",
    },
}

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def e(text):
    return escape(str(text))


def fmt_date_short(iso_date):
    if not iso_date:
        return ""
    y, m, d = iso_date.split("-")
    return f"{MONTH_NAMES[int(m) - 1]} {int(d)}"


def fmt_date_full(iso_date):
    if not iso_date:
        return ""
    y, m, d = iso_date.split("-")
    return f"{MONTH_NAMES[int(m) - 1]} {int(d)}, {y}"


def fmt_range_short(start, end):
    if not start or not end:
        return "No active streak"
    sy, sm, sd = start.split("-")
    ey, em, ed = end.split("-")
    if sy == ey and sm == em:
        return f"{MONTH_NAMES[int(sm) - 1]} {int(sd)}–{int(ed)}, {ey}"
    if sy == ey:
        return f"{MONTH_NAMES[int(sm) - 1]} {int(sd)} – {MONTH_NAMES[int(em) - 1]} {int(ed)}, {ey}"
    return f"{fmt_date_full(start)} – {fmt_date_full(end)}"


def svg_wrap(w, h, body, extra_defs="", extra_style="", label=""):
    aria = f' role="img" aria-label="{e(label)}"' if label else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none"{aria}>\n'
        f'  <defs>\n{extra_defs}  </defs>\n'
        f'{extra_style}'
        f'{body}\n'
        f'</svg>\n'
    )


def dot_pattern(pid, color, spacing=20, r=1.0):
    return (
        f'    <pattern id="{pid}" width="{spacing}" height="{spacing}" patternUnits="userSpaceOnUse">\n'
        f'      <circle cx="{spacing / 2}" cy="{spacing / 2}" r="{r}" fill="{color}" opacity="0.55"/>\n'
        f'    </pattern>\n'
    )


def corner_ticks(x, y, w, h, color, length=9, sw=1.4):
    return (
        f'  <path d="M{x},{y+length} L{x},{y} L{x+length},{y} '
        f'M{x+w-length},{y} L{x+w},{y} L{x+w},{y+length} '
        f'M{x},{y+h-length} L{x},{y+h} L{x+length},{y+h} '
        f'M{x+w-length},{y+h} L{x+w},{y+h} L{x+w},{y+h-length}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="square" opacity="0.72"/>\n'
    )


def save_svg(filename, content):
    os.makedirs(ASSETS_DIR, exist_ok=True)
    path = os.path.join(ASSETS_DIR, filename)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    return path


# ---------------------------------------------------------------------------
# 1. HERO (animated systems topology centerpiece)
# ---------------------------------------------------------------------------
def build_hero(t, mode, data, mobile=False):
    user = data["user"]
    name = user.get("name") or "Yash Magarde"
    joined = user.get("created_at", "2023-12-21")
    est_label = f"EST. {MONTH_NAMES[int(joined[5:7])-1].upper()} {joined[:4]}"

    style = """  <style>
    @keyframes pulseDot { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
    @keyframes flowDash { from { stroke-dashoffset: 60; } to { stroke-dashoffset: 0; } }
    @keyframes flowDashSlow { from { stroke-dashoffset: 0; } to { stroke-dashoffset: 80; } }
    @keyframes ringPulse { 0%, 100% { opacity: 0.18; } 50% { opacity: 0.65; } }
    .blink { animation: pulseDot 2.1s ease-in-out infinite; }
    .flow { stroke-dasharray: 7 13; animation: flowDash 2.6s linear infinite; }
    .flow-rev { stroke-dasharray: 5 15; animation: flowDashSlow 3.4s linear infinite; }
    .ring { animation: ringPulse 2.8s ease-in-out infinite; }
    .ring-d { animation: ringPulse 2.8s ease-in-out 1.4s infinite; }
  </style>
"""

    defs = (
        dot_pattern(f"hg-{mode}-{'m' if mobile else 'd'}", t["grid_dot"], 22, 1.05)
        + f'    <radialGradient id="glowA-{mode}" cx="80%" cy="48%" r="48%">\n'
        + f'      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{t["glow_opacity"]}"/>\n'
        + f'      <stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>\n'
        + f'    </radialGradient>\n'
        + f'    <radialGradient id="glowB-{mode}" cx="22%" cy="15%" r="50%">\n'
        + f'      <stop offset="0%" stop-color="{t["accent_2"]}" stop-opacity="{t["glow2_opacity"]}"/>\n'
        + f'      <stop offset="100%" stop-color="{t["accent_2"]}" stop-opacity="0"/>\n'
        + f'    </radialGradient>\n'
        + f'    <linearGradient id="accentBar-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">\n'
        + f'      <stop offset="0%" stop-color="{t["accent"]}"/>\n'
        + f'      <stop offset="100%" stop-color="{t["accent_2"]}"/>\n'
        + f'    </linearGradient>\n'
        + f'    <clipPath id="heroClip-{mode}-{"m" if mobile else "d"}">\n'
        + f'      <rect x="0.5" y="0.5" width="{439 if mobile else 999}" height="{467 if mobile else 335}" rx="{16 if mobile else 18}"/>\n'
        + f'    </clipPath>\n'
    )

    if not mobile:
        w, h = 1000, 336
        # Right topology panel geometry
        px, py, pw, ph = 602, 58, 360, 240
        nodes = [
            (782, 108, "API", "Gateway"),
            (676, 168, "AGENT", "Spring AI"),
            (888, 168, "PGVEC", "Runbooks"),
            (718, 232, "REDIS", "Queue"),
            (846, 232, "LSM", "C++17 KV"),
        ]
        edges = [
            (0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 4), (0, 3), (0, 4)
        ]
        topo_svg = []
        topo_svg.append(f'  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        topo_svg.append(corner_ticks(px, py, pw, ph, t["accent_2"], 10, 1.3))
        topo_svg.append(f'  <text x="{px+16}" y="{py+22}" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t["text_3"]}">TOPOLOGY // ACTIVE</text>')
        topo_svg.append(f'  <circle cx="{px+pw-20}" cy="{py+18}" r="3.5" fill="{t["live_dot"]}" class="blink"/>')
        topo_svg.append(f'  <line x1="{px+16}" y1="{py+32}" x2="{px+pw-16}" y2="{py+32}" stroke="{t["border"]}" stroke-width="1"/>')

        # Edges + animated signal pulses
        for idx, (a, b) in enumerate(edges):
            x1, y1 = nodes[a][0], nodes[a][1]
            x2, y2 = nodes[b][0], nodes[b][1]
            topo_svg.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["border_hi"]}" stroke-width="1.2" opacity="0.55"/>')
            cls = "flow" if idx % 2 == 0 else "flow-rev"
            col = t["accent_2"] if idx in (1, 2, 5) else t["accent"]
            topo_svg.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.7" opacity="0.85" class="{cls}"/>')

        # Nodes
        for i, (nx, ny, title, sub) in enumerate(nodes):
            ring_cls = "ring" if i % 2 == 0 else "ring-d"
            col = t["accent_2"] if i in (1, 2) else t["accent"]
            topo_svg.append(f'  <rect x="{nx-38}" y="{ny-20}" width="76" height="40" rx="8" fill="{t["bg"]}" stroke="{col}" stroke-width="1.15" opacity="0.22" class="{ring_cls}"/>')
            topo_svg.append(f'  <rect x="{nx-34}" y="{ny-16}" width="68" height="32" rx="7" fill="{t["card_alt"]}" stroke="{col}" stroke-width="1.25"/>')
            topo_svg.append(f'  <text x="{nx}" y="{ny-1}" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="0.6" fill="{t["text"]}">{e(title)}</text>')
            topo_svg.append(f'  <text x="{nx}" y="{ny+10}" text-anchor="middle" font-family="{SANS}" font-size="8" fill="{t["text_3"]}">{e(sub)}</text>')

        # Oscilloscope / heartbeat trace at bottom of topology panel
        wave_y = py + ph - 22
        topo_svg.append(f'  <line x1="{px+16}" y1="{wave_y-16}" x2="{px+pw-16}" y2="{wave_y-16}" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="2 3"/>')
        wave = (
            f"M{px+18},{wave_y} L{px+70},{wave_y} L{px+82},{wave_y-7} L{px+92},{wave_y+6} "
            f"L{px+104},{wave_y-12} L{px+114},{wave_y+9} L{px+124},{wave_y} L{px+192},{wave_y} "
            f"L{px+202},{wave_y-5} L{px+210},{wave_y+4} L{px+220},{wave_y-10} L{px+230},{wave_y+7} "
            f"L{px+240},{wave_y} L{px+342},{wave_y}"
        )
        topo_svg.append(f'  <path d="{wave}" stroke="{t["accent"]}" stroke-width="1.5" opacity="0.4"/>')
        topo_svg.append(f'  <path d="{wave}" stroke="{t["accent_2"]}" stroke-width="1.7" class="flow"/>')

        chips = ["JAVA 21 · SPRING BOOT", "TYPESCRIPT · NEXT.JS", "C++17 · PYTHON"]
        chip_svg = []
        cx = 40
        for label in chips:
            cw = len(label) * 6.9 + 24
            chip_svg.append(f'  <rect x="{cx}" y="256" width="{cw:.0f}" height="28" rx="6" fill="{t["chip"]}" stroke="{t["border_hi"]}" stroke-width="1"/>')
            chip_svg.append(f'  <text x="{cx + cw/2:.1f}" y="274" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="0.5" fill="{t["text_2"]}">{e(label)}</text>')
            cx += cw + 10

        body = f"""  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="url(#hg-{mode}-d)"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="url(#glowA-{mode})"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="url(#glowB-{mode})"/>
  <rect x="0" y="0" width="{w}" height="4" fill="url(#accentBar-{mode})" clip-path="url(#heroClip-{mode}-d)"/>

  <!-- Status rail -->
  <circle cx="46" cy="36" r="4" fill="{t["live_dot"]}" class="blink"/>
  <text x="58" y="39.5" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.4" fill="{t["accent_2"]}">SYS.ONLINE</text>
  <text x="148" y="39.5" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="{t["text_3"]}">//  MAGARDEYASH</text>
  <rect x="282" y="25" width="114" height="22" rx="11" fill="{t["live_bg"]}" stroke="{t["live_border"]}" stroke-width="1"/>
  <text x="339" y="39.5" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="{t["live_dot"]}">OPEN TO WORK</text>
  <text x="962" y="39.5" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1.2" fill="{t["text_3"]}">{e(est_label)}</text>
  <line x1="40" y1="56" x2="578" y2="56" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Left hero identity -->
  <text x="40" y="128" font-family="{SANS}" font-size="54" font-weight="800" letter-spacing="-1.6" fill="{t["text"]}">{e(name)}</text>
  <text x="40" y="162" font-family="{SANS}" font-size="18.5" font-weight="600" fill="{t["accent_text"]}">Backend Systems &amp; AI Engineer</text>
  <text x="40" y="198" font-family="{SANS}" font-size="14.5" fill="{t["text_2"]}">Loves to try different and unique stuff — from LevelDB-style</text>
  <text x="40" y="219" font-family="{SANS}" font-size="14.5" fill="{t["text_2"]}">C++ storage engines to autonomous on-call AI agents.</text>

  <!-- Tech chips -->
{chr(10).join(chip_svg)}

  <!-- Subtle bottom metadata -->
  <text x="40" y="309" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t["text_3"]}">GITHUB.COM/MAGARDEYASH  ·  SYSTEMS · DISTRIBUTED INFRA · AGENTIC AI</text>

  <!-- Right animated architecture topology -->
{chr(10).join(topo_svg)}"""
    else:
        w, h = 440, 468
        # Compact centered topology strip below text
        px, py, pw, ph = 24, 276, 392, 166
        nodes = [
            (220, 326, "API", "Gateway"),
            (88, 366, "AGENT", "Spring AI"),
            (352, 366, "PGVEC", "Runbooks"),
            (150, 408, "REDIS", "Queue"),
            (290, 408, "LSM", "C++17 KV"),
        ]
        edges = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 4)]
        topo_svg = []
        topo_svg.append(f'  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        topo_svg.append(corner_ticks(px, py, pw, ph, t["accent_2"], 9, 1.2))
        topo_svg.append(f'  <text x="{px+14}" y="{py+20}" font-family="{MONO}" font-size="8.5" font-weight="600" letter-spacing="1.1" fill="{t["text_3"]}">TOPOLOGY // ACTIVE</text>')
        topo_svg.append(f'  <circle cx="{px+pw-16}" cy="{py+16}" r="3" fill="{t["live_dot"]}" class="blink"/>')
        for idx, (a, b) in enumerate(edges):
            x1, y1 = nodes[a][0], nodes[a][1]
            x2, y2 = nodes[b][0], nodes[b][1]
            topo_svg.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["border_hi"]}" stroke-width="1.1" opacity="0.5"/>')
            cls = "flow" if idx % 2 == 0 else "flow-rev"
            col = t["accent_2"] if idx in (1, 2, 5) else t["accent"]
            topo_svg.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.5" opacity="0.85" class="{cls}"/>')
        for i, (nx, ny, title, sub) in enumerate(nodes):
            col = t["accent_2"] if i in (1, 2) else t["accent"]
            topo_svg.append(f'  <rect x="{nx-32}" y="{ny-15}" width="64" height="30" rx="6" fill="{t["card_alt"]}" stroke="{col}" stroke-width="1.2"/>')
            topo_svg.append(f'  <text x="{nx}" y="{ny-1}" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" fill="{t["text"]}">{e(title)}</text>')
            topo_svg.append(f'  <text x="{nx}" y="{ny+9}" text-anchor="middle" font-family="{SANS}" font-size="7.5" fill="{t["text_3"]}">{e(sub)}</text>')

        body = f"""  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="15" fill="url(#hg-{mode}-m)"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="15" fill="url(#glowA-{mode})"/>
  <rect x="0" y="0" width="{w}" height="4" fill="url(#accentBar-{mode})" clip-path="url(#heroClip-{mode}-m)"/>

  <circle cx="30" cy="34" r="3.5" fill="{t["live_dot"]}" class="blink"/>
  <text x="41" y="37" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t["accent_2"]}">SYS.ONLINE</text>
  <rect x="304" y="23" width="112" height="22" rx="11" fill="{t["live_bg"]}" stroke="{t["live_border"]}" stroke-width="1"/>
  <text x="360" y="37" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="700" letter-spacing="0.9" fill="{t["live_dot"]}">OPEN TO WORK</text>
  <line x1="24" y1="54" x2="416" y2="54" stroke="{t["border"]}" stroke-width="1"/>

  <text x="24" y="106" font-family="{SANS}" font-size="40" font-weight="800" letter-spacing="-1.2" fill="{t["text"]}">{e(name)}</text>
  <text x="24" y="135" font-family="{SANS}" font-size="16" font-weight="600" fill="{t["accent_text"]}">Backend Systems &amp; AI Engineer</text>
  <text x="24" y="166" font-family="{SANS}" font-size="13.5" fill="{t["text_2"]}">Loves to try different and unique stuff —</text>
  <text x="24" y="186" font-family="{SANS}" font-size="13.5" fill="{t["text_2"]}">from C++ LSM engines to autonomous AI agents.</text>

  <rect x="24" y="210" width="128" height="25" rx="6" fill="{t["chip"]}" stroke="{t["border_hi"]}" stroke-width="1"/>
  <text x="88" y="226" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="600" fill="{t["text_2"]}">JAVA 21 · SPRING</text>
  <rect x="160" y="210" width="128" height="25" rx="6" fill="{t["chip"]}" stroke="{t["border_hi"]}" stroke-width="1"/>
  <text x="224" y="226" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="600" fill="{t["text_2"]}">TS · NEXT.JS</text>
  <rect x="296" y="210" width="120" height="25" rx="6" fill="{t["chip"]}" stroke="{t["border_hi"]}" stroke-width="1"/>
  <text x="356" y="226" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="600" fill="{t["text_2"]}">C++17 · PYTHON</text>

  <text x="24" y="258" font-family="{MONO}" font-size="8.5" letter-spacing="0.8" fill="{t["text_3"]}">MAGARDEYASH  ·  {e(est_label)}</text>
{chr(10).join(topo_svg)}"""

    return svg_wrap(
        w, h, body, defs, style,
        f"{name} — Backend Systems & AI Engineer. Java 21, Spring Boot, TypeScript, Next.js, C++17, Python."
    )


# ---------------------------------------------------------------------------
# 2. METRICS (4 real KPI cards)
# ---------------------------------------------------------------------------
def build_metrics(t, mode, data, mobile=False):
    u = data["user"]
    c = data["contributions"]
    best = c["best_day"]
    streak_sub = fmt_range_short(c["longest_streak_start"], c["longest_streak_end"])
    tiles = [
        (str(u["owned_repos"]), "OWNED REPOS", f"+ {u['fork_repos']} OSS forks · {u['public_repos']} public", t["accent"]),
        (str(u["live_deployments"]), "LIVE DEPLOYS", "Verified Vercel deployments", t["accent_2"]),
        (str(c["total_last_year"]), "CONTRIBUTIONS", f"Last 12 mo · {c['active_days']} active days", t["accent"]),
        (f"{c['longest_streak']}d", "LONGEST STREAK", f"{streak_sub} · peak {best['count']}/d", t["accent_2"]),
    ]

    parts = []
    if not mobile:
        w, h = 1000, 128
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        gap = 16
        cw = (w - 48 - gap * 3) / 4
        for i, (val, label, sub, col) in enumerate(tiles):
            x = 24 + i * (cw + gap)
            y = 18
            ch = 92
            parts.append(f'  <rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
            parts.append(f'  <rect x="{x+18:.1f}" y="{y}" width="44" height="3" rx="1.5" fill="{col}"/>')
            parts.append(f'  <text x="{x+18:.1f}" y="{y+26}" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.1" fill="{t["text_3"]}">{e(label)}</text>')
            parts.append(f'  <text x="{x+18:.1f}" y="{y+62}" font-family="{SANS}" font-size="34" font-weight="800" letter-spacing="-1" fill="{t["text"]}">{e(val)}</text>')
            parts.append(f'  <text x="{x+18:.1f}" y="{y+81}" font-family="{SANS}" font-size="10.5" fill="{t["text_2"]}">{e(sub)}</text>')
    else:
        w, h = 440, 224
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        gap = 12
        cw = (w - 36 - gap) / 2
        ch = 88
        for i, (val, label, sub, col) in enumerate(tiles):
            r, col_i = divmod(i, 2)
            x = 18 + col_i * (cw + gap)
            y = 18 + r * (ch + gap)
            parts.append(f'  <rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
            parts.append(f'  <rect x="{x+14:.1f}" y="{y}" width="36" height="3" rx="1.5" fill="{col}"/>')
            parts.append(f'  <text x="{x+14:.1f}" y="{y+24}" font-family="{MONO}" font-size="8.5" font-weight="600" letter-spacing="0.9" fill="{t["text_3"]}">{e(label)}</text>')
            parts.append(f'  <text x="{x+14:.1f}" y="{y+58}" font-family="{SANS}" font-size="30" font-weight="800" letter-spacing="-0.8" fill="{t["text"]}">{e(val)}</text>')
            parts.append(f'  <text x="{x+14:.1f}" y="{y+76}" font-family="{SANS}" font-size="9.2" fill="{t["text_2"]}">{e(sub)}</text>')

    return svg_wrap(
        w, h, "\n".join(parts), "", "",
        f"GitHub Metrics: {u['owned_repos']} owned repos, {u['live_deployments']} live deploys, {c['total_last_year']} contributions in the last year, {c['longest_streak']} day longest streak."
    )


# ---------------------------------------------------------------------------
# 3. TELEMETRY (real contribution heatmap + streaks + monthly velocity)
# ---------------------------------------------------------------------------
def build_telemetry(t, mode, data, mobile=False):
    c = data["contributions"]
    days = c["days"]
    monthly = c["monthly_2026"]
    best = c["best_day"]
    heat = t["heat"]
    range_lbl = f"{fmt_date_full(c['range_start']).upper()} – {fmt_date_full(c['range_end']).upper()}"

    # Group days into Sunday-aligned weeks
    weeks = []
    cur_week = []
    if days:
        first_dt = dt.date.fromisoformat(days[0]["date"])
        pad = (first_dt.weekday() + 1) % 7  # Sunday=0 .. Saturday=6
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

    parts = []
    if not mobile:
        w, h = 1000, 316
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        # Header
        parts.append(f'  <text x="28" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent_2"]}">CONTRIBUTION TELEMETRY</text>')
        parts.append(f'  <text x="226" y="34" font-family="{MONO}" font-size="9.5" letter-spacing="1" fill="{t["text_3"]}">//  {e(range_lbl)}</text>')
        # Legend
        lx = 836
        parts.append(f'  <text x="{lx}" y="33" font-family="{MONO}" font-size="9" fill="{t["text_3"]}">Less</text>')
        for li, col in enumerate(heat):
            parts.append(f'  <rect x="{lx + 30 + li*13}" y="24" width="10" height="10" rx="2" fill="{col}"/>')
        parts.append(f'  <text x="{lx + 100}" y="33" font-family="{MONO}" font-size="9" fill="{t["text_3"]}">More</text>')
        parts.append(f'  <line x1="28" y1="48" x2="972" y2="48" stroke="{t["border"]}" stroke-width="1"/>')

        # Left heatmap card
        hx, hy, hw, hh = 28, 64, 678, 224
        parts.append(f'  <rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')

        cell = 9.5
        step = 11.7
        gx = hx + 36
        gy = hy + 34
        # Show up to 53 weeks
        shown = weeks[-53:]
        last_month = None
        for wi, wk in enumerate(shown):
            first_real = next((d for d in wk if d is not None), None)
            if first_real:
                m_idx = int(first_real["date"][5:7]) - 1
                if m_idx != last_month and wi < len(shown) - 1:
                    parts.append(f'  <text x="{gx + wi*step:.1f}" y="{gy - 10}" font-family="{MONO}" font-size="8.5" fill="{t["text_3"]}">{MONTH_NAMES[m_idx]}</text>')
                    last_month = m_idx
            for di, cell_d in enumerate(wk):
                if cell_d is None:
                    continue
                lvl = max(0, min(4, cell_d["level"]))
                cx = gx + wi * step
                cy = gy + di * step
                parts.append(f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2" fill="{heat[lvl]}"/>')

        for di, lbl in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            parts.append(f'  <text x="{hx + 12}" y="{gy + di*step + 8:.1f}" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">{lbl}</text>')

        # Monthly velocity micro bar chart inside bottom of left card
        by_base = hy + hh - 24
        parts.append(f'  <line x1="{hx+16}" y1="{hy+124}" x2="{hx+hw-16}" y2="{hy+124}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{hx+18}" y="{hy+141}" font-family="{MONO}" font-size="8.5" font-weight="600" letter-spacing="1" fill="{t["text_3"]}">2026 MONTHLY VELOCITY</text>')
        parts.append(f'  <text x="{hx+hw-18}" y="{hy+141}" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="{t["text_3"]}">2025: {c["total_2025"]}  →  2026: {c["total_2026"]}</text>')

        max_m = max((m["count"] for m in monthly), default=1) or 1
        bar_area_x = hx + 24
        bar_area_w = hw - 48
        slot = bar_area_w / 12.0
        bw = slot - 12
        max_bh = 32
        for mi, m in enumerate(monthly):
            cnt = m["count"]
            bh = max(3, (cnt / max_m) * max_bh) if cnt > 0 else 2
            bx = bar_area_x + mi * slot + 6
            by = by_base - bh
            is_peak = cnt == max_m and cnt > 0
            bcol = t["accent_2"] if is_peak else (t["accent"] if cnt > 0 else t["heat"][0])
            parts.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{bcol}"/>')
            m_lbl = MONTH_NAMES[int(m["month"][5:7]) - 1]
            parts.append(f'  <text x="{bx + bw/2:.1f}" y="{by_base + 14}" text-anchor="middle" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">{m_lbl}</text>')
            if is_peak or cnt >= 45:
                parts.append(f'  <text x="{bx + bw/2:.1f}" y="{by - 5:.1f}" text-anchor="middle" font-family="{MONO}" font-size="7.5" font-weight="600" fill="{t["accent_2"] if is_peak else t["text_2"]}">{cnt}</text>')

        # Right instrumentation rail (Streak & Totals)
        rx, ry, rw, rh = 722, 64, 250, 224
        parts.append(f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(corner_ticks(rx, ry, rw, rh, t["accent"], 9, 1.2))
        parts.append(f'  <text x="{rx+18}" y="{ry+24}" font-family="{MONO}" font-size="9" font-weight="600" letter-spacing="1.1" fill="{t["text_3"]}">STREAK MONITOR</text>')
        parts.append(f'  <line x1="{rx+18}" y1="{ry+34}" x2="{rx+rw-18}" y2="{ry+34}" stroke="{t["border"]}" stroke-width="1"/>')

        cur_val = f"{c['current_streak']}d"
        cur_sub = fmt_range_short(c["current_streak_start"], c["current_streak_end"]) if c["current_streak"] > 0 else "Starts on next commit"
        rows = [
            ("CURRENT STREAK", cur_val, cur_sub, t["accent_2"] if c["current_streak"] > 0 else t["text"]),
            ("LONGEST STREAK", f"{c['longest_streak']}d", fmt_range_short(c["longest_streak_start"], c["longest_streak_end"]), t["accent_text"]),
            ("BEST DAY", str(best["count"]), fmt_date_full(best["date"]), t["text"]),
            ("ACTIVE DAYS", f"{c['active_days']}", f"of {len(days)} tracked days", t["text"]),
        ]
        for idx, (lbl, val, sub, col) in enumerate(rows):
            row_y = ry + 56 + idx * 42
            parts.append(f'  <text x="{rx+18}" y="{row_y}" font-family="{MONO}" font-size="8.5" letter-spacing="0.8" fill="{t["text_3"]}">{e(lbl)}</text>')
            parts.append(f'  <text x="{rx+18}" y="{row_y+14}" font-family="{SANS}" font-size="9.5" fill="{t["text_2"]}">{e(sub)}</text>')
            parts.append(f'  <text x="{rx+rw-18}" y="{row_y+10}" text-anchor="end" font-family="{SANS}" font-size="22" font-weight="800" fill="{col}">{e(val)}</text>')
            if idx < len(rows) - 1:
                parts.append(f'  <line x1="{rx+18}" y1="{row_y+24}" x2="{rx+rw-18}" y2="{row_y+24}" stroke="{t["border"]}" stroke-width="0.8" opacity="0.7"/>')
    else:
        w, h = 440, 358
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="18" y="30" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t["accent_2"]}">CONTRIBUTION TELEMETRY</text>')
        parts.append(f'  <line x1="18" y1="42" x2="422" y2="42" stroke="{t["border"]}" stroke-width="1"/>')

        # 2x2 streak summary strip
        s_items = [
            ("CURRENT", f"{c['current_streak']}d"),
            ("LONGEST", f"{c['longest_streak']}d"),
            ("BEST DAY", str(best["count"])),
            ("2026 TOTAL", str(c["total_2026"])),
        ]
        sw = (404 - 24) / 4
        for i, (lbl, val) in enumerate(s_items):
            sx = 18 + i * (sw + 8)
            parts.append(f'  <rect x="{sx:.1f}" y="54" width="{sw:.1f}" height="56" rx="9" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
            parts.append(f'  <text x="{sx + sw/2:.1f}" y="72" text-anchor="middle" font-family="{MONO}" font-size="7.5" letter-spacing="0.6" fill="{t["text_3"]}">{lbl}</text>')
            parts.append(f'  <text x="{sx + sw/2:.1f}" y="97" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="800" fill="{t["text"]}">{val}</text>')

        # Compact heatmap showing last 26 weeks (~6 months) cleanly readable on mobile
        hx, hy, hw, hh = 18, 122, 404, 122
        parts.append(f'  <rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="10" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{hx+14}" y="{hy+20}" font-family="{MONO}" font-size="8" letter-spacing="0.8" fill="{t["text_3"]}">LAST 26 WEEKS</text>')
        shown = weeks[-26:]
        cell = 11.2
        step = 14.3
        gx = hx + 16
        gy = hy + 30
        for wi, wk in enumerate(shown):
            for di, cell_d in enumerate(wk):
                if cell_d is None:
                    continue
                lvl = max(0, min(4, cell_d["level"]))
                parts.append(f'  <rect x="{gx + wi*step:.1f}" y="{gy + di*12:.1f}" width="{cell}" height="9.4" rx="2" fill="{heat[lvl]}"/>')

        # Monthly bar chart
        mx, my, mw, mh = 18, 256, 404, 86
        parts.append(f'  <rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="10" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{mx+14}" y="{my+19}" font-family="{MONO}" font-size="8" letter-spacing="0.8" fill="{t["text_3"]}">2026 MONTHLY  ·  2025: {c["total_2025"]} → 2026: {c["total_2026"]}</text>')
        max_m = max((m["count"] for m in monthly), default=1) or 1
        slot = (mw - 28) / 12.0
        base_y = my + 66
        for mi, m in enumerate(monthly):
            cnt = m["count"]
            bh = max(3, (cnt / max_m) * 34) if cnt > 0 else 2
            bx = mx + 14 + mi * slot + 3
            col = t["accent_2"] if cnt == max_m and cnt > 0 else (t["accent"] if cnt > 0 else t["heat"][0])
            parts.append(f'  <rect x="{bx:.1f}" y="{base_y - bh:.1f}" width="{slot-6:.1f}" height="{bh:.1f}" rx="2" fill="{col}"/>')
            m_lbl = MONTH_NAMES[int(m["month"][5:7]) - 1][0]
            parts.append(f'  <text x="{bx + (slot-6)/2:.1f}" y="{base_y + 12}" text-anchor="middle" font-family="{MONO}" font-size="7.5" fill="{t["text_3"]}">{m_lbl}</text>')

    return svg_wrap(
        w, h, "\n".join(parts), "", "",
        f"Contribution Telemetry: {c['total_last_year']} contributions in the last year, current streak {c['current_streak']} days, longest streak {c['longest_streak']} days, peak day {best['count']} on {best['date']}."
    )


# ---------------------------------------------------------------------------
# 4. FEATURED ARCHITECTURE (6 real standout repos)
# ---------------------------------------------------------------------------
PROJECTS = [
    {
        "idx": "01",
        "name": "Incident-Triage-Agent",
        "badge": "AI · LIVE",
        "live": True,
        "line1": "Autonomous on-call AI copilot gathering read-only logs, metrics",
        "line2": "& runbooks via pgvector with verified [EVID-] citation checks.",
        "tags": ["Java 21", "Spring AI", "pgvector", "Gemini 2.5"],
    },
    {
        "idx": "02",
        "name": "FinSight-AI",
        "badge": "AI · LIVE",
        "live": True,
        "line1": "Stateful agentic invoice processing with Redis distributed locks,",
        "line2": "Celery workers & human-in-the-loop LangGraph checkpoints.",
        "tags": ["Python", "FastAPI", "LangGraph", "Redis"],
    },
    {
        "idx": "03",
        "name": "PulseTrace",
        "badge": "AI · LIVE",
        "live": True,
        "line1": "High-concurrency incident observability platform with live SSE",
        "line2": "streams, GitHub webhook sync & Gemini root-cause diagnostics.",
        "tags": ["Next.js 16", "TypeScript", "Prisma", "Redis"],
    },
    {
        "idx": "04",
        "name": "lsm_engine",
        "badge": "SYSTEMS",
        "live": False,
        "line1": "Persistent, thread-safe LevelDB-style LSM Tree KV store in C++17",
        "line2": "with SkipList MemTable, Write-Ahead Log & SSTable compaction.",
        "tags": ["C++17", "CMake", "WAL", "SSTable"],
    },
    {
        "idx": "05",
        "name": "WorkQueue",
        "badge": "PINNED",
        "live": False,
        "line1": "Distributed background task processing system with decoupled",
        "line2": "Spring Boot producer & worker microservices backed by Redis.",
        "tags": ["Java", "Spring Boot", "Redis", "Docker"],
    },
    {
        "idx": "06",
        "name": "offlineupi",
        "badge": "SYSTEMS",
        "live": False,
        "line1": "Mesh-based offline UPI payment simulator with store-and-forward",
        "line2": "gossip propagation, RSA encryption & bridge-node settlement.",
        "tags": ["Java 21", "Spring Boot", "TypeScript", "RSA"],
    },
]


def build_projects(t, mode, data, mobile=False):
    parts = []
    if not mobile:
        w, h = 1000, 488
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="28" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent_2"]}">FEATURED ARCHITECTURE</text>')
        parts.append(f'  <text x="972" y="34" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="1" fill="{t["text_3"]}">06 / {data["user"]["owned_repos"]} OWNED REPOS  ·  LINKS BELOW</text>')
        parts.append(f'  <line x1="28" y1="48" x2="972" y2="48" stroke="{t["border"]}" stroke-width="1"/>')

        gap_x, gap_y = 18, 16
        cw = (w - 56 - gap_x) / 2
        ch = 126
        for i, p in enumerate(PROJECTS):
            r, c_i = divmod(i, 2)
            x = 28 + c_i * (cw + gap_x)
            y = 66 + r * (ch + gap_y)
            parts.append(f'  <rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
            top_col = t["accent_2"] if p["live"] else t["accent"]
            parts.append(f'  <rect x="{x:.1f}" y="{y+16}" width="3.5" height="28" rx="1.75" fill="{top_col}"/>')

            parts.append(f'  <text x="{x+18:.1f}" y="{y+25}" font-family="{MONO}" font-size="9" font-weight="600" letter-spacing="1" fill="{t["text_3"]}">{p["idx"]}</text>')
            parts.append(f'  <text x="{x+18:.1f}" y="{y+46}" font-family="{SANS}" font-size="17" font-weight="700" fill="{t["text"]}">{e(p["name"])}</text>')

            bw = len(p["badge"]) * 6.5 + 20
            bx = x + cw - bw - 16
            b_bg = t["live_bg"] if p["live"] else t["accent_soft"]
            b_bd = t["live_border"] if p["live"] else t["border_hi"]
            b_tx = t["live_dot"] if p["live"] else t["accent_text"]
            parts.append(f'  <rect x="{bx:.1f}" y="{y+16}" width="{bw:.0f}" height="21" rx="10.5" fill="{b_bg}" stroke="{b_bd}" stroke-width="1"/>')
            parts.append(f'  <text x="{bx+bw/2:.1f}" y="{y+30}" text-anchor="middle" font-family="{MONO}" font-size="8.2" font-weight="700" letter-spacing="0.6" fill="{b_tx}">{e(p["badge"])}</text>')

            parts.append(f'  <text x="{x+18:.1f}" y="{y+68}" font-family="{SANS}" font-size="12" fill="{t["text_2"]}">{e(p["line1"])}</text>')
            parts.append(f'  <text x="{x+18:.1f}" y="{y+84}" font-family="{SANS}" font-size="12" fill="{t["text_2"]}">{e(p["line2"])}</text>')

            tx = x + 18
            for tg in p["tags"]:
                tw = len(tg) * 6.1 + 16
                parts.append(f'  <rect x="{tx:.1f}" y="{y+95}" width="{tw:.0f}" height="20" rx="5" fill="{t["chip"]}" stroke="{t["border"]}" stroke-width="0.9"/>')
                parts.append(f'  <text x="{tx+tw/2:.1f}" y="{y+108.5}" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="600" fill="{t["text_2"]}">{e(tg)}</text>')
                tx += tw + 7
    else:
        w, h = 440, 818
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="18" y="30" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t["accent_2"]}">FEATURED ARCHITECTURE</text>')
        parts.append(f'  <line x1="18" y1="42" x2="422" y2="42" stroke="{t["border"]}" stroke-width="1"/>')

        ch = 116
        gap = 12
        for i, p in enumerate(PROJECTS):
            x = 18
            y = 54 + i * (ch + gap)
            cw = 404
            parts.append(f'  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
            top_col = t["accent_2"] if p["live"] else t["accent"]
            parts.append(f'  <rect x="{x}" y="{y+14}" width="3.5" height="24" rx="1.75" fill="{top_col}"/>')
            parts.append(f'  <text x="{x+14}" y="{y+24}" font-family="{MONO}" font-size="8.5" fill="{t["text_3"]}">{p["idx"]}</text>')
            parts.append(f'  <text x="{x+14}" y="{y+42}" font-family="{SANS}" font-size="15.5" font-weight="700" fill="{t["text"]}">{e(p["name"])}</text>')

            bw = len(p["badge"]) * 6.0 + 18
            bx = x + cw - bw - 12
            b_bg = t["live_bg"] if p["live"] else t["accent_soft"]
            b_bd = t["live_border"] if p["live"] else t["border_hi"]
            b_tx = t["live_dot"] if p["live"] else t["accent_text"]
            parts.append(f'  <rect x="{bx:.1f}" y="{y+14}" width="{bw:.0f}" height="19" rx="9.5" fill="{b_bg}" stroke="{b_bd}" stroke-width="1"/>')
            parts.append(f'  <text x="{bx+bw/2:.1f}" y="{y+27}" text-anchor="middle" font-family="{MONO}" font-size="7.8" font-weight="700" fill="{b_tx}">{e(p["badge"])}</text>')

            parts.append(f'  <text x="{x+14}" y="{y+61}" font-family="{SANS}" font-size="10.8" fill="{t["text_2"]}">{e(p["line1"])}</text>')
            parts.append(f'  <text x="{x+14}" y="{y+76}" font-family="{SANS}" font-size="10.8" fill="{t["text_2"]}">{e(p["line2"])}</text>')

            tx = x + 14
            for tg in p["tags"]:
                tw = len(tg) * 5.6 + 14
                parts.append(f'  <rect x="{tx:.1f}" y="{y+87}" width="{tw:.0f}" height="18" rx="4.5" fill="{t["chip"]}" stroke="{t["border"]}" stroke-width="0.9"/>')
                parts.append(f'  <text x="{tx+tw/2:.1f}" y="{y+99}" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="600" fill="{t["text_2"]}">{e(tg)}</text>')
                tx += tw + 6

    return svg_wrap(
        w, h, "\n".join(parts), "", "",
        "Featured projects: Incident-Triage-Agent, FinSight-AI, PulseTrace, lsm_engine, WorkQueue, offlineupi."
    )


# ---------------------------------------------------------------------------
# 5. STACK, LANGUAGE BAR, COMPETITIVE PROGRAMMING & OSS FORKS
# ---------------------------------------------------------------------------
STACK_ROWS = [
    ("LANGUAGES", ["Java 21", "TypeScript", "Python", "C++17", "JavaScript"]),
    ("BACKEND", ["Spring Boot 3", "FastAPI", "Next.js 16", "React 19", "Docker"]),
    ("AI & AGENTS", ["Spring AI", "LangGraph", "Gemini", "Groq", "pgvector"]),
    ("DATA & QUEUE", ["PostgreSQL", "Redis", "MongoDB", "MySQL", "Prisma", "Celery"]),
]


def prepare_langs(raw_langs):
    main_names = ["TypeScript", "Java", "C++", "Python", "JavaScript"]
    by_name = {l["name"]: l["bytes"] for l in raw_langs}
    tot = sum(by_name.values()) or 1
    out = []
    other_b = 0
    for k, v in by_name.items():
        if k not in main_names:
            other_b += v
    for mn in main_names:
        if mn in by_name:
            out.append({"name": mn, "pct": round(by_name[mn] * 100.0 / tot, 1)})
    if other_b > 0:
        out.append({"name": "Other", "pct": round(other_b * 100.0 / tot, 1)})
    return out


def build_stack(t, mode, data, mobile=False):
    langs = prepare_langs(data["languages"])
    forks = data["user"].get("forks", ["strimzi-kafka-operator", "kestra", "plugin-debezium"])
    lc = t["lang_colors"]

    parts = []
    if not mobile:
        w, h = 1000, 326
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="28" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent_2"]}">STACK &amp; SIGNAL</text>')
        parts.append(f'  <text x="972" y="34" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="1" fill="{t["text_3"]}">VERIFIED ACROSS {data["user"]["owned_repos"]} OWNED REPOS</text>')
        parts.append(f'  <line x1="28" y1="48" x2="972" y2="48" stroke="{t["border"]}" stroke-width="1"/>')

        # Language stacked bar card
        bx, by, bw = 28, 62, 944
        parts.append(f'  <rect x="{bx}" y="{by}" width="{bw}" height="64" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{bx+18}" y="{by+20}" font-family="{MONO}" font-size="8.5" font-weight="600" letter-spacing="1" fill="{t["text_3"]}">LANGUAGE DISTRIBUTION (BY CODE BYTES)</text>')
        bar_x, bar_y, bar_w, bar_h = bx + 18, by + 29, bw - 36, 10
        cur_x = bar_x
        total_pct = sum(l["pct"] for l in langs) or 100
        for i, l in enumerate(langs):
            seg_w = (l["pct"] / total_pct) * bar_w
            if i == len(langs) - 1:
                seg_w = (bar_x + bar_w) - cur_x
            rx_val = 4 if (i == 0 or i == len(langs) - 1) else 0
            parts.append(f'  <rect x="{cur_x:.1f}" y="{bar_y}" width="{max(2, seg_w - 1.5):.1f}" height="{bar_h}" rx="{rx_val}" fill="{lc.get(l["name"], lc["Other"])}"/>')
            cur_x += seg_w
        # Legend row
        lx = bar_x
        for l in langs:
            col = lc.get(l["name"], lc["Other"])
            parts.append(f'  <circle cx="{lx+4}" cy="{by+52}" r="3.5" fill="{col}"/>')
            txt = f"{l['name']}  {l['pct']:.1f}%"
            parts.append(f'  <text x="{lx+12}" y="{by+55.5}" font-family="{MONO}" font-size="9" fill="{t["text_2"]}">{e(txt)}</text>')
            lx += len(txt) * 5.9 + 30

        # Bottom Left: Tech Matrix
        tx_box, ty_box, tw_box, th_box = 28, 142, 600, 162
        parts.append(f'  <rect x="{tx_box}" y="{ty_box}" width="{tw_box}" height="{th_box}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        for ri, (cat, items) in enumerate(STACK_ROWS):
            ry = ty_box + 28 + ri * 35
            parts.append(f'  <text x="{tx_box+18}" y="{ry+4}" font-family="{MONO}" font-size="9" font-weight="600" letter-spacing="0.9" fill="{t["text_3"]}">{e(cat)}</text>')
            cx = tx_box + 124
            for it in items:
                cw = len(it) * 6.3 + 18
                parts.append(f'  <rect x="{cx:.1f}" y="{ry-11}" width="{cw:.0f}" height="22" rx="5.5" fill="{t["chip"]}" stroke="{t["border_hi"]}" stroke-width="0.9"/>')
                parts.append(f'  <text x="{cx+cw/2:.1f}" y="{ry+3.5}" text-anchor="middle" font-family="{SANS}" font-size="10.5" font-weight="600" fill="{t["text"]}">{e(it)}</text>')
                cx += cw + 8

        # Bottom Right top: Competitive Programming
        rx, ry_cp, rw = 644, 142, 328
        parts.append(f'  <rect x="{rx}" y="{ry_cp}" width="{rw}" height="86" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{rx+18}" y="{ry_cp+22}" font-family="{MONO}" font-size="8.8" font-weight="600" letter-spacing="1" fill="{t["text_3"]}">PROBLEM SOLVING</text>')
        parts.append(f'  <text x="{rx+rw-18}" y="{ry_cp+22}" text-anchor="end" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">PROFILE README</text>')
        # LeetCode & CodeChef split
        parts.append(f'  <rect x="{rx+16}" y="{ry_cp+32}" width="142" height="42" rx="8" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{rx+26}" y="{ry_cp+49}" font-family="{MONO}" font-size="8.5" fill="{t["text_3"]}">LEETCODE</text>')
        parts.append(f'  <text x="{rx+26}" y="{ry_cp+65}" font-family="{SANS}" font-size="14" font-weight="800" fill="{t["accent_text"]}">1800+</text>')
        parts.append(f'  <text x="{rx+148}" y="{ry_cp+64}" text-anchor="end" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">rating</text>')

        parts.append(f'  <rect x="{rx+170}" y="{ry_cp+32}" width="142" height="42" rx="8" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{rx+180}" y="{ry_cp+49}" font-family="{MONO}" font-size="8.5" fill="{t["text_3"]}">CODECHEF</text>')
        parts.append(f'  <text x="{rx+180}" y="{ry_cp+65}" font-family="{SANS}" font-size="14" font-weight="800" fill="{t["accent_2"]}">3★</text>')
        parts.append(f'  <text x="{rx+302}" y="{ry_cp+64}" text-anchor="end" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">yash_magarde</text>')

        # Bottom Right bottom: OSS Forks (exact repo names, never truncated)
        ry_oss = 240
        parts.append(f'  <rect x="{rx}" y="{ry_oss}" width="{rw}" height="64" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="{rx+18}" y="{ry_oss+22}" font-family="{MONO}" font-size="8.8" font-weight="600" letter-spacing="1" fill="{t["text_3"]}">OPEN-SOURCE FORKS ({len(forks)})</text>')
        fork_line = " · ".join(forks[:3])
        parts.append(f'  <text x="{rx+18}" y="{ry_oss+44}" font-family="{MONO}" font-size="8.6" font-weight="600" fill="{t["accent_text"]}">{e(fork_line)}</text>')
    else:
        w, h = 440, 488
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="18" y="30" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t["accent_2"]}">STACK &amp; SIGNAL</text>')
        parts.append(f'  <line x1="18" y1="42" x2="422" y2="42" stroke="{t["border"]}" stroke-width="1"/>')

        # Language card
        parts.append(f'  <rect x="18" y="54" width="404" height="84" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="32" y="74" font-family="{MONO}" font-size="8" letter-spacing="0.9" fill="{t["text_3"]}">LANGUAGES (OWNED REPOS)</text>')
        bar_x, bar_w = 32, 376
        cur_x = bar_x
        total_pct = sum(l["pct"] for l in langs) or 100
        for i, l in enumerate(langs):
            seg_w = (l["pct"] / total_pct) * bar_w
            if i == len(langs) - 1:
                seg_w = (bar_x + bar_w) - cur_x
            parts.append(f'  <rect x="{cur_x:.1f}" y="82" width="{max(2, seg_w - 1.5):.1f}" height="9" rx="3" fill="{lc.get(l["name"], lc["Other"])}"/>')
            cur_x += seg_w
        for i, l in enumerate(langs[:6]):
            row_i, col_i = divmod(i, 3)
            lx = 32 + col_i * 128
            ly = 109 + row_i * 17
            parts.append(f'  <circle cx="{lx+3}" cy="{ly-3}" r="3" fill="{lc.get(l["name"], lc["Other"])}"/>')
            parts.append(f'  <text x="{lx+10}" y="{ly}" font-family="{MONO}" font-size="8.2" fill="{t["text_2"]}">{e(l["name"])} {l["pct"]:.1f}%</text>')

        # Tech matrix stacked
        parts.append(f'  <rect x="18" y="150" width="404" height="176" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        for ri, (cat, items) in enumerate(STACK_ROWS):
            ry = 176 + ri * 39
            parts.append(f'  <text x="32" y="{ry}" font-family="{MONO}" font-size="7.8" font-weight="600" letter-spacing="0.8" fill="{t["text_3"]}">{e(cat)}</text>')
            cx = 32
            for it in items:
                cw = len(it) * 5.2 + 12
                if cx + cw > 412:
                    break
                parts.append(f'  <rect x="{cx:.1f}" y="{ry+6}" width="{cw:.0f}" height="19" rx="4.5" fill="{t["chip"]}" stroke="{t["border_hi"]}" stroke-width="0.8"/>')
                parts.append(f'  <text x="{cx+cw/2:.1f}" y="{ry+18.5}" text-anchor="middle" font-family="{SANS}" font-size="8.8" font-weight="600" fill="{t["text"]}">{e(it)}</text>')
                cx += cw + 4.5

        # CP + OSS cards
        parts.append(f'  <rect x="18" y="338" width="196" height="72" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="32" y="357" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">LEETCODE</text>')
        parts.append(f'  <text x="32" y="388" font-family="{SANS}" font-size="24" font-weight="800" fill="{t["accent_text"]}">1800+</text>')
        parts.append(f'  <text x="32" y="401" font-family="{MONO}" font-size="7.5" fill="{t["text_3"]}">yashmagarde</text>')

        parts.append(f'  <rect x="226" y="338" width="196" height="72" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="240" y="357" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">CODECHEF</text>')
        parts.append(f'  <text x="240" y="388" font-family="{SANS}" font-size="24" font-weight="800" fill="{t["accent_2"]}">3★</text>')
        parts.append(f'  <text x="240" y="401" font-family="{MONO}" font-size="7.5" fill="{t["text_3"]}">yash_magarde</text>')

        parts.append(f'  <rect x="18" y="422" width="404" height="50" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="32" y="440" font-family="{MONO}" font-size="8" letter-spacing="0.8" fill="{t["text_3"]}">OPEN-SOURCE FORKS ({len(forks)})</text>')
        parts.append(f'  <text x="32" y="458" font-family="{MONO}" font-size="8.8" fill="{t["accent_text"]}">strimzi-kafka-operator · kestra · plugin-debezium</text>')

    return svg_wrap(
        w, h, "\n".join(parts), "", "",
        "Tech stack, language distribution, LeetCode 1800+, CodeChef 3 star, and open-source forks."
    )


# ---------------------------------------------------------------------------
# 6. CHRONOLOGICAL BUILD LOG TIMELINE (real GitHub repo dates)
# ---------------------------------------------------------------------------
TIMELINE = [
    ("DEC 2023", "Account Init", "Joined GitHub", "magardeyash"),
    ("JAN–MAR 2026", "Core & Internals", "contesthub · booksafe", "lsm_engine (C++17)"),
    ("APR–JUL 2026", "Offline & Tools", "VentureLens · devnotes", "offlineupi · Loom"),
    ("SEP–OCT 2026", "Distributed & AI", "IncidentOps · WorkQueue", "RescueLink · Triage Agent"),
    ("NOV–DEC 2026", "Agentic Sprint", "FinSight-AI · Resume-JD", "PulseTrace · EduNexus · TDD"),
]


def build_timeline(t, mode, data, mobile=False):
    parts = []
    if not mobile:
        w, h = 1000, 232
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="28" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent_2"]}">BUILD LOG</text>')
        parts.append(f'  <text x="972" y="34" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="1" fill="{t["text_3"]}">CHRONOLOGICAL SHIPPING HISTORY (GITHUB REPO DATES)</text>')
        parts.append(f'  <line x1="28" y1="48" x2="972" y2="48" stroke="{t["border"]}" stroke-width="1"/>')

        rail_y = 88
        parts.append(f'  <line x1="100" y1="{rail_y}" x2="900" y2="{rail_y}" stroke="{t["border_hi"]}" stroke-width="2.5" stroke-linecap="round"/>')
        parts.append(f'  <line x1="100" y1="{rail_y}" x2="900" y2="{rail_y}" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="6 4" opacity="0.75"/>')

        gap = 14
        cw = (944 - gap * 4) / 5
        for i, (date, title, l1, l2) in enumerate(TIMELINE):
            x = 28 + i * (cw + gap)
            cx = x + cw / 2
            is_last = i == len(TIMELINE) - 1
            node_col = t["accent_2"] if is_last else t["accent"]
            parts.append(f'  <circle cx="{cx:.1f}" cy="{rail_y}" r="11" fill="{t["bg"]}" stroke="{node_col}" stroke-width="1.8" opacity="0.45"/>')
            parts.append(f'  <circle cx="{cx:.1f}" cy="{rail_y}" r="5.5" fill="{node_col}"/>')
            parts.append(f'  <text x="{cx:.1f}" y="69" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" letter-spacing="0.8" fill="{node_col}">{e(date)}</text>')

            parts.append(f'  <rect x="{x:.1f}" y="112" width="{cw:.1f}" height="96" rx="10" fill="{t["card"]}" stroke="{t["border_hi"] if is_last else t["border"]}" stroke-width="1"/>')
            parts.append(f'  <rect x="{x+14:.1f}" y="112" width="32" height="2.8" rx="1.4" fill="{node_col}"/>')
            parts.append(f'  <text x="{x+14:.1f}" y="138" font-family="{SANS}" font-size="13.2" font-weight="700" fill="{t["text"]}">{e(title)}</text>')
            parts.append(f'  <text x="{x+14:.1f}" y="160" font-family="{MONO}" font-size="9.2" fill="{t["text_2"]}">{e(l1)}</text>')
            parts.append(f'  <text x="{x+14:.1f}" y="177" font-family="{MONO}" font-size="9.2" fill="{t["text_2"]}">{e(l2)}</text>')
            parts.append(f'  <text x="{x+14:.1f}" y="196" font-family="{MONO}" font-size="8" fill="{t["text_3"]}">PHASE 0{i+1}</text>')
    else:
        w, h = 440, 412
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <text x="18" y="30" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t["accent_2"]}">BUILD LOG</text>')
        parts.append(f'  <line x1="18" y1="42" x2="422" y2="42" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <line x1="34" y1="74" x2="34" y2="366" stroke="{t["border_hi"]}" stroke-width="2"/>')
        for i, (date, title, l1, l2) in enumerate(TIMELINE):
            y = 56 + i * 68
            is_last = i == len(TIMELINE) - 1
            col = t["accent_2"] if is_last else t["accent"]
            parts.append(f'  <circle cx="34" cy="{y+26}" r="5.5" fill="{col}"/>')
            parts.append(f'  <rect x="52" y="{y}" width="370" height="56" rx="9" fill="{t["card"]}" stroke="{t["border_hi"] if is_last else t["border"]}" stroke-width="1"/>')
            parts.append(f'  <text x="66" y="{y+19}" font-family="{MONO}" font-size="8.2" font-weight="700" fill="{col}">{e(date)}</text>')
            parts.append(f'  <text x="172" y="{y+19}" font-family="{SANS}" font-size="12" font-weight="700" fill="{t["text"]}">{e(title)}</text>')
            parts.append(f'  <text x="66" y="{y+39}" font-family="{MONO}" font-size="8.6" fill="{t["text_2"]}">{e(l1)}  ·  {e(l2)}</text>')

    return svg_wrap(
        w, h, "\n".join(parts), "", "",
        "Chronological GitHub build timeline from Dec 2023 through Dec 2026."
    )


# ---------------------------------------------------------------------------
# 7. QUOTE / OPERATING PRINCIPLE + CONNECT CTA
# ---------------------------------------------------------------------------
def build_quote(t, mode, data, mobile=False):
    defs = dot_pattern(f"qg-{mode}-{'m' if mobile else 'd'}", t["grid_dot"], 24, 0.9)
    parts = []
    if not mobile:
        w, h = 1000, 174
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="15" fill="url(#qg-{mode}-d)"/>')
        parts.append(f'  <rect x="28" y="34" width="4" height="106" rx="2" fill="{t["accent"]}"/>')
        parts.append(f'  <text x="50" y="54" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="1.4" fill="{t["accent_2"]}">OPERATING PRINCIPLE</text>')
        parts.append(f'  <text x="50" y="90" font-family="{SANS}" font-size="19.5" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">“Build the system like the network will drop, the logs will lie,</text>')
        parts.append(f'  <text x="50" y="116" font-family="{SANS}" font-size="19.5" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">and the traffic will spike at 3 AM.”</text>')
        parts.append(f'  <text x="50" y="142" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t["text_3"]}">OPEN TO BACKEND, DISTRIBUTED SYSTEMS &amp; AI ENGINEERING ROLES  ·  MAGARDEYASH</text>')

        # Right subtle badge button look
        parts.append(f'  <rect x="786" y="64" width="180" height="46" rx="10" fill="{t["accent"]}"/>')
        parts.append(f'  <text x="876" y="92" text-anchor="middle" font-family="{SANS}" font-size="13.5" font-weight="700" fill="#FFFFFF">Connect on LinkedIn →</text>')
    else:
        w, h = 440, 214
        parts.append(f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>')
        parts.append(f'  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="15" fill="url(#qg-{mode}-m)"/>')
        parts.append(f'  <rect x="18" y="24" width="3.5" height="104" rx="1.75" fill="{t["accent"]}"/>')
        parts.append(f'  <text x="34" y="42" font-family="{MONO}" font-size="8.5" font-weight="700" letter-spacing="1.2" fill="{t["accent_2"]}">OPERATING PRINCIPLE</text>')
        parts.append(f'  <text x="34" y="70" font-family="{SANS}" font-size="16" font-weight="700" fill="{t["text"]}">“Build the system like the network</text>')
        parts.append(f'  <text x="34" y="92" font-family="{SANS}" font-size="16" font-weight="700" fill="{t["text"]}">will drop, the logs will lie, and the</text>')
        parts.append(f'  <text x="34" y="114" font-family="{SANS}" font-size="16" font-weight="700" fill="{t["text"]}">traffic will spike at 3 AM.”</text>')
        parts.append(f'  <rect x="18" y="148" width="404" height="44" rx="10" fill="{t["accent"]}"/>')
        parts.append(f'  <text x="220" y="175" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="#FFFFFF">Connect on LinkedIn →</text>')

    return svg_wrap(
        w, h, "\n".join(parts), defs, "",
        "Operating principle quote and link to connect with Yash Magarde on LinkedIn."
    )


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

    total_bytes = 0
    count = 0
    for name, fn in builders:
        for mode in ("dark", "light"):
            t = THEMES[mode]
            for mobile in (False, True):
                fname = f"{name}-m-{mode}.svg" if mobile else f"{name}-{mode}.svg"
                svg = fn(t, mode, data, mobile=mobile)
                path = save_svg(fname, svg)
                total_bytes += os.path.getsize(path)
                count += 1
    print(f"Generated {count} SVGs in {ASSETS_DIR} ({total_bytes/1024:.1f} KB total)")


if __name__ == "__main__":
    main()
