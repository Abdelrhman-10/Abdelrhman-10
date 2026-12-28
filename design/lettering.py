"""Type and drawing helpers: text is shaped and saved as outlines, so every viewer sees the same letters."""
from __future__ import annotations
import io
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = Path(__file__).parent / "fonts"
FACES = {
    "display": "marcellus-latin-400-normal.woff2",
    "regular": "figtree-latin-400-normal.woff2",
    "medium": "figtree-latin-500-normal.woff2",
    "semibold": "figtree-latin-600-normal.woff2",
    "bold": "figtree-latin-700-normal.woff2",
}


@lru_cache(None)
def face(name: str):
    tt = TTFont(FONTS / FACES[name])
    tt.flavor = None
    buf = io.BytesIO()
    tt.save(buf)
    return tt, hb.Font(hb.Face(buf.getvalue())), tt["head"].unitsPerEm


@lru_cache(None)
def glyph_path(name: str, gid: int, scale: float) -> str:
    tt, _, _ = face(name)
    pen = SVGPathPen(tt.getGlyphSet(), ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    glyphs = tt.getGlyphSet()
    glyphs[tt.getGlyphOrder()[gid]].draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
    return pen.getCommands()


def shape(text: str, name: str):
    _, font, upem = face(name)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    return buf.glyph_infos, buf.glyph_positions, upem


def width(text: str, size: float, name: str = "regular") -> float:
    _, pos, upem = shape(text, name)
    return sum(p.x_advance for p in pos) * size / upem


class Canvas:
    """Collects shapes; letters are stored once and reused, which keeps the files small."""

    def __init__(self, w: int, h: int, title: str, desc: str, css: str = ""):
        self.w, self.h, self.title, self.desc, self.css = w, h, title, desc, css
        self.body: list[str] = []
        self.defs: list[str] = []
        self.glyphs: dict[tuple, str] = {}

    def add(self, markup: str):
        self.body.append(markup)

    def define(self, markup: str):
        if markup not in self.defs:
            self.defs.append(markup)

    def group(self, x=0, y=0, k=1.0, extra=""):
        self.add(f'<g transform="translate({x} {y}) scale({k})"{extra}>')

    def end(self):
        self.add("</g>")

    def text(self, x, y, s, size=16, fill="#000", name="regular", anchor="start"):
        infos, pos, upem = shape(s, name)
        k = size / upem
        w = sum(p.x_advance for p in pos) * k
        x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        out, cx = [], 0.0
        for i, p in zip(infos, pos):
            d = glyph_path(name, i.codepoint, round(k, 6))
            if d:
                key = (name, i.codepoint, round(k, 6))
                gid = self.glyphs.setdefault(key, f"g{len(self.glyphs)}")
                out.append(f'<use href="#{gid}" x="{cx + p.x_offset * k:.1f}" y="{-p.y_offset * k:.1f}"/>')
            cx += p.x_advance * k
        self.add(f'<g transform="translate({x0:.1f} {y:.1f})" fill="{fill}">{"".join(out)}</g>')
        return w

    def wrap(self, x, y, s, size, fill, name="regular", max_w=300, lead=1.35):
        line, lines = "", []
        for word in s.split():
            t = f"{line} {word}".strip()
            if width(t, size, name) > max_w and line:
                lines.append(line)
                line = word
            else:
                line = t
        lines.append(line)
        for i, l in enumerate(lines):
            self.text(x, y + i * size * lead, l, size, fill, name)
        return len(lines) * size * lead

    def svg(self) -> str:
        defs = "".join(self.defs) + "".join(f'<path id="{gid}" d="{glyph_path(*key)}"/>' for key, gid in self.glyphs.items())
        style = f"<style>{self.css}</style>" if self.css else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'role="img" aria-labelledby="t d"><title id="t">{self.title}</title><desc id="d">{self.desc}</desc>'
                f'{style}<defs>{defs}</defs>{"".join(self.body)}</svg>\n')
