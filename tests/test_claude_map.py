"""CLAUDE.md is a map (Phase 19 E1): under 150 lines, every area file it names exists, and every docs/rules file is named in it. The word
for word check of the split itself is scripts/check_claude_map.py (it needs the history, which CI's shallow checkout lacks); its result is
docs/rules/CHECK.md."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Map(unittest.TestCase):
    def setUp(self):
        self.t = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")

    def test_short(self):
        self.assertLess(len(self.t.split("\n")), 150)

    def test_every_area_file(self):
        named = set(re.findall(r"\(docs/rules/([a-z-]+\.md)\)", self.t))
        have = {p.name for p in (ROOT / "docs/rules").glob("*.md")} - {"CHECK.md"}
        self.assertEqual(named, have, "CLAUDE.md names exactly the files under docs/rules/")
        for n in have:
            body = (ROOT / "docs/rules" / n).read_text(encoding="utf-8")
            self.assertTrue(body.startswith("# "), n)
            self.assertIn("\n- ", body, n + " has its rules")

    def test_the_split_lost_nothing(self):
        self.assertIn("**0 missing**", (ROOT / "docs/rules/CHECK.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
