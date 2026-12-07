#!/usr/bin/env python3
"""export — turn a recipe into the files of a Claude Slides deck (editable in Claude, not a picture).

    python export.py work/recipe.json work/slides_<name>

Writes  <out>/project/deck.json, <out>/project/deck.css and <out>/project/slides/<id>.html
plus    <out>/handoff.json   what was written, what was skipped, which pictures still need an upload.

Covered parts (16:9 and 4:3): cover, statement, stat_band, numbered_list / esc_list, timeline,
section, process, compare, checklist, table, closing — the plain name and its esc_ twin share one layout.
Other parts are listed under "skipped" for the agent to write by hand (see SLIDES.md).
Nothing is uploaded here: the agent sends the folder with its artifact tool.
"""
import datetime
import html
import json
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):      # Windows pipes default to cp949
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pptx"))
from be_pptx import load_theme, theme_fonts  # noqa: E402

# families the Slides type can load by link (Google Fonts). Anything else falls back to these.
GOOGLE = {"JetBrains Mono", "Hahmlet", "Bricolage Grotesque", "Gasoek One", "Instrument Serif", "Black Han Sans",
          "Noto Sans KR", "IBM Plex Sans KR", "Gothic A1", "Montserrat", "Inter"}
TEXT_FALLBACK = "Noto Sans KR"


def e(v):
    return html.escape("" if v is None else str(v)).replace("\n", "<br>")


def css(theme, text_face, label_face):
    c = theme["colors"]
    v = "\n".join(f"  --{k.replace('_', '-')}: {val};" for k, val in c.items())
    return f""":root {{
{v}
}}
section {{ padding: 128px; background: var(--paper); color: var(--ink); font-family: '{text_face}', Arial, sans-serif;
  display: flex; flex-direction: column; }}
section.dark {{ background: var(--ink); color: var(--paper); }}
section.field {{ background: var(--brand); color: var(--on-brand); }}
h1 {{ font-size: 150px; font-weight: 800; line-height: 1.05; letter-spacing: -0.02em; margin: 0; }}
h2 {{ font-size: 72px; font-weight: 800; line-height: 1.15; letter-spacing: -0.02em; margin: 0; }}
h3 {{ font-size: 38px; font-weight: 700; line-height: 1.25; margin: 0; }}
p {{ font-size: 28px; line-height: 1.45; margin: 0; }}
.eyebrow {{ font-family: '{label_face}', 'Courier New', monospace; font-size: 24px; font-weight: 700; letter-spacing: 0.08em; }}
.soft {{ color: var(--ink2); }}
.accent {{ color: var(--brand); }}
.spacer {{ flex: 1; }}
.head {{ display: flex; flex-direction: row; align-items: center; gap: 24px; margin-bottom: 28px; }}
.key {{ display: flex; align-items: flex-start; padding: 6px 12px; border: 5px solid var(--ink); border-right-width: 11px;
  border-bottom-width: 13px; border-radius: 16px; background: var(--paper); color: var(--ink); }}
.key p {{ font-size: 26px; font-weight: 800; line-height: 1.1; }}
.key.big {{ padding: 22px 30px; min-width: 250px; min-height: 230px; border-width: 8px 20px 24px 8px; border-radius: 40px; }}
.key.big p {{ font-size: 96px; }}
.key.on {{ background: var(--brand); color: var(--on-brand); }}
.bar {{ width: 132px; height: 16px; background: var(--brand); margin: 30px 0; }}
.rule {{ border-top: 4px solid var(--ink); padding-top: 24px; }}
.row {{ display: flex; flex-direction: row; gap: 48px; }}
.cols {{ display: grid; gap: 40px; margin-top: 48px; }}
.col {{ display: flex; flex-direction: column; gap: 14px; padding-top: 24px; border-top: 4px solid var(--ink); }}
.col.first {{ border-top-color: var(--brand); }}
.num {{ font-size: 96px; font-weight: 800; line-height: 1; letter-spacing: -0.02em; }}
.time {{ font-size: 72px; font-weight: 800; line-height: 1; }}
.note {{ margin-top: 40px; padding-left: 24px; border-left: 8px solid var(--brand); }}
.items {{ display: flex; flex-direction: column; margin-top: 36px; }}
.item {{ display: grid; grid-template-columns: 90px 560px 1fr; align-items: center; gap: 24px; padding: 20px 0;
  border-top: 2px solid var(--line); }}
.item .detail {{ font-size: 24px; }}
.pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0; margin-top: 48px; flex: 1; }}
.side {{ display: flex; flex-direction: column; gap: 22px; padding: 44px; }}
.side.to {{ background: var(--brand); color: var(--on-brand); }}
.tick {{ display: flex; flex-direction: row; align-items: center; gap: 18px; }}
.box {{ width: 28px; height: 28px; border: 4px solid var(--ink); }}
table {{ width: 100%; border-collapse: collapse; margin-top: 44px; }}
th {{ font-size: 26px; font-weight: 700; text-align: left; padding: 18px 16px; border-bottom: 4px solid var(--ink); }}
td {{ font-size: 28px; padding: 20px 16px; border-bottom: 2px solid var(--line); }}
.line {{ display: grid; grid-template-columns: 320px 1fr; align-items: center; padding: 18px 0; border-top: 2px solid var(--on-brand); }}
.line .value {{ font-size: 38px; font-weight: 800; }}
section.field .key, section.dark .key {{ border-color: var(--paper); }}
"""


def head(t, eyebrow, title=""):
    mark = t.get("mark", "esc")
    key = f'<div class="key"><p>{e(mark)}</p></div>' if mark else ""
    out = f'<div class="head">{key}<p class="eyebrow">{e(eyebrow)}</p></div>'
    return out + (f"<h2>{e(title)}</h2>" if title else "")


def r_cover(t, title, subtitle="", meta="", brand_label="", kicker=""):
    metas = "".join(f'<p class="eyebrow soft">{e(m.strip())}</p>' for m in meta.split("·")[:3]) if meta else ""
    return ("", f'{head(t, brand_label)}<p class="soft">{e(kicker)}</p><div class="spacer"></div>'
            f'<h1>{e(title)}</h1><div class="bar"></div><h2>{e(subtitle)}</h2><div class="spacer"></div>'
            f'<div class="rule row">{metas}</div>')


def r_statement(t, eyebrow, text, by="", footer=""):
    lines = text.split("\n")
    accent = ' class="accent"'           # kept out of the f-string: backslashes there break Python 3.9-3.11
    body = "".join(f'<h1{accent if i == len(lines) - 1 and len(lines) > 1 else ""}>{e(l)}</h1>' for i, l in enumerate(lines))
    return ("dark", f'{head(t, eyebrow)}<div class="spacer"></div>{body}<div class="spacer"></div>'
            + (f'<p class="eyebrow">{e(by)}</p>' if by else ""))


def r_stat_band(t, eyebrow, statement, stats, note="", footer=""):
    cols = "".join(f'<div class="col{" first" if i == len(stats) - 1 else ""}"><p class="num{" accent" if i == len(stats) - 1 else ""}">{e(n)}</p>'
                   f'<p class="soft">{e(lab)}</p></div>' for i, (n, lab) in enumerate(stats))
    return ("", f'{head(t, eyebrow, statement)}<div class="cols" style="grid-template-columns: repeat({len(stats)}, 1fr)">{cols}</div>'
            + (f'<p class="note">{e(note)}</p>' if note else ""))


def r_list(t, eyebrow, title, items, footer=""):
    rows = "".join(f'<div class="item"><div class="key{" on" if i == 0 else ""}"><p>{i + 1}</p></div><h3>{e(it[0])}</h3>'
                   f'<div><p>{e(it[1] if len(it) > 1 else "")}</p><p class="detail soft">{e(it[2] if len(it) > 2 else "")}</p></div></div>'
                   for i, it in enumerate(items))
    return ("", f'{head(t, eyebrow, title)}<div class="items">{rows}</div>')


def r_timeline(t, eyebrow, title, steps, footer=""):
    cols = "".join(f'<div class="col{" first" if i == 0 else ""}"><p class="time{" accent" if i == 0 else ""}">{e(s[0])}</p>'
                   f'<h3>{e(s[1])}</h3><p class="soft">{e(s[2] if len(s) > 2 else "")}</p></div>' for i, s in enumerate(steps))
    return ("", f'{head(t, eyebrow, title)}<div class="cols" style="grid-template-columns: repeat({len(steps)}, 1fr)">{cols}</div>')


def r_section(t, number, title, note=""):
    n = f"{number:02d}" if isinstance(number, int) else str(number)
    return ("field", f'<div class="spacer"></div><div class="row" style="align-items: center"><div class="key big"><p>{e(n)}</p></div>'
            f'<div><h1>{e(title)}</h1><p style="margin-top: 28px">{e(note)}</p></div></div><div class="spacer"></div>')


def r_process(t, eyebrow, title, steps, footer=""):
    cols = "".join(f'<div class="col{" first" if i == len(steps) - 1 else ""}"><p class="num">{i + 1:02d}</p><h3>{e(s[0])}</h3>'
                   f'<p class="soft">{e(s[1] if len(s) > 1 else "")}</p></div>' for i, s in enumerate(steps))
    return ("", f'{head(t, eyebrow, title)}<div class="cols" style="grid-template-columns: repeat({len(steps)}, 1fr)">{cols}</div>')


def r_compare(t, eyebrow, title, left, right, footer=""):
    def side(data, cls):
        return f'<div class="side {cls}"><h3>{e(data[0])}</h3>' + "".join(f"<p>{e(x)}</p>" for x in data[1]) + "</div>"
    return ("", f'{head(t, eyebrow, title)}<div class="pair">{side(left, "from")}{side(right, "to")}</div>')


def r_checklist(t, eyebrow, title, groups, footer=""):
    cols = "".join(f'<div class="col"><h3>{e(name)}</h3>' + "".join(
        f'<div class="tick"><div class="box"></div><p>{e(x)}</p></div>' for x in items) + "</div>" for name, items in groups)
    return ("", f'{head(t, eyebrow, title)}<div class="cols" style="grid-template-columns: repeat({len(groups)}, 1fr)">{cols}</div>')


def r_table(t, eyebrow, title, rows, note="", col_widths=None, footer=""):
    th = "".join(f"<th>{e(c)}</th>" for c in rows[0])
    trs = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
    return ("", f'{head(t, eyebrow, title)}<table><tr>{th}</tr>{trs}</table>' + (f'<p class="eyebrow soft" style="margin-top: 24px">{e(note)}</p>' if note else ""))


def r_closing(t, title, lines, note="", brand_label=""):
    rows = "".join(f'<div class="line"><p class="eyebrow">{e(a)}</p><p class="value">{e(b)}</p></div>' for a, b in lines)
    return ("field", f'{head(t, brand_label)}<h1>{e(title)}</h1><p style="margin-top: 28px">{e(note)}</p><div class="spacer"></div>{rows}')


RENDER = {"cover": r_cover, "statement": r_statement, "stat_band": r_stat_band, "numbered_list": r_list, "list": r_list,
          "timeline": r_timeline, "section": r_section, "process": r_process, "compare": r_compare,
          "checklist": r_checklist, "table": r_table, "closing": r_closing}


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    recipe = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    out = Path(sys.argv[2])
    fmt = recipe.get("format", "16:9")
    if fmt not in ("16:9", "4:3"):
        sys.exit(json.dumps({"exported": False, "error": f"판형 {fmt}는 슬라이드로 열 수 없습니다. 16:9와 4:3만 됩니다."}, ensure_ascii=False))
    theme = load_theme(recipe.get("theme", "esc-vermilion"))
    for group, values in (recipe.get("theme_overrides") or {}).items():
        theme[group] = {**(theme.get(group) or {}), **values} if isinstance(values, dict) else values
    fams = theme_fonts(theme)
    label = next((f for f in fams if "Mono" in f and f in GOOGLE), "JetBrains Mono")
    text = next((f for f in fams if f in GOOGLE and "Mono" not in f), TEXT_FALLBACK)
    replaced = [f for f in fams if f not in GOOGLE]

    (out / "project" / "slides").mkdir(parents=True, exist_ok=True)
    order, skipped = [], []
    for i, spec in enumerate(recipe["slides"], 1):
        spec = dict(spec)
        part = spec.pop("part")
        spec.pop("theme", None)
        fn = RENDER.get(part.removeprefix("esc_"))
        sid = f"s{i:02d}-{part.removeprefix('esc_').replace('_', '-')}"
        if fn is None:
            skipped.append({"n": i, "part": part, "id": sid})
            continue
        cls, body = fn(theme, **spec)
        section = f'<section id="{sid}"' + (f' class="{cls}"' if cls else "") + f">\n{body}\n</section>\n"
        (out / "project" / "slides" / f"{sid}.html").write_text(section, encoding="utf-8")
        order.append(sid)
    if not order:
        sys.exit(json.dumps({"exported": False, "error": "슬라이드로 옮길 수 있는 부품이 없습니다."}, ensure_ascii=False))
    first = recipe["slides"][0]
    title = first.get("title") or "Deck"
    faces = {}
    for fam, w in ((text, "400..900" if text == TEXT_FALLBACK else "400;700;800"), (label, "400;700")):
        faces[fam.lower().replace(" ", "-")] = {
            "family": fam, "href": f"https://fonts.googleapis.com/css2?family={fam.replace(' ', '+')}:wght@{w}&display=swap"}
    deck = {"v": 5, "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
            "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]}, "title": title, "order": order,
            "cover": order[0], "sections": {"s1": {"description": title, "start": order[0]}}, "faces": faces, "designSystems": []}
    if fmt == "4:3":
        deck["size"] = "4:3"
    (out / "project" / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "project" / "deck.css").write_text(css(theme, text, label), encoding="utf-8")
    pictures = [str(p) for p in ((theme.get("backgrounds") or {}).values())] + ([theme["logo"]["path"]] if theme.get("logo") else [])
    report = {"exported": True, "root": str(out.resolve()), "slides": order, "skipped": skipped,
              "fonts": {"text": text, "label": label, "replaced": replaced},
              "template_pictures_not_placed": pictures,
              "next": "SLIDES.md 의 순서대로 Slides 덱을 만들고 이 폴더의 project/ 파일을 보냅니다."}
    (out / "handoff.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
