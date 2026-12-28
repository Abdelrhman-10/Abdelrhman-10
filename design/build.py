"""Draws every graphic on the profile from content.json.

    pip install fonttools brotli uharfbuzz
    python design/build.py

Each graphic comes out twice: wide for desktop and narrow for phones.
"""
from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path

from lettering import Canvas, width

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
DATA = json.loads((HERE / "content.json").read_text(encoding="utf-8"))

MIDNIGHT, NAVY, RAISED = "#070D1E", "#0F1A38", "#16244B"
EDGE, SAPPHIRE, SKY = "#2B3D70", "#4877FF", "#9DB9FF"
ICE, MIST, GOLD, GOLD_LIGHT = "#F0F4FF", "#A3B3D6", "#DDBF84", "#F4E2BC"

ICONS = {  # 24 x 24, drawn as lines
    "clipboard": "M8 5H6a1.5 1.5 0 0 0-1.5 1.5v13A1.5 1.5 0 0 0 6 21h12a1.5 1.5 0 0 0 1.5-1.5v-13A1.5 1.5 0 0 0 18 5h-2M9 3h6v4H9zM8.5 12h7M8.5 16h4.5",
    "flow": "M3.5 4h6v5h-6zM14.5 9.5h6v5h-6zM3.5 15h6v5h-6zM9.5 6.5H12v11H9.5M12 12h2.500",
    "spark": "M11 3.500c.8 4.600 2.900 6.700 7.500 7.500-4.600.8-6.700 2.900-7.500 7.500-.8-4.600-2.900-6.700-7.500-7.500 4.600-.8 6.700-2.900 7.500-7.500zM19 16.500v5M16.500 19h5",
    "window": "M3.500 6A1.500 1.500 0 0 1 5 4.500h14A1.500 1.500 0 0 1 20.500 6v12a1.500 1.500 0 0 1-1.500 1.500H5A1.500 1.500 0 0 1 3.500 18zM3.500 9h17M9 9v10.500",
    "shield": "M12 3l7.500 2.800v5.700c0 4.500-3 7.800-7.500 9.500-4.500-1.700-7.500-5-7.500-9.500V5.800zM8.800 12l2.300 2.300 4.200-4.500",
    "database": "M4.500 6c0-1.700 3.400-3 7.500-3s7.500 1.300 7.500 3-3.400 3-7.500 3-7.500-1.300-7.500-3zM4.500 6v12c0 1.700 3.400 3 7.500 3s7.500-1.300 7.500-3V6M4.500 12c0 1.700 3.400 3 7.500 3s7.500-1.300 7.500-3",
    "code": "M8 7l-5 5 5 5M16 7l5 5-5 5M13.500 4.500l-3 15",
    "person": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.500 20.500c.6-4 3.600-6 7.500-6s6.900 2 7.500 6",
    "mail": "M3.500 6.500h17v12h-17zM3.500 7l8.500 6.500L20.500 7",
}


# ---------------------------------------------------------------- shared parts

def icon(c, name, x, y, size=24, colour=GOLD, stroke=1.6):
    c.add(f'<path transform="translate({x} {y}) scale({size / 24:.3f})" d="{ICONS[name]}" fill="none" stroke="{colour}" '
          f'stroke-width="{stroke * 24 / size:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')


def rosette(c, cx, cy, radius, opacity=.5, waves=9, turns=18, deep=.24):
    """Engraved line pattern, the kind found on watch dials and banknotes. One curve, rotated."""
    pts = []
    for i in range(181):
        a = i / 180 * 2 * math.pi
        r = radius * (1 - deep + deep * math.cos(waves * a))
        pts.append(f"{r * math.cos(a):.1f} {r * math.sin(a):.1f}")
    rid = f"r{int(radius)}{waves}"
    c.define(f'<path id="{rid}" d="M{"L".join(pts)}Z" fill="none" stroke="{GOLD}" stroke-width=".7"/>')
    step = 360 / waves / turns
    c.add(f'<g transform="translate({cx} {cy})" opacity="{opacity}">'
          + "".join(f'<use href="#{rid}" transform="rotate({i * step:.2f})"/>' for i in range(turns)) + "</g>")


def panel(title, desc, w, h, glow=(.75, .4), css="", rad=20):
    c = Canvas(w, h, escape(title), escape(desc), css)
    c.define(f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{NAVY}"/><stop offset="1" stop-color="{MIDNIGHT}"/></linearGradient>'
             f'<radialGradient id="glow" cx="{glow[0]}" cy="{glow[1]}" r=".62"><stop stop-color="{SAPPHIRE}" stop-opacity=".30"/>'
             f'<stop offset="1" stop-color="{SAPPHIRE}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{GOLD}" stop-opacity=".85"/>'
             f'<stop offset=".32" stop-color="{EDGE}"/><stop offset=".75" stop-color="{EDGE}"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".6"/></linearGradient>'
             f'<linearGradient id="card" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#1B2B58"/><stop offset="1" stop-color="#121E40"/></linearGradient>'
             f'<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="#CBA766"/></linearGradient>'
             f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="{rad}"/></clipPath>')
    c.add(f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#glow)"/>')
    return c


def close(c, rad=20):
    c.add(f'</g><rect x=".75" y=".75" width="{c.w - 1.5}" height="{c.h - 1.5}" rx="{rad - .75}" fill="none" stroke="url(#rim)" stroke-width="1.5"/>')
    return c


def tile(c, name, x, y, s=36):
    c.add(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .28:.1f}" fill="{MIDNIGHT}" stroke="{EDGE}"/>')
    icon(c, name, x + s * .2, y + s * .2, s * .6)


def tick(c, x, y, r=9, extra=""):
    c.add(f'<g{extra}><circle cx="{x}" cy="{y}" r="{r}" fill="url(#gold)"/><path d="M{x - r * .42:.1f} {y + r * .04:.1f}l{r * .3:.1f} {r * .32:.1f} {r * .56:.1f}-{r * .64:.1f}" '
          f'fill="none" stroke="{MIDNIGHT}" stroke-width="{r * .2:.1f}" stroke-linecap="round" stroke-linejoin="round"/></g>')


def button(c, x, y, label, solid=False, h=42):
    w = width(label, 16, "semibold") + 62
    if solid:
        c.add(f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="url(#gold)"/>')
    else:
        c.add(f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{MIDNIGHT}" fill-opacity=".55" stroke="{GOLD}" stroke-width="1.3"/>')
    ink = MIDNIGHT if solid else GOLD_LIGHT
    c.text(x + 22, y + h / 2 + 5.6, label, 16, ink, "semibold")
    ax, ay = x + w - 27, y + h / 2
    c.add(f'<path d="M{ax - 4:.1f} {ay + 4}l8.500-8.500M{ax - 2.5:.1f} {ay - 4.5}h7v7" fill="none" stroke="{ink}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    return w


MOTION = "@media (prefers-reduced-motion:no-preference){%s}"


# ---------------------------------------------------------------- hero: an automatic movement

CYCLE = 17.5  # seconds for one full turn through the five skills
IN, OUT_TILES = ("sheet", "mail", "photo"), ("database", "window", "shield")
ICONS.update({
    "sheet": "M6 3h8.500L19 7.500V21H6zM14 3v5h5M9 12.500h7M9 16.500h4.500",
    "photo": "M3.500 7.500h4l1.500-2.500h6l1.500 2.500h4v11.500h-17zM12 16.500a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7z",
})


def movement_css(n):
    seg = 100 / n
    css = "".join(
        f".w{i},.n{i}{{animation:w{i} {CYCLE}s linear infinite}}"
        f"@keyframes w{i}{{0%,{max(0, i * seg - .1):.1f}%{{opacity:0}}{i * seg + 2.2:.1f}%,{(i + 1) * seg - 1.6:.1f}%{{opacity:1}}{min(100, (i + 1) * seg):.1f}%,100%{{opacity:0}}}}"
        f".v{i}{{animation:v{i} {CYCLE}s linear infinite}}"
        f"@keyframes v{i}{{0%,{i * seg:.1f}%{{opacity:0}}{i * seg + 2.2:.1f}%,97.500%{{opacity:1}}100%{{opacity:0}}}}"
        f".p{i}{{animation:p{i} {CYCLE}s linear infinite}}"
        f"@keyframes p{i}{{0%,{i * seg:.1f}%{{stroke-dashoffset:1}}{(i + 1) * seg - 1:.1f}%,97.500%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}"
        for i in range(n))
    # the hand rests on each skill, then moves on with a small, damped swing
    hand = "".join(f"{i * seg:.1f}%{{transform:rotate({i * 360 / n - 360 / n * .06 if i else 0:.1f}deg)}}"
                   f"{i * seg + 1.2:.1f}%{{transform:rotate({i * 360 / n + (2.5 if i else 0):.1f}deg)}}"
                   f"{i * seg + 2.4:.1f}%,{(i + 1) * seg - 3.6:.1f}%{{transform:rotate({i * 360 / n:.1f}deg)}}" for i in range(n))
    css += (f"@keyframes hand{{{hand}100%{{transform:rotate(360deg)}}}}.hand{{animation:hand {CYCLE}s ease-in-out infinite}}"
            "@keyframes cw{to{transform:rotate(360deg)}}@keyframes ccw{to{transform:rotate(-360deg)}}"
            ".cw{animation:cw 60s linear infinite}.ccw{animation:ccw 38s linear infinite}.shine{animation:cw 11s linear infinite}"
            "@keyframes feed{0%{stroke-dashoffset:1.16;opacity:0}8%{opacity:1}52%{opacity:1}60%,100%{stroke-dashoffset:0;opacity:0}}"
            ".feed{animation:feed 3.500s cubic-bezier(.5,0,.4,1) infinite}"
            "@keyframes halo{0%,100%{opacity:.35}50%{opacity:.8}}.halo{animation:halo 3.500s ease-in-out infinite}"
            )
    return (".hand,.cw,.ccw,.shine{transform-origin:0 0}.w0,.w1,.w2,.w3,.w4,.feed{opacity:0}" + MOTION % css)


def polar(r, deg):
    return r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))


def gem(c, r):
    """A round brilliant, seen from above."""
    k, light = 14, -128
    ring = lambda rad, off: [polar(rad, i * 360 / k + off) for i in range(k)]
    table, mid, edge = ring(r * .60, 0), ring(r * .82, 180 / k), ring(r, 0)
    pt = lambda q: f"{q[0]:.1f} {q[1]:.1f}"

    def facet(tri, turn, lift):
        mx, my = sum(q[0] for q in tri) / 3, sum(q[1] for q in tri) / 3
        f = (math.cos(math.radians(math.degrees(math.atan2(my, mx)) * turn - light)) + 1) / 2
        f = min(1, max(0, f * .8 + lift))
        lo, md, hi = (16, 32, 92), (66, 112, 246), (224, 234, 255)
        col = [round(lo[j] + (md[j] - lo[j]) * f / .6) if f < .6 else round(md[j] + (hi[j] - md[j]) * (f - .6) / .4) for j in range(3)]
        c.add(f'<path d="M{"L".join(pt(q) for q in tri)}Z" fill="#{col[0]:02x}{col[1]:02x}{col[2]:02x}" stroke="{ICE}" stroke-opacity=".35" stroke-width=".5" stroke-linejoin="round"/>')

    for i in range(k):
        j = (i + 1) % k
        facet((table[i], table[j], mid[i]), 1, .16)
        facet((mid[i], edge[i], edge[j]), 1, -.02)
        facet((mid[i - 1], table[i], edge[i]), 3, .02)
    c.add(f'<circle r="{r * .60:.1f}" fill="{MIDNIGHT}" stroke="url(#metal)" stroke-width="2"/>')


def movement(c, cx, cy, k=1.0):
    """The engine: bezel, minute track, turning wheel, sapphire and a hand that visits five skills."""
    n = len(DATA["run"])
    c.define('<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#FFF4DA"/><stop offset=".22" stop-color="#C79F58"/>'
             '<stop offset=".45" stop-color="#7C5F2E"/><stop offset=".62" stop-color="#F0D9A6"/><stop offset="1" stop-color="#9A7739"/></linearGradient>'
             f'<radialGradient id="dial" cx=".38" cy=".3" r=".85"><stop stop-color="#2A448F"/><stop offset=".55" stop-color="#14234F"/><stop offset="1" stop-color="#090F24"/></radialGradient>'
             f'<radialGradient id="halo"><stop stop-color="{SAPPHIRE}" stop-opacity=".75"/><stop offset="1" stop-color="{SAPPHIRE}" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="shade"><stop offset=".7" stop-color="#02040B" stop-opacity=".75"/><stop offset="1" stop-color="#02040B" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="ray" x1="0" x2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".20"/></linearGradient>')
    c.group(cx, cy, k)
    c.add('<g class="cw">')
    rosette(c, 0, 0, 147, .46, 12, 14, .12)
    c.add('</g>')
    c.add('<circle cx="3" cy="9" r="132" fill="url(#shade)"/><circle r="112" fill="url(#dial)"/>')
    # engraved rays on the enamel
    c.add(f'<path d="{"".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*polar(50, a * 3), *polar(80, a * 3)) for a in range(120))}" stroke="{SKY}" stroke-opacity=".17" stroke-width=".7"/>')
    c.add('<g class="shine"><path d="M0 0L-104 -34A109 109 0 0 1 -34 -104Z" fill="url(#ray)"/><path d="M0 0L104 34A109 109 0 0 1 34 104Z" fill="url(#ray)" transform="rotate(8)"/></g>')
    # toothed wheel
    teeth = 90
    d = ""
    for i in range(teeth):
        a = i * 360 / teeth
        for r, off in ((82, 0), (82, 1.25), (86.5, 1.7), (86.5, 2.9), (82, 3.35)):
            x, y = polar(r, a + off)
            d += f"{'M' if not d else 'L'}{x:.1f} {y:.1f}"
    c.add(f'<g class="ccw"><path d="{d}Z" fill="none" stroke="{GOLD}" stroke-width="1"/><circle r="77" fill="none" stroke="{GOLD}" stroke-opacity=".55" stroke-width=".8"/>')
    for i in range(6):
        x, y = polar(79.6, i * 60)
        c.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.9" fill="{GOLD_LIGHT}"/>')
    c.add('</g>')
    # minute track and bezel
    fine = "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*polar(98.5, a * 3), *polar(103, a * 3)) for a in range(120) if a % 5)
    bold = "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*polar(95.5, a * 15), *polar(103, a * 15)) for a in range(24))
    c.add(f'<path d="{fine}" stroke="{MIST}" stroke-opacity=".6" stroke-width=".8"/><path d="{bold}" stroke="{GOLD_LIGHT}" stroke-width="1.5"/>')
    c.add('<circle r="112" fill="none" stroke="url(#metal)" stroke-width="6"/><circle r="107.500" fill="none" stroke="#050915" stroke-opacity=".6" stroke-width="1.500"/><circle r="115.300" fill="none" stroke="#FFF4DA" stroke-opacity=".5" stroke-width=".6"/>')
    # hand
    c.add(f'<g class="hand"><path d="M-3.200 -44L-4.600 -66L0 -94L4.600 -66L3.200 -44Z" fill="url(#metal)" stroke="{MIDNIGHT}" stroke-width=".6"/><path d="M0 -46V-90" stroke="{MIDNIGHT}" stroke-opacity=".5" stroke-width=".8"/></g>')
    c.add('<circle r="62" fill="url(#halo)" class="halo"/>')
    gem(c, 47)
    c.text(-.5, 11, "AA", 30, GOLD_LIGHT, "display", "middle")
    # five skills on the bezel
    for i, (ic, title, sub) in enumerate(DATA["run"]):
        x, y = polar(112, -90 + i * 360 / n)
        c.add(f'<circle cx="{x:.1f}" cy="{y + 2:.1f}" r="23.500" fill="#02040B" fill-opacity=".5"/>'
              f'<circle cx="{x:.1f}" cy="{y:.1f}" r="21" fill="{NAVY}" stroke="{EDGE}" stroke-width="2"/>'
              f'<circle cx="{x:.1f}" cy="{y:.1f}" r="21" fill="none" stroke="url(#metal)" stroke-width="2.200" class="v{i}"/>')
        icon(c, ic, x - 11, y - 11, 22)
        c.add(f'<g class="w{i}"><circle cx="{x:.1f}" cy="{y:.1f}" r="30" fill="{GOLD}" fill-opacity=".20"/><circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="url(#gold)"/>')
        icon(c, ic, x - 11, y - 11, 22, MIDNIGHT, 1.8)
        c.add('</g>')
    c.end()


def scene(c, cx, cy, k=1.0, reach=180, label=14, big=20, small=15.5, drop=60):
    """Problems come in on the left, working software leaves on the right."""
    port = cy + 24 * k
    s = 44 * k
    for side, names, words in ((-1, IN, ("Business", "problems")), (1, OUT_TILES, ("Working", "software"))):
        tx = cx + side * reach
        for i, name in enumerate(names):
            ty = port + (i - 1) * 72 * k
            x1, x2 = tx - side * s / 2, cx + side * 112 * k
            a, b = (x1, ty), (x2, port)
            if side > 0:
                a, b = b, a
            mx = (x1 + x2) / 2
            path = f"M{a[0]:.1f} {a[1]:.1f}C{mx:.1f} {a[1]:.1f} {mx:.1f} {b[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
            delay = i * 1.15 + (0 if side < 0 else 1.75)
            c.add(f'<path d="{path}" fill="none" stroke="{EDGE}" stroke-width="2"/>'
                  f'<path d="{path}" fill="none" stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.200"/>'
                  f'<path class="feed" style="animation-delay:-{delay}s" d="{path}" pathLength="1" fill="none" stroke="{GOLD_LIGHT}" stroke-width="3.500" stroke-linecap="round" stroke-dasharray=".16 2"/>')
            c.add(f'<rect x="{tx - s / 2:.1f}" y="{ty - s / 2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{12 * k:.1f}" fill="url(#card)" stroke="{GOLD if side > 0 else EDGE}" stroke-opacity="{.8 if side > 0 else 1}" stroke-width="1.200"/>')
            icon(c, name, tx - 12 * k, ty - 12 * k, 24 * k, GOLD_LIGHT if side > 0 else SKY)
        for j, w in enumerate(words):
            c.text(tx, port + 72 * k + s / 2 + 20 + j * (label + 3), w, label, MIST, "medium", "middle")
    movement(c, cx, cy, k)
    # what the hand is pointing at
    y = cy + 112 * k + drop
    n = len(DATA["run"])
    for i, (_, title, sub) in enumerate(DATA["run"]):
        c.add(f'<g class="n{i}">')
        c.text(cx, y, title, big, ICE, "semibold", "middle")
        c.text(cx, y + 25, sub, small, GOLD_LIGHT, "regular", "middle")
        c.add('</g>')
    w, gap = 34, 8
    x0 = cx - (n * w + (n - 1) * gap) / 2
    for i in range(n):
        x = x0 + i * (w + gap)
        c.add(f'<path d="M{x:.1f} {y + 49}h{w}" stroke="{EDGE}" stroke-width="3" stroke-linecap="round"/>'
              f'<path class="p{i}" d="M{x:.1f} {y + 49}h{w}" pathLength="1" stroke-dasharray="1 2" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>')


# Without motion the engine rests on the second skill, so only that caption shows.
STILL = "@media (prefers-reduced-motion:reduce){.n0,.n2,.n3,.n4{display:none}.w1{opacity:1}.hand{transform:rotate(72deg)}}"


HERO_DESC = ("Software Engineering, Amman, Jordan. A watch-like engine with the initials AA takes in business problems, works through five skills "
             "and delivers working software: " + "; ".join(f"{t}, with {u}" for _, t, u in DATA["run"]) + ".")


def hero_wide():
    n = len(DATA["run"])
    c = panel(" ".join(DATA["name"]), HERO_DESC, 860, 456, (.73, .42), movement_css(n) + STILL)
    c.text(47, 136, DATA["name"][0], 60, ICE, "display")
    c.text(47, 201, DATA["name"][1], 60, ICE, "display")
    c.add(f'<path d="M50 232h64" stroke="{GOLD}" stroke-width="2"/>')
    c.text(49, 268, DATA["role"], 20, GOLD_LIGHT, "medium")
    c.text(49, 294, DATA["place"], 16, MIST)
    c.wrap(49, 346, DATA["statement"], 19, ICE, "medium", 330, 1.45)
    scene(c, 630, 182)
    return close(c)


def hero_narrow():
    n = len(DATA["run"])
    c = panel(" ".join(DATA["name"]), HERO_DESC, 400, 764, (.5, .64), movement_css(n) + STILL, 18)
    c.text(28, 88, DATA["name"][0], 56, ICE, "display")
    c.text(28, 146, DATA["name"][1], 56, ICE, "display")
    c.add(f'<path d="M30 172h54" stroke="{GOLD}" stroke-width="2"/>')
    c.text(29, 206, DATA["role"], 20, GOLD_LIGHT, "medium")
    c.text(29, 231, DATA["place"], 16.5, MIST)
    c.wrap(29, 276, DATA["statement"], 18.5, ICE, "medium", 340, 1.42)
    scene(c, 200, 480, .94, 151, 15, 21, 16.5, 86)
    return close(c, 18)


# ---------------------------------------------------------------- illustrations, each in a 360 x 230 box

def sheet(c, x, y, w, h, fill="url(#card)", fold=16):
    c.add(f'<path d="M{x + 8} {y}H{x + w - fold}L{x + w} {y + fold}V{y + h - 8}a8 8 0 0 1-8 8H{x + 8}a8 8 0 0 1-8-8V{y + 8}a8 8 0 0 1 8-8z" fill="{fill}" stroke="{EDGE}"/>'
          f'<path d="M{x + w - fold} {y}v{fold}h{fold}" fill="{RAISED}" stroke="{EDGE}"/>')


def bar(c, x, y, w, colour=EDGE, h=6, extra=""):
    c.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{colour}"{extra}/>')


def art_power(c):
    """An invoice is read, a list row appears."""
    sheet(c, 6, 22, 128, 178)
    c.text(20, 52, "Invoice", 15, ICE, "semibold")
    bar(c, 20, 66, 54, SAPPHIRE)
    c.add(f'<rect x="14" y="60" width="66" height="18" rx="5" fill="none" stroke="{GOLD}" stroke-width="1.4"/>')
    for i, w in enumerate((100, 86, 94)):
        bar(c, 20, 96 + i * 16, w)
    bar(c, 20, 152, 40)
    bar(c, 84, 152, 36, SAPPHIRE)
    c.add(f'<rect x="78" y="146" width="48" height="18" rx="5" fill="none" stroke="{GOLD}" stroke-width="1.4"/>')
    bar(c, 20, 176, 70)
    c.add(f'<path d="M80 69C120 69 134 96 158 104M126 155C146 155 146 124 158 118" fill="none" stroke="{GOLD}" stroke-width="1.6" class="go"/>')
    c.add(f'<path d="M182 78l28 16v34l-28 16-28-16V94z" fill="{MIDNIGHT}" stroke="{GOLD}" stroke-width="1.6"/>')
    icon(c, "spark", 168, 97, 28)
    c.add(f'<path d="M210 111h26" stroke="{GOLD}" stroke-width="1.6" class="go"/>')
    c.add(f'<rect x="236" y="36" width="122" height="150" rx="10" fill="url(#card)" stroke="{EDGE}"/><path d="M236 62h122" stroke="{EDGE}"/>')
    c.text(250, 54, "List", 14, ICE, "semibold")
    for i in range(4):
        y = 76 + i * 27
        on = i == 1
        if on:
            c.add(f'<rect x="242" y="{y - 9}" width="110" height="25" rx="6" fill="{SAPPHIRE}" fill-opacity=".28" stroke="{GOLD}" stroke-width="1.2" class="row"/>')
        bar(c, 250, y, 44, SKY if on else EDGE)
        bar(c, 302, y, 24 if i % 2 else 34, SKY if on else EDGE)


def art_face(c, k=1.0):
    """A cut-stone face: every triangle of a generic face model, shaded by its angle to the light."""
    m = json.loads((HERE / "face_model.json").read_text())
    p = m["points"]
    yaw, pitch = math.radians(-27), math.radians(4)
    pts = []
    for i in range(0, len(p), 3):
        x, y, z = p[i], p[i + 1], p[i + 2]
        x, z = x * math.cos(yaw) + z * math.sin(yaw), -x * math.sin(yaw) + z * math.cos(yaw)
        y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
        pts.append((x, y, z))
    light = (-.45, .5, .74)
    shades: dict[int, list] = {}
    t = m["triangles"]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    scale = 98 * k
    cx, cy = 180 - (min(xs) + max(xs)) / 2 * scale, 112 + (min(ys) + max(ys)) / 2 * scale
    order = []
    for i in range(0, len(t), 3):
        a, b, d = (pts[j] for j in t[i:i + 3])
        u, v = [b[j] - a[j] for j in range(3)], [d[j] - a[j] for j in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        ln = math.sqrt(sum(q * q for q in n)) or 1
        n = [q / ln for q in n]
        if n[2] < 0.02:
            continue
        lum = max(0, sum(q * w for q, w in zip(n, light)))
        order.append((min(11, int(lum * 12)), (a, b, d)))
    for s, tri in order:
        shades.setdefault(s, []).append("M" + "L".join(f"{cx + q[0] * scale:.1f} {cy - q[1] * scale:.1f}" for q in tri) + "Z")
    lo, mid, hi = (13, 24, 58), (54, 98, 226), (214, 226, 255)
    for s in sorted(shades):
        f = s / 11
        col = [round(lo[j] + (mid[j] - lo[j]) * f / .62) if f < .62 else round(mid[j] + (hi[j] - mid[j]) * (f - .62) / .38) for j in range(3)]
        hexa = "#%02x%02x%02x" % tuple(col)
        c.add(f'<path d="{"".join(shades[s])}" fill="{hexa}" stroke="{SKY}" stroke-opacity=".32" stroke-width=".5" stroke-linejoin="round"/>')
    for j in (33, 133, 362, 263, 4, 61, 291):  # eye corners, nose tip, mouth corners
        x, y = cx + pts[j][0] * scale, cy - pts[j][1] * scale
        c.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{GOLD_LIGHT}" stroke="{MIDNIGHT}" stroke-width="1.2"/>')
    c.add(f'<path d="M66 36V8h28M266 8h28v28M294 188v28h-28M94 216H66v-28" fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    c.define(f'<linearGradient id="beam" x1="0" x2="1"><stop stop-color="{GOLD}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>')
    c.add('<rect x="60" y="110" width="240" height="2" fill="url(#beam)" class="scan"/>')


def art_school(c):
    """The portal window, with the workflow that processes the marks."""
    c.add(f'<rect x="4" y="6" width="300" height="190" rx="12" fill="url(#card)" stroke="{EDGE}"/><path d="M4 32h300M74 32v164" stroke="{EDGE}"/>')
    for i in range(3):
        c.add(f'<circle cx="{20 + i * 12}" cy="19" r="3.2" fill="{EDGE}"/>')
    for i in range(5):
        on = i == 1
        if on:
            c.add(f'<rect x="12" y="{66}" width="54" height="20" rx="6" fill="{SAPPHIRE}" fill-opacity=".35"/>')
        bar(c, 20, 46 + i * 27, 38 if i % 2 else 30, SKY if on else EDGE)
    c.text(90, 58, "Grades", 15.5, ICE, "semibold")
    for i, v in enumerate((.86, .62, .74, .5)):
        y = 78 + i * 28
        c.add(f'<circle cx="98" cy="{y + 3}" r="7" fill="{EDGE}"/>')
        bar(c, 114, y, 46)
        bar(c, 176, y, 108, "#22325F")
        bar(c, 176, y, 108 * v, SAPPHIRE)
    c.add(f'<rect x="150" y="158" width="208" height="62" rx="12" fill="{MIDNIGHT}" stroke="{GOLD}" stroke-width="1.4"/>')
    for i, (ic, x) in enumerate((("clipboard", 164), ("flow", 236), ("database", 308))):
        tile(c, ic, x, 171, 36)
        if i < 2:
            c.add(f'<path d="M{x + 36} 189h36" stroke="{GOLD}" stroke-width="1.6" class="go"/>')


def art_predict(c):
    """Past results lead into a predicted range."""
    c.add(f'<rect x="4" y="8" width="352" height="208" rx="12" fill="url(#card)" stroke="{EDGE}"/>')
    for i in range(4):
        c.add(f'<path d="M24 {52 + i * 40}h312" stroke="{EDGE}" stroke-opacity=".7"/>')
    past = [(34, 150), (74, 132), (114, 140), (154, 112), (194, 118)]
    c.define(f'<linearGradient id="fan" x1="0" x2="1"><stop stop-color="{GOLD}" stop-opacity=".10"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".38"/></linearGradient>')
    c.add(f'<path d="M194 118C230 100 270 66 326 40V108C270 112 230 116 194 118Z" fill="url(#fan)"/>')
    c.add('<path d="M' + "L".join(f"{x} {y}" for x, y in past) + f'" fill="none" stroke="{SAPPHIRE}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    c.add(f'<path d="M194 118C230 108 270 88 326 72" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round" class="go"/>')
    for x, y in past:
        c.add(f'<circle cx="{x}" cy="{y}" r="5" fill="{MIDNIGHT}" stroke="{SKY}" stroke-width="2.200"/>')
    c.add(f'<circle cx="326" cy="72" r="12" fill="{GOLD}" fill-opacity=".25"/><circle cx="326" cy="72" r="6" fill="url(#gold)"/>')
    c.text(34, 200, "Results so far", 14, MIST, "medium")
    c.text(334, 200, "Predicted", 14, GOLD_LIGHT, "medium", "end")


def art_docs(c):
    """Requirements traced through to design."""
    for i, (x, y, name) in enumerate(((4, 34, "SRS"), (46, 18, "SDD"))):
        sheet(c, x, y, 112, 158, "url(#card)")
        c.text(x + 14, y + 32, name, 18, ICE, "semibold")
        for j, w in enumerate((82, 64, 76, 50, 70)):
            bar(c, x + 14, y + 52 + j * 18, w, SAPPHIRE if (i, j) in ((1, 0), (1, 3)) else EDGE)
    gx, gy, s = 206, 26, 30
    c.add(f'<rect x="{gx - 18}" y="{gy - 16}" width="170" height="196" rx="12" fill="{MIDNIGHT}" stroke="{GOLD}" stroke-width="1.4"/>')
    c.text(gx - 2, gy + 12, "RTM", 18, ICE, "semibold")
    hits = {(0, 0), (1, 1), (1, 2), (2, 0), (2, 3), (3, 2), (4, 1), (4, 3)}
    for r in range(5):
        for q in range(4):
            x, y = gx + 14 + q * 34, gy + 38 + r * 28
            if (r, q) in hits:
                tick(c, x, y, 8.5)
            else:
                c.add(f'<circle cx="{x}" cy="{y}" r="3" fill="{EDGE}"/>')
    c.add(f'<path d="M158 88h30" stroke="{GOLD}" stroke-width="1.6" class="go"/>')


ART = {"power-platform": art_power, "vigilantface": art_face, "school-portal": art_school,
       "grade-predictor": art_predict, "mostasharek": art_docs}
CARD_CSS = MOTION % (
    ".go{stroke-dasharray:5 5;animation:go 1.1s linear infinite}@keyframes go{to{stroke-dashoffset:-10}}"
    ".row{animation:row 5s ease-in-out infinite}@keyframes row{0%,12%{opacity:0}28%,88%{opacity:1}100%{opacity:0}}"
    ".scan{animation:scan 5.500s ease-in-out infinite alternate}@keyframes scan{from{transform:translateY(-92px)}to{transform:translateY(92px)}}")


def state_dot(c, x, y, state):
    if state == "built":
        tick(c, x, y, 7.5)
    elif state == "prototype":
        c.add(f'<circle cx="{x}" cy="{y}" r="6.500" fill="none" stroke="{GOLD}" stroke-width="1.600"/><path d="M{x} {y - 6.5}a6.500 6.500 0 0 0 0 13z" fill="{GOLD}"/>')
    elif state == "model":
        c.add(f'<path d="M{x} {y - 8}l8 8-8 8-8-8z" fill="{SAPPHIRE}" stroke="{SKY}" stroke-width="1.200"/>')
    else:
        c.add(f'<circle cx="{x}" cy="{y}" r="6.500" fill="none" stroke="{MIST}" stroke-width="1.500"/>')


def card_wide(key, flip=False):
    p = DATA["projects"][key]
    nine = "items" in p
    tw = 384
    size = next((z for z in (42, 40, 38, 36, 34, 32) if width(p["title"], z, "display") <= tw), 32)
    probe = Canvas(1, 1, "", "")
    note = probe.wrap(0, 0, p["note"], 16.5, ICE, "medium", tw, 1.4)
    body = probe.wrap(0, 0, p["summary"], 16.5, ICE, "regular", tw - 8, 1.5) + 8 if "summary" in p else 0
    block = size * .72 + 32 + note + body + (52 if "action" in p else -14)
    top = max(306, block + 84)  # height of the part with the illustration
    h = round(top + (196 if nine else 0))
    c = panel(p["title"], p.get("summary", p["note"]), 860, h, (.24 if flip else .78, top / h * .5), CARD_CSS)
    tx = 436 if flip else 48
    c.group(40 if flip else 454, round((top - 228) / 2), 1.0)
    ART[key](c)
    c.end()
    y = (top - block) / 2 + size * .72
    c.text(tx, y, p["title"], size, ICE, "display")
    y += 32
    y += c.wrap(tx + 1, y, p["note"], 16.5, GOLD_LIGHT, "medium", tw, 1.4)
    if body:
        y += 8 + c.wrap(tx + 1, y + 8, p["summary"], 16.5, "#CBD6F0", "regular", tw - 8, 1.5)
    if "action" in p:
        button(c, tx, round(y - 4), p["action"])
    if nine:
        c.add(f'<path d="M48 {top}h764" stroke="{EDGE}"/>')
        for i, (name, state) in enumerate(p["items"]):
            x, yy = 56 + (i % 3) * 262, top + 36 + (i // 3) * 34
            state_dot(c, x, yy, state)
            c.text(x + 20, yy + 5.6, name, 16.5, ICE, "medium")
        x = 56
        for state, name in p["states"].items():
            state_dot(c, x, top + 158, state)
            x += 18 + c.text(x + 16, top + 163, name, 14.5, MIST) + 28
    return close(c)


def card_narrow(key):
    p = DATA["projects"][key]
    nine = "items" in p
    probe = Canvas(1, 1, "", "")
    n = probe.wrap(0, 0, p["note"], 17, ICE, "medium", 344, 1.38)
    s = probe.wrap(0, 0, p["summary"], 17.5, ICE, "regular", 344, 1.48) + 10 if "summary" in p else 0
    title = 33 if width(p["title"], 33, "display") < 346 else 29
    h = int(312 + 30 + n + s + (56 if "action" in p else 0) + (9 * 33 + 2 * 28 + 34 if nine else 0)) + 6
    c = panel(p["title"], p.get("summary", p["note"]), 400, h, (.5, 110 / h), CARD_CSS, 18)
    c.group(20, 24)
    ART[key](c)
    c.end()
    y = 306
    c.text(28, y, p["title"], title, ICE, "display")
    y += 32
    y += c.wrap(29, y, p["note"], 17, GOLD_LIGHT, "medium", 344, 1.38)
    if s:
        y += 8
        y += c.wrap(29, y, p["summary"], 17.5, "#CBD6F0", "regular", 344, 1.48)
    if "action" in p:
        button(c, 27, y - 4, p["action"])
        y += 56
    if nine:
        y += 14
        c.add(f'<path d="M28 {y - 8:.0f}h344" stroke="{EDGE}"/>')
        y += 18
        for name, state in p["items"]:
            state_dot(c, 37, y, state)
            c.text(58, y + 6, name, 17.5, ICE, "medium")
            y += 33
        y += 8
        for i, (state, name) in enumerate(p["states"].items()):
            x, yy = 37 + (i % 2) * 160, y + (i // 2) * 28
            state_dot(c, x, yy, state)
            c.text(x + 17, yy + 5, name, 15, MIST)
    return close(c, 18)


# ---------------------------------------------------------------- toolkit, training, small parts

def chips(c, x, y, items, max_w, size=15):
    x0, rows = x, 1
    for s in items:
        w = width(s, size, "medium") + 24
        if x + w > x0 + max_w and x > x0:
            x, y, rows = x0, y + 38, rows + 1
        c.add(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="30" rx="8" fill="{MIDNIGHT}" fill-opacity=".6" stroke="{EDGE}"/>')
        c.text(x + 12, y + 20.3, s, size, ICE, "medium")
        x += w + 8
    return rows


def toolkit(narrow=False):
    desc = "; ".join(f"{t}: {', '.join(i)}" for _, t, i in DATA["toolkit"])
    if narrow:
        c = panel("Skills", desc, 400, 760, (.8, .2), "", 18)
        y = 30
        for ic, t, items in DATA["toolkit"]:
            tile(c, ic, 26, y, 36)
            c.text(74, y + 25, t, 19, ICE, "semibold")
            y += 50 + chips(c, 26, y + 48, items, 350, 15.5) * 38 + 18
        c.h = int(y + 6)
        fix_height(c)
        return close(c, 18)
    c = panel("Skills", desc, 860, 372, (.5, 0))
    for i, (ic, t, items) in enumerate(DATA["toolkit"]):
        x, y = 44 + (i % 3) * 266, 38 + (i // 3) * 176
        tile(c, ic, x, y, 38)
        c.text(x + 52, y + 26, t, 19, ICE, "semibold")
        chips(c, x, y + 54, items, 250)
    c.add(f'<path d="M44 192h772" stroke="{EDGE}" stroke-opacity=".8"/>')
    return close(c)


def fix_height(c):
    """Panels whose height depends on their content are resized once it is known."""
    c.body[0] = c.body[0].replace('height="760"', f'height="{c.h}"').replace('height="900"', f'height="{c.h}"')
    c.defs[0] = c.defs[0].replace('height="760"', f'height="{c.h}"').replace('height="900"', f'height="{c.h}"')


def medal(c, x, y, place, r=50):
    rosette(c, x, y, r, .8, 12, 10, .16)
    c.add(f'<circle cx="{x}" cy="{y}" r="{r * .64:.1f}" fill="{MIDNIGHT}" stroke="{GOLD}" stroke-width="1.4"/>')
    c.text(x, y + r * .17, place, r * .5, GOLD_LIGHT, "display", "middle")


def training(narrow=False):
    desc = ". ".join(f"{a}: {b}, {d}" for a, b, d in DATA["training"]) + ". " + ". ".join(f"{a} place, {b} {d}" for a, b, d in DATA["results"])
    if narrow:
        c = panel("Training, education and results", desc, 400, 900, (.5, .8), "", 18)
        y = 46
        for i, (when, what, more) in enumerate(DATA["training"]):
            y0 = y
            c.text(58, y, when, 15.5, GOLD_LIGHT, "medium")
            y += 24
            y += c.wrap(58, y, what, 18, ICE, "semibold", 316, 1.3)
            y += c.wrap(58, y, more, 16, MIST, "regular", 316, 1.42) + 22
            if i < 2:
                c.add(f'<path d="M35 {y0 + 4}V{y - 12:.0f}" stroke="{EDGE}" stroke-width="2"/>')
            c.add(f'<circle cx="35" cy="{y0 - 5}" r="6" fill="{MIDNIGHT}" stroke="{GOLD}" stroke-width="2"/>')
        c.add(f'<path d="M28 {y - 14:.0f}h344" stroke="{EDGE}"/>')
        y += 46
        for a, b, d in DATA["results"]:
            medal(c, 74, round(y), a, 44)
            c.text(136, y - 3, b, 18, ICE, "semibold")
            c.text(136, y + 20, d, 16, MIST)
            y += 104
        c.h = int(y - 38)
        fix_height(c)
        return close(c, 18)
    c = panel("Training, education and results", desc, 860, 900, (.5, 1))
    y = 58
    for i, (when, what, more) in enumerate(DATA["training"]):
        y0 = y
        c.text(84, y, when, 15.5, GOLD_LIGHT, "medium")
        c.text(296, y, what, 18, ICE, "semibold")
        y += 24 + c.wrap(296, y + 24, more, 15.5, MIST, "regular", 516, 1.42) + 22
        if i < 2:
            c.add(f'<path d="M57 {y0}V{y - 6:.0f}" stroke="{EDGE}" stroke-width="2"/>')
        c.add(f'<circle cx="57" cy="{y0 - 5}" r="6" fill="{MIDNIGHT}" stroke="{GOLD}" stroke-width="2"/>')
    y = round(y - 10)
    c.add(f'<path d="M48 {y}h764" stroke="{EDGE}"/>')
    for x, (a, b, d) in zip((86, 338, 620), DATA["results"]):
        medal(c, x, y + 76, a, 38)
        c.text(x + 50, y + 73, b, 15.2, ICE, "semibold")
        c.text(x + 50, y + 94, d, 14.5, MIST)
    c.h = y + 152
    fix_height(c)
    return close(c)


def heading(text, dark, narrow=False):
    w = 400 if narrow else 860
    size = 30 if narrow else 34
    c = Canvas(w, 58, escape(text), escape(text))
    ink = ICE if dark else "#101B39"
    tw = c.text(0, 40, text, size, ink, "display")
    gold = GOLD if dark else "#A98544"
    c.add(f'<path d="M{tw + 22:.0f} 30H{w}" stroke="{gold}" stroke-opacity=".55"/><path d="M{tw + 22:.0f} 25.500l4.500 4.500-4.500 4.500-4.500-4.500z" fill="{gold}"/>')
    return c


def pill(label, solid, ic):
    w = round(width(label, 17, "semibold") + 78)
    c = Canvas(w, 50, escape(label), escape(label))
    c.define(f'<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="#CBA766"/></linearGradient>')
    c.add(f'<rect x="1" y="1" width="{w - 2}" height="48" rx="24" fill="{"url(#gold)" if solid else NAVY}" stroke="{GOLD}" stroke-width="1.400"/>')
    ink = MIDNIGHT if solid else GOLD_LIGHT
    icon(c, ic, 22, 14, 22, ink, 1.8)
    c.text(54, 31, label, 17, ink, "semibold")
    return c


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    out = {"hero": hero_wide(), "hero-narrow": hero_narrow(), "toolkit": toolkit(), "toolkit-narrow": toolkit(True),
           "training": training(), "training-narrow": training(True),
           "button-projects": pill("See the projects", True, "flow"), "button-email": pill("Email me", False, "mail"),
           "button-linkedin": pill("LinkedIn", False, "person")}
    for i, key in enumerate(DATA["projects"]):
        out[key] = card_wide(key, flip=i % 2 == 1)
        out[f"{key}-narrow"] = card_narrow(key)
    for slug, text in (("projects", "Projects"), ("skills", "Skills"), ("training", "Training and results")):
        for theme in ("light", "dark"):
            out[f"title-{slug}-{theme}"] = heading(text, theme == "dark")
            out[f"title-{slug}-{theme}-narrow"] = heading(text, theme == "dark", True)
    for name, c in out.items():
        (OUT / f"{name}.svg").write_text(c.svg(), encoding="utf-8")
    files = sorted(OUT.glob("*.svg"))
    print(f"{len(files)} files, {sum(f.stat().st_size for f in files) // 1024} KB, largest {max(f.stat().st_size for f in files) // 1024} KB")


if __name__ == "__main__":
    main()
