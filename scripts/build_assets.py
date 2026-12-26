"""Builds the animated SVG panels used in the profile README.

    pip install fonttools brotli uharfbuzz
    python scripts/build_assets.py

Text is converted to outlines because GitHub blocks web fonts inside images.
Motion is plain CSS and switches off when the visitor prefers reduced motion.
"""
import io
import math
import random
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"

NIGHT, DEEP, BEAM, CYAN, PALE = "#020A1C", "#062A6B", "#0B6BD3", "#4FC0EA", "#D8F3FA"
MUTED, SIGNAL = "#9DBFE0", "#FFB65C"
ARCH_ALT = ("Architecture of the claim triage agent. A claim passes intake checks, the agent, a safety review and becomes a report. The agent calls past claims, a repair cost table and a policy coverage table. Claims can be rejected at intake or blocked at the safety review.")
W = 1200


class Face:
    def __init__(self, weight):
        self.tt = TTFont(HERE / f"fonts/familjen-grotesk-latin-{weight}-normal.woff2")
        self.tt.flavor = None
        buf = io.BytesIO()
        self.tt.save(buf)
        self.hb = hb.Font(hb.Face(buf.getvalue()))
        self.upem = self.tt["head"].unitsPerEm
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        return list(zip(buf.glyph_infos, buf.glyph_positions))


FACES = {w: Face(w) for w in (400, 500, 700)}


def width(text, size, weight=500):
    f = FACES[weight]
    return sum(p.x_advance for _, p in f.shape(text)) * size / f.upem


def text(s, x, y, size, fill=PALE, weight=500, anchor="start", extra=""):
    f = FACES[weight]
    k = size / f.upem
    if anchor != "start":
        x -= width(s, size, weight) * (0.5 if anchor == "middle" else 1)
    pen = SVGPathPen(f.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for info, pos in f.shape(s):
        f.glyphs[f.order[info.codepoint]].draw(
            TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y)))
        x += pos.x_advance * k
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


def panel(name, h, alt, css, body, glow=(1010, 150, 620), w=W):
    gx, gy, gr = glow
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}">
<title>{alt}</title>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset=".15" stop-color="{NIGHT}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{CYAN}" stop-opacity=".42"/><stop offset=".12" stop-color="{CYAN}" stop-opacity=".4"/><stop offset=".35" stop-color="#2C93DE" stop-opacity=".32"/><stop offset=".65" stop-color="{BEAM}" stop-opacity=".16"/><stop offset=".85" stop-color="{BEAM}" stop-opacity=".04"/><stop offset="1" stop-color="{BEAM}" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="24"/></clipPath>
</defs>
<style>
.glow{{animation:drift 16s ease-in-out infinite alternate}}
@keyframes drift{{to{{transform:translate(-90px,50px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#bg)"/>
<g class="glow"><ellipse cx="{gx}" cy="{gy}" rx="{gr}" ry="{gr * .55:.0f}" fill="url(#glow)" transform="rotate(-38 {gx} {gy})"/></g>
{body}
</g></svg>'''
    (OUT / f"{name}.svg").write_text(svg)


def project(name, alt, css, lines, sub, diagram, shift, k=1):
    """Writes the wide panel, and a phone version with the diagram under the text."""
    panel(name, 400, alt, css, heading(lines, sub) + diagram)
    top = 92 + 60 * len(lines) + 38 * len(sub) - 14
    small = f'<g transform="translate({shift} {top}) scale({k})">{diagram}</g>'
    panel(f"{name}-mobile", round(top + 384 * k), alt, css, heading(lines, sub, x=40) + small, (470, top + 170, 460), 640)


def heading(lines, sub, y=92, x=56):
    out = []
    for line in lines:
        out.append(text(line, x, y, 58, weight=700))
        y += 60
    y += 4
    for line in sub:
        out.append(text(line, x, y, 28, MUTED, 400))
        y += 38
    return "".join(out)


def hero(phone=False):
    """Scattered inputs cross the panel and settle into a dot-matrix tick."""
    rnd = random.Random(7)
    cols, rows, gap, x0, y0 = (12, 10, 40, 100, 446) if phone else (12, 10, 36, 742, 84)
    ticks = {(1, 5), (2, 6), (3, 7), (4, 8), (5, 7), (6, 6), (7, 5), (8, 4), (9, 3), (10, 2),
             (1, 4), (2, 5), (3, 6), (4, 7), (5, 6), (6, 5), (7, 4), (8, 3), (9, 2), (10, 1)}
    dots = []
    for c in range(cols):
        for r in range(rows):
            x, y, on = x0 + c * gap, y0 + r * gap, (c, r) in ticks
            sx, sy = (rnd.uniform(30, 610), rnd.uniform(420, 830)) if phone else (rnd.uniform(30, 700), rnd.uniform(422, 474))
            style = f"--x:{sx - x:.0f}px;--y:{sy - y:.0f}px;animation-delay:{c * .09 + rnd.random() * .5:.2f}s"
            dot = f'<circle class="{"on" if on else "off"}" cx="{x}" cy="{y}" r="{11 if on else 4.5}" fill="{PALE if on else CYAN}" {"" if on else "opacity=%s.55%s" % (chr(34), chr(34))}/>'
            dots.append(f'<g class="p" style="{style}">{dot}</g>')
    css = '''
.p{animation:settle 13s cubic-bezier(.6,0,.2,1) infinite both}
@keyframes settle{0%{transform:translate(var(--x),var(--y));opacity:0}7%{transform:translate(var(--x),var(--y));opacity:.8}36%,86%{transform:none;opacity:1}94%,100%{transform:none;opacity:0}}
.on{transform-box:fill-box;transform-origin:center;animation:grow 13s ease-out infinite both}
@keyframes grow{0%,37%{transform:scale(.42)}44%,100%{transform:none}}'''
    body = "".join(dots)
    x = 40 if phone else 54
    body += text("Ariel Núñez", x, 156, 106 if phone else 112, weight=700)
    body += text("Valencia", x, 262, 106 if phone else 112, weight=700)
    body += text("I design and build AI systems that turn", x + 4, 330, 30.5 if phone else 32, MUTED, 400)
    body += text("messy input into a decision you can check.", x + 4, 371, 30.5 if phone else 32, MUTED, 400)
    panel("hero-mobile" if phone else "hero", 862 if phone else 494, "Ariel Núñez Valencia. I design and build AI systems that turn messy input into a decision you can check.",
          css, body, (430, 620, 560) if phone else (960, 250, 760), 640 if phone else W)


def claim():
    cx, cy, r, T = 715, 205, 100, 12
    pt = lambda deg, rad=r: (cx + rad * math.cos(math.radians(deg)), cy + rad * math.sin(math.radians(deg)))
    ax, ay = pt(30)
    css = f'''
.orbit{{transform-origin:{cx}px {cy}px;animation:spin 3s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.hit{{animation:hit {T}s linear infinite both}}
@keyframes hit{{0%{{opacity:0}}3%,13%{{opacity:1}}18%,100%{{opacity:0}}}}
.done{{animation:done {T}s linear infinite both}}
@keyframes done{{0%,76%{{opacity:0}}80%,97%{{opacity:1}}100%{{opacity:0}}}}'''
    b = ""
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CYAN}" stroke-opacity=".4" stroke-width="3"/>'
    tools = ["Similar past claims", "Repair cost", "Policy coverage"]
    for i, label in enumerate(tools):
        y = 82 + i * 66
        curve = f"M{ax:.0f} {ay:.0f}C{ax + 60:.0f} {ay:.0f} {ax + 40:.0f} {y} 892 {y}"
        delay = f'style="animation-delay:{i * 3 + .9}s"'
        b += f'<path d="{curve}" fill="none" stroke="{CYAN}" stroke-opacity=".28" stroke-width="2.5"/>'
        b += text(label, 916, y + 9, 28, MUTED)
        b += f'<g class="hit" {delay}><path d="{curve}" fill="none" stroke="{PALE}" stroke-width="4"/><circle cx="892" cy="{y}" r="8" fill="{PALE}"/>{text(label, 916, y + 9, 28, "#fff")}</g>'
    b += f'<g class="orbit"><path d="M{pt(-165)[0]:.1f} {pt(-165)[1]:.1f}A{r} {r} 0 0 1 {cx} {cy - r}" fill="none" stroke="{PALE}" stroke-width="5" stroke-linecap="round" stroke-opacity=".75"/><circle cx="{cx}" cy="{cy - r}" r="11" fill="#fff"/></g>'
    for deg in (-90, 30, 150):
        x, y = pt(deg)
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{CYAN}"/>'
    b += text("Reason", cx, cy - r - 24, 28, anchor="middle")
    b += text("Act", ax + 6, ay + 42, 28)
    ox, oy = pt(150)
    b += text("Observe", ox - 2, oy + 42, 28, anchor="end")
    final = lambda c: text("Safety review, then", 916, 318, 28, c) + text("the report", 916, 352, 28, c)
    b += final(MUTED)
    b += f'<g class="done"><circle cx="892" cy="309" r="8" fill="{SIGNAL}"/>{final(SIGNAL)}</g>'
    project("claim-triage-agent", "Claim Triage Agent. A reason, act, observe loop calls three tools, then a safety review runs before the report.", css, ["Claim Triage", "Agent"], ["Reads the text, photos and PDF", "of an insurance claim, checks", "the facts, then explains itself."], b, -458, 0.93)


def architecture():
    """One claim travels through the system described in the README."""
    T, y, bh = 13, 128, 84
    css = f'''
.pk{{animation:go {T}s ease-in-out infinite both}}
@keyframes go{{0%{{transform:translateX(0);opacity:0}}3%{{opacity:1}}9%,14%{{transform:translateX(222px)}}21%,62%{{transform:translateX(472px)}}69%,75%{{transform:translateX(722px)}}82%,95%{{transform:translateX(944px);opacity:1}}100%{{transform:translateX(944px);opacity:0}}}}
.call{{animation:call {T}s linear infinite both}}
@keyframes call{{0%{{opacity:0}}2%,10%{{opacity:1}}13%,100%{{opacity:0}}}}'''
    b = f'<path d="M190 {y}H1010" stroke="{CYAN}" stroke-opacity=".6" stroke-width="3"/>'
    for cx, word, why in ((350, "Rejected", "before the agent runs"), (850, "Blocked", "if it still fails")):
        b += f'<path d="M{cx} {y + bh / 2}V226" stroke="{SIGNAL}" stroke-width="3" stroke-dasharray="6 6"/>'
        b += text(word, cx, 256, 28, SIGNAL, 700, "middle") + text(why, cx, 288, 24, MUTED, 400, "middle")
    for i, (cx, a, c) in enumerate(((300, "Past claims", "semantic search"), (600, "Repair cost", "fixed table"), (900, "Policy coverage", "fixed table"))):
        d = f"M600 {y + bh / 2}C600 330 {cx} 300 {cx} 372"
        box = lambda col, wd: f'<rect x="{cx - 130}" y="372" width="260" height="92" rx="12" fill="{NIGHT}" fill-opacity=".7" stroke="{col}" stroke-width="{wd}"/>'
        b += f'<path d="{d}" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-width="3"/>' + box(BEAM, 2)
        b += f'<g class="call" style="animation-delay:{2.9 + i * 1.65:.2f}s"><path d="{d}" fill="none" stroke="{PALE}" stroke-width="4"/>{box(PALE, 4)}</g>'
        b += text(a, cx, 412, 28, anchor="middle") + text(c, cx, 444, 24, MUTED, 400, "middle")
    for x, w, a in ((56, 144, "Claim"), (250, 200, "Intake checks"), (500, 200, "Agent"), (750, 200, "Safety review"), (1000, 144, "Report")):
        b += f'<rect x="{x}" y="{y - bh / 2}" width="{w}" height="{bh}" rx="12" fill="{DEEP}" stroke="{CYAN}" stroke-width="3"/>'
        b += text(a, x + w / 2, y + 10, 28, weight=700, anchor="middle")
    b += f'<circle class="pk" cx="128" cy="{y - bh / 2}" r="12" fill="#fff"/>'
    panel("architecture", 500, ARCH_ALT, css, b, (1000, 120, 600))


def architecture_phone():
    T, cx = 13, 176
    ys = (84, 224, 434, 644, 784)
    hop = [y - ys[0] for y in ys]
    css = f'''
.pk{{animation:go {T}s ease-in-out infinite both}}
@keyframes go{{0%{{transform:none;opacity:0}}3%{{opacity:1}}9%,14%{{transform:translateY({hop[1]}px)}}21%,62%{{transform:translateY({hop[2]}px)}}69%,75%{{transform:translateY({hop[3]}px)}}82%,95%{{transform:translateY({hop[4]}px);opacity:1}}100%{{transform:translateY({hop[4]}px);opacity:0}}}}
.call{{animation:call {T}s linear infinite both}}
@keyframes call{{0%{{opacity:0}}2%,10%{{opacity:1}}13%,100%{{opacity:0}}}}'''
    b = f'<path d="M{cx} {ys[0]}V{ys[-1]}" stroke="{CYAN}" stroke-opacity=".6" stroke-width="3"/>'
    for y, word, why in ((ys[1], "Rejected", "before the agent runs"), (ys[3], "Blocked", "if it still fails")):
        b += f'<path d="M302 {y}H346" stroke="{SIGNAL}" stroke-width="3" stroke-dasharray="6 6"/>'
        b += text(word, 362, y - 2, 30, SIGNAL, 700) + text(why, 362, y + 30, 25, MUTED, 400)
    for i, (y, a, c) in enumerate(((334, "Past claims", "semantic search"), (434, "Repair cost", "fixed table"), (534, "Policy coverage", "fixed table"))):
        d = f"M302 {ys[2]}C340 {ys[2]} 330 {y} 368 {y}"
        box = lambda col, wd: f'<rect x="368" y="{y - 42}" width="236" height="84" rx="12" fill="{NIGHT}" fill-opacity=".7" stroke="{col}" stroke-width="{wd}"/>'
        b += f'<path d="{d}" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-width="3"/>' + box(BEAM, 2)
        b += f'<g class="call" style="animation-delay:{2.9 + i * 1.65:.2f}s"><path d="{d}" fill="none" stroke="{PALE}" stroke-width="4"/>{box(PALE, 4)}</g>'
        b += text(a, 486, y - 4, 29, anchor="middle") + text(c, 486, y + 27, 25, MUTED, 400, "middle")
    for y, a in zip(ys, ("Claim", "Intake checks", "Agent", "Safety review", "Report")):
        b += f'<rect x="50" y="{y - 42}" width="252" height="84" rx="12" fill="{DEEP}" stroke="{CYAN}" stroke-width="3"/>'
        b += text(a, cx, y + 11, 32, weight=700, anchor="middle")
    b += f'<circle class="pk" cx="50" cy="{ys[0]}" r="13" fill="#fff"/>'
    panel("architecture-mobile", 868, ARCH_ALT, css, b, (480, 430, 480), 640)


def clinical():
    T, bx, scale = 11, 850, 500
    X = lambda p: bx + p * scale
    rows = [("Prior admissions", .16), ("Discharge destination", .13), ("Medication changes", .09), ("Time in hospital", -.03)]
    css = f'''
.up,.down{{transform-box:fill-box;transform-origin:left;animation:bar {T}s cubic-bezier(.3,.7,.2,1) infinite both}}
.down{{transform-origin:right}}
@keyframes bar{{0%{{transform:scaleX(0)}}9%,85%{{transform:none;opacity:1}}90%,100%{{transform:none;opacity:0}}}}
.flag{{animation:flag {T}s linear infinite both}}
@keyframes flag{{0%,56%{{opacity:0}}61%,88%{{opacity:1}}93%,100%{{opacity:0}}}}'''
    b = ""
    p = .09
    tx = X(.4)
    for i, (label, d) in enumerate(rows):
        y = 70 + i * 60
        b += text(label, 548, y + 25, 28, MUTED)
        lo, hi = min(p, p + d), max(p, p + d)
        cls = "up" if d > 0 else "down"
        b += f'<line x1="{X(p):.0f}" y1="{y - 18}" x2="{X(p):.0f}" y2="{y + 34}" stroke="{CYAN}" stroke-opacity=".5" stroke-width="2"/>'
        b += f'<rect class="{cls}" style="animation-delay:{i * 1.15 + .4:.2f}s" x="{X(lo):.0f}" y="{y}" width="{(hi - lo) * scale:.0f}" height="34" rx="4" fill="{PALE if d > 0 else CYAN}"/>'
        p += d
    b += f'<line x1="{tx}" y1="44" x2="{tx}" y2="302" stroke="{SIGNAL}" stroke-width="3" stroke-dasharray="7 7"/>'
    b += text("Threshold 0.4", tx, 338, 26, SIGNAL, anchor="middle")
    b += f'<g class="flag">{text("Flagged for a clinician", 548, 338, 28, "#fff", 700)}</g>'
    project("clinical-risk-engine", "Clinical Risk Engine. Illustrative patient: each factor pushes the risk score until it crosses the 0.4 threshold and is flagged for a clinician.", css, ["Clinical Risk", "Engine"], ["Predicts readmission within", "30 days and shows which", "factors moved the score."], b, -518, 1)


def revenue():
    T, x0, x1, split = 11, 560, 1144, 850
    f = lambda x: 262 - (x - x0) * .22 - 26 * math.sin((x - x0) / 27) - 9 * math.sin((x - x0) / 9.5)
    g = lambda x: 262 - (x - x0) * .22 - 26 * math.sin((x - x0) / 27)
    shift = f(split) - g(split)
    fc = lambda x: g(x) + shift * math.exp(-(x - split) / 30)
    path = lambda fn, a, b: "M" + "L".join(f"{x} {fn(x):.1f}" for x in range(a, b + 1, 4))
    spread = lambda x: 6 + 46 * ((x - split) / (x1 - split)) ** .6
    xs = list(range(split, x1 + 1, 6))
    band = "M" + "L".join(f"{x} {fc(x) - spread(x):.1f}" for x in xs) + "L" + "L".join(f"{x} {fc(x) + spread(x):.1f}" for x in reversed(xs)) + "Z"
    css = f'''
.hist,.fore{{stroke-dasharray:1;animation:draw {T}s linear infinite both}}
@keyframes draw{{0%{{stroke-dashoffset:1;opacity:1}}26%,88%{{stroke-dashoffset:0;opacity:1}}94%,100%{{stroke-dashoffset:0;opacity:0}}}}
.fore{{animation-name:ahead}}
@keyframes ahead{{0%,28%{{stroke-dashoffset:1;opacity:1}}50%,88%{{stroke-dashoffset:0;opacity:1}}94%,100%{{stroke-dashoffset:0;opacity:0}}}}
.band{{animation:band {T}s ease-out infinite both}}
@keyframes band{{0%,40%{{opacity:0}}56%,88%{{opacity:1}}94%,100%{{opacity:0}}}}'''
    b = ""
    for y in (110, 190, 270):
        b += f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{CYAN}" stroke-opacity=".16" stroke-width="2"/>'
    b += f'<path class="band" d="{band}" fill="{CYAN}" fill-opacity=".32"/>'
    b += f'<path class="hist" pathLength="1" d="{path(f, x0, split)}" fill="none" stroke="{PALE}" stroke-width="5" stroke-linejoin="round"/>'
    b += f'<path class="fore" pathLength="1" d="{path(fc, split, x1 - 2)}" fill="none" stroke="{SIGNAL}" stroke-width="5" stroke-linejoin="round"/>'
    b += f'<line x1="{split}" y1="60" x2="{split}" y2="306" stroke="{PALE}" stroke-opacity=".5" stroke-width="2"/>'
    b += text("Sales history", split - 18, 344, 28, MUTED, anchor="end")
    b += text("Forecast and range", split + 18, 344, 28, SIGNAL)
    project("revenueos", "RevenueOS. An illustrative sales history continues into a forecast with a widening uncertainty range.", css, ["RevenueOS"], ["Drop in a sales CSV. Get a", "forecast, customer segments", "and answers to questions", "asked in plain language."], b, -532, 1)


def stack(phone=False):
    T = 10
    rows = [("Agents", ["Tool calling", "RAG", "Qdrant", "Guardrails", "Evals"]),
            ("Models", ["XGBoost", "scikit-learn", "SHAP", "Prophet", "PyTorch"]),
            ("Services", ["Python", "FastAPI", "Streamlit", "Docker", "CI/CD"]),
            ("Data", ["SQL", "BigQuery", "Supabase", "MongoDB", "n8n"]),
            ("Platform", ["Kafka", "Flink", "Ansible", "Prometheus", "Grafana"])]
    h, top, step = (850, 74, 158) if phone else (500, 74, 88)
    css = f'''
.pulse{{animation:fall {T}s linear infinite both}}
@keyframes fall{{0%{{transform:translateY(-70px);opacity:0}}6%{{opacity:1}}94%{{opacity:1}}100%{{transform:translateY({step * 4 + 70}px);opacity:0}}}}
.lit{{animation:lit {T}s linear infinite both}}
@keyframes lit{{0%{{opacity:0}}4%,16%{{opacity:1}}26%,100%{{opacity:0}}}}'''
    b = f'<line x1="72" y1="{top}" x2="72" y2="{top + step * 4}" stroke="{CYAN}" stroke-opacity=".35" stroke-width="3"/>'
    for i, (label, items) in enumerate(rows):
        y = top + i * step
        b += f'<circle cx="72" cy="{y}" r="8" fill="{CYAN}"/>'
        b += text(label, 108, y + 12, 36, weight=700)
        if phone:
            spots, x, ly = [], 108, y + 58
            for s in items:
                if x + width(s, 30) > 610:
                    x, ly = 108, ly + 42
                spots.append((s, x, ly))
                x += width(s, 30) + 34
        else:
            spots = [(s, 320 + j * 172, y + 11) for j, s in enumerate(items)]
        line = lambda fill: "".join(text(s, x, ly, 30 if phone else 29, fill) for s, x, ly in spots)
        delay = (70 + i * step) / (step * 4 + 140) * T - .5
        b += line(MUTED) + f'<g class="lit" style="animation-delay:{delay:.2f}s">{line("#fff")}</g>'
    b += f'<circle class="pulse" cx="72" cy="{top}" r="13" fill="#fff"/>'
    alt = "Tech stack. " + " ".join(f"{l}: {', '.join(i)}." for l, i in rows)
    panel("stack-mobile" if phone else "stack", h, alt, css, b, (500, 640, 480) if phone else (1050, 420, 640), 640 if phone else W)


def button(name, label, primary=False):
    w = round(width(label, 30, 700) + 72)
    fill, ink = (PALE, NIGHT) if primary else (DEEP, PALE)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 80" width="{w / 2:.0f}" height="40" role="img" aria-label="{label}"><title>{label}</title>'
        f'<rect width="{w}" height="80" rx="16" fill="{fill}"/>{text(label, 36, 50, 30, ink, 700)}</svg>')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero(); hero(phone=True); architecture(); architecture_phone(); stack(phone=True)
    claim(); clinical(); revenue(); stack()
    button("btn-linkedin", "Message me on LinkedIn", True)
    button("btn-email", "Email me")
