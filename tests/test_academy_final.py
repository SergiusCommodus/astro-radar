"""Phase 18 C2 and C3: each course's final check of five questions from its own lessons, the certificate that waits for it, and the
learning paths page. python -m unittest tests.test_academy_final"""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import academy_pages as A  # noqa: E402


def fake_page(slug, title, desc, body, ctx, **kw):
    return f"<title>{title}</title>{kw.get('head', '')}{kw.get('band') or ''}{body}"


class FinalCheck(unittest.TestCase):
    def test_every_course_has_five_questions_from_its_own_lessons(self):
        for slug, title, _b, ls, _m in A.courses():
            picks = A.final_picks(ls)
            self.assertEqual(len(picks), A.FINAL_N, slug)
            self.assertEqual(len({(l["slug"], qi) for l, qi in picks}), A.FINAL_N, "no question twice")
            own = {l["slug"] for l in ls}
            for l, qi in picks:
                self.assertIn(l["slug"], own)
            h = A.final_check(slug, ls)
            self.assertEqual(h.count('class="ac-q"'), A.FINAL_N)
            for l, qi in picks:
                q, opts, right, why = l["quiz"][qi]
                self.assertIn(f'data-right="{right}"', h)
                self.assertIn(__import__("html").escape(opts[right]), h)

    def test_certificate_says_passed_only_after_the_final(self):
        js = (ROOT / "src/academy.js").read_text(encoding="utf-8")
        self.assertIn("passed(key)", js)
        self.assertIn("Passed the final check in", js)
        self.assertNotIn("'Finished every lesson in'", js)
        h = A.course_page("launch", {}, fake_page)
        self.assertIn('id="acFinal"', h)
        self.assertIn('data-key="launch"', h)
        self.assertLess(h.index('id="final"'), h.index("<h2>Certificate</h2>"))

    def test_privacy_says_what_the_final_keeps(self):
        t = (ROOT / "info_pages.py").read_text(encoding="utf-8")
        self.assertIn("for each course whose final check you passed", t)


class Paths(unittest.TestCase):
    def test_three_paths_of_real_courses(self):
        self.assertEqual([g[1] for g in A.GUIDED], ["First launch watcher", "Space science basics", "How rockets work"])
        h = A.paths_page({}, fake_page)
        for key, name, _l, keys in A.GUIDED:
            self.assertIn(f'id="{key}"', h)
            for k in keys:
                self.assertIn(k, A.META)
                self.assertIn(f'href="/academy/course/{k}/"', h)
        self.assertEqual(h.count('class="ac-path"'), 3)
        self.assertIn("/academy.js", h)


if __name__ == "__main__":
    unittest.main()
