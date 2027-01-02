#!/usr/bin/env python3
"""Generate the animated SVGs used by the profile README.

No dependencies. Run from the repo root:  python3 scripts/build_assets.py

Constraints these files are written against (GitHub serves them through <img>):
  - no web fonts, scripts, foreignObject or links inside the SVG
  - CSS @keyframes and SMIL both animate; prefers-reduced-motion is honoured
  - text widths vary by OS, so reveals are whole-line or over-sized clips
"""
import base64
import math
import re
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

# ── tokens ────────────────────────────────────────────────────────────────
BG = "#0B0F17"
SURFACE = "#101725"
BORDER = "#1E293B"
TEXT = "#E6EDF3"
MUTED = "#8B97A8"
DIM = "#4B5565"
CYAN = "#22D3EE"
VIOLET = "#A78BFA"
GREEN = "#34D399"
AMBER = "#FBBF24"
PINK = "#F472B6"

MONO = "ui-monospace,'SF Mono',SFMono-Regular,Menlo,'JetBrains Mono',Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"

BASE_CSS = f"""
.mono{{font-family:{MONO}}}
.sans{{font-family:{SANS}}}
.up{{animation:up .6s cubic-bezier(.2,.7,.2,1) both}}
.fade{{animation:fade .6s ease both}}
.blink{{animation:blink 1.1s steps(1) infinite}}
.pulse{{animation:pulse 1.8s ease-out infinite;transform-box:fill-box;transform-origin:center}}
.flow{{stroke-dasharray:4 10;animation:flow 1.2s linear infinite}}
@keyframes up{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes pulse{{0%{{opacity:.8;transform:scale(1)}}100%{{opacity:0;transform:scale(2.6)}}}}
@keyframes flow{{to{{stroke-dashoffset:-28}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, label, body, css="", x0=0):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x0} 0 {w} {h}" '
        f'role="img" aria-label="{esc(label)}" fill="none">\n'
        f"<title>{esc(label)}</title>\n<style>{BASE_CSS}{css}</style>\n{body}\n</svg>\n"
    )


def write(name, content):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"  {path.relative_to(OUT.parent)}  ({len(content):,} bytes)")


def type_clip(cid, x, y, h, width, begin, dur):
    """Clip that grows left→right in discrete steps: a typing reveal that never
    depends on the exact glyph width (width is deliberately over-sized)."""
    steps = 24
    vals = ";".join(f"{width * i / steps:.1f}" for i in range(steps + 1))
    return (
        f'<clipPath id="{cid}"><rect x="{x}" y="{y}" height="{h}" width="0">'
        f'<animate attributeName="width" values="{vals}" calcMode="discrete" '
        f'begin="{begin}s" dur="{dur}s" fill="freeze"/></rect></clipPath>'
    )


def chrome(w, title, y=0, r=16):
    """Window title bar with traffic lights."""
    return f"""
<path d="M{r} {y}H{w - r}a{r} {r} 0 0 1 {r} {r}V{y + 40}H0V{y + r}a{r} {r} 0 0 1 {r}-{r}z" fill="{SURFACE}"/>
<circle cx="24" cy="{y + 20}" r="6" fill="#FF5F57"/><circle cx="44" cy="{y + 20}" r="6" fill="#FEBC2E"/><circle cx="64" cy="{y + 20}" r="6" fill="#28C840"/>
<text x="{w / 2}" y="{y + 24.5}" text-anchor="middle" class="mono" font-size="12" fill="{MUTED}">{esc(title)}</text>
<line x1="0" y1="{y + 40.5}" x2="{w}" y2="{y + 40.5}" stroke="{BORDER}"/>"""


GRAD_DEFS = f"""
<linearGradient id="brand" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
  <stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;0 0" dur="6s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
</linearGradient>"""


# ── hero ──────────────────────────────────────────────────────────────────
def hero():
    W, H = 880, 400
    cx, cy = 706, 200
    sats = [
        ("React", 0), ("TS", 60), ("Next", 120), ("Node", 180), ("LLM", 240), ("Figma", 300),
    ]
    ring = 86
    graph = []
    for i, (label, deg) in enumerate(sats):
        a = math.radians(deg - 90)
        sx, sy = cx + ring * math.cos(a), cy + ring * math.sin(a)
        d = f"M{cx:.1f} {cy:.1f}L{sx:.1f} {sy:.1f}"
        graph.append(f'<path d="{d}" stroke="{BORDER}" stroke-width="1.5"/>')
        graph.append(f'<path d="{d}" stroke="{CYAN if i % 2 else VIOLET}" stroke-opacity=".7" stroke-width="1.5" class="flow" style="animation-delay:{-i * .2:.1f}s"/>')
        graph.append(
            f'<circle r="3" fill="{CYAN if i % 2 else VIOLET}"><animateMotion path="{d}" dur="2.4s" '
            f'begin="{i * .4:.1f}s" repeatCount="indefinite"/></circle>'
        )
        graph.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="22" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>')
        graph.append(f'<text x="{sx:.1f}" y="{sy + 4:.1f}" text-anchor="middle" class="mono" font-size="11" fill="{TEXT}">{label}</text>')

    bars = []
    for i in range(28):
        x = 600 + i * 8
        dur = 0.9 + (i * 37 % 11) / 10
        lo, hi = 4 + (i * 7 % 5), 10 + (i * 13 % 14)
        bars.append(
            f'<rect x="{x}" width="5" rx="1.5" fill="{CYAN if i % 9 else AMBER}" fill-opacity=".75">'
            f'<animate attributeName="height" values="{lo};{hi};{lo}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{362 - lo};{362 - hi};{362 - lo}" dur="{dur:.1f}s" repeatCount="indefinite"/></rect>'
        )

    lines = [
        ("ship real-time fintech dashboards @ Octane", 2.0, CYAN),
        ("design systems · render performance · motion", 2.7, VIOLET),
        ("build my own AI dev tooling — MCP, Claude, Raycast", 3.4, GREEN),
    ]
    clips, typed = [], []
    for i, (txt, t, col) in enumerate(lines):
        y = 238 + i * 28
        clips.append(type_clip(f"t{i}", 40, y - 16, 22, 520, t, 0.7))
        typed.append(
            f'<g clip-path="url(#t{i})"><text x="40" y="{y}" class="mono" font-size="14" fill="{TEXT}">'
            f'<tspan fill="{col}">›</tspan> {esc(txt)}</text></g>'
        )

    css = f"""
.glow{{animation:drift 14s ease-in-out infinite alternate;transform-box:view-box}}
.glow2{{animation:drift 18s ease-in-out infinite alternate-reverse;transform-box:view-box}}
@keyframes drift{{from{{transform:translate(-40px,-10px)}}to{{transform:translate(60px,30px)}}}}
"""
    body = f"""
<defs>
{GRAD_DEFS}
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" stroke="{BORDER}" stroke-width="1"/></pattern>
<radialGradient id="fadeR" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="gridMask"><rect width="{W}" height="{H}" fill="url(#fadeR)"/></mask>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
<linearGradient id="ringG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
{''.join(clips)}
{type_clip("t-who", 40, 70, 24, 360, 0.3, 0.6)}
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <circle class="glow" cx="220" cy="150" r="150" fill="{CYAN}" fill-opacity=".14" filter="url(#blur)"/>
  <circle class="glow2" cx="700" cy="250" r="170" fill="{VIOLET}" fill-opacity=".16" filter="url(#blur)"/>
  <rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#gridMask)" opacity=".55"/>
  {chrome(W, "bishr@mansoura-eg: ~/profile — zsh")}

  <g clip-path="url(#t-who)"><text x="40" y="88" class="mono" font-size="14" fill="{TEXT}"><tspan fill="{GREEN}">➜</tspan> <tspan fill="{CYAN}">~/profile</tspan> <tspan fill="{MUTED}">git:(</tspan><tspan fill="{PINK}">main</tspan><tspan fill="{MUTED}">)</tspan> whoami</text></g>

  <text x="38" y="150" class="sans up" style="animation-delay:1s" font-size="46" font-weight="800" textLength="440" lengthAdjust="spacingAndGlyphs" fill="url(#brand)">Mohamed Wael Bishr</text>
  <text x="40" y="184" class="sans up" style="animation-delay:1.3s" font-size="18" fill="{TEXT}" fill-opacity=".88" textLength="410" lengthAdjust="spacingAndGlyphs">Senior Software Engineer <tspan fill="{DIM}">·</tspan> Frontend Architecture</text>
  <line x1="40" y1="206" x2="500" y2="206" stroke="url(#sweep)" class="fade" style="animation-delay:1.6s"/>
  {''.join(typed)}

  <text x="40" y="336" class="mono fade" style="animation-delay:4.2s" font-size="14" fill="{TEXT}"><tspan fill="{GREEN}">➜</tspan> <tspan fill="{CYAN}">~/profile</tspan> <tspan fill="{CYAN}" class="blink">▍</tspan></text>

  <g class="fade" style="animation-delay:4.4s">
    <rect x="40.5" y="352.5" width="330" height="28" rx="14" fill="{SURFACE}" stroke="{BORDER}"/>
    <circle cx="58" cy="366.5" r="4" fill="{GREEN}"/>
    <circle cx="58" cy="366.5" r="4" fill="{GREEN}" class="pulse"/>
    <text x="70" y="371" class="mono" font-size="12" fill="{TEXT}">open to interesting frontend problems</text>
  </g>

  <g class="fade" style="animation-delay:.6s">
    <rect x="572.5" y="64.5" width="268" height="314" rx="14" fill="{BG}" fill-opacity=".7" stroke="{BORDER}"/>
    <circle cx="592" cy="86" r="3.5" fill="{GREEN}"/><circle cx="592" cy="86" r="3.5" fill="{GREEN}" class="pulse"/>
    <text x="602" y="90" class="mono" font-size="11" fill="{MUTED}">runtime · live</text>
    <text x="826" y="90" text-anchor="end" class="mono" font-size="11" fill="{DIM}">v2026.10</text>
    <circle cx="{cx}" cy="{cy}" r="{ring + 30}" stroke="{BORDER}" stroke-dasharray="2 6">
      <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="40s" repeatCount="indefinite"/>
    </circle>
    {''.join(graph)}
    <circle cx="{cx}" cy="{cy}" r="30" fill="{SURFACE}" stroke="url(#ringG)" stroke-width="2"/>
    <circle cx="{cx}" cy="{cy}" r="30" stroke="{CYAN}" class="pulse" style="animation-duration:2.6s"/>
    <text x="{cx}" y="{cy + 5}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{TEXT}">&lt;MB/&gt;</text>
    {''.join(bars)}
    <text x="600" y="330" class="mono" font-size="10.5" fill="{DIM}">frame budget · 16.6ms</text>
  </g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" stroke="{BORDER}"/>"""
    write("hero.svg", svg(W, H, "Mohamed Wael Bishr — Senior Software Engineer, Frontend Architecture, Mansoura, Egypt", body, css))


# ── now.ts editor ─────────────────────────────────────────────────────────
def now_editor():
    W = 880
    K, S, C, P, N = VIOLET, GREEN, DIM, TEXT, CYAN  # keyword, string, comment, plain, key

    def arr(*items):
        out = [(P, "[")]
        for i, it in enumerate(items):
            out.append((S, f'"{it}"'))
            if i < len(items) - 1:
                out.append((P, ", "))
        out.append((P, "],"))
        return out

    code = [
        [(C, "// now.ts — last updated Oct 2026")],
        [(K, "export const "), (N, "mohamed"), (P, " = {")],
        [(N, "  role:      "), (S, '"Senior Software Engineer"'), (P, ",")],
        [(N, "  shipping:  "), (S, '"real-time fintech dashboards @ Octane"'), (P, ",")],
        [(N, "  focus:     ")] + arr("Frontend Architecture", "Design Systems", "Data UI"),
        [(N, "  daily:     ")] + arr("TypeScript", "React", "Next.js", "Tailwind"),
        [(N, "  exploring: ")] + arr("LLM tooling", "MCP servers", "Render perf"),
        [(N, "  motto:     "), (S, '"Ship it, measure it, then make it beautiful."'), (P, ",")],
        [(P, "} "), (K, "as const"), (P, ";")],
        [],
        [(K, "export default "), (N, "mohamed"), (P, ".motto"), (P, ";"), (N, " ▍")],
    ]
    BLINK = ' class="blink"'
    top, lh = 74, 24
    H = top + len(code) * lh + 52
    rows = []
    for i, toks in enumerate(code):
        y = top + i * lh
        spans = "".join(
            f'<tspan fill="{col}"{BLINK if t == " ▍" else ""}>{esc(t)}</tspan>' for col, t in toks
        )
        rows.append(
            f'<g class="up" style="animation-delay:{.3 + i * .12:.2f}s">'
            f'<text x="44" y="{y}" text-anchor="end" class="mono" font-size="13" fill="{DIM}">{i + 1}</text>'
            f'<text x="64" y="{y}" class="mono" font-size="13.5" xml:space="preserve">{spans}</text></g>'
        )
    css = ""
    hl_vals = ";".join(f"{top + i * lh - 17}" for i in range(len(code)))
    body = f"""
<defs>{GRAD_DEFS}</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="{BG}" stroke="{BORDER}"/>
{chrome(W, "~/profile/now.ts — VS Code")}
<rect x="96" y="8" width="96" height="32" rx="6" fill="{BG}" stroke="{BORDER}"/>
<text x="112" y="29" class="mono" font-size="12" fill="{TEXT}"><tspan fill="{CYAN}">TS</tspan> now.ts</text>
<rect x="1" y="{top - 17}" width="{W - 2}" height="{lh}" fill="{CYAN}" fill-opacity=".06">
  <animate attributeName="y" values="{hl_vals}" dur="{len(code) * .12:.2f}s" begin=".3s" calcMode="discrete" fill="freeze"/>
</rect>
<line x1="56.5" y1="48" x2="56.5" y2="{H - 34}" stroke="{BORDER}"/>
{''.join(rows)}
<line x1="0" y1="{H - 28.5}" x2="{W}" y2="{H - 28.5}" stroke="{BORDER}"/>
<text x="20" y="{H - 10}" class="mono" font-size="11" fill="{MUTED}"><tspan fill="{GREEN}">✓</tspan> 0 problems   <tspan fill="{DIM}">·</tspan>   ⎇ main</text>
<text x="{W - 20}" y="{H - 10}" text-anchor="end" class="mono" font-size="11" fill="{MUTED}">Ln {len(code)}, Col 34   UTF-8   LF   TypeScript React</text>"""
    write("now.svg", svg(W, H, "now.ts — role: Senior Software Engineer; shipping real-time fintech dashboards at Octane; focus: frontend architecture, design systems, data UI", body, css))


# ── how I ship pipeline ───────────────────────────────────────────────────
def pipeline():
    W, H = 880, 250
    stages = [
        ("clipboard-check", "spec", "read the real problem"),
        ("pen-tool", "design", "figma → tokens"),
        ("terminal-prompt", "build", "typed end to end"),
        ("bug-shield", "test", "unit · e2e · a11y"),
        ("rocket", "ship", "ci/cd → prod"),
        ("analytics-dashboard", "measure", "telemetry → iterate"),
    ]
    bw, gap, x0, by = 124, 20, 20, 54
    period = 7.2
    boxes = []
    for i, (glyph, name, cap) in enumerate(stages):
        x = x0 + i * (bw + gap)
        delay = period * (i + .5) / len(stages) - period * .08
        boxes.append(f"""
<g>
  <rect x="{x + .5}" y="{by + .5}" width="{bw}" height="72" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>
  <rect x="{x + .5}" y="{by + .5}" width="{bw}" height="72" rx="12" stroke="{CYAN}" stroke-width="1.5" class="lit" style="animation-delay:{delay:.2f}s"/>
  {koboyo(glyph, x + 14, by + 11, 26, 24, CYAN)}
  <text x="{x + 16}" y="{by + 56}" class="sans" font-size="16" font-weight="700" fill="{TEXT}">{name}</text>
  <text x="{x + bw - 12}" y="{by + 30}" text-anchor="end" class="mono" font-size="10.5" fill="{DIM}">0{i + 1}</text>
  <text x="{x + bw / 2 + .5}" y="{by + 98}" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{esc(cap)}</text>
</g>""")
    y_mid = by
    x_end = x0 + 5 * (bw + gap) + bw
    rail = f"M{x0 + 10} {y_mid}H{x_end - 10}"
    loop = f"M{x_end - 40} {by + 112}C{x_end - 40} {H - 44} {x0 + 40} {H - 44} {x0 + 40} {by + 112}"
    css = f"""
.lit{{opacity:0;animation:lit {period}s ease-out infinite}}
@keyframes lit{{0%{{opacity:0}}6%{{opacity:1}}22%{{opacity:0}}100%{{opacity:0}}}}
"""
    body = f"""
<defs>{GRAD_DEFS}</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="{BG}" stroke="{BORDER}"/>
<text x="20" y="32" class="mono" font-size="12" fill="{MUTED}"><tspan fill="{GREEN}">$</tspan> make ship <tspan fill="{DIM}"># how a feature moves through my hands</tspan></text>
<path d="{rail}" stroke="{BORDER}" stroke-width="2"/>
<path d="{rail}" stroke="{CYAN}" stroke-opacity=".5" stroke-width="2" class="flow"/>
{''.join(boxes)}
<path d="{loop}" stroke="{VIOLET}" stroke-opacity=".55" stroke-width="1.5" class="flow" style="animation-direction:reverse"/>
<text x="{W / 2}" y="{H - 14}" text-anchor="middle" class="mono" font-size="11" fill="{VIOLET}">↺ feedback loop — measure, then make it beautiful</text>
<circle r="5" fill="{CYAN}"><animateMotion path="{rail}" dur="{period}s" repeatCount="indefinite"/></circle>
<circle r="11" fill="{CYAN}" fill-opacity=".2"><animateMotion path="{rail}" dur="{period}s" repeatCount="indefinite"/></circle>"""
    write("pipeline.svg", svg(W, H, "How I ship: spec, design, build, test, ship, measure — then loop back", body, css))


# ── project cards ─────────────────────────────────────────────────────────
CW, CH = 440, 260
GUTTER = 8  # transparent space on a card's inner edge; README pairs them at 50% + 50% with no gap
# column each paired card sits in, so its outer edge lines up with the full-width sections
SIDE = {"chronoflow": "left", "teacher-toolbox": "left", "raycast-prompt-enhancer": "left"}
PX, PY, PW, PH = 20, 78, 400, 124  # preview area


def card(slug, title, tagline, icon, accent, status, chips, preview, label, css=""):
    status_col = {"live": GREEN, "private": MUTED, "oss": VIOLET}[status[0]]
    chip_svg, x = [], 20
    for c in chips:
        w = len(c) * 7.4 + 18
        chip_svg.append(
            f'<rect x="{x + .5}" y="218.5" width="{w:.0f}" height="22" rx="11" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<text x="{x + w / 2 + .5:.1f}" y="233.5" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{esc(c)}</text>'
        )
        x += w + 6
    body = f"""
<defs>{GRAD_DEFS}
<clipPath id="pv"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="10"/></clipPath>
<linearGradient id="topline" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{accent}" stop-opacity="0"/><stop offset=".5" stop-color="{accent}"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/></linearGradient>
</defs>
<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="15.5" fill="{BG}" stroke="{BORDER}"/>
<rect x="16" y=".5" width="{CW - 32}" height="1.5" fill="url(#topline)"/>
<rect x="20" y="20" width="40" height="40" rx="10" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".35"/>
{koboyo(icon, 26, 26, 28, 28, accent)}
<text x="72" y="38" class="sans" font-size="19" font-weight="700" fill="{TEXT}">{esc(title)}</text>
<text x="72" y="57" class="sans" font-size="12.5" fill="{MUTED}">{esc(tagline)}</text>
<circle cx="{CW - 20 - len(status[1]) * 7.2 - 10:.1f}" cy="34" r="3.5" fill="{status_col}"/>
<text x="{CW - 20}" y="38" text-anchor="end" class="mono" font-size="11" fill="{status_col}">{status[1]}</text>
<rect x="{PX + .5}" y="{PY + .5}" width="{PW - 1}" height="{PH - 1}" rx="10" fill="{SURFACE}" stroke="{BORDER}"/>
<g clip-path="url(#pv)">{preview}</g>
{''.join(chip_svg)}"""
    x0 = 0 if SIDE.get(slug) == "left" else -GUTTER
    write(f"cards/{slug}.svg", svg(CW + GUTTER, CH, label, body, css, x0))


def card_chronoflow():
    ox, oy = PX, PY
    nodes = [("trigger", 52, 62), ("validate", 148, 34), ("enrich", 148, 90), ("approve", 250, 62), ("audit", 346, 62)]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]
    out = []
    for a, b in edges:
        x1, y1 = ox + nodes[a][1] + 34, oy + nodes[a][2]
        x2, y2 = ox + nodes[b][1] - 34, oy + nodes[b][2]
        mx = (x1 + x2) / 2
        d = f"M{x1} {y1}C{mx} {y1} {mx} {y2} {x2} {y2}"
        out.append(f'<path d="{d}" stroke="{BORDER}" stroke-width="1.5"/><path d="{d}" stroke="{AMBER}" stroke-opacity=".7" stroke-width="1.5" class="flow"/>')
    delays = [0, .5, .5, 1.0, 1.5]
    for (name, x, y), dl in zip(nodes, delays):
        X, Y = ox + x, oy + y
        out.append(
            f'<rect x="{X - 34}" y="{Y - 13}" width="68" height="26" rx="7" fill="{BG}" stroke="{BORDER}"/>'
            f'<rect x="{X - 34}" y="{Y - 13}" width="68" height="26" rx="7" fill="{AMBER}" fill-opacity=".12" stroke="{AMBER}" class="run" style="animation-delay:{dl}s"/>'
            f'<text x="{X}" y="{Y + 4}" text-anchor="middle" class="mono" font-size="10.5" fill="{TEXT}">{name}</text>'
        )
    out.append(f'<text x="{ox + 14}" y="{oy + PH - 10}" class="mono" font-size="10.5" fill="{MUTED}"><tspan fill="{GREEN}">✓</tspan> run complete · audit trail sealed</text>')
    css = ".run{opacity:0;animation:run 3.2s ease-out infinite}@keyframes run{0%{opacity:0}10%{opacity:1}45%{opacity:.25}100%{opacity:0}}"
    card("chronoflow", "ChronoFlow", "Workflow orchestration for auditable ops", "workflow", AMBER, ("private", "private"),
         ["Next.js 15", "NestJS 11", "Postgres", "Redis", "Docker"], "".join(out),
         "ChronoFlow — visual workflow builder with 40+ node types, real-time collaboration and an auditable execution engine", css)


def card_mocklyst():
    ox, oy = PX + 14, PY + 24
    lines = [
        (f'<tspan fill="{GREEN}">$</tspan> curl mocklyst.vercel.app/api/<tspan fill="{CYAN}">x7f2</tspan>/users', 0),
        (f'<tspan fill="{GREEN}">HTTP/1.1 200 OK</tspan>  <tspan fill="{DIM}">·</tspan>  <tspan fill="{AMBER}">latency 142ms</tspan>', .7),
        (f'<tspan fill="{MUTED}">[{{ </tspan><tspan fill="{CYAN}">"id"</tspan>: 1, <tspan fill="{CYAN}">"name"</tspan>: <tspan fill="{GREEN}">"Ada"</tspan>, <tspan fill="{CYAN}">"role"</tspan>: <tspan fill="{GREEN}">"admin"</tspan><tspan fill="{MUTED}"> }}, …]</tspan>', 1.2),
    ]
    out = [
        f'<text x="{ox}" y="{oy + i * 24}" class="mono ln" font-size="11.5" fill="{TEXT}" style="animation-delay:{d}s">{t}</text>'
        for i, (t, d) in enumerate(lines)
    ]
    out.append(f'<rect x="{ox}" y="{oy + 66}" width="372" height="4" rx="2" fill="{BG}"/>')
    out.append(f'<rect x="{ox}" y="{oy + 66}" width="372" height="4" rx="2" fill="{CYAN}" class="bar"/>')
    out.append(f'<text x="{ox}" y="{oy + 88}" class="mono" font-size="10.5" fill="{MUTED}">endpoint live in &lt; 30s · expires in 7d</text>')
    css = (
        ".ln{animation:ln 4.5s ease infinite both}@keyframes ln{0%{opacity:0;transform:translateX(-6px)}8%,85%{opacity:1;transform:none}100%{opacity:0}}"
        ".bar{transform-box:fill-box;transform-origin:left;animation:bar 4.5s cubic-bezier(.2,.7,.2,1) infinite}@keyframes bar{0%,15%{transform:scaleX(0)}40%,85%{transform:scaleX(1)}100%{transform:scaleX(1);opacity:0}}"
    )
    card("mocklyst", "Mocklyst", "Instant API mocking — no signup, no install", "api-gateway", CYAN, ("live", "live"),
         ["Next.js 15", "React 19", "Supabase", "Tailwind 4"], "".join(out),
         "Mocklyst — a working mock API endpoint in under 30 seconds, with schema designer, status codes, latency and analytics", css)


def card_teacher():
    ox, oy = PX, PY
    paper = f"""
<rect x="{ox + 14}" y="{oy + 12}" width="210" height="140" rx="6" fill="#F8FAFC"/>
<text x="{ox + 28}" y="{oy + 34}" class="sans" font-size="11" font-weight="700" fill="#0F172A">Worksheet · Algebra I</text>
<text x="{ox + 28}" y="{oy + 56}" class="mono" font-size="11" fill="#334155">1.  2x + 6 = 14</text>
<text x="{ox + 28}" y="{oy + 76}" class="mono" font-size="11" fill="#334155">2.  ∫₀¹ x² dx = ⅓</text>
<rect x="{ox + 28}" y="{oy + 86}" width="180" height="22" rx="4" stroke="#94A3B8" stroke-dasharray="3 3"/>"""
    chip = f"""
<g class="drag"><rect x="{ox + 30}" y="{oy + 88}" width="176" height="18" rx="4" fill="{GREEN}" fill-opacity=".9"/>
<text x="{ox + 38}" y="{oy + 101}" class="mono" font-size="10.5" fill="#052E16">3.  multiple choice</text></g>"""
    side = f"""
<text x="{ox + 244}" y="{oy + 34}" class="mono" font-size="10.5" fill="{MUTED}">AI · generate</text>
<rect x="{ox + 244}" y="{oy + 44}" width="140" height="6" rx="3" fill="{BG}"/><rect x="{ox + 244}" y="{oy + 44}" width="140" height="6" rx="3" fill="{GREEN}" class="gen"/>
<text x="{ox + 244}" y="{oy + 78}" class="mono" font-size="10.5" fill="{MUTED}">KaTeX ✓</text>
<text x="{ox + 244}" y="{oy + 98}" class="mono" font-size="10.5" fill="{MUTED}">drag &amp; drop ✓</text>
<text x="{ox + 244}" y="{oy + 118}" class="mono" font-size="10.5" fill="{GREEN}">export .docx ↓</text>"""
    css = (
        ".drag{animation:drag 4s cubic-bezier(.3,.7,.2,1) infinite}@keyframes drag{0%{transform:translate(200px,-40px);opacity:0}15%{opacity:1}45%,85%{transform:none;opacity:1}100%{opacity:0}}"
        ".gen{transform-box:fill-box;transform-origin:left;animation:gen 4s ease infinite}@keyframes gen{0%{transform:scaleX(0)}40%,100%{transform:scaleX(1)}}"
    )
    card("teacher-toolbox", "Teacher Toolbox", "AI-generated worksheets for classrooms", "toolbox", GREEN, ("live", "live"),
         ["Next.js", "Strapi", "TanStack Query", "dnd-kit"], paper + chip + side,
         "Teacher Toolbox — AI worksheet generator with drag-and-drop builder, KaTeX math and DOCX export", css)


def card_azooz():
    cx, cy, s = PX + 80, PY + PH / 2, 30
    verts = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    edges = [(a, b) for a in range(8) for b in range(a + 1, 8) if sum(verts[a][k] != verts[b][k] for k in range(3)) == 1]
    tilt = math.radians(24)
    phase = math.radians(35)
    frames = 36

    def proj(v, th):
        x, y, z = v
        th += phase
        x, z = x * math.cos(th) + z * math.sin(th), -x * math.sin(th) + z * math.cos(th)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        k = 3.2 / (3.2 + z)  # perspective, so no frame reads as a flat square
        return cx + x * s * k, cy + y * s * k

    out = []
    for a, b in edges:
        pts = [(proj(verts[a], 2 * math.pi * f / frames), proj(verts[b], 2 * math.pi * f / frames)) for f in range(frames + 1)]
        anims = "".join(
            f'<animate attributeName="{attr}" values="{";".join(f"{p[i][j]:.1f}" for p in pts)}" dur="8s" repeatCount="indefinite"/>'
            for attr, i, j in (("x1", 0, 0), ("y1", 0, 1), ("x2", 1, 0), ("y2", 1, 1))
        )
        (x1, y1), (x2, y2) = pts[0]
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{PINK}" stroke-width="1.5" stroke-linecap="round">{anims}</line>')
    out.append(f'<ellipse cx="{cx}" cy="{cy + 50}" rx="38" ry="5" fill="{PINK}" fill-opacity=".12"/>')
    rx = PX + 170
    out.append(f"""
<text x="{rx}" y="{PY + 30}" class="mono" font-size="10.5" fill="{MUTED}">course · Motion Design</text>
<text x="{rx}" y="{PY + 52}" class="sans" font-size="14" font-weight="700" fill="{TEXT}">Module 3 · Springs &amp; easing</text>
<rect x="{rx}" y="{PY + 64}" width="210" height="6" rx="3" fill="{BG}"/>
<rect x="{rx}" y="{PY + 64}" width="210" height="6" rx="3" fill="{PINK}" class="prog"/>
<text x="{rx}" y="{PY + 92}" class="mono" font-size="10.5" fill="{MUTED}">lessons</text>
{''.join(f'<rect x="{rx + 58 + i * 16}" y="{PY + 83}" width="11" height="11" rx="3" fill="{PINK}" fill-opacity="{1 if i < 4 else .18}"/>' for i in range(8))}
<text x="{rx}" y="{PY + 112}" class="mono" font-size="10.5" fill="{DIM}">R3F scene · mixpanel funnel tracked</text>""")
    css = ".prog{transform-box:fill-box;transform-origin:left;animation:prog 5s cubic-bezier(.2,.7,.2,1) infinite}@keyframes prog{0%{transform:scaleX(.05)}60%,100%{transform:scaleX(.72)}}"
    card("azooz-lms", "Azooz LMS", "Learning management that feels like a product", "graduation-cap", PINK, ("live", "live"),
         ["Next.js", "R3F", "Framer Motion", "Mixpanel"], "".join(out),
         "Azooz LMS — course delivery and dashboards with React Three Fiber 3D scenes, Framer Motion and Mixpanel analytics", css)


def card_raycast():
    ox, oy = PX + 14, PY + 14
    out = f"""
<rect x="{ox}" y="{oy}" width="372" height="30" rx="8" fill="{BG}" stroke="{BORDER}"/>
<text x="{ox + 12}" y="{oy + 20}" class="mono" font-size="11.5" fill="{DIM}">⌘␣</text>
<text x="{ox + 44}" y="{oy + 20}" class="mono" font-size="11.5" fill="{TEXT}">fix my code pls<tspan fill="{PINK}" class="blink">▍</tspan></text>
<text x="{ox + 360}" y="{oy + 20}" text-anchor="end" class="mono" font-size="10.5" fill="#FF6363">enhance ↵</text>
<text x="{ox + 4}" y="{oy + 52}" class="mono ln" font-size="11" fill="{MUTED}" style="animation-delay:.6s"><tspan fill="#FF6363">→</tspan> Act as a senior TypeScript reviewer.</text>
<text x="{ox + 4}" y="{oy + 70}" class="mono ln" font-size="11" fill="{MUTED}" style="animation-delay:1.1s"><tspan fill="#FF6363">→</tspan> Find the bug, explain the root cause,</text>
<text x="{ox + 4}" y="{oy + 88}" class="mono ln" font-size="11" fill="{MUTED}" style="animation-delay:1.6s"><tspan fill="#FF6363">→</tspan> then propose a minimal diff + a test.</text>"""
    css = ".ln{animation:ln 4.5s ease infinite both}@keyframes ln{0%{opacity:0;transform:translateX(-6px)}8%,85%{opacity:1;transform:none}100%{opacity:0}}"
    card("raycast-prompt-enhancer", "Prompt Enhancer", "Raycast: a lazy prompt in, a good one out", "wand-sparkles", "#FF6363", ("oss", "open source"),
         ["TypeScript", "Raycast API", "LLM"], out,
         "Raycast Prompt Enhancer — a Raycast extension that rewrites weak prompts with an LLM without leaving the launcher", css)


def card_turbo_select():
    ox, oy = PX + 14, PY + 12
    chips, x = [], ox + 8
    for i, c in enumerate(["React", "Next.js", "Svelte"]):
        w = len(c) * 7 + 26
        chips.append(
            f'<g class="chip" style="animation-delay:{.4 + i * .6:.1f}s"><rect x="{x}" y="{oy + 6}" width="{w}" height="18" rx="9" fill="{VIOLET}" fill-opacity=".18" stroke="{VIOLET}" stroke-opacity=".5"/>'
            f'<text x="{x + 9}" y="{oy + 19}" class="mono" font-size="10.5" fill="{TEXT}">{c} <tspan fill="{MUTED}">×</tspan></text></g>'
        )
        x += w + 6
    opts = ["React", "Next.js", "Svelte", "Vue"]
    row = 18
    list_ = "".join(
        f'<text x="{ox + 14}" y="{oy + 52 + i * row}" class="mono" font-size="11" fill="{TEXT}">{o}</text>'
        f'<text x="{ox + 160}" y="{oy + 52 + i * row}" text-anchor="end" class="mono" font-size="11" fill="{VIOLET}">{"✓" if i < 3 else ""}</text>'
        for i, o in enumerate(opts)
    )
    out = f"""
<rect x="{ox}" y="{oy}" width="372" height="30" rx="8" fill="{BG}" stroke="{VIOLET}" stroke-opacity=".6"/>
{''.join(chips)}
<text x="{ox + 358}" y="{oy + 20}" text-anchor="end" class="mono" font-size="11" fill="{MUTED}">▾</text>
<rect x="{ox}" y="{oy + 36}" width="172" height="78" rx="8" fill="{BG}" stroke="{BORDER}"/>
<rect x="{ox + 4}" y="{oy + 39}" width="164" height="18" rx="5" fill="{VIOLET}" fill-opacity=".16" class="cur"/>
{list_}
<text x="{ox + 196}" y="{oy + 52}" class="mono" font-size="10.5" fill="{MUTED}">single · multi · tags</text>
<text x="{ox + 196}" y="{oy + 70}" class="mono" font-size="10.5" fill="{MUTED}">fully themeable</text>
<text x="{ox + 196}" y="{oy + 88}" class="mono" font-size="10.5" fill="{MUTED}">keyboard-first, a11y</text>
<text x="{ox + 196}" y="{oy + 108}" class="mono" font-size="10.5" fill="{VIOLET}">npm i react-turbo-select</text>"""
    css = (
        ".chip{animation:chip 4.2s cubic-bezier(.3,1.4,.5,1) infinite both}@keyframes chip{0%{opacity:0;transform:translateY(4px)}10%,85%{opacity:1;transform:none}100%{opacity:0}}"
        ".cur{animation:cur 4.2s steps(1) infinite}@keyframes cur{0%{transform:translateY(0)}14%{transform:translateY(0)}28%{transform:translateY(18px)}42%{transform:translateY(36px)}56%,100%{transform:translateY(54px)}}"
    )
    card("react-turbo-select", "react-turbo-select", "The select I kept rewriting — so I shipped it", "dropdown-menu", VIOLET, ("oss", "open source"),
         ["React", "TypeScript", "npm"], out,
         "react-turbo-select — a flexible, themeable React select with single, multi and tag modes", css)


def card_open_gebra():
    """Full-width featured card: copy on the left, a live sine graph on the right."""
    W, H = 880, 260
    accent = "#8B5CF6"
    gx, gy, gw, gh = 452, 20, 408, 220  # graph panel
    ox, oy = gx + gw / 2, gy + gh / 2 - 6  # graph origin
    ux, uy = 30, 26  # px per unit
    amps = [1.6, .8, 2.2, 1.6]
    xs = [i / 5 for i in range(-32, 33)]

    def wave(a):
        return "M" + "L".join(f"{ox + x * ux:.1f} {oy - a * math.sin(x) * uy:.1f}" for x in xs)

    period = 9
    d_vals = ";".join(wave(a) for a in amps)
    px = 3.6
    py_vals = ";".join(f"{oy - a * math.sin(px) * uy:.1f}" for a in amps)
    slider_x0, slider_w = gx + 150, 150
    knob_vals = ";".join(f"{slider_x0 + slider_w * (a - .5) / 2:.1f}" for a in amps)
    spline = "keySplines=\".45 0 .55 1;.45 0 .55 1;.45 0 .55 1\" calcMode=\"spline\""

    grid = []
    for i in range(-6, 7):
        x = ox + i * ux
        grid.append(f'<line x1="{x}" y1="{gy + 40}" x2="{x}" y2="{gy + gh - 40}" stroke="{BORDER}" stroke-opacity=".6"/>')
    for j in range(-2, 3):
        y = oy + j * uy
        grid.append(f'<line x1="{gx + 12}" y1="{y}" x2="{gx + gw - 12}" y2="{y}" stroke="{BORDER}" stroke-opacity=".6"/>')

    # amplitude readout: one text per value, shown in turn
    readouts = []
    n = len(amps) - 1
    for k, a in enumerate(amps[:-1]):
        vis = ";".join("1" if i == k else "0" for i in range(n)) + (";1" if k == 0 else ";0")
        readouts.append(
            f'<text x="{slider_x0 + slider_w + 14}" y="{gy + gh - 15}" class="mono" font-size="11.5" font-weight="700" fill="{TEXT}" opacity="{1 if k == 0 else 0}">{a}'
            f'<animate attributeName="opacity" values="{vis}" keyTimes="{";".join(f"{i / n:.3f}" for i in range(n + 1))}" calcMode="discrete" dur="{period}s" repeatCount="indefinite"/></text>'
        )

    tools = ["Graphing", "Geometry", "3D", "CAS", "AI worksheets"]
    chip_svg, x = [], 24
    for c in tools:
        w = len(c) * 7.4 + 18
        chip_svg.append(
            f'<rect x="{x + .5}" y="206.5" width="{w:.0f}" height="22" rx="11" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<text x="{x + w / 2 + .5:.1f}" y="221.5" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{c}</text>'
        )
        x += w + 6

    body = f"""
<defs>{GRAD_DEFS}
<clipPath id="pv"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="12"/></clipPath>
<linearGradient id="topline" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{accent}" stop-opacity="0"/><stop offset=".5" stop-color="{accent}"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="og" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="{BG}" stroke="{BORDER}"/>
<circle cx="200" cy="40" r="90" fill="{accent}" fill-opacity=".14" filter="url(#blur)"/>
<rect x="16" y=".5" width="{W - 32}" height="1.5" fill="url(#topline)"/>

<rect x="24" y="24" width="44" height="44" rx="11" fill="{accent}" fill-opacity=".16" stroke="{accent}" stroke-opacity=".45"/>
{koboyo("cosine-wave", 30, 30, 32, 32, accent)}
<text x="82" y="44" class="sans" font-size="24" font-weight="800" letter-spacing="-.4" fill="{TEXT}">Open <tspan fill="url(#og)">Gebra</tspan></text>
<text x="82" y="64" class="sans" font-size="13" fill="{MUTED}">An all-in-one interactive math suite</text>
<rect x="{gx - 124.5}" y="24.5" width="104" height="22" rx="11" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".5"/>
<circle cx="{gx - 110}" cy="35.5" r="3.5" fill="{GREEN}"/><circle cx="{gx - 110}" cy="35.5" r="3.5" fill="{GREEN}" class="pulse"/>
<text x="{gx - 101}" y="39.5" class="mono" font-size="11" fill="{TEXT}">new · live</text>

<text x="24" y="110" class="sans" font-size="15" fill="{TEXT}">Graph, construct, calculate and teach in one</text>
<text x="24" y="131" class="sans" font-size="15" fill="{TEXT}">connected workspace — <tspan fill="{accent}" font-weight="700">12 tools</tspan>, one canvas.</text>
<text x="24" y="166" class="mono" font-size="11.5" fill="{MUTED}"><tspan fill="{GREEN}">✓</tspan> no install   <tspan fill="{GREEN}">✓</tspan> no account   <tspan fill="{GREEN}">✓</tspan> classroom-ready</text>
<text x="24" y="190" class="mono" font-size="11.5" fill="{accent}">www.open-gebra.com ↗</text>
{''.join(chip_svg)}

<rect x="{gx + .5}" y="{gy + .5}" width="{gw - 1}" height="{gh - 1}" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>
<g clip-path="url(#pv)">
  <text x="{gx + 16}" y="{gy + 24}" class="mono" font-size="11" fill="{MUTED}">Open Gebra / Graphing</text>
  <text x="{gx + gw - 16}" y="{gy + 24}" text-anchor="end" class="mono" font-size="11" fill="{accent}">y = a · sin(x)</text>
  {''.join(grid)}
  <line x1="{gx + 12}" y1="{oy}" x2="{gx + gw - 12}" y2="{oy}" stroke="{DIM}"/>
  <line x1="{ox}" y1="{gy + 40}" x2="{ox}" y2="{gy + gh - 40}" stroke="{DIM}"/>
  <path d="{wave(amps[0])}" stroke="{accent}" stroke-width="5" stroke-opacity=".18" stroke-linejoin="round">
    <animate attributeName="d" values="{d_vals}" dur="{period}s" repeatCount="indefinite" {spline}/></path>
  <path d="{wave(amps[0])}" stroke="url(#og)" stroke-width="2.4" stroke-linejoin="round">
    <animate attributeName="d" values="{d_vals}" dur="{period}s" repeatCount="indefinite" {spline}/></path>
  <circle cx="{ox + px * ux}" cy="{oy - amps[0] * math.sin(px) * uy:.1f}" r="5" fill="{BG}" stroke="{TEXT}" stroke-width="2">
    <animate attributeName="cy" values="{py_vals}" dur="{period}s" repeatCount="indefinite" {spline}/></circle>
  <text x="{ox + px * ux - 12}" y="{oy + 44}" text-anchor="end" class="mono" font-size="10.5" fill="{MUTED}">P = (3.6, a·sin 3.6)</text>
  <text x="{gx + 16}" y="{gy + gh - 15}" class="mono" font-size="11" fill="{MUTED}">amplitude</text>
  <rect x="{slider_x0}" y="{gy + gh - 22}" width="{slider_w}" height="4" rx="2" fill="{BORDER}"/>
  <circle cx="{slider_x0 + slider_w * .55:.1f}" cy="{gy + gh - 20}" r="7" fill="{accent}" stroke="{BG}" stroke-width="2">
    <animate attributeName="cx" values="{knob_vals}" dur="{period}s" repeatCount="indefinite" {spline}/></circle>
  {''.join(readouts)}
</g>"""
    write("cards/open-gebra.svg", svg(W, H, "Open Gebra — an all-in-one interactive math suite: graphing, geometry, 3D, CAS and AI worksheets in one workspace", body))


# full-width feature cards: copy on the left, an app window on the right
FW, FH = 880, 260
FX, FY, FPW, FPH = 452, 20, 408, 220  # app window


def feature_card(slug, label, *, icon, accent, accent2, title, tagline, badge, lines, checks, link, chips, window, panel, defs="", css=""):
    """title is (plain, highlighted); badge is (text, dot colour); window is
    (title, right-hand status); panel is the window's content below its title bar."""
    gx, gy, gw, gh = FX, FY, FPW, FPH
    chip_svg, cx = [], 24
    for c in chips:
        w = len(c) * 7.4 + 18
        chip_svg.append(
            f'<rect x="{cx + .5}" y="206.5" width="{w:.0f}" height="22" rx="11" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<text x="{cx + w / 2 + .5:.1f}" y="221.5" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{esc(c)}</text>'
        )
        cx += w + 6
    ticks = "   ".join(f'<tspan fill="{GREEN}">✓</tspan> {esc(c)}' for c in checks)
    btext, bdot = badge
    bw = len(btext) * 6.9 + 30
    body = f"""
<defs>{GRAD_DEFS}
<clipPath id="pv"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="12"/></clipPath>
<linearGradient id="topline" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{accent}" stop-opacity="0"/><stop offset=".5" stop-color="{accent}"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
{defs}
</defs>
<rect x=".5" y=".5" width="{FW - 1}" height="{FH - 1}" rx="15.5" fill="{BG}" stroke="{BORDER}"/>
<circle cx="200" cy="40" r="90" fill="{accent}" fill-opacity=".12" filter="url(#blur)"/>
<rect x="16" y=".5" width="{FW - 32}" height="1.5" fill="url(#topline)"/>

<rect x="24" y="24" width="44" height="44" rx="11" fill="{accent}" fill-opacity=".16" stroke="{accent}" stroke-opacity=".45"/>
{koboyo(icon, 30, 30, 32, 32, accent)}
<text x="82" y="44" class="sans" font-size="24" font-weight="800" letter-spacing="-.4" fill="{TEXT}">{esc(title[0])}<tspan fill="url(#hl)">{esc(title[1])}</tspan></text>
<text x="82" y="64" class="sans" font-size="13" fill="{MUTED}">{esc(tagline)}</text>
<rect x="{gx - 20.5 - bw:.1f}" y="24.5" width="{bw:.0f}" height="22" rx="11" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".5"/>
<circle cx="{gx - 6 - bw:.1f}" cy="35.5" r="3.5" fill="{bdot}"/><circle cx="{gx - 6 - bw:.1f}" cy="35.5" r="3.5" fill="{bdot}" class="pulse"/>
<text x="{gx + 3 - bw:.1f}" y="39.5" class="mono" font-size="11" fill="{TEXT}">{esc(btext)}</text>

<text x="24" y="110" class="sans" font-size="15" fill="{TEXT}">{lines[0]}</text>
<text x="24" y="131" class="sans" font-size="15" fill="{TEXT}">{lines[1]}</text>
<text x="24" y="166" class="mono" font-size="11.5" fill="{MUTED}">{ticks}</text>
<text x="24" y="190" class="mono" font-size="11.5" fill="{accent}">{esc(link)}</text>
{''.join(chip_svg)}

<rect x="{gx + .5}" y="{gy + .5}" width="{gw - 1}" height="{gh - 1}" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>
<g clip-path="url(#pv)">
  <circle cx="{gx + 18}" cy="{gy + 18}" r="4" fill="#FF5F57"/><circle cx="{gx + 30}" cy="{gy + 18}" r="4" fill="#FEBC2E"/><circle cx="{gx + 42}" cy="{gy + 18}" r="4" fill="#28C840"/>
  <text x="{gx + 56}" y="{gy + 22}" class="mono" font-size="11" fill="{MUTED}">{esc(window[0])}</text>
  <text x="{gx + gw - 16}" y="{gy + 22}" text-anchor="end" class="mono" font-size="11" fill="{accent}">{esc(window[1])}</text>{panel}
</g>"""
    write(f"cards/{slug}.svg", svg(FW, FH, label, body, css))


def card_image_studio():
    """Full-width card: copy on the left, the studio's gallery on the right,
    where a new image renders into the first tile, then the loop repeats."""
    accent = "#FB923C"
    gx, gy, gw, gh = FX, FY, FPW, FPH
    tw, th, gap = 88, 54, 8  # gallery tiles
    gx0, gy0 = gx + 16, gy + 74

    def tile_xy(i):
        return gx0 + (i % 4) * (tw + gap), gy0 + (i // 4) * (th + gap)

    # (sky top, sky bottom, hill, sun, badge) for tiles 1-7; tile 0 is the new render
    palettes = [
        ("#0EA5E9", "#A5F3FC", "#0F766E", "#FEF3C7", None),
        ("#4C1D95", "#DB2777", "#1E1B4B", "#FDE68A", "4×"),
        ("#14532D", "#86EFAC", "#052E16", "#ECFCCB", None),
        ("#7C2D12", "#FDBA74", "#431407", "#FFF7ED", None),
        ("#1E3A8A", "#93C5FD", "#1E293B", "#F8FAFC", "LUT"),
        ("#831843", "#F9A8D4", "#500724", "#FCE7F3", None),
        ("#0F172A", "#334155", "#020617", "#E2E8F0", None),
    ]
    defs, tiles = [], []
    for i in range(8):
        x, y = tile_xy(i)
        defs.append(f'<clipPath id="t{i}"><rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="6"/></clipPath>')
    for i, (top, bot, hill, sun, badge) in enumerate(palettes, start=1):
        x, y = tile_xy(i)
        defs.append(f'<linearGradient id="s{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>')
        k = (i * 37) % 10 / 10  # vary the landscape per tile
        sx, sy = x + tw * (.25 + .5 * k), y + th * (.3 + .1 * (i % 3))
        h1, h2, h3 = y + th * (.62 + .1 * k), y + th * (.42 + .12 * (1 - k)), y + th * (.66 - .08 * k)
        stars = ""
        if i == 7:  # night: a moon and a few stars
            stars = "".join(f'<circle cx="{x + px}" cy="{y + py}" r=".9" fill="#E2E8F0"/>' for px, py in ((12, 9), (30, 18), (52, 7), (74, 15), (20, 26)))
        tiles.append(
            f'<g clip-path="url(#t{i})"><rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="url(#s{i})"/>{stars}'
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{6 + i % 3}" fill="{sun}" fill-opacity=".9"/>'
            f'<path d="M{x} {h1:.1f}Q{x + tw * .3:.1f} {h2:.1f} {x + tw * .55:.1f} {h3:.1f}T{x + tw} {y + th * .58:.1f}V{y + th}H{x}z" fill="{hill}"/>'
            f'<path d="M{x} {y + th * .82:.1f}Q{x + tw * .5:.1f} {y + th * .7:.1f} {x + tw} {y + th * .86:.1f}V{y + th}H{x}z" fill="{hill}" fill-opacity=".7"/></g>'
        )
        if badge:
            bw = len(badge) * 6.6 + 10
            tiles.append(
                f'<rect x="{x + tw - bw - 4:.1f}" y="{y + 4}" width="{bw:.1f}" height="14" rx="7" fill="{BG}" fill-opacity=".8"/>'
                f'<text x="{x + tw - bw / 2 - 4:.1f}" y="{y + 14}" text-anchor="middle" class="mono" font-size="9.5" fill="{TEXT}">{badge}</text>'
            )

    # tile 0: "a lighthouse at dusk", rendered in place of a shimmering placeholder
    x, y = tile_xy(0)
    lx, hz = x + 24, y + th * .66  # lighthouse x, horizon
    defs.append(f'<linearGradient id="s0" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#312E81"/><stop offset=".7" stop-color="{accent}"/></linearGradient>')
    defs.append(f'<linearGradient id="shim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{accent}" stop-opacity="0"/><stop offset=".5" stop-color="{accent}" stop-opacity=".22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></linearGradient>')
    new_img = f"""<g class="img"><g clip-path="url(#t0)">
<rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="url(#s0)"/>
<circle cx="{x + 62}" cy="{hz:.1f}" r="11" fill="#FDE68A" fill-opacity=".9"/>
<rect x="{x}" y="{hz:.1f}" width="{tw}" height="{th * .34:.1f}" fill="#1E1B4B"/>
<path d="M{x + 50} {hz + 5:.1f}h24M{x + 56} {hz + 10:.1f}h12" stroke="#FDE68A" stroke-opacity=".5" stroke-linecap="round"/>
<path d="M{lx + 2} {y + 14}L{lx + 90} {y + 2}V{y + 26}z" fill="#FEF3C7" class="beam"/>
<path d="M{lx - 3} {hz:.1f}L{lx - 1} {y + 18}h6L{lx + 7} {hz:.1f}z" fill="#F8FAFC"/>
<path d="M{lx - 2.3} {y + 30}h8.6l.4 5h-9.4z" fill="#DC2626"/>
<rect x="{lx - 1.5}" y="{y + 11}" width="7" height="7" rx="1" fill="#FDE68A"/>
<path d="M{lx - 3} {y + 11}l5-4 5 4z" fill="#1E1B4B"/>
<path d="M{x} {y + th}V{hz + 4:.1f}q10-5 18-2t14 0 6 8z" fill="#0F0D2E"/></g>
<rect x="{x + tw - 42}" y="{y + th - 18}" width="38" height="14" rx="7" fill="{BG}" fill-opacity=".85"/>
<text x="{x + tw - 23}" y="{y + th - 8}" text-anchor="middle" class="mono" font-size="9.5" fill="{GREEN}">$0.04</text></g>"""
    placeholder = f"""<g class="ph">
<rect x="{x + .5}" y="{y + .5}" width="{tw - 1}" height="{th - 1}" rx="6" fill="{BG}" stroke="{accent}" stroke-opacity=".6" stroke-dasharray="3 3"/>
<g clip-path="url(#t0)"><rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="url(#shim)" class="shim"/></g>
<text x="{x + tw / 2}" y="{y + 25}" text-anchor="middle" class="mono" font-size="9.5" fill="{MUTED}">rendering…</text>
<rect x="{x + 14}" y="{y + 34}" width="{tw - 28}" height="3" rx="1.5" fill="{BORDER}"/>
<rect x="{x + 14}" y="{y + 34}" width="{tw - 28}" height="3" rx="1.5" fill="{accent}" class="bar"/></g>"""

    feature_card(
        "image-studio", "Image Studio — a desktop app for making, editing and organising AI images, with a Rust (Tauri) backend, for macOS and Windows 11",
        icon="gallery", accent=accent, accent2=PINK, title=("Image ", "Studio"), tagline="A desktop studio for AI images",
        badge=("new · desktop", GREEN),
        lines=("Make, edit and organise AI images in one native",
               f'window — <tspan fill="{accent}" font-weight="700">Rust + Tauri</tspan>, no runtime to install.'),
        checks=["any model", "local upscaler", "cost per image"],
        link="github.com/MohamedWaelBishr/image-studio-desktop ↗",
        chips=["Rust", "Tauri 2", "macOS", "Windows 11", "Real-ESRGAN"],
        window=("Image Studio / Gallery", "$0.42 today"),
        panel=f"""
  <rect x="{gx + 16}" y="{gy + 34}" width="{gw - 32}" height="28" rx="8" fill="{BG}" stroke="{BORDER}"/>
  <text x="{gx + 28}" y="{gy + 52}" class="mono" font-size="11" fill="{TEXT}"><tspan fill="{accent}">›</tspan> a lighthouse at dusk, 35mm film<tspan fill="{PINK}" class="blink">▍</tspan></text>
  <text x="{gx + gw - 28}" y="{gy + 52}" text-anchor="end" class="mono" font-size="10.5" fill="{accent}">generate ↵</text>
  {''.join(tiles)}
  {placeholder}
  {new_img}
  <text x="{gx + 16}" y="{gy + gh - 12}" class="mono" font-size="10.5" fill="{MUTED}">8 images · upscale 4× · LUT Studio</text>
  <text x="{gx + gw - 16}" y="{gy + gh - 12}" text-anchor="end" class="mono" font-size="10.5" fill="{GREEN}">✓ backed up</text>""",
        defs="".join(defs),
        css=(
            ".ph{animation:ph 6s ease infinite}@keyframes ph{0%{opacity:0}6%,48%{opacity:1}56%,100%{opacity:0}}"
            ".img{animation:img 6s ease infinite}@keyframes img{0%,48%{opacity:0}58%,90%{opacity:1}100%{opacity:0}}"
            ".bar{transform-box:fill-box;transform-origin:left;animation:bar 6s cubic-bezier(.4,.1,.3,1) infinite}@keyframes bar{0%,6%{transform:scaleX(0)}48%,100%{transform:scaleX(1)}}"
            ".shim{animation:shim 1.3s linear infinite}@keyframes shim{from{transform:translateX(-90px)}to{transform:translateX(90px)}}"
            ".beam{animation:beam 2.4s ease-in-out infinite alternate}@keyframes beam{from{opacity:.15}to{opacity:.6}}"
        ),
    )


def card_think_saas():
    """Full-width card: an idea runs through the pipeline stages, then the
    generated tickets land on the board."""
    accent = "#818CF8"
    gx, gy, gw, gh = FX, FY, FPW, FPH
    stages = ["ideate", "validate", "blueprint", "flow", "tickets"]
    pw, step, sy = 68, 77, gy + 72  # stage pills
    out = [
        f'<rect x="{gx + 16}" y="{gy + 34}" width="{gw - 32}" height="28" rx="8" fill="{BG}" stroke="{BORDER}"/>'
        f'<text x="{gx + 28}" y="{gy + 52}" class="mono" font-size="11" fill="{TEXT}"><tspan fill="{accent}">›</tspan> a marketplace for local tutors<tspan fill="{PINK}" class="blink">▍</tspan></text>'
        f'<text x="{gx + gw - 28}" y="{gy + 52}" text-anchor="end" class="mono" font-size="10.5" fill="{accent}">run pipeline ↵</text>'
    ]
    for i, name in enumerate(stages):
        x = gx + 16 + i * step
        if i:
            out.append(f'<line x1="{x - step + pw}" y1="{sy + 10}" x2="{x}" y2="{sy + 10}" stroke="{accent}" stroke-opacity=".6" class="flow"/>')
        out.append(
            f'<rect x="{x + .5}" y="{sy + .5}" width="{pw - 1}" height="19" rx="9.5" fill="{BG}" stroke="{BORDER}"/>'
            f'<text x="{x + pw / 2}" y="{sy + 14}" text-anchor="middle" class="mono" font-size="10" fill="{DIM}">{name}</text>'
            f'<g class="st" style="animation-delay:{i * .45:.2f}s"><rect x="{x + .5}" y="{sy + .5}" width="{pw - 1}" height="19" rx="9.5" fill="{accent}" fill-opacity=".18" stroke="{accent}"/>'
            f'<text x="{x + pw / 2}" y="{sy + 14}" text-anchor="middle" class="mono" font-size="10" fill="{TEXT}">{name}</text></g>'
        )
    kinds = {"EPIC": VIOLET, "STORY": GREEN, "TASK": CYAN, "BUG": "#F87171"}
    cols = [
        ("backlog", [("EPIC", "TS-1", "Tutor marketplace"), ("STORY", "TS-14", "Booking calendar")]),
        ("in sprint", [("STORY", "TS-9", "Tutor profiles"), ("BUG", "TS-31", "Timezone drift")]),
        ("done", [("TASK", "TS-3", "Auth + roles"), ("TASK", "TS-12", "Stripe payouts")]),
    ]
    cw, cgap, ky = 118, 11, gy + 104
    k = 0
    for c, (head, tickets) in enumerate(cols):
        x = gx + 16 + c * (cw + cgap)
        out.append(f'<text x="{x}" y="{ky + 10}" class="mono" font-size="9.5" fill="{MUTED}">{head.upper()} <tspan fill="{DIM}">{len(tickets)}</tspan></text>')
        for r, (kind, key, title) in enumerate(tickets):
            y = ky + 18 + r * 30
            col = kinds[kind]
            out.append(
                f'<g class="tk" style="animation-delay:{2.4 + k * .25:.2f}s">'
                f'<rect x="{x + .5}" y="{y + .5}" width="{cw - 1}" height="25" rx="5" fill="{BG}" stroke="{BORDER}"/>'
                f'<rect x="{x + 1}" y="{y + 5}" width="2.5" height="16" rx="1.25" fill="{col}"/>'
                f'<text x="{x + 9}" y="{y + 10.5}" class="mono" font-size="8" fill="{col}">{kind} <tspan fill="{DIM}">· {key}</tspan></text>'
                f'<text x="{x + 9}" y="{y + 21}" class="mono" font-size="10" fill="{TEXT}">{esc(title)}</text></g>'
            )
            k += 1
    out.append(
        f'<text x="{gx + 16}" y="{gy + gh - 12}" class="mono" font-size="10.5" fill="{MUTED}">6 epics · 24 stories · 61 tasks</text>'
        f'<text x="{gx + gw - 16}" y="{gy + gh - 12}" text-anchor="end" class="mono" font-size="10.5" fill="{GREEN}">✓ sprint 1 planned</text>'
    )
    feature_card(
        "think-saas", "Think SaaS — an AI pipeline that turns a SaaS idea into a validated blueprint, flow maps and sprint-ready tickets",
        icon="lightbulb", accent=accent, accent2=CYAN, title=("Think ", "SaaS"), tagline="Idea to execution, orchestrated by AI",
        badge=("private beta", AMBER),
        lines=("Debate an idea with AI agents, score it on six",
               f'pillars, then get the <tspan fill="{accent}" font-weight="700">blueprint, flow and tickets</tspan>.'),
        checks=["agent debate", "kanban + sprints", "MCP IDE handoff"],
        link="private source · more on the portfolio ↗",
        chips=["Next.js", "NestJS", "BullMQ", "React Flow", "Postgres"],
        window=("Think SaaS / Pipeline", "score 82/100"),
        panel="".join(out),
        css=(
            ".st{opacity:0;animation:st 8s ease infinite both}@keyframes st{0%{opacity:0}6%,82%{opacity:1}92%,100%{opacity:0}}"
            ".tk{opacity:0;animation:tk 8s cubic-bezier(.2,.7,.2,1) infinite both}@keyframes tk{0%{opacity:0;transform:translateY(-6px)}6%,82%{opacity:1;transform:none}92%,100%{opacity:0}}"
        ),
    )


def card_calenvyx():
    """Full-width card: a week view where each Google account's events merge
    in, one account at a time."""
    accent = "#1DB386"
    gx, gy, gw, gh = FX, FY, FPW, FPH
    accounts = [("N", "#3B6FE0"), ("G", "#E39B0E"), ("S", "#EF6A2E")]
    blue, violet, amber, pink, teal, orange = "#3B6FE0", "#7C4DEB", "#E39B0E", "#E5486B", "#14A38B", "#EF6A2E"
    # (account, day 0-4, start hour, hours, title, colour)
    events = [
        *[(0, d, 9, .5, "", violet) for d in range(5)],
        (0, 0, 10, 1, "Q4 roadmap", blue), (0, 0, 15, 1, "Client sync", blue), (0, 1, 12.5, 1, "1:1 Jordan", blue),
        (0, 3, 13, 2, "Offsite", blue), (0, 1, 14, 1, "Sprint plan", violet), (0, 4, 11, 1, "Demo day", violet),
        (1, 0, 13, 1, "Lunch w/ Dad", pink), (1, 2, 14.5, 1, "Dentist", amber), (1, 4, 14, 1, "Yoga", teal),
        (2, 1, 11, 1, "Design crit", orange), (2, 2, 10.5, 1.5, "Workshop", orange),
    ]
    cx0, top, row = gx + 46, gy + 54, 20
    cw = (gx + gw - 16 - cx0) / 5
    out = []
    for i, (letter, col) in enumerate(accounts):
        ax = gx + 128 + i * 18
        out.append(
            f'<circle cx="{ax}" cy="{gy + 18}" r="7" fill="{col}" fill-opacity=".25"/>'
            f'<circle cx="{ax}" cy="{gy + 18}" r="7" fill="{col}" class="acc" style="animation-delay:{i * .9:.1f}s"/>'
            f'<text x="{ax}" y="{gy + 21}" text-anchor="middle" class="sans" font-size="8.5" font-weight="700" fill="#FFFFFF">{letter}</text>'
        )
    out.append(f'<rect x="{cx0 + cw:.1f}" y="{top - 22}" width="{cw:.1f}" height="{7 * row + 22}" fill="{accent}" fill-opacity=".06"/>')
    for d, (name, num) in enumerate([("MON", 30), ("TUE", 1), ("WED", 2), ("THU", 3), ("FRI", 4)]):
        mid = cx0 + cw * (d + .5)
        if d == 1:
            out.append(f'<circle cx="{mid + 15:.1f}" cy="{gy + 41}" r="7.5" fill="{accent}"/>')
        out.append(
            f'<text x="{mid - 4:.1f}" y="{gy + 44.5}" text-anchor="middle" class="mono" font-size="9" fill="{accent if d == 1 else MUTED}">{name}</text>'
            f'<text x="{mid + 15:.1f}" y="{gy + 44.5}" text-anchor="middle" class="sans" font-size="9.5" font-weight="700" fill="{TEXT}">{num}</text>'
        )
        if d:
            out.append(f'<line x1="{cx0 + cw * d:.1f}" y1="{top}" x2="{cx0 + cw * d:.1f}" y2="{top + 7 * row}" stroke="{BORDER}" stroke-opacity=".7"/>')
    for i, label in enumerate(["9", "10", "11", "12", "1", "2", "3"]):
        y = top + i * row
        out.append(
            f'<line x1="{cx0}" y1="{y}" x2="{gx + gw - 16}" y2="{y}" stroke="{BORDER}" stroke-opacity=".7"/>'
            f'<text x="{cx0 - 6}" y="{y + 3}" text-anchor="end" class="mono" font-size="8.5" fill="{DIM}">{label}</text>'
        )
    for a in range(len(accounts)):
        group = []
        for acc, d, start, hours, title, col in events:
            if acc != a:
                continue
            x, y = cx0 + d * cw + 2, top + (start - 9) * row + 1
            h = hours * row - 2
            group.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw - 4:.1f}" height="{h:.1f}" rx="3" fill="{col}" fill-opacity=".24"/>'
                f'<rect x="{x:.1f}" y="{y:.1f}" width="2.5" height="{h:.1f}" rx="1.25" fill="{col}"/>'
                + (f'<text x="{x + 6:.1f}" y="{y + 11:.1f}" class="sans" font-size="8.5" font-weight="600" fill="{TEXT}">{esc(title)}</text>' if title else "")
            )
        out.append(f'<g class="acc" style="animation-delay:{a * .9:.1f}s">{"".join(group)}</g>')
    ny = top + (10 + 40 / 60 - 9) * row
    out.append(
        f'<line x1="{cx0 + cw:.1f}" y1="{ny:.1f}" x2="{cx0 + 2 * cw:.1f}" y2="{ny:.1f}" stroke="#E5484D" stroke-width="1.5"/>'
        f'<circle cx="{cx0 + cw:.1f}" cy="{ny:.1f}" r="3" fill="#E5484D"/><circle cx="{cx0 + cw:.1f}" cy="{ny:.1f}" r="3" fill="#E5484D" class="pulse"/>'
        f'<text x="{gx + 16}" y="{gy + gh - 12}" class="mono" font-size="10.5" fill="{MUTED}">3 accounts · 6 calendars · 1 view</text>'
        f'<text x="{gx + gw - 16}" y="{gy + gh - 12}" text-anchor="end" class="mono" font-size="10.5" fill="{GREEN}">✓ works offline</text>'
    )
    feature_card(
        "calenvyx", "Calenvyx — a native macOS calendar that merges calendars from several Google accounts into one color-coded view",
        icon="calendar", accent=accent, accent2="#6EE7B7", title=("Calen", "vyx"), tagline="All your Google calendars in one view",
        badge=("open source · macOS", VIOLET),
        lines=("Every Google account, merged into one color-coded",
               f'Day / Week / Month / Year view — <tspan fill="{accent}" font-weight="700">native, no server</tspan>.'),
        checks=["Keychain tokens", "offline cache", "native reminders"],
        link="github.com/MohamedWaelBishr/calenvyx ↗",
        chips=["Rust", "Tauri 2", "React 19", "SQLite", "Google OAuth"],
        window=("Calenvyx", "synced just now"),
        panel="".join(out),
        css=".acc{opacity:0;animation:acc 8s ease infinite both}@keyframes acc{0%{opacity:0;transform:translateY(3px)}6%,85%{opacity:1;transform:none}95%,100%{opacity:0}}",
    )


def card_skyfall():
    """Full-width card: real frames of the game's River of Time, all shot from the
    same spot. Each age opens as a circle growing out of the kayak, as in the game.

    A frame's label sits inside its clipped group, so picture and text always
    change together. Reduced motion hides the ages and leaves the first frame."""
    accent = "#FF7A3D"
    gx, gy, gw, gh = FX, FY, FPW, FPH
    top, ih = gy + 36, gh - 36
    frames = [  # (file, age 1-8, name in the game)
        ("1-first-forest", 1, "The First Forest"), ("3-atlantis", 3, "Atlantis"), ("4-blossom-kingdom", 4, "The Blossom Kingdom"),
        ("6-megacity", 6, "The Megacity"), ("8-last-moment", 8, "The Last Moment"),
    ]
    slot, grow = 3.4, 1.1  # seconds per age, and how long the circle takes to open
    total = slot * len(frames)
    bx, by, far = gx + gw / 2, top + ih * .69, 250  # tip of the bow; far reaches past every corner

    def scene(i):
        _, age, name = frames[i]
        w = len(name) * 6.7 + 20
        dots = "".join(
            f'<circle cx="{gx + gw - 88 + n * 10}" cy="{gy + gh - 19}" r="{3 if n + 1 == age else 2}" fill="{accent if n + 1 == age else "#FFFFFF"}" fill-opacity="{1 if n + 1 == age else .5}"/>'
            for n in range(8)
        )
        return (
            f'<use href="#drawn"/><use href="#f{i}"/>'
            f'<rect x="{gx + 12}" y="{gy + gh - 30}" width="{w:.0f}" height="22" rx="11" fill="{BG}" fill-opacity=".78"/>'
            f'<text x="{gx + 12 + w / 2:.1f}" y="{gy + gh - 15}" text-anchor="middle" class="mono" font-size="11" fill="{TEXT}">{esc(name)}</text>'
            f'<rect x="{gx + gw - 98}" y="{gy + gh - 30}" width="90" height="22" rx="11" fill="{BG}" fill-opacity=".78"/>{dots}'
        )

    images, ages = [], []
    clips = [f'<clipPath id="view"><rect x="{gx}" y="{top}" width="{gw}" height="{ih}"/></clipPath>']  # keeps the rim off the title bar
    for i, (name, _, _) in enumerate(frames):
        images.append(picture(f"f{i}", f"skyfall/{name}.webp", gx, top, gw, ih))
    # the last step opens the first age again, so the loop has no jump
    for step in range(1, len(frames) + 1):
        end = step * slot / total
        start = end - grow / total
        times = f"0;{start:.4f};{end:.4f}" + ("" if end == 1 else ";1")
        vals = f"0;0;{far}" + ("" if end == 1 else f";{far}")
        splines = "0 0 1 1;.5 0 .3 1" + ("" if end == 1 else ";0 0 1 1")
        anim = (
            f'<animate attributeName="r" values="{vals}" keyTimes="{times}" calcMode="spline" keySplines="{splines}" '
            f'dur="{total:.1f}s" repeatCount="indefinite"/>'
        )
        clips.append(f'<clipPath id="a{step}"><circle cx="{bx:.0f}" cy="{by:.0f}" r="0">{anim}</circle></clipPath>')
        ages.append(
            f'<g class="age"><g clip-path="url(#a{step})">{scene(step % len(frames))}</g>'
            f'<g clip-path="url(#view)"><circle cx="{bx:.0f}" cy="{by:.0f}" r="0" stroke="#FFE3C2" stroke-opacity=".85" stroke-width="2.5">{anim}</circle></g></g>'
        )
    # drawn stand-in under every frame, seen only where a viewer refuses embedded pictures
    sea = top + ih * .56
    drawn = (
        f'<g id="drawn"><rect x="{gx}" y="{top}" width="{gw}" height="{ih}" fill="#B9C8C4"/>'
        f'<path d="M{gx + 200} {sea:.0f}l32-92 18 60 14-46 28 78z" fill="#6F8481"/>'
        f'<rect x="{gx}" y="{sea:.0f}" width="{gw}" height="{ih}" fill="#1F7F6E"/>'
        f'<path d="M{bx:.0f} {by:.0f}l56 {gy + gh - by:.0f}h-112z" fill="{accent}"/></g>'
    )
    feature_card(
        "skyfall-rivers", "SKYFALL: Rivers Above the Clouds — an endless first-person kayaking game in the browser, where each waterfall on the River of Time leads to a new age",
        icon="kayak", accent=accent, accent2="#FFC46B", title=("SKY", "FALL"), tagline="Rivers Above the Clouds",
        badge=("live · play in browser", GREEN),
        lines=("An endless first-person kayaking game. Ride the",
               f'<tspan fill="{accent}" font-weight="700">River of Time</tspan>: each waterfall leads to a new age.'),
        checks=["no install", "8 ages", "12 creature species"],
        link="skyfall-rivers.vercel.app ↗",
        chips=["Three.js", "TypeScript", "WebGL 2", "GLSL", "Web Audio"],
        window=("SKYFALL", "River of Time"),
        defs=drawn + "".join(images + clips),
        panel=scene(0) + "".join(ages),
        css="@media (prefers-reduced-motion:reduce){.age{display:none}}",
    )


def card_crownfall():
    """Full-width card: three cards on the game's own table, each turning over to
    show a second monster and back. The faces are captured from the live game.

    At rest the first three faces are up, so reduced motion shows them still."""
    accent = "#E0B052"
    gx, gy, gw, gh = FX, FY, FPW, FPH
    top, ih = gy + 36, gh - 36
    pairs = [("solvyr", "glacier-kraken"), ("nymora", "infernal-lion"), ("vexil", "ashen-phoenix")]
    w, h, gap = 102, 143, 14
    x0, y0 = gx + (gw - 3 * w - 2 * gap) / 2, top + (ih - h) / 2
    defs, out = [picture("table", "crownfall/table.webp", gx, top, gw, ih)], []
    defs.append(
        f'<radialGradient id="shade"><stop offset=".35" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}" stop-opacity=".45"/></radialGradient>'
        f'<clipPath id="edge"><rect width="{w}" height="{h}" rx="4.5"/></clipPath>'
        + picture("back", "crownfall/back.webp", 0, 0, w, h)
    )
    # the plain shapes under the pictures are seen only where a viewer refuses embedded pictures
    out.append(
        f'<rect x="{gx}" y="{top}" width="{gw}" height="{ih}" fill="#0B2A22"/><use href="#table"/>'
        f'<rect x="{gx}" y="{top}" width="{gw}" height="{ih}" fill="url(#shade)"/>'
    )
    for i, names in enumerate(pairs):
        layers = ""
        for cls, pid, paper in (("fa", names[0], "#EADFC4"), ("fb", names[1], "#EADFC4"), ("bk", "back", "#14463A")):
            if pid != "back":
                defs.append(picture(pid, f"crownfall/{pid}.webp", 0, 0, w, h))
            layers += (
                f'<g class="{cls}" style="animation-delay:{i * .16:.2f}s"><rect y="5" width="{w}" height="{h}" rx="6" fill="#000000" fill-opacity=".45"/><g clip-path="url(#edge)">'
                f'<rect width="{w}" height="{h}" fill="{paper}"/><use href="#{pid}"/></g></g>'
            )
        out.append(
            f'<g transform="translate({x0 + i * (w + gap):.1f} {y0:.1f})"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="4" fill="#000000" fill-opacity=".25" stroke="#C8994A" stroke-opacity=".7"/>{layers}'
            f'<rect x="-1.5" y="-1.5" width="{w + 3}" height="{h + 3}" rx="6" stroke="#FFD66B" stroke-width="2.5" class="lit" style="animation-delay:{i * .16:.2f}s"/></g>'
        )
    feature_card(
        "crownfall", "Crownfall — a fantasy card duel in the browser with 60 cards and 8 champions, where monsters can be summoned, fused and evolved",
        icon="crown", accent=accent, accent2="#FFE9B0", title=("Crown", "fall"), tagline="A card duel under a total eclipse",
        badge=("live · play in browser", GREEN),
        lines=("Summon, fuse and evolve monsters in a duel against",
               f'the computer, with <tspan fill="{accent}" font-weight="700">60 cards and 8 champions</tspan>.'),
        checks=["no account", "deck builder", "short lessons"],
        link="crownfall-sage.vercel.app ↗",
        chips=["Three.js", "React 19", "TypeScript", "Zustand", "GLSL"],
        window=("Crownfall", "8000 LP"),
        defs="".join(defs),
        panel="".join(out),
        # a turn is four quarter-steps: face closes, back opens, back closes, other face opens
        css=".fa,.fb,.bk{transform-box:fill-box;transform-origin:center;animation:12s ease-in-out infinite}"
            ".fb,.bk{transform:scaleX(0)}.lit{opacity:0;animation:lit 12s ease-in-out infinite}"
            ".fa{animation-name:fa}.fb{animation-name:fb}.bk{animation-name:bk}"
            "@keyframes fa{0%,38%{transform:scaleX(1)}41%,97%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
            "@keyframes bk{0%,41%{transform:scaleX(0)}44%,47%{transform:scaleX(1)}50%,88%{transform:scaleX(0)}91%,94%{transform:scaleX(1)}97%,100%{transform:scaleX(0)}}"
            "@keyframes fb{0%,50%{transform:scaleX(0)}53%,85%{transform:scaleX(1)}88%,100%{transform:scaleX(0)}}"
            "@keyframes lit{0%{opacity:.9}8%,52%{opacity:0}54%{opacity:.9}62%,99%{opacity:0}100%{opacity:.9}}",
    )


# ── stack ─────────────────────────────────────────────────────────────────
VENDOR = OUT / "vendor"


def koboyo(slug, x, y, w, h, color, extra=""):
    """Hand-drawn icon from koboyo.com/icons (free for commercial use, no
    attribution required), cached in assets/vendor/koboyo and inlined as a
    nested <svg> so it can take any palette colour. The files are plain
    filled paths, so they inherit the fill set here."""
    path = VENDOR / "koboyo" / f"{slug}.svg"
    if not path.exists():
        req = urllib.request.Request(f"https://koboyo.com/icons/svg/{slug}.svg", headers={"User-Agent": "profile-readme-build"})
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    src = path.read_text()
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    inner = src[src.index(">", src.index("<svg")) + 1 : src.rindex("</svg>")]
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}" fill="{color}"{extra}>{inner}</svg>'


def picture(pid, file, x, y, w, h):
    """A picture from assets/vendor, embedded so the card needs no other request."""
    data = base64.b64encode((VENDOR / file).read_bytes()).decode()
    return f'<image id="{pid}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="data:image/webp;base64,{data}"/>'


def skillicons(row, ids):
    """Skill icon strip from skillicons.dev, cached in assets/vendor so the
    build is repeatable offline and the README never depends on that host.
    Element ids are prefixed per row so nested strips cannot collide."""
    path = VENDOR / f"skillicons-{row}.svg"
    if not path.exists():
        url = f"https://skillicons.dev/icons?i={','.join(ids)}&perline={len(ids)}"
        VENDOR.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-build"})  # default UA gets a 403
        path.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    src = path.read_text()
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    inner = src[src.index(">", src.index("<svg")) + 1 : src.rindex("</svg>")]
    inner = re.sub(r'id="([^"]+)"', rf'id="{row}-\1"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", rf"url(#{row}-\1)", inner)
    inner = re.sub(r'href="#([^"]+)"', rf'href="#{row}-\1"', inner)
    return vb, inner


def stack():
    W = 880
    icon_rows = [
        ("frontend", ["ts", "js", "react", "nextjs", "redux", "tailwind", "sass", "html", "css", "angular"]),
        ("backend", ["nodejs", "nestjs", "express", "postgres", "mysql", "mongodb", "redis", "supabase", "python"]),
        ("delivery", ["git", "githubactions", "docker", "jest", "vercel", "figma", "vscode", "threejs"]),
    ]
    chip_rows = [
        ("ui_motion", [("shadcn/ui", TEXT), ("Radix", TEXT), ("Framer Motion", VIOLET), ("React Native", CYAN), ("Chakra UI", GREEN)]),
        ("ai_tooling", [("Claude", "#D97757"), ("Anthropic API", TEXT), ("OpenAI API", TEXT), ("MCP servers", CYAN), ("Raycast", "#FF6363")]),
    ]
    top, step, ix = 64, 58, 196
    rows = []
    for i, (key, ids) in enumerate(icon_rows):
        y = top + i * step
        vb, inner = skillicons(key, ids)
        vw, vh = map(float, vb.split()[2:])
        h = 40
        rows.append(
            f'<g class="up" style="animation-delay:{.2 + i * .12:.2f}s">'
            f'<text x="28" y="{y + 26}" class="mono" font-size="14"><tspan fill="{CYAN}">{key}</tspan><tspan fill="{MUTED}">:</tspan></text>'
            f'<svg x="{ix}" y="{y}" width="{vw * h / vh:.1f}" height="{h}" viewBox="{vb}">{inner}</svg></g>'
        )
    for j, (key, chips) in enumerate(chip_rows):
        i = len(icon_rows) + j
        y = top + i * step
        out, x = [], ix
        for name, col in chips:
            w = len(name) * 7.8 + 34
            out.append(
                f'<rect x="{x + .5}" y="{y + 6.5}" width="{w:.0f}" height="28" rx="14" fill="{SURFACE}" stroke="{BORDER}"/>'
                f'<circle cx="{x + 15}" cy="{y + 20.5}" r="4" fill="{col}"/>'
                f'<text x="{x + 26}" y="{y + 25}" class="mono" font-size="12.5" fill="{TEXT}">{esc(name)}</text>'
            )
            x += w + 8
        rows.append(
            f'<g class="up" style="animation-delay:{.2 + i * .12:.2f}s">'
            f'<text x="28" y="{y + 26}" class="mono" font-size="14"><tspan fill="{CYAN}">{key}</tspan><tspan fill="{MUTED}">:</tspan></text>'
            f'{"".join(out)}</g>'
        )
    H = top + (len(icon_rows) + len(chip_rows)) * step + 6
    body = f"""
<defs>{GRAD_DEFS}</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="{BG}" stroke="{BORDER}"/>
{chrome(W, "~/profile/stack.yaml")}
<line x1="{ix - 20.5}" y1="52" x2="{ix - 20.5}" y2="{H - 14}" stroke="{BORDER}"/>
{''.join(rows)}"""
    write("stack.svg", svg(W, H, "Stack — frontend: TypeScript, JavaScript, React, Next.js, Redux, Tailwind, Sass, HTML, CSS, Angular; backend: Node.js, NestJS, Express, PostgreSQL, MySQL, MongoDB, Redis, Supabase, Python; delivery: Git, GitHub Actions, Docker, Jest, Vercel, Figma, VS Code, Three.js; UI and motion: shadcn/ui, Radix, Framer Motion, React Native, Chakra UI; AI tooling: Claude, Anthropic API, OpenAI API, MCP servers, Raycast", body))


# ── section headers ───────────────────────────────────────────────────────
def section_headers():
    """Dark title bars, so the README reads dark on GitHub's light theme too."""
    sections = [
        ("about", "About", "~/about.md", "teacher-laptop"),
        ("now", "Right now", "~/now.ts", "coffee-mug"),
        ("stack", "Stack", "~/stack.yaml", "layers"),
        ("work", "Selected work", "~/projects/*", "briefcase"),
        ("ship", "How I ship", "~/Makefile", "deploy-rocket"),
        ("telemetry", "Telemetry", "~/.github/stats", "chart"),
    ]
    W, H = 880, 64
    css = """
.scan{animation:scan 5s cubic-bezier(.6,0,.4,1) infinite;transform-box:view-box}
@keyframes scan{from{transform:translateX(-240px)}to{transform:translateX(900px)}}
"""
    for i, (slug, title, path, icon) in enumerate(sections, 1):
        body = f"""
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect x="0" y="{H - 2}" width="200" height="2" fill="url(#g)" class="scan"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" stroke="{BORDER}"/>
{koboyo(icon, 18, 15, 34, 34, CYAN)}
<text x="64" y="38" class="mono" font-size="14" font-weight="700" fill="{CYAN}">{i:02d}</text>
<text x="94" y="38" class="mono" font-size="14" fill="{MUTED}">/</text>
<text x="110" y="40" class="sans" font-size="24" font-weight="800" letter-spacing="-.4" fill="{TEXT}">{esc(title)}</text>
<text x="{W - 22}" y="38" text-anchor="end" class="mono" font-size="13" fill="{MUTED}">{esc(path)}</text>"""
        write(f"headers/{slug}.svg", svg(W, H, f"{i:02d} — {title}", body, css))


# ── about.md ──────────────────────────────────────────────────────────────
def about():
    """The About copy as a dark panel. The README keeps the full text in alt."""
    import textwrap
    W = 880
    blocks = [
        ("now", CYAN, "Real-time financial dashboards at **Octane**: transaction monitoring, risk assessment, analytics that update while you watch. A dropped frame or a mislabeled axis costs someone money, so I own both halves: the render path and the pixel."),
        ("before", VIOLET, "Full-stack at **Everest Minds**, shipping process-automation tools and cross-platform healthcare apps with React, NestJS, Angular, React Native, MySQL and MongoDB. Features owned end to end, design through deploy."),
        ("origin", GREEN, "Biomedical and telecom field ops: complex hardware, compliance, real consequences. That's where I learned most bugs are systems problems wearing a code costume."),
    ]

    def line_svg(x, y, line):
        parts = line.replace("\u00a0", " ").split("**")
        spans = "".join(
            f'<tspan font-weight="700" fill="{TEXT}">{esc(t)}</tspan>' if k % 2 else esc(t) for k, t in enumerate(parts)
        )
        return f'<text x="{x}" y="{y}" class="sans" font-size="15" fill="{TEXT}" fill-opacity=".86">{spans}</text>'

    y, lh, tx = 120, 23, 128
    out = []
    for i, (key, col, txt) in enumerate(blocks):
        # keep bold names on one line by joining their words before wrapping
        lines = textwrap.wrap(txt.replace("Everest Minds", "Everest\u00a0Minds"), 84)
        top = y
        rows = "".join(line_svg(tx, y + k * lh, l) for k, l in enumerate(lines))
        y += len(lines) * lh
        out.append(
            f'<g class="up" style="animation-delay:{.5 + i * .25:.2f}s">'
            f'<rect x="28" y="{top - 15}" width="3" height="{y - top - 2}" rx="1.5" fill="{col}"/>'
            f'<text x="42" y="{top}" class="mono" font-size="13" fill="{col}">{key}</text>{rows}</g>'
        )
        y += 18
    H = y + 6
    body = f"""
<defs>{GRAD_DEFS}</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="{BG}" stroke="{BORDER}"/>
{chrome(W, "~/profile/about.md — preview")}
<text x="28" y="84" class="sans up" style="animation-delay:.2s" font-size="24" font-weight="800" letter-spacing="-.4" fill="url(#brand)">I build the screens where decisions get made.</text>
{''.join(out)}"""
    write("about.svg", svg(W, H, "About — I build the screens where decisions get made.", body))


# ── footer ────────────────────────────────────────────────────────────────
def footer():
    W, H = 880, 150
    body = f"""
<defs>{GRAD_DEFS}<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter></defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<circle cx="760" cy="150" r="120" fill="{VIOLET}" fill-opacity=".14" filter="url(#blur)"/>
<circle cx="120" cy="0" r="110" fill="{CYAN}" fill-opacity=".12" filter="url(#blur)"/>
<g class="float">{koboyo("handshake", 690, 30, 156, 90, VIOLET, ' fill-opacity=".85"')}</g>
<text x="32" y="46" class="mono" font-size="14" fill="{TEXT}"><tspan fill="{GREEN}">➜</tspan> <tspan fill="{CYAN}">~/profile</tspan> echo $NEXT</text>
<text x="32" y="88" class="sans up" style="animation-delay:.4s" font-size="26" font-weight="800" letter-spacing="-.5" fill="url(#brand)">Let's build something people actually use.</text>
<text x="32" y="122" class="mono fade" style="animation-delay:.9s" font-size="13" fill="{MUTED}">mohamedwaelbishr@gmail.com <tspan fill="{DIM}">·</tspan> process exited with code <tspan fill="{GREEN}">0</tspan> <tspan fill="{CYAN}" class="blink">▍</tspan></text>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" stroke="{BORDER}"/>"""
    css = ".float{animation:float 4s ease-in-out infinite alternate}@keyframes float{to{transform:translateY(-6px)}}"
    write("footer.svg", svg(W, H, "Let's build something people actually use — mohamedwaelbishr@gmail.com", body, css))


if __name__ == "__main__":
    print("building assets/")
    hero()
    now_editor()
    pipeline()
    stack()
    card_open_gebra()
    card_image_studio()
    card_chronoflow()
    card_mocklyst()
    card_teacher()
    card_azooz()
    card_raycast()
    card_turbo_select()
    card_think_saas()
    card_calenvyx()
    card_skyfall()
    card_crownfall()
    section_headers()
    about()
    footer()
