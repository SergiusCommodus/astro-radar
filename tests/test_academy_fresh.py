"""Lesson freshness (Phase 16 C4): each lesson says the day its course's facts were checked (the research record's day), and scripts/academy_review.py lists the
lessons checked more than 180 days ago into docs/ACADEMY_REVIEW.md."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import academy_fresh as F  # noqa: E402
import academy_lessons as AL  # noqa: E402


class Fresh(unittest.TestCase):
    def test_every_mapped_record_exists_and_has_a_day(self):
        for course, name in F.RESEARCH.items():
            p = ROOT / "docs" / f"research_{name}.json"
            self.assertTrue(p.exists(), p)
            d = json.loads(p.read_text(encoding="utf-8"))
            self.assertRegex(str(d.get("read") or d.get("checked")), r"^\d{4}-\d\d-\d\d", name)
            self.assertIn(course, {l["slug"] for l in __import__("academy_pages").META and []} | set(__import__("academy_pages").META), course)

    def test_day_comes_from_the_record(self):
        d = json.loads((ROOT / "docs/research_iss.json").read_text(encoding="utf-8"))
        self.assertEqual(F.checked_on("iss")[0], date.fromisoformat(str(d["read"])[:10]))
        self.assertEqual(F.checked_on("launch")[1], "academy_lessons.CHECKED")

    def test_due_after_180_days(self):
        self.assertEqual(F.due(date(2026, 12, 15)), [])
        late = F.due(date(2027, 7, 1))
        self.assertTrue(late)
        self.assertTrue(all(age > 180 for *_x, age, _s in [(a, b, c, d, e, f) for a, b, c, d, e, f in late]))
        self.assertEqual([x[4] for x in late], sorted((x[4] for x in late), reverse=True), "oldest first")

    def test_script_writes_the_list(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "r.md"
            subprocess.run([sys.executable, str(ROOT / "scripts/academy_review.py"), "--today", "2027-07-01", "--out", str(out)], check=True, capture_output=True)
            m = out.read_text(encoding="utf-8")
            self.assertIn("lessons due", m)
            self.assertIn("https://astroradar.io/academy/", m)
            subprocess.run([sys.executable, str(ROOT / "scripts/academy_review.py"), "--today", "2026-12-15", "--out", str(out)], check=True, capture_output=True)
            self.assertIn("Nothing is due", out.read_text(encoding="utf-8"))

    @unittest.skipUnless((DIST / "academy/iss-size/index.html").exists() or (DIST / "academy").exists(), "needs a build")
    def test_lesson_pages_show_their_course_day(self):
        seen = {}
        for l in AL.ALL:
            f = DIST / "academy" / l["slug"] / "index.html"
            if not f.exists():
                continue
            h = f.read_text(encoding="utf-8")
            m = re.search(r"Written in our own words and checked against these pages on ([A-Z][a-z]+ \d{1,2}, \d{4})\.", h)
            self.assertTrue(m, l["slug"])
            self.assertEqual(m.group(1), F.text(AL.topic_key(l["slug"])), l["slug"])
            seen[m.group(1)] = 1
        self.assertGreaterEqual(len(seen), 3, "courses were checked on different days")


if __name__ == "__main__":
    unittest.main()
