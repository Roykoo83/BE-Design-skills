#!/usr/bin/env python3
"""build — turn a recipe (JSON) into a .pptx.

    python build.py recipe.json out/name.pptx

Recipe:
    {"format": "16:9" | "4:3" | "a4" | "a4l" | "a3" | "mobile",
     "theme": "esc-vermilion",          (a shipped theme, one in ~/.be-design/themes, or a path)
     "footer": "text shown at the bottom of standard slides",
     "theme_overrides": {"colors": {"brand": "#0A6E4F"}},      (optional)
     "slides": [{"part": "cover", "title": "...", ...}, ...]}

A slide may name its own "theme": the sample deck that shows several design directions uses this.

Each slide names one part from parts.PARTS; the other keys are that part's arguments.
Exit code 0 = saved. 1 = a slide broke a limit or named an unknown part (nothing saved).
"""
import inspect
import json
import sys

for _s in (sys.stdout, sys.stderr):      # Windows pipes default to cp949
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from be_pptx import Deck, load_theme  # noqa: E402
import parts  # noqa: E402


def _theme(name, overrides):
    theme = load_theme(name)
    for group, values in (overrides or {}).items():   # e.g. {"colors": {"brand": "#0A6E4F"}}
        if isinstance(values, dict):
            theme[group] = {**(theme.get(group) or {}), **values}
        else:
            theme[group] = values
    return theme


def _role(part):
    for role in ("cover", "section", "closing"):
        if role in part:
            return role
    return "content"


def build(recipe, out):
    errors = []
    try:
        main = _theme(recipe.get("theme", "esc-vermilion"), recipe.get("theme_overrides"))
        d = Deck(recipe.get("format", "16:9"), main)
    except ValueError as e:
        print(json.dumps({"saved": False, "errors": [str(e)]}, ensure_ascii=False, indent=1))
        return 1
    if not isinstance(recipe.get("slides"), list) or not recipe["slides"]:
        print(json.dumps({"saved": False, "errors": ["레시피에 slides 목록이 없습니다."]}, ensure_ascii=False, indent=1))
        return 1
    for i, spec in enumerate(recipe["slides"], 1):
        spec = dict(spec)
        name = spec.pop("part", None)
        own = spec.pop("theme", None)
        try:
            d.use_theme(_theme(own, recipe.get("theme_overrides")) if own else main)
        except ValueError as e:
            errors.append(f"{i}번: {e}")
            continue
        d.role = _role(name or "")
        fn = parts.PARTS.get(name)
        if fn is None:
            errors.append(f"{i}번: '{name}'이라는 부품이 없습니다. 쓸 수 있는 부품: {', '.join(parts.PARTS)}")
            continue
        params = inspect.signature(fn).parameters
        if "footer" in params and "footer" not in spec and recipe.get("footer"):
            spec["footer"] = recipe["footer"]
        unknown = [k for k in spec if k not in params]
        if unknown:
            errors.append(f"{i}번 {name}: 모르는 칸 {unknown}. 쓸 수 있는 칸: {[p for p in params if p != 'd']}")
            continue
        try:
            fn(d, **spec)
        except (ValueError, TypeError, IndexError, KeyError, AttributeError, OSError) as e:
            errors.append(f"{i}번 {name}: {type(e).__name__}: {e}. 칸의 모양(목록·표의 줄 수, 그림 경로)을 parts.md와 맞춰 보세요.")
    if errors:
        print(json.dumps({"saved": False, "errors": errors}, ensure_ascii=False, indent=1))
        return 1
    path = d.save(out)
    print(json.dumps({"saved": True, "file": path, "slides": len(d.prs.slides),
                      "format": d.fmt, "theme": main["name"],
                      "warnings": d.warnings}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig")), sys.argv[2]))
