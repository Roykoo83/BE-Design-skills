#!/usr/bin/env python3
"""be_pptx — native, editable PowerPoint drawing toolkit for the be-design skill.

Everything is drawn as real PowerPoint shapes, text runs, tables and pictures,
so a person can finish the file by hand in PowerPoint.

Author in canvas pixels; the toolkit converts to EMU/points per format:
    "16:9"  1600 x 900   (13.333 x 7.5 in)
    "4:3"   1600 x 900 drawing centred on a 10 x 7.5 in slide
    "a4"     794 x 1123  (210 x 297 mm, portrait)
    "a4l"   1123 x 794   (landscape)
    "a3"    1123 x 1587  (297 x 420 mm, portrait)

Usage:
    from be_pptx import Deck
    d = Deck(fmt="16:9", theme="esc-vermilion")
    s = d.slide(bg="brand")
    s.text(90, 300, 1200, 120, "Title", "display", color="on_brand")
    d.save("out/demo.pptx")

A theme may also carry a template: "base_pptx" (use that file's masters and layouts),
"backgrounds" (one picture per slide role), "logo" and "safe" (the box the drawing is fitted into).
Fonts are never bundled: a theme names its faces and PowerPoint substitutes when one is missing.
Requires: python-pptx (pip install python-pptx). Pillow is optional (photo cropping).
"""
import json
import os
import re
import sys

for _s in (sys.stdout, sys.stderr):      # Windows pipes default to cp949
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent

# format -> (canvas_w, canvas_h, emu_per_px, pt_per_px)
FORMATS = {
    "16:9": (1600, 900, 7620, 0.6),
    "4:3": (1600, 900, 5715, 0.45),         # same 1600 x 900 drawing, scaled to a 10 x 7.5 in slide and centred
    "a4": (794, 1123, 9525, 0.75),
    "a4l": (1123, 794, 9525, 0.75),
    "a3": (1123, 1587, 9525, 0.75),
    "mobile": (540, 960, 11430, 0.9),      # 9:16 phone screen, 6.75 x 12 in
}
# exact page sizes in EMU where the px grid does not land on them
# 4:3 slide: the 16:9 drawing keeps its proportions; the bands above and below take the slide colour
SLIDE_43 = (9144000, 6858000)

PAGE_EMU = {
    "a4": (7560000, 10692000),
    "a4l": (10692000, 7560000),
    "a3": (10692000, 15120000),
}

# used when a theme names no fonts. "|b" = no separate bold family, set the bold flag
DEFAULT_FONTS = {
    "display": {"ea": "Pretendard ExtraBold"},
    "body": {"ea": {"400": "Pretendard", "500": "Pretendard Medium", "600": "Pretendard SemiBold",
                    "700": "Pretendard|b", "800": "Pretendard ExtraBold"}},
    "numeric": {"ea": "Pretendard ExtraBold"},
    "label": {"ea": "Pretendard SemiBold"},
}
ROLES = ("cover", "section", "content", "closing")
FIXED = "be-design background"     # shapes with this name keep their place when a slide's drawing is shifted
HOME = Path(os.environ.get("BE_DESIGN_HOME") or Path.home() / ".be-design")   # the user's own sets, themes, templates, notes

# numbers, times, dates, percentages -> numeric font
_NUM = re.compile(r"\d[\d,.:/%+\-–~]*\d|\d")

ALIGN = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
ANCHOR = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}


def rgb(hex_str):
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _font_dirs():
    home = Path.home()
    dirs = [home / "Library/Fonts", Path("/Library/Fonts"),
            home / ".fonts", home / ".local/share/fonts", Path("/usr/share/fonts")]
    windir = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if windir:
        dirs.append(Path(windir) / "Fonts")
    local = os.environ.get("LOCALAPPDATA")
    if local:
        dirs.append(Path(local) / "Microsoft/Windows/Fonts")
    return [d for d in dirs if d.exists()]


def _font_files():
    files = []
    for d in _font_dirs():
        try:
            files += [p.name.lower().replace(" ", "").replace("-", "").replace("_", "")
                      for p in d.rglob("*") if p.suffix.lower() in (".ttf", ".otf", ".ttc")]
        except OSError:
            pass
    return files


_WEIGHT = r"\|b$| (Thin|ExtraLight|Light|Regular|Medium|SemiBold|Bold|ExtraBold|Black)$"


def theme_fonts(theme):
    """Family names a theme uses (weight suffixes removed)."""
    fams = set()
    for role in (theme.get("fonts") or {}).values():
        for spec in role.values():
            for name in ([spec] if isinstance(spec, str) else spec.values()):
                fams.add(re.sub(_WEIGHT, "", name))
    return sorted(fams)


def fonts_installed(families):
    """{family: bool} by font file name lookup. A miss is a hint, not proof: PowerPoint decides."""
    files = _font_files()
    return {f: any(f.lower().replace(" ", "") in n for n in files) for f in families}


def find_theme(name):
    """A path, a theme in the user's home (~/.be-design/themes), or one shipped with the skill."""
    for p in (Path(name), HOME / "themes" / f"{name}.json", HOME / "themes" / name / "theme.json",
              SKILL / "themes" / f"{name}.json"):
        if p.is_file():
            return p
    raise ValueError(f"'{name}' 테마가 없습니다. 있는 테마: {', '.join(list_themes())}")


def list_themes():
    out = [p.stem for p in sorted((SKILL / "themes").glob("*.json"))]
    if (HOME / "themes").is_dir():
        out += [p.stem for p in sorted((HOME / "themes").glob("*.json"))]
        out += [p.parent.name for p in sorted((HOME / "themes").glob("*/theme.json"))]
    return out


def load_theme(name):
    p = find_theme(name)
    t = json.loads(p.read_text(encoding="utf-8-sig"))
    t.setdefault("fonts", DEFAULT_FONTS)
    t["_dir"] = str(p.parent)          # pictures named in the theme are looked up from here
    return t


class Slide:
    def __init__(self, deck, slide):
        self.d = deck
        self._s = slide
        self.W, self.H = deck.W, deck.H
        self.flip = False      # True: the part wanted a dark slide but the template's light art is shown instead

    # --- helpers --------------------------------------------------------

    def _e(self, v):
        return Emu(int(round(v * self.d.emu)))

    def _pt(self, v):
        return Pt(round(v * self.d.ptpx, 1))

    def col(self, c):
        """Theme colour name or '#RRGGBB' -> '#RRGGBB'."""
        if c is None:
            return None
        if c.startswith("#"):
            return c
        if self.flip and c == "on_brand":
            c = "ink"
        by_role = (self.d.theme.get("colors_by_role") or {}).get(self.d.role) or {}     # e.g. light text on a dark cover picture
        return by_role.get(c) or self.d.theme["colors"][c]

    def _style_shape(self, sp, fill, line, line_w, shadow, dash=None):
        if fill:
            sp.fill.solid()
            sp.fill.fore_color.rgb = rgb(self.col(fill))
        else:
            sp.fill.background()
        if line:
            sp.line.color.rgb = rgb(self.col(line))
            sp.line.width = Pt(line_w * self.d.ptpx)
            if dash:
                self._dash(sp, dash)
        else:
            sp.line.fill.background()
        sp.shadow.inherit = False
        if shadow:
            self._shadow(sp)
        if sp.has_text_frame:
            sp.text_frame.text = ""
        return sp

    @staticmethod
    def _dash(sp, kind="dash"):
        ln = sp.line._get_or_add_ln()
        for old in ln.findall(qn("a:prstDash")):
            ln.remove(old)
        d = ln.makeelement(qn("a:prstDash"), {"val": kind})
        ln.append(d)

    def _shadow(self, sp, blur=22, dist=6, alpha=14):
        spPr = sp._element.spPr
        for old in spPr.findall(qn("a:effectLst")):
            spPr.remove(old)
        eff = spPr.makeelement(qn("a:effectLst"), {})
        sh = eff.makeelement(qn("a:outerShdw"), {
            "blurRad": str(int(blur * self.d.emu)), "dist": str(int(dist * self.d.emu)),
            "dir": "5400000", "algn": "t", "rotWithShape": "0"})
        clr = sh.makeelement(qn("a:srgbClr"), {"val": "000000"})
        clr.append(clr.makeelement(qn("a:alpha"), {"val": str(alpha * 1000)}))
        sh.append(clr)
        eff.append(sh)
        spPr.append(eff)

    # --- shapes ---------------------------------------------------------

    def rect(self, x, y, w, h, fill=None, line=None, line_w=1, radius=None, shadow=False):
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
        sp = self._s.shapes.add_shape(kind, self._e(x), self._e(y), self._e(w), self._e(h))
        if radius:
            sp.adjustments[0] = min(0.5, radius / min(w, h))
        return self._style_shape(sp, fill, line, line_w, shadow)

    def oval(self, x, y, w, h=None, fill=None, line=None, line_w=1, shadow=False):
        h = w if h is None else h
        sp = self._s.shapes.add_shape(MSO_SHAPE.OVAL, self._e(x), self._e(y), self._e(w), self._e(h))
        return self._style_shape(sp, fill, line, line_w, shadow)

    def slant(self, x, y, w, h, fill, lean=0.35, flip=False):
        """Parallelogram band (the slanted title strip). lean = slant as a share of height."""
        sp = self._s.shapes.add_shape(MSO_SHAPE.PARALLELOGRAM, self._e(x), self._e(y), self._e(w), self._e(h))
        sp.adjustments[0] = min(1.0, lean * h / w * (w / h) if w < h else lean)
        if flip:
            sp.element.spPr.get_or_add_xfrm().set("flipH", "1")
        return self._style_shape(sp, fill, None, 1, False)

    def chevron(self, x, y, w, h, fill, first=False):
        kind = MSO_SHAPE.PENTAGON if first else MSO_SHAPE.CHEVRON
        sp = self._s.shapes.add_shape(kind, self._e(x), self._e(y), self._e(w), self._e(h))
        sp.adjustments[0] = min(0.5, 0.32 * h / w * 1.4)
        return self._style_shape(sp, fill, None, 1, False)

    def arrow(self, x, y, w, h, fill):
        sp = self._s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, self._e(x), self._e(y), self._e(w), self._e(h))
        return self._style_shape(sp, fill, None, 1, False)

    def line(self, x1, y1, x2, y2, color="line", width=1.5, dash=None):
        """Straight line between two points. dash: None | 'dash' | 'sysDot' | 'sysDash'."""
        if not dash and (x1 == x2 or y1 == y2):
            # axis-aligned solid rule: a thin filled box renders crisply everywhere (connectors pick up theme effects)
            if y1 == y2:
                return self.rect(min(x1, x2), y1 - width / 2, abs(x2 - x1), width, fill=color)
            return self.rect(x1 - width / 2, min(y1, y2), width, abs(y2 - y1), fill=color)
        ln = self._s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, self._e(x1), self._e(y1), self._e(x2), self._e(y2))
        ln.line.color.rgb = rgb(self.col(color))
        ln.line.width = Pt(width * self.d.ptpx)
        if dash:
            self._dash(ln, dash)
        return ln

    # --- text -----------------------------------------------------------

    @staticmethod
    def _pick(spec, weight):
        """spec: 'Family' or {weight: 'Family'} -> family name nearest to weight."""
        if isinstance(spec, str):
            return spec
        table = {int(k): v for k, v in spec.items()}
        return table.get(weight) or table[min(table, key=lambda k: abs(k - weight))]

    def _apply_font(self, run, weight, numeric, style=None):
        tf = self.d.theme.get("fonts") or DEFAULT_FONTS
        # {"display": {"ea": spec, "latin": spec}, "body": {...}, "numeric": {...}, "label": {...}}
        # numerals inside a sentence stay in that sentence's face; only the "number" style gets the numeric face
        want = {"number": "numeric", "display": "display", "title": "display", "eyebrow": "label", "caption": "label"}.get(style, "body")
        role = tf.get(want) or tf.get("body") or DEFAULT_FONTS["body"]
        ea = self._pick(role.get("ea") or role["latin"], weight)
        latin = self._pick(role.get("latin") or role["ea"], weight)
        # a trailing "|b" means: this family has no separate bold name, use the bold flag
        run.font.bold = latin.endswith("|b") or ea.endswith("|b")
        latin, ea = latin.removesuffix("|b"), ea.removesuffix("|b")
        run.font.name = latin
        # python-pptx sets only the Latin face; Hangul needs the East Asian face too
        rPr = run.font._rPr
        for tag in ("a:ea", "a:cs"):
            for old in rPr.findall(qn(tag)):
                rPr.remove(old)
            rPr.append(rPr.makeelement(qn(tag), {"typeface": ea}))

    def text(self, x, y, w, h, content, style="body", color="ink", weight=None,
             align="left", anchor="top", line_spacing=None, num_font=True, size=None,
             space_after=0):
        """content: str | list of paragraphs. A paragraph is str or a list of
        (text, colour_or_None, weight_or_None) runs. '\\n' in a str starts a new paragraph."""
        st = self.d.theme["type"][style]
        size_px = size or st["size"][self.d.fkey]
        weight = weight or st["weight"]
        spacing = st.get("spacing", 0)
        line_spacing = line_spacing or st.get("line", 1.2)

        box = self._s.shapes.add_textbox(self._e(x), self._e(y), self._e(w), self._e(h))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = ANCHOR[anchor]

        paras = content.split("\n") if isinstance(content, str) else content
        for i, para in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = ALIGN[align]
            p.line_spacing = line_spacing
            if space_after:
                p.space_after = self._pt(space_after)
            runs = [(para, None, None)] if isinstance(para, str) else para
            for txt, rcolor, rweight in runs:
                wt = rweight or weight
                for piece, is_num in self._split_numeric(txt) if num_font else [(txt, False)]:
                    r = p.add_run()
                    r.text = piece
                    self._apply_font(r, wt, is_num, style)
                    r.font.size = self._pt(size_px)
                    name = rcolor or color
                    if self.flip and name in ("paper", "white"):
                        name = "ink"
                    r.font.color.rgb = rgb(self.col(name))
                    if spacing and not is_num:
                        r.font._rPr.set("spc", str(int(spacing * size_px * self.d.ptpx * 100)))
        return box

    @staticmethod
    def _split_numeric(txt):
        out, pos = [], 0
        for m in _NUM.finditer(txt):
            if m.start() > pos:
                out.append((txt[pos:m.start()], False))
            out.append((m.group(), True))
            pos = m.end()
        if pos < len(txt):
            out.append((txt[pos:], False))
        return out or [(txt, False)]

    # --- pictures -------------------------------------------------------

    def image(self, path, x, y, w, h, radius=None, circle=False):
        """Place a picture cropped to fill the box (cover). Missing file -> grey placeholder."""
        p = Path(path) if path else Path("__none__")
        if not p.is_file():
            ph = self.oval(x, y, w, h, fill="panel") if circle else self.rect(x, y, w, h, fill="panel", radius=radius)
            self.text(x, y, w, h, "사진", "caption", color="ink3", align="center", anchor="middle")
            return ph
        pic = self._s.shapes.add_picture(str(p), self._e(x), self._e(y))
        iw, ih = pic.image.size
        box_r, img_r = w / h, iw / ih
        if img_r > box_r:      # image wider -> crop sides
            cut = (1 - box_r / img_r) / 2
            pic.crop_left = pic.crop_right = cut
        else:                  # image taller -> crop top/bottom
            cut = (1 - img_r / box_r) / 2
            pic.crop_top = pic.crop_bottom = cut
        pic.left, pic.top, pic.width, pic.height = self._e(x), self._e(y), self._e(w), self._e(h)
        if circle or radius:
            geom = pic._element.spPr.find(qn("a:prstGeom"))
            geom.set("prst", "ellipse" if circle else "roundRect")
            if radius and not circle:
                av = geom.find(qn("a:avLst"))
                if av is None:
                    av = geom.makeelement(qn("a:avLst"), {})
                    geom.append(av)
                av.append(av.makeelement(qn("a:gd"), {
                    "name": "adj", "fmla": f"val {int(min(0.5, radius / min(w, h)) * 100000)}"}))
        return pic

    def icon(self, name, x, y, size, color="white"):
        """Icon PNG from icons/<color>/<name>.png (color: white | ink | red)."""
        p = SKILL / "icons" / color / f"{name}.png"
        if not p.is_file():
            self.d.warnings.append(f"아이콘 없음: {color}/{name}")
            return None
        return self._s.shapes.add_picture(str(p), self._e(x), self._e(y), self._e(size), self._e(size))

    # --- table ----------------------------------------------------------

    def table(self, x, y, w, rows, col_widths=None, row_h=None, header_fill="brand",
              header_color="on_brand", align=None, style="body", zebra=True):
        """rows[0] is the header. align: list of 'left'|'center'|'right' per column."""
        n_r, n_c = len(rows), len(rows[0])
        row_h = row_h or self.d.theme["type"][style]["size"][self.d.fkey] * 2.4
        gf = self._s.shapes.add_table(n_r, n_c, self._e(x), self._e(y), self._e(w), self._e(row_h * n_r))
        tbl = gf.table
        tbl.first_row = False
        tbl.horz_banding = False
        widths = col_widths or [w / n_c] * n_c
        for i, cw in enumerate(widths):
            tbl.columns[i].width = self._e(cw)
        align = align or ["left"] + ["center"] * (n_c - 1)
        size_px = self.d.theme["type"][style]["size"][self.d.fkey]
        for ri, row in enumerate(rows):
            tbl.rows[ri].height = self._e(row_h)
            for ci, val in enumerate(row):
                cell = tbl.cell(ri, ci)
                cell.text = ""
                cell.margin_left = cell.margin_right = self._e(size_px * 0.8)
                cell.margin_top = cell.margin_bottom = self._e(size_px * 0.3)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                if ri == 0:
                    bg = self.col(header_fill)
                elif zebra and ri % 2 == 0:
                    bg = self.col("panel")
                else:
                    bg = self.col("paper")
                cell.fill.fore_color.rgb = rgb(bg)
                self._cell_borders(cell, None if ri in (0, n_r - 1) else self.col("line"))
                p = cell.text_frame.paragraphs[0]
                p.alignment = ALIGN[align[ci]]
                wt = 700 if (ri == 0 or ci == 0) else 400
                colr = header_color if ri == 0 else "ink"
                for piece, is_num in self._split_numeric(str(val)):
                    r = p.add_run()
                    r.text = piece
                    self._apply_font(r, wt, is_num)
                    r.font.size = self._pt(size_px)
                    r.font.color.rgb = rgb(self.col(colr))
        return tbl

    def _cell_borders(self, cell, bottom=None, width_px=1):
        tcPr = cell._tc.get_or_add_tcPr()
        for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
            for old in tcPr.findall(qn(tag)):
                tcPr.remove(old)
        for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
            ln = tcPr.makeelement(qn(tag), {})
            if tag == "a:lnB" and bottom:
                ln.set("w", str(int(width_px * self.d.ptpx * 12700)))
                fill = ln.makeelement(qn("a:solidFill"), {})
                fill.append(fill.makeelement(qn("a:srgbClr"), {"val": bottom.lstrip("#")}))
                ln.append(fill)
            else:
                ln.append(ln.makeelement(qn("a:noFill"), {}))
            tcPr.append(ln)

    def notes(self, text):
        self._s.notes_slide.notes_text_frame.text = text


class Deck:
    def __init__(self, fmt="16:9", theme="esc-vermilion"):
        if fmt not in FORMATS:
            raise ValueError(f"fmt must be one of {list(FORMATS)}")
        self.fmt = fmt
        self.fkey = "deck" if fmt in ("16:9", "4:3") else "page"
        self.W, self.H, self.emu, self.ptpx = FORMATS[fmt]
        self.warnings = []
        self.role = "content"        # set by build.py before each part is drawn
        self._shift = {}             # slide_id -> (dx, dy) EMU, applied on save to every shape not named FIXED
        self._checked = set()
        self.theme = None
        self.use_theme(load_theme(theme) if isinstance(theme, str) else theme)
        base = self._asset(self.theme.get("base_pptx"))
        if self.theme.get("base_pptx") and not base:
            raise ValueError(f"양식 파일이 없습니다: {self.theme['base_pptx']}")
        self.prs = Presentation(str(base)) if base else Presentation()
        if base:
            self._clear_slides()
            ratio = self.prs.slide_width / self.prs.slide_height
            want = self.W / self.H if fmt != "4:3" else 4 / 3
            if abs(ratio - want) > 0.02:
                raise ValueError(f"양식 파일의 화면 비율({ratio:.2f})이 판형 {fmt}와 다릅니다. "
                                 "16:9 양식은 format 16:9, 4:3 양식은 format 4:3으로 만드세요.")
        elif fmt == "4:3":
            self.prs.slide_width, self.prs.slide_height = (Emu(v) for v in SLIDE_43)
        elif fmt in PAGE_EMU:
            self.prs.slide_width, self.prs.slide_height = (Emu(v) for v in PAGE_EMU[fmt])
        else:
            self.prs.slide_width = Emu(self.W * self.emu)
            self.prs.slide_height = Emu(self.H * self.emu)
        # the drawing grid follows the real slide width, so a template of any size works
        self.SW, self.SH = int(self.prs.slide_width), int(self.prs.slide_height)
        self.emu0 = self.SW / self.W
        self.band = (self.SH - self.H * self.emu0) / 2 if fmt == "4:3" else 0     # EMU above and below the drawing

    # --- theme ----------------------------------------------------------

    def use_theme(self, theme):
        """Switch theme; later slides are drawn with it (a sample deck shows several directions in one file)."""
        self.theme = theme
        key = theme.get("name", "")
        if key not in self._checked:
            self._checked.add(key)
            missing = [f for f, ok in fonts_installed(theme_fonts(theme)).items() if not ok]
            if missing:
                self.warnings.append(f"글꼴이 설치되어 있지 않은 것 같습니다: {', '.join(missing)} (테마 {key}). "
                                     "없으면 PowerPoint가 다른 글꼴로 바꿔 보여 줍니다. 설치 방법은 README의 글꼴 항목에 있습니다.")

    def _asset(self, rel):
        """Path of a file named in the theme: absolute, or relative to the theme file."""
        if not rel:
            return None
        p = Path(rel).expanduser()
        if not p.is_absolute():
            p = Path(self.theme.get("_dir", ".")) / p
        return p if p.is_file() else None

    def _clear_slides(self):
        """Drop every slide of the template file; its masters, layouts and theme stay."""
        ids = self.prs.slides._sldIdLst
        for sld in list(ids):
            self.prs.part.drop_rel(sld.rId)
            ids.remove(sld)

    def _layout(self, role):
        want = (self.theme.get("layouts") or {}).get(role) or (self.theme.get("layouts") or {}).get("content")
        if want is not None:
            for i, lay in enumerate(self.prs.slide_layouts):
                if lay.name == want or i == want:
                    return lay
            self.warnings.append(f"양식에 '{want}' 레이아웃이 없어 빈 레이아웃을 썼습니다.")
        for lay in self.prs.slide_layouts:
            if lay.name.lower() in ("blank", "빈 화면"):
                return lay
        return self.prs.slide_layouts[min(6, len(self.prs.slide_layouts) - 1)]

    def _raw_picture(self, s, path, left, top, width, height=None):
        pic = s.shapes.add_picture(str(path), Emu(int(left)), Emu(int(top)), Emu(int(width)),
                                   Emu(int(height)) if height else None)
        pic.name = FIXED
        return pic

    def slide(self, bg="paper"):
        t, role = self.theme, self.role
        s = self.prs.slides.add_slide(self._layout(role))
        for ph in list(s.placeholders):               # we draw our own text boxes
            ph._element.getparent().remove(ph._element)
        # fit the 1600 x 900 (or page) drawing into the theme's safe box, keeping its proportions
        safe = (t.get("safe") or {}).get(role) or (t.get("safe") or {}).get("all") or [0, 0, 100, 100]
        sx, sy, sw, sh = (v / 100 for v in safe)
        draw_h = self.H * self.emu0
        k = min(sw, sh * (self.SH - 2 * self.band) / draw_h) if safe != [0, 0, 100, 100] else 1
        self.emu = self.emu0 * k
        self.ptpx = self.emu / 12700
        dx = sx * self.SW + (sw * self.SW - self.W * self.emu) / 2
        dy = self.band + sy * (self.SH - 2 * self.band) + (sh * (self.SH - 2 * self.band) - self.H * self.emu) / 2
        self._shift[s.slide_id] = (int(dx), int(dy))
        sl = Slide(self, s)
        bgs = t.get("backgrounds") or {}
        pic = self._asset(bgs.get(role) or bgs.get("all"))
        # the part's own colour background is painted when there is no template art, or the theme asks for it on this role
        painted = role in (t.get("paint") or []) or not (pic or t.get("base_pptx"))
        sl.flip = not painted and bg in ("brand", "ink", "brand_dark") and role not in (t.get("dark_roles") or [])
        if painted:
            r = sl.rect(0, 0, 1, 1, fill=bg)
            r.left, r.top, r.width, r.height = Emu(-12700), Emu(-12700), Emu(self.SW + 25400), Emu(self.SH + 25400)
            r.name = FIXED
        if pic and not painted:
            self._raw_picture(s, pic, 0, 0, self.SW, self.SH)
        logo = t.get("logo") or {}
        lp = self._asset((logo.get("paths") or {}).get(role) or logo.get("path"))     # paths: a different file per role
        if lp and role in (logo.get("on") or ROLES):
            x, y, w = (logo.get("box") or {}).get(role) or logo.get("at") or [84, 4, 12]      # percent of the slide
            self._raw_picture(s, lp, x / 100 * self.SW, y / 100 * self.SH, w / 100 * self.SW)
        return sl

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not getattr(self, "_shifted", False):
            for s in self.prs.slides:
                dx, dy = self._shift.get(s.slide_id, (0, 0))
                if not (dx or dy):
                    continue
                for sp in s.shapes:
                    if sp.name == FIXED:
                        continue
                    sp.left, sp.top = Emu(sp.left + dx), Emu(sp.top + dy)
            self._shifted = True
        cp = self.prs.core_properties                # neither the library's nor the template owner's name goes out
        cp.author = cp.last_modified_by = "be-design"
        cp.title = cp.subject = cp.keywords = cp.comments = cp.category = ""
        self.prs.save(str(path))
        for w in self.warnings:
            print("알림:", w, file=sys.stderr)
        return str(path)


if __name__ == "__main__":
    report = {"formats": list(FORMATS), "home": str(HOME), "themes": {}}
    for name in list_themes():
        fams = theme_fonts(load_theme(name))
        report["themes"][name] = fonts_installed(fams)
    print(json.dumps(report, ensure_ascii=False, indent=1))
