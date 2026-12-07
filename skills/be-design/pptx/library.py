#!/usr/bin/env python3
"""library — keep, list and reuse template sets, and keep the correction notes.

    python library.py list
    python library.py show <id>
    python library.py use  <id> <work/recipe.json>          copy a set's recipe to work on
    python library.py save <id> <recipe.json> --name "이름" --purpose "언제 쓰나" [--preview x.png] [--force]
    python library.py designs                                the user's own designs and the shipped themes
    python library.py notes                                  print the correction notes
    python library.py note --target "부품/세트/테마" --wrong "무엇이 틀렸나" --fix "어떻게 고쳤나" --scope once|set|all [--set <id>]

A set = set.json (what it is for) + recipe.json (slide order, parts, placeholder content,
format, theme, theme_overrides). Sets shipped with the skill live in library/base/.
Sets the user confirmed live in ~/.be-design/sets/ and the notes in ~/.be-design/notes/,
outside the skill folder, so an update or reinstall of the skill never touches them.
"""
import argparse
import datetime
import json
import re
import shutil
import sys

for _s in (sys.stdout, sys.stderr):      # Windows pipes default to cp949
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from be_pptx import HOME, SKILL, fonts_installed, load_theme, theme_fonts  # noqa: E402

BASE = Path(__file__).resolve().parent.parent / "library" / "base"
MINE = HOME / "sets"
NOTES = HOME / "notes" / "CORRECTIONS.md"
SCOPES = {"once": "이번 파일만", "set": "이 세트", "design": "이 디자인", "all": "모든 문서"}


def _sets():
    out = {}
    for group, root in (("base", BASE), ("mine", MINE)):                 # mine wins on the same id
        for p in sorted(root.glob("*/set.json")):
            meta = json.loads(p.read_text(encoding="utf-8"))
            meta["_dir"], meta["_group"] = p.parent, group
            out[p.parent.name] = meta
    return out


def cmd_list(_):
    rows = [{"id": k, "이름": v["name"], "용도": v["purpose"], "판형": v["format"], "테마": v["theme"],
             "장수": v["slides"], "구분": "내 세트" if v["_group"] == "mine" else "기본", "저장일": v["saved"]}
            for k, v in _sets().items()]
    print(json.dumps(rows, ensure_ascii=False, indent=1))


def _get(set_id):
    sets = _sets()
    if set_id not in sets:
        sys.exit(f"'{set_id}' 세트가 없습니다. 있는 세트: {', '.join(sets) or '없음'}")
    return sets[set_id]


def cmd_show(a):
    meta = _get(a.id)
    recipe = json.loads((meta["_dir"] / "recipe.json").read_text(encoding="utf-8"))
    print(json.dumps({"set": {k: v for k, v in meta.items() if not k.startswith("_")},
                      "parts": [s["part"] for s in recipe["slides"]], "recipe": recipe},
                     ensure_ascii=False, indent=1))


def cmd_use(a):
    meta = _get(a.id)
    dest = Path(a.dest)
    if dest.exists():
        sys.exit(f"{dest} 가 이미 있습니다. 다른 이름을 쓰세요.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(meta["_dir"] / "recipe.json", dest)
    print(json.dumps({"copied": str(dest), "from": a.id, "next": "내용을 바꾼 뒤 build.py로 만드세요."}, ensure_ascii=False))


def cmd_save(a):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}", a.id):   # never a path: the id becomes a folder name
        sys.exit("세트 id는 영문·숫자·하이픈·밑줄만 씁니다 (40자 이내).")
    recipe = json.loads(Path(a.recipe).read_text(encoding="utf-8-sig"))
    target = MINE / a.id
    if target.exists() and not a.force:
        sys.exit(f"내 세트 '{a.id}'가 이미 있습니다. 덮어쓰려면 사용자에게 확인한 뒤 --force 를 붙이세요.")
    target.mkdir(parents=True, exist_ok=True)
    (target / "recipe.json").write_text(json.dumps(recipe, ensure_ascii=False, indent=1), encoding="utf-8")
    meta = {"name": a.name, "purpose": a.purpose, "format": recipe.get("format", "16:9"),
            "theme": recipe.get("theme", "esc-vermilion"), "slides": len(recipe["slides"]),
            "saved": datetime.date.today().isoformat()}
    (target / "set.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.preview and Path(a.preview).is_file():
        shutil.copyfile(a.preview, target / ("preview" + Path(a.preview).suffix))
    print(json.dumps({"saved": a.id, "dir": str(target)}, ensure_ascii=False))


def cmd_note(a):
    NOTES.parent.mkdir(parents=True, exist_ok=True)
    if not NOTES.exists():
        NOTES.write_text("# 오답노트\n\n", encoding="utf-8")
    if a.scope == "set" and not a.set:
        sys.exit("--scope set 에는 --set <세트 id> 가 필요합니다.")
    if a.scope == "design" and not a.design:
        sys.exit("--scope design 에는 --design <디자인 이름> 이 필요합니다.")
    which = a.set if a.scope == "set" else a.design if a.scope == "design" else None
    scope = SCOPES[a.scope] + (f" ({which})" if which else "")
    entry = (f"## {datetime.date.today().isoformat()} · {a.target}\n\n"
             f"- 틀린 것: {a.wrong}\n- 고친 것: {a.fix}\n- 범위: {scope}\n\n")
    with NOTES.open("a", encoding="utf-8") as f:
        f.write(entry)
    print(json.dumps({"noted": a.target, "scope": scope, "file": str(NOTES)}, ensure_ascii=False))


def cmd_designs(_):
    rows = []
    mine = sorted(p.stem for p in (HOME / "themes").glob("*.json")) + sorted(p.parent.name for p in (HOME / "themes").glob("*/theme.json"))
    for group, names in (("내 디자인", mine), ("기본 테마", sorted(p.stem for p in (SKILL / "themes").glob("*.json")))):
        for name in names:
            t = load_theme(name)
            missing = [f for f, ok in fonts_installed(theme_fonts(t)).items() if not ok]
            rows.append({"이름": name, "구분": group, "설명": t.get("note", ""), "주색": t["colors"]["brand"],
                         "양식": bool(t.get("backgrounds") or t.get("base_pptx")), "없는 글꼴": missing})
    print(json.dumps(rows, ensure_ascii=False, indent=1))


def cmd_notes(_):
    print(NOTES.read_text(encoding="utf-8") if NOTES.exists() else "오답노트가 아직 없습니다.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    sub.add_parser("designs").set_defaults(fn=cmd_designs)
    sub.add_parser("notes").set_defaults(fn=cmd_notes)
    p = sub.add_parser("show"); p.add_argument("id"); p.set_defaults(fn=cmd_show)
    p = sub.add_parser("use"); p.add_argument("id"); p.add_argument("dest"); p.set_defaults(fn=cmd_use)
    p = sub.add_parser("save"); p.add_argument("id"); p.add_argument("recipe")
    p.add_argument("--name", required=True); p.add_argument("--purpose", required=True)
    p.add_argument("--preview"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_save)
    p = sub.add_parser("note"); p.add_argument("--target", required=True); p.add_argument("--wrong", required=True)
    p.add_argument("--fix", required=True); p.add_argument("--scope", choices=list(SCOPES), required=True)
    p.add_argument("--set"); p.add_argument("--design"); p.set_defaults(fn=cmd_note)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
