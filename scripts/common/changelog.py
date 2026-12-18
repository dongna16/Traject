"""CHANGELOG.md에서 한 버전의 항목만 뽑아 출력합니다(릴리스 노트용).

  python scripts/common/changelog.py CHANGELOG.md 1.4.0
  python scripts/common/changelog.py mono/CHANGELOG.md 0.1.0

해당 버전 항목이 없으면 exit 1입니다.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def section(path, version: str) -> str | None:
    text = Path(path).read_text(encoding="utf-8")
    m = re.search(rf"^##\s+\[?v?{re.escape(version)}\]?.*$", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    n = re.search(r"^##\s+|^\[[^\]]+\]:\s", rest, re.M)
    body = rest[: n.start()] if n else rest
    return body.strip() + "\n"


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        raise SystemExit(2)
    s = section(argv[0], argv[1])
    if s is None:
        print(f"[fail-closed] {argv[0]}에 {argv[1]} 항목이 없습니다", file=sys.stderr)
        raise SystemExit(1)
    sys.stdout.write(s)


if __name__ == "__main__":
    main()
