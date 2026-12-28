"""Draws the banner of the Power Platform repository in the same style.

    python design/repo_banner.py path/to/Microsoft-Power-Platform-AI-Automation/.github/assets
"""
import sys
from pathlib import Path

from build import DATA, EDGE, GOLD, GOLD_LIGHT, ICE, MIST, close, panel, rosette, state_dot, tile

P = DATA["projects"]["power-platform"]
ICON = ["flow", "clipboard", "window", "flow", "mail", "clipboard", "clipboard", "mail", "spark"]
ALT = "Nine projects. " + ". ".join(f"{i + 1} {n}: {P['states'][s]}" for i, (n, s) in enumerate(P["items"]))


def cell(c, x, y, w, i):
    name, state = P["items"][i]
    c.add(f'<rect x="{x}" y="{y}" width="{w}" height="60" rx="14" fill="url(#card)" stroke="{EDGE}"/>'
          f'<path d="M{x + 14} {y + .5}h{w - 28}" stroke="#fff" stroke-opacity=".14"/>')
    tile(c, ICON[i], x + 13, y + 12, 36)
    c.text(x + 60, y + 35.2, name, 15.2 if w < 300 else 17, ICE, "semibold")
    state_dot(c, x + w - 22, y + 30, state)


def wide():
    c = panel("Microsoft Power Platform projects", ALT, 860, 446, (.8, .1))
    rosette(c, 790, 60, 190, .3, 12, 14, .2)
    c.text(47, 88, "Microsoft Power Platform", 46, ICE, "display")
    c.text(49, 124, "AI and business process automation, nine projects", 18.5, GOLD_LIGHT, "medium")
    for i in range(9):
        cell(c, 48 + (i % 3) * 258, 162 + (i // 3) * 76, 248, i)
    x = 57
    for state, name in P["states"].items():
        state_dot(c, x, 413, state)
        x += 18 + c.text(x + 16, 418, name, 15, MIST) + 30
    return close(c)


def narrow():
    c = panel("Microsoft Power Platform projects", ALT, 400, 878, (.8, .08), "", 18)
    rosette(c, 350, 40, 170, .3, 12, 14, .2)
    c.text(27, 78, "Microsoft", 44, ICE, "display")
    c.text(27, 126, "Power Platform", 44, ICE, "display")
    c.text(29, 160, "AI and business process automation", 17.5, GOLD_LIGHT, "medium")
    for i in range(9):
        cell(c, 24, 190 + i * 68, 352, i)
    for i, (state, name) in enumerate(P["states"].items()):
        x, y = 36 + (i % 2) * 168, 824 + (i // 2) * 28
        state_dot(c, x, y, state)
        c.text(x + 17, y + 5, name, 15.5, MIST)
    return close(c, 18)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    (out / "banner.svg").write_text(wide().svg(), encoding="utf-8")
    (out / "banner-narrow.svg").write_text(narrow().svg(), encoding="utf-8")
