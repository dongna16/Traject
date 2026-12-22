#!/usr/bin/env python3
"""Traject Mono 1.000: 0.700 세 파일의 이름과 판 번호만 바꾼다. 윤곽, 폭, cmap, GSUB, 세로 지표는 건드리지 않는다.

  python rename.py --base <0.700 TTF 폴더> --out <출력 폴더>

name과 head 표만 다시 만들고 나머지 표는 원본 바이트를 그대로 옮긴다. 같은 입력이면 결과가 바이트까지 같다.
"""
import argparse
import hashlib
from pathlib import Path

from fontTools.ttLib import TTFont

VERSION = "1.000"
OLD_PS, PS, FAMILY = "TrajectMonoPilot", "TrajectMono", "Traject Mono"
URL = "https://github.com/dongna16/Traject"
DESCRIPTION = ("Traject Mono is the official monospaced companion of Traject, the official typeface of JECT. "
               "One Hangul syllable occupies two Latin cells.")
# name ID 0: LICENSE 머리말의 저작권 고지 6줄을 잇고, 마침표가 없는 두 줄에는 마침표를 붙여 고지 사이를 구분한다. 원천별 설명 문장은 LICENSE와 README에만 둔다.
# FontBakery 권장 길이(500자)를 넘기지 않는다.
COPYRIGHT = " ".join([
    "Copyright (c) 2026 Kim Dongyoung (Traject Mono).",
    "Copyright (c) 2026 Kim Dongyoung (Traject).",
    "Copyright 2024 The Asta Sans Project Authors (https://github.com/42dot/Asta-Sans).",
    "Copyright 2026 The Geist Project Authors (https://github.com/vercel/geist-font).",
    "Copyright (c) 2016 The Inter Project Authors (https://github.com/rsms/inter).",
    "Copyright (c) 2015-2026, Renzhi Li (aka. Belleve Invis) (https://github.com/be5invis/Iosevka).",
])
BASE_SHA = {
    "Regular": "e70d529ef534f79669a596ab97b4e7082f10525012fed7edea271d14e1a41291",
    "Medium": "ccff4048f494d66d13a7ea8a9d22851ced6a03ab2690f176fb55e6f2c315a67a",
    "Bold": "20659d3f7734f0e7744d73b4a3632352bafcb3b590437b5f31537e6f5cc37c2a",
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rename(src: Path, dst: Path, style: str) -> None:
    f = TTFont(src, recalcTimestamp=False)
    nm = f["name"]
    old0 = nm.getName(0, 3, 1, 0x409).toUnicode()
    assert old0.count("(Traject Mono Pilot)") == 1 and len(COPYRIGHT) <= 500
    medium = style == "Medium"  # Regular, Bold는 4종 묶음, Medium은 별도 묶음 이름과 typographic 이름을 가진다
    values = {
        0: COPYRIGHT,
        1: f"{FAMILY} Medium" if medium else FAMILY,
        2: "Regular" if medium else style,
        3: f"{VERSION};JECT;{PS}-{style}",
        4: f"{FAMILY} {style}",
        5: f"Version {VERSION}",
        6: f"{PS}-{style}",
        10: DESCRIPTION,
        11: URL,
        12: URL,
    }
    if medium:
        values.update({16: FAMILY, 17: "Medium"})
    for i, v in values.items():
        nm.setName(v, i, 3, 1, 0x409)
    f["head"].fontRevision = float(VERSION)
    f.save(dst)


def build(base: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    for style, want in BASE_SHA.items():
        src = base / f"{OLD_PS}-{style}.ttf"
        if sha(src) != want:
            raise SystemExit(f"0.700 SHA-256 불일치: {src.name}")
        dst = out / f"{PS}-{style}.ttf"
        rename(src, dst, style)
        result[style] = sha(dst)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    for style, h in build(a.base, a.out).items():
        print(h, f"{PS}-{style}.ttf")
