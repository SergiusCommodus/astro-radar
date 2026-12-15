"""Last checked (checked.py, Phase 16 A2): every page that shows launch data says when it was checked and from what, in one wording, with a time element the
visitor's zone is put into; the Spanish page says it in Spanish."""
import re
import unittest
from pathlib import Path

import checked

DIST = Path(__file__).resolve().parent.parent / "dist"
TIME = r'<time datetime="[^"]+" data-local="d?t?">[^<]+</time>'


class Checked(unittest.TestCase):
    def test_helper(self):
        self.assertEqual(checked.inner("Launch Library 2", "X"), "Launch Library 2, data checked X.")
        with self.assertRaises(AssertionError):
            checked.inner("Somewhere else", "X")

    def pages(self):
        out = []
        for g in ("launch/*/", "pad/*/", "provider/*/", "rocket/*/", "see/*/", "week/", "satellites/"):
            out += [p for p in DIST.glob(g + "index.html")]
        return out

    def test_every_data_page_says_when_it_was_checked(self):
        ps = self.pages()
        self.assertGreater(len(ps), 20)
        for p in ps:
            if p.parent.name == "satellites" and "Orbit data" not in p.read_text(encoding="utf-8"):
                continue
            t = p.read_text(encoding="utf-8")
            self.assertRegex(t, r"(Launch Library 2[^<]{0,40}|CelesTrak), data checked (" + TIME + "|the last update)", str(p.relative_to(DIST)))

    def test_spanish(self):
        t = (DIST / "es/week/index.html").read_text(encoding="utf-8")
        self.assertRegex(t, r"datos comprobados el <time")
        self.assertNotIn("data checked", t)


if __name__ == "__main__":
    unittest.main()
