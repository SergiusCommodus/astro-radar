"""The weekly error summary script (scripts/errors_summary.py): the report, the exit codes, and that it needs no setup to be harmless."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import errors_summary as es  # noqa: E402

S = {"days": 7, "since": "2026-12-05", "total": 5, "dropped": 1, "errors": [
    {"msg": "x is not a function | really", "src": "/app-1.js", "line": 3, "col": 9, "page": "/launch/a/", "browser": "Safari 18 on iOS", "n": 4, "first": 1765500000000, "last": 1765600000000},
    {"msg": "boom", "src": "", "line": 0, "col": 0, "page": "/", "browser": "Chrome 131 on Android", "n": 1, "first": 1765500000000, "last": 1765500000000}]}


def run(argv, env=None):
    out, err = io.StringIO(), io.StringIO()
    old = dict(os.environ)
    os.environ.pop("ERRORS_URL", None)
    os.environ.pop("ERRORS_KEY", None)
    os.environ.update(env or {})
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = es.main(argv)
    finally:
        os.environ.clear()
        os.environ.update(old)
    return code, out.getvalue(), err.getvalue()


class Summary(unittest.TestCase):
    def test_report(self):
        r = es.report(S)
        self.assertIn("**5** in all", r)
        self.assertIn("1 more were dropped", r)
        self.assertIn("| 4 | x is not a function / really | /app-1.js:3:9 | /launch/a/ | Safari 18 on iOS |", r)
        self.assertEqual(es.report({"days": 7, "since": "x", "total": 0, "errors": []}).splitlines()[-1], "No errors.")

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s.json"
            f.write_text(json.dumps(S), encoding="utf-8")
            self.assertEqual(run(["--file", str(f)])[0], 10)
            f.write_text(json.dumps({"days": 7, "total": 0, "errors": []}), encoding="utf-8")
            self.assertEqual(run(["--file", str(f)])[0], 0)

    def test_not_set_up_is_harmless(self):
        code, out, err = run([])
        self.assertEqual((code, out), (0, ""))
        self.assertIn("not set up", err)

    def test_unreachable_log_fails_without_printing_the_key(self):
        code, out, err = run([], {"ERRORS_URL": "http://127.0.0.1:9", "ERRORS_KEY": "super-secret-key"})
        self.assertEqual(code, 1)
        self.assertNotIn("super-secret-key", out + err)


if __name__ == "__main__":
    unittest.main()
