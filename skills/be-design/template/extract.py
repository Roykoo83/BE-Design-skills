#!/usr/bin/env python3
"""extract — read a PowerPoint file the user wants to use as a design template.

    python extract.py <template.pptx> --id <name>

Writes to ~/.be-design/themes/<name>/ :
    report.json   slide size, colours and fonts in use, layouts, every picture with its place on the slide
    img/          each distinct picture, once
    template.pptx a copy of the file (used when the theme sets "base_pptx")
    theme.json    a DRAFT theme: colours, fonts, background pictures per slide role, logo

The draft is a first guess from counting. Open the pictures in img/, read report.json,
then correct theme.json before building with it (see DESIGN.md, "양식 파일에서 디자인 가져오기").
The template file itself is only read.
"""
import argparse
import colorsys
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

for _s in (sys.stdout, sys.stderr):      # Windows pipes default to cp949
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pptx"))
from be_pptx import HOME, SKILL  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def _hex(c):
    return "#" + c.upper()


def _mix(a, b, t):
    """Blend colour a toward b by t (0..1)."""
    pa, pb = (int(a[i:i + 2], 16) for i in (1, 3, 5)), (int(b[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


def _hls(c):
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)


def _pictures(shapes, sw, sh, saved, img_dir, out, where):
    for sp in shapes:
        if sp.shape_type == 6:                         # group
            _pictures(sp.shapes, sw, sh, saved, img_dir, out, where)
            continue
        if sp.shape_type != 13 or sp.width is None:    # picture
            continue
        try:
            blob, ext = sp.image.blob, sp.image.ext
        except Exception:                              # linked or unreadable picture
            continue
        key = hashlib.sha1(blob).hexdigest()[:10]
        if key not in saved:
            saved[key] = f"img/{key}.{ext}"
            (img_dir / f"{key}.{ext}").write_bytes(blob)
        box = [round(sp.left / sw * 100, 1), round(sp.top / sh * 100, 1),
               round(sp.width / sw * 100, 1), round(sp.height / sh * 100, 1)]
        out.append({"file": saved[key], "where": where, "box_pct": box,
                    "area_pct": round(box[2] * box[3] / 100, 1), "name": sp.name})


def _look(path):
    """(mean lightness 0..1, saturated colours by how often they occur) of a picture; None when it cannot be read."""
    try:
        from PIL import Image
        im = Image.open(path).convert("RGB").resize((64, 36))
    except Exception:
        return None
    px = list(im.getdata())
    light = sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px) / 255
    sat = Counter()
    for r, g, b in px:
        c = "#%02X%02X%02X" % (r // 8 * 8, g // 8 * 8, b // 8 * 8)
        h, l, sv = _hls(c)
        if sv > 0.35 and 0.25 < l < 0.75:
            sat[c] += 1
    return light, [c for c, _ in sat.most_common(6)]


def _theme_part(prs):
    for rel in prs.slide_masters[0].part.rels.values():
        if rel.reltype.endswith("/theme"):
            return rel.target_part.blob.decode("utf-8", "replace")
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--id", required=True, help="theme name: letters, digits, hyphen")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", a.id):
        sys.exit("--id 는 영문·숫자·하이픈만 씁니다.")
    src = Path(a.pptx)
    if not src.is_file():
        sys.exit(f"파일이 없습니다: {src}")
    if (SKILL / "themes" / f"{a.id}.json").exists():
        sys.exit(f"'{a.id}'는 기본 테마 이름입니다. 다른 이름을 쓰세요.")
    dest = HOME / "themes" / a.id
    if dest.exists() and not a.force:
        sys.exit(f"'{a.id}' 테마가 이미 있습니다. 덮어쓰려면 사용자에게 확인한 뒤 --force 를 붙이세요.")
    if dest.resolve() in src.resolve().parents:
        sys.exit("양식 파일이 그 디자인 폴더 안에 있습니다. 파일을 다른 곳에 복사한 뒤 다시 실행하세요.")
    try:                                   # read the template before touching an existing design
        prs = Presentation(str(src))
    except Exception as e:
        sys.exit(f"양식 파일을 열 수 없습니다 ({type(e).__name__}). PowerPoint에서 .pptx로 다시 저장해 보세요.")
    if dest.exists():
        shutil.rmtree(dest)
    img_dir = dest / "img"
    img_dir.mkdir(parents=True)
    shutil.copyfile(src, dest / "template.pptx")
    sw, sh = int(prs.slide_width), int(prs.slide_height)
    ratio = sw / sh
    fmt = "16:9" if abs(ratio - 16 / 9) < 0.03 else "4:3" if abs(ratio - 4 / 3) < 0.03 else \
        "a4" if abs(ratio - 210 / 297) < 0.02 else "a4l" if abs(ratio - 297 / 210) < 0.03 else None

    # colours and fonts written on the slides
    fills, text_cols, latin, ea = Counter(), Counter(), Counter(), Counter()
    for s in prs.slides:
        root = s._element
        for el in root.iter(A + "srgbClr"):
            par = el.getparent().getparent().tag if el.getparent() is not None else ""
            (text_cols if par.endswith("}rPr") or par.endswith("}defRPr") else fills)[_hex(el.get("val"))] += 1
        for el in root.iter(A + "latin"):
            latin[el.get("typeface")] += 1
        for el in root.iter(A + "ea"):
            ea[el.get("typeface")] += 1
    theme_xml = _theme_part(prs)
    scheme = dict(re.findall(r"<a:(dk1|lt1|dk2|lt2|accent[1-6])>\s*<a:(?:srgbClr val|sysClr[^>]*lastClr)=\"([0-9A-Fa-f]{6})\"", theme_xml))
    tfonts = re.findall(r"<a:(major|minor)Font>\s*<a:latin typeface=\"([^\"]*)\"[^>]*/>\s*<a:ea typeface=\"([^\"]*)\"", theme_xml)

    saved, slides = {}, []
    for i, s in enumerate(prs.slides, 1):
        pics = []
        _pictures(s.shapes, sw, sh, saved, img_dir, pics, f"slide {i}")
        title = next((sp.text_frame.text.strip().replace("\n", " ")[:60] for sp in s.shapes
                      if sp.has_text_frame and sp.text_frame.text.strip()), "")
        slides.append({"n": i, "layout": s.slide_layout.name, "first_text": title,
                       "shapes": len(s.shapes), "pictures": pics})
    layouts = []
    for i, lay in enumerate(prs.slide_layouts):
        pics = []
        _pictures(lay.shapes, sw, sh, saved, img_dir, pics, f"layout {lay.name}")
        _pictures(lay.slide_master.shapes, sw, sh, saved, img_dir, pics, "master")
        layouts.append({"index": i, "name": lay.name, "used_by_slides": sum(1 for s in prs.slides if s.slide_layout == lay),
                        "placeholders": [ph.placeholder_format.type.__str__().split(" ")[0] for ph in lay.placeholders],
                        "drawn_shapes": sum(1 for sp in lay.shapes if not sp.is_placeholder), "pictures": pics})

    # candidates
    n = len(slides)
    use = Counter(p["file"] for s in slides for p in s["pictures"])
    bg_by_slide = {s["n"]: max((p for p in s["pictures"] if p["area_pct"] >= 85), key=lambda p: p["area_pct"], default=None) for s in slides}
    bg_files = Counter(p["file"] for p in bg_by_slide.values() if p)
    middle = Counter(p["file"] for k, p in bg_by_slide.items() if p and 1 < k < n)
    logos = [p for s in slides for p in s["pictures"] if p["area_pct"] < 6 and use[p["file"]] >= max(2, n // 4)]
    logo = Counter((p["file"], tuple(p["box_pct"][:3])) for p in logos).most_common(1)

    def bg(k):
        return bg_by_slide.get(k)["file"] if bg_by_slide.get(k) else None

    backgrounds = {}
    if bg(1):
        backgrounds["cover"] = bg(1)
    if middle:
        ranked = [f for f, _ in middle.most_common()]
        backgrounds["content"] = ranked[0]
        if len(ranked) > 1:
            backgrounds["section"] = ranked[1]
    if n > 1 and bg(n):
        backgrounds["closing"] = bg(n)

    # draft colours: the most used saturated colour is the brand, the darkest text colour is the ink
    allc = fills + text_cols
    sat = [(c, k) for c, k in allc.most_common() if _hls(c)[2] > 0.35 and 0.12 < _hls(c)[1] < 0.75]
    brand = sat[0][0] if sat else _hex(scheme.get("accent1", "1F4E9A"))
    darks = [c for c, _ in text_cols.most_common() if _hls(c)[1] < 0.3]
    ink = darks[0] if darks else "#1F1F1F"
    paper = "#FFFFFF"
    colors = {"brand": brand, "brand_dark": _mix(brand, "#000000", 0.25), "brand_soft": _mix(brand, paper, 0.55),
              "brand_tint": _mix(brand, paper, 0.88), "on_brand": "#FFFFFF", "ink": ink, "ink2": _mix(ink, paper, 0.3),
              "ink3": _mix(ink, paper, 0.55), "paper": paper, "panel": _mix(ink, paper, 0.94), "line": _mix(ink, paper, 0.82),
              "white": "#FFFFFF", "accent": brand}
    # fonts: what the slides actually use first, the theme fonts second; no Korean font in the template -> Pretendard
    skip = {None, "", "+mn-lt", "+mj-lt", "+mn-ea", "+mj-ea"}
    f_latin = next((f for f, _ in latin.most_common() if f not in skip), None) or (tfonts[0][1] if tfonts else None)
    f_ea = next((f for f, _ in ea.most_common() if f not in skip), None) or next((t[2] for t in tfonts if t[2]), None)
    ea_guess = not f_ea
    f_ea = f_ea or "Pretendard"

    # look at the background pictures: dark ones need light text, and colours painted into them are not in the XML
    looks = {role: _look(img_dir / Path(f).name) for role, f in backgrounds.items()}
    dark = [r for r, v in looks.items() if v and v[0] < 0.42]
    def far(c):                                   # clearly another colour than the brand
        return sum(abs(int(c[i:i + 2], 16) - int(brand[i:i + 2], 16)) for i in (1, 3, 5)) > 120
    pic_cols = Counter(c for v in looks.values() if v for c in v[1] if far(c))
    if pic_cols:
        colors["accent"] = pic_cols.most_common(1)[0][0]
    base = json.loads((SKILL / "themes" / "esc-ivory.json").read_text(encoding="utf-8"))
    theme = {"name": a.id, "note": f"{src.name} 에서 가져온 디자인 (초안. 그림을 보고 고칠 것)", "from_template": src.name,
             "format": fmt, "mark": "", "mark_end": "", "colors": colors, "type": base["type"]}
    if f_latin or f_ea:
        one = {"ea": {"400": f_ea or f_latin, "700": (f_ea or f_latin) + "|b"},
               "latin": {"400": f_latin or f_ea, "700": (f_latin or f_ea) + "|b"}}
        theme["fonts"] = {"display": {"ea": (f_ea or f_latin) + "|b", "latin": (f_latin or f_ea) + "|b"},
                          "body": one, "numeric": {"ea": (f_ea or f_latin) + "|b", "latin": (f_latin or f_ea) + "|b"}, "label": one}
    if backgrounds:
        theme["backgrounds"] = backgrounds
        theme["safe"] = {"all": [2, 10, 96, 88]}
        if dark:
            theme["dark_roles"] = dark
            light_text = {"ink": "#FFFFFF", "ink2": _mix("#FFFFFF", ink, 0.15), "ink3": _mix("#FFFFFF", ink, 0.45),
                          "line": _mix("#FFFFFF", ink, 0.45), "brand": colors["accent"] if colors["accent"] != ink else "#FFFFFF"}
            theme["colors_by_role"] = {r: dict(light_text) for r in dark}
    if logo:
        (f, (x, y, w)), _ = logo[0]
        theme["logo"] = {"path": f, "at": [x, y, w]}
        # a different logo file on the first or last slide (e.g. a white logo on a dark cover)
        small = {s["n"]: [p for p in s["pictures"] if p["area_pct"] < 6] for s in slides}
        for role, k in (("cover", 1), ("closing", n)):
            other = [p for p in small.get(k, []) if p["file"] != f]
            if other and not any(p["file"] == f for p in small.get(k, [])):
                theme["logo"].setdefault("paths", {})[role] = other[0]["file"]
                theme["logo"].setdefault("box", {})[role] = other[0]["box_pct"][:3]
    art_layouts = [lay["name"] for lay in layouts if lay["drawn_shapes"] or lay["pictures"]]
    if not backgrounds and art_layouts:
        theme["base_pptx"] = "template.pptx"
        theme["layouts"] = {"content": max(layouts, key=lambda lay: lay["used_by_slides"])["name"]}
        theme["safe"] = {"all": [2, 10, 96, 88]}

    report = {"file": src.name, "slides": n, "slide_size_emu": [sw, sh], "ratio": round(ratio, 3), "format": fmt,
              "theme_colors": {k: _hex(v) for k, v in scheme.items()},
              "theme_fonts": [{"role": r, "latin": la, "ea": e} for r, la, e in tfonts],
              "fill_colors_top": fills.most_common(12), "text_colors_top": text_cols.most_common(8),
              "fonts_latin_top": latin.most_common(6), "fonts_ea_top": ea.most_common(6),
              "background_look": {r: {"lightness": round(v[0], 2), "colours": v[1]} for r, v in looks.items() if v},
              "background_pictures": [{"file": f, "slides": [k for k, p in bg_by_slide.items() if p and p["file"] == f]}
                                      for f, _ in bg_files.most_common()],
              "logo_candidates": [{"file": f, "at_pct": list(pos), "times": c}
                                  for (f, pos), c in Counter((p["file"], tuple(p["box_pct"][:3])) for p in logos).most_common(5)],
              "layouts": layouts, "slide_list": slides}
    (dest / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    (dest / "theme.json").write_text(json.dumps(theme, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "theme": a.id, "dir": str(dest), "format": fmt, "slides": n, "pictures_saved": len(saved),
        "draft": {"brand": brand, "ink": ink, "accent": colors["accent"], "font_latin": f_latin,
                  "font_ea": f_ea + (" (양식에 한글 글꼴이 없어 넣은 추천값. 사용자에게 확인)" if ea_guess else ""),
                  "dark_roles": dark,
                  "backgrounds": backgrounds, "logo": theme.get("logo"), "base_pptx": theme.get("base_pptx")},
        "next": "report.json 과 img/ 의 그림을 직접 열어 보고 theme.json 을 고친 뒤, 견본을 만들어 사용자에게 보여 줍니다.",
        "warning": None if fmt else "화면 비율이 16:9, 4:3, A4가 아닙니다. 가장 가까운 판형으로 만들면 배경이 늘어나 보일 수 있습니다."},
        ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
