"""Render helpers, checked against tests/unit/render_cases.json (shared with Go and JS)."""
import json
import unittest
from pathlib import Path

from git_wrapped import render

CASES = json.loads((Path(__file__).resolve().parents[2] / "tests/unit/render_cases.json")
                   .read_text(encoding="utf-8"))


class SharedRenderCases(unittest.TestCase):
    def test_cases(self):
        for name, cases in CASES.items():
            fn = getattr(render, name)
            for case in cases:
                with self.subTest(helper=name, args=case[:-1]):
                    self.assertEqual(fn(*case[:-1]), case[-1])


if __name__ == "__main__":
    unittest.main()
