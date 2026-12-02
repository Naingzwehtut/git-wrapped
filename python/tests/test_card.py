"""The SVG share card must be well-formed XML at 1200x630, whatever the stats contain."""
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from git_wrapped.card import render_svg
from git_wrapped.stats import compute

GOLDEN = Path(__file__).resolve().parents[2] / "tests/golden"


def commit(date, subject, files, name):
    return {"hash": date + subject, "name": name, "email": "x@example.com", "date": date,
            "subject": subject, "files": files, "repo": "app"}


class Card(unittest.TestCase):
    def check(self, svg):
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertEqual((root.get("width"), root.get("height")), ("1200", "630"))
        return root

    def test_golden_cards_are_valid_xml(self):
        files = sorted(GOLDEN.glob("*.svg"))
        self.assertTrue(files)
        for f in files:
            with self.subTest(card=f.name):
                self.check(f.read_text(encoding="utf-8"))

    def test_markup_in_names_and_paths_is_escaped(self):
        nasty = '<script>&"\'</script>'
        c = commit("2026-05-05T10:00:00Z", nasty, [(5, 1, nasty + ".py")], nasty)
        root = self.check(render_svg(compute([c], 2026, ["app"], False)))
        self.assertFalse(any(el.tag.endswith("script") for el in root.iter()))
        self.assertIn(nasty, "".join(root.itertext()))


if __name__ == "__main__":
    unittest.main()
