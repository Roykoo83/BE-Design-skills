#!/usr/bin/env python3
"""Install the be-design skill for the current user so /be-design works in any folder.

    python install.py            (Windows: py install.py)

Copies skills/be-design to ~/.claude/skills/be-design (Windows: C:\\Users\\<name>\\.claude\\skills\\be-design).
Your own designs, sets and notes live in ~/.be-design and are never touched.
Also checks Python and the python-pptx package, and installs python-pptx when it is missing.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):      # Windows pipes default to cp949
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SRC = Path(__file__).resolve().parent / "skills" / "be-design"
DST = Path.home() / ".claude" / "skills" / "be-design"


def main():
    if len(sys.argv) > 1:               # any argument (e.g. --help) only prints the usage
        print(__doc__)
        return
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9 이상이 필요합니다. https://www.python.org/downloads/ 에서 설치하세요.")
    try:
        import pptx  # noqa: F401
        pkg = "있음"
    except ImportError:
        r = subprocess.run([sys.executable, "-m", "pip", "install", "python-pptx"], capture_output=True)   # bytes: no decoding
        pkg = "설치함" if r.returncode == 0 else "설치 실패"
    if not (SRC / "SKILL.md").is_file():
        sys.exit("skills/be-design 폴더를 찾을 수 없습니다. 저장소를 통째로 내려받았는지 확인하세요.")
    if SRC == DST.resolve():
        sys.exit("이미 설치 위치에서 실행하고 있습니다.")
    DST.parent.mkdir(parents=True, exist_ok=True)
    new = DST.with_name("be-design.new")        # copy first, swap after: a failed copy keeps the old install
    if new.exists():
        shutil.rmtree(new)
    shutil.copytree(SRC, new, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    if DST.exists():
        shutil.rmtree(DST)
    new.rename(DST)
    ok = pkg != "설치 실패"
    print(json.dumps({"installed": True, "ready": ok, "path": str(DST), "python": sys.version.split()[0], "python-pptx": pkg,
                      "your_data": str(Path.home() / ".be-design"),
                      "next": "Claude를 새 대화로 열고 /be-design 을 입력합니다." if ok else
                              "스킬은 복사했지만 python-pptx 설치에 실패했습니다. '" + sys.executable +
                              " -m pip install python-pptx' 를 실행한 뒤 사용하세요."}, ensure_ascii=False, indent=1))
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
