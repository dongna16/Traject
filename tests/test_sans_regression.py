"""Traject(Sans) 셰이핑 회귀: scripts/sans/regress.py를 기준값(tests/golden/sans-shaping.json)과 비교한다."""
import importlib.util
import os
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts/sans"))
HAS_HB = importlib.util.find_spec("uharfbuzz") is not None


@unittest.skipUnless(HAS_HB or os.environ.get("CI"), "uharfbuzz 없음(CI에서는 필수)")
class SansShapingRegression(unittest.TestCase):
    def test_matches_golden(self):
        import regress
        self.assertEqual(regress.main([]), 0, "셰이핑, 테이블 지문 또는 NFD 조합이 기준값과 다릅니다. 의도한 변경이면 --write로 갱신")


if __name__ == "__main__":
    unittest.main()
