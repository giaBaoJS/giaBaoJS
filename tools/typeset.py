"""Text to SVG outlines.

SVGs shown through <img> on GitHub cannot load web fonts, so every string is
shaped with HarfBuzz and emitted as glyph paths. Each glyph is defined once per
document in <defs> and placed with <use>, which keeps the files small.
"""
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
import os as _os
_RR = Path(_os.environ.get("README_ROOT", "/tmp/rdm2"))

FONTS = (_RR / "fonts")


class Font:
    def __init__(self, file):
        path = FONTS / file
        self.key = path.stem.replace("-", "").lower()
        self.tt = TTFont(path)
        self.upem = self.tt["head"].unitsPerEm
        self.glyphset = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def shape(self, text, tracking=0.0):
        """Return [(glyph_name, x_in_font_units)] and the advance width in font units."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True})
        x, out = 0, []
        track = tracking * self.upem
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((self.order[info.codepoint], x + pos.x_offset))
            x += pos.x_advance + track
        return out, x - (track if out else 0)

    def width(self, text, size, tracking=0.0):
        return self.shape(text, tracking)[1] * size / self.upem

    @lru_cache(maxsize=None)
    def outline(self, name):
        pen = SVGPathPen(self.glyphset)
        self.glyphset[name].draw(pen)
        return pen.getCommands()


@lru_cache(maxsize=None)
def font(file):
    return Font(file)


class Doc:
    """Collects glyph definitions for one SVG document."""

    def __init__(self):
        self.defs = {}

    def text(self, s, f, size, x, y, fill, anchor="start", tracking=0.0, opacity=None):
        fnt = font(f) if isinstance(f, str) else f
        glyphs, adv = fnt.shape(s, tracking)
        scale = size / fnt.upem
        w = adv * scale
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        uses = []
        for name, gx in glyphs:
            d = fnt.outline(name)
            if not d:
                continue
            gid = f"{fnt.key}-{name}".replace(".", "_")
            self.defs[gid] = d
            uses.append(f'<use href="#{gid}" x="{gx:.0f}"/>')
        op = f' opacity="{opacity}"' if opacity is not None else ""
        return (f'<g fill="{fill}"{op} transform="translate({x:.2f} {y:.2f}) scale({scale:.5f} {-scale:.5f})">'
                + "".join(uses) + "</g>")

    def wrap(self, s, f, size, max_w, tracking=0.0):
        fnt = font(f)
        lines, cur = [], ""
        for word in s.split():
            trial = f"{cur} {word}".strip()
            if cur and fnt.width(trial, size, tracking) > max_w:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        if cur:
            lines.append(cur)
        return lines

    def svg(self, w, h, body, label, extra_defs=""):
        defs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.defs.items())
        esc = label.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc}" fill="none">'
                f"<title>{esc}</title><defs>{defs}{extra_defs}</defs>{body}</svg>")
