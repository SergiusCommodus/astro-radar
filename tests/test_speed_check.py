"""The monthly speed check (scripts/speed_check.py): reading a Lighthouse answer, the log rows, and failing only on a big drop."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import speed_check as sc  # noqa: E402


def lh(score, lcp, tbt=100, cls=0.01, kb=500):
    return {"finalDisplayedUrl": "https://astroradar.io/", "categories": {"performance": {"score": score / 100}},
            "audits": {"largest-contentful-paint": {"numericValue": lcp}, "total-blocking-time": {"numericValue": tbt},
                       "cumulative-layout-shift": {"numericValue": cls}, "total-byte-weight": {"numericValue": kb * 1024}}}


def run(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = sc.main(args)
    return code, out.getvalue(), err.getvalue()


class Parts(unittest.TestCase):
    def test_extract_and_row(self):
        m = sc.extract(lh(96, 2140, 188, 0.0, 526))
        self.assertEqual((m["score"], m["lcp"], m["tbt"], m["cls"], m["bytes"]), (96, 2140, 188, 0.0, 526 * 1024))
        self.assertEqual(sc.row("2026-12-12", "Main page", m, "a|b"), "| 2026-12-12 | Main page | 96 | 2.1 s | 188 ms | 0.000 | 526 KB | a/b |")
        with self.assertRaises(ValueError):
            sc.extract({"categories": {"performance": {"score": None}}, "audits": {}})

    def test_history_reads_its_own_rows(self):
        text = sc.HEADER + "| 2026-11-01 | Main page | 94 | 2.4 s | 1 ms | 0.000 | 1 KB | |\n| 2026-11-01 | A launch page | 100 | 1.7 s | 0 ms | 0.000 | 1 KB | |\n"
        self.assertEqual(sc.history(text, "Main page"), [(94, 2400.0)])
        self.assertEqual(sc.history(text, "A launch page"), [(100, 1700.0)])

    def test_verdict_needs_three_rows_and_a_big_drop(self):
        past = [(95, 2000.0), (96, 2100.0), (94, 2200.0)]
        ok = sc.extract(lh(88, 2900))
        self.assertEqual(sc.verdict("Main page", ok, past), [], "a small dip is not a failure")
        self.assertEqual(len(sc.verdict("Main page", sc.extract(lh(78, 2000)), past)), 1)
        self.assertEqual(len(sc.verdict("Main page", sc.extract(lh(95, 3600)), past)), 1)
        self.assertEqual(len(sc.verdict("Main page", sc.extract(lh(40, 9000)), past)), 2)
        self.assertEqual(sc.verdict("Main page", sc.extract(lh(40, 9000)), past[:2]), [], "two rows are not a baseline yet")
        self.assertEqual(sc.verdict("Main page", sc.extract(lh(95, 1300)), [(95, 400.0)] * 3), [], "a fast page that doubled is still under a second more")


class Main(unittest.TestCase):
    def test_logs_a_run_and_fails_on_a_big_drop(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            log = d / "log.md"
            f1, f2 = d / "a.json", d / "b.json"
            f1.write_text(json.dumps(lh(96, 2100)), encoding="utf-8")
            f2.write_text(json.dumps(lh(100, 1700)), encoding="utf-8")
            args = ["--file", f"main={f1}", "--file", f"launch={f2}", "--log", str(log)]
            for _ in range(3):
                self.assertEqual(run(args)[0], 0)
            text = log.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# Speed log"))
            self.assertEqual(text.count("| Main page |"), 3)
            f1.write_text(json.dumps(lh(60, 6000)), encoding="utf-8")
            code, out, _ = run(args)
            self.assertEqual(code, 1)
            self.assertIn("FAIL Main page", out)
            self.assertEqual(run(args + ["--no-log"])[0], 1)
            self.assertEqual(log.read_text(encoding="utf-8").count("| Main page |"), 4 + 0)

    def test_unreadable_answer_is_not_a_failure_of_the_site(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.json"
            f.write_text("{}", encoding="utf-8")
            self.assertEqual(run(["--file", f"main={f}", "--no-log"])[0], 2)

    def test_committed_log_is_a_table(self):
        t = (ROOT / "docs/SPEED-LOG.md").read_text(encoding="utf-8")
        self.assertIn(sc.HEADER.splitlines()[0], t)
        self.assertTrue(sc.history(t, "Main page"))


if __name__ == "__main__":
    unittest.main()
