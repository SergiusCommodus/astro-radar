"""Phase 17 E2: Academy quality checks over every lesson. Quizzes (three questions, distinct options, a valid right answer, the options shown mixed so the right answer is not
first in most questions), length (3 to 6 steps, a step under 90 words, a lesson under 300), reading level (Flesch Kincaid grade: no lesson over 13, the average under 9) and
glossary links (every word a step links is a glossary term that exists)."""
import re
import statistics
import unittest

import academy_lessons as A


def syl(w):
    w = w.lower()
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def grade(t):
    s = max(1, len(re.findall(r"[.!?]+", t)))
    ws = re.findall(r"[A-Za-z']+", t)
    return 0.39 * len(ws) / s + 11.8 * sum(map(syl, ws)) / len(ws) - 15.59 if ws else 0


class Quality(unittest.TestCase):
    def test_quizzes(self):
        for l in A.ALL:
            self.assertEqual(len(l["quiz"]), 3, l["slug"])
            for q, opts, right, why in l["quiz"]:
                self.assertTrue(2 <= len(opts) <= 4, (l["slug"], q))
                self.assertEqual(len(set(o.strip().lower() for o in opts)), len(opts), (l["slug"], q, "two options are the same"))
                self.assertTrue(0 <= right < len(opts), (l["slug"], q))
                self.assertTrue(q.strip().endswith("?"), (l["slug"], q))
                self.assertTrue(len(why) > 10, (l["slug"], q))

    def test_the_right_answer_is_not_first_in_most_questions(self):
        first = total = 0
        for l in A.ALL:
            for qi, (q, opts, right, why) in enumerate(l["quiz"]):
                order = A.shown_order(l["slug"], qi, len(opts))
                self.assertEqual(sorted(order), list(range(len(opts))))
                total += 1
                first += order[0] == right
        self.assertLess(first / total, 0.5, f"the right answer is first in {first} of {total} questions")

    def test_the_right_answer_is_not_the_longest_in_most_questions(self):
        """Phase 17 (docs/BUGS.md): the right answer was the strict longest in 62 percent of the questions whose options differ in length, a tell. Chance is about 33 percent
        for three options and 25 for four; the options were rewritten so it sits near that, and neither a tell for the longest nor a reverse tell for the shortest is allowed."""
        var = lng = 0
        for l in A.ALL:
            for q, opts, right, why in l["quiz"]:
                ls = [len(o) for o in opts]
                if len(set(ls)) > 1:
                    var += 1
                    lng += ls[right] == max(ls) and ls.count(max(ls)) == 1
        self.assertGreater(var, 400)
        self.assertLess(lng / var, 0.40, lng / var)
        self.assertGreater(lng / var, 0.15, lng / var)

    def test_the_order_is_the_same_every_time(self):
        self.assertEqual(A.shown_order("countdown", 0, 3), A.shown_order("countdown", 0, 3))

    def test_length(self):
        for l in A.ALL:
            n = len(l["steps"])
            self.assertTrue(3 <= n <= 6, (l["slug"], n))
            words = [len(s[1].split()) for s in l["steps"]]
            self.assertLessEqual(max(words), 90, (l["slug"], words))
            self.assertLessEqual(sum(words), 300, (l["slug"], sum(words)))

    def test_reading_level(self):
        g = [(grade(" ".join(s[1] for s in l["steps"])), l["slug"]) for l in A.ALL]
        self.assertLessEqual(max(g)[0], 13, max(g))   # Phase 17: watch-bring (13.1) and astronaut-train (12.2) were rewritten in plainer words
        self.assertLessEqual(statistics.mean(x for x, _ in g), 9)

    def test_glossary_links_resolve(self):
        """a step's glossary id that is not a term is dropped silently by the page; here it fails"""
        import academy_pages
        ids = {t[0] for t in academy_pages.TERMS}
        for l in A.ALL:
            for s in l["steps"]:
                for t in s[2]:
                    self.assertIn(t, ids, (l["slug"], t))


if __name__ == "__main__":
    unittest.main()
