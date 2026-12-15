"""scripts/cwv_check.py (Phase 16 A5): a local server stands in for the site, and a saved PageSpeed Insights answer stands in for Google.
Run: python3 -m unittest tests.test_cwv_check"""
import gzip
import http.server
import pathlib
import sys
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import cwv_check  # noqa: E402

MAIN = b"<html><body>" + b'<a href="/launch/abc1/">x</a>' + b"filler " * 4000 + b"</body></html>"


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path in ("/", "/launch/abc1/"):
            body = MAIN if self.path == "/" else b"<html>launch</html>"
            gz = "gzip" in (self.headers.get("Accept-Encoding") or "") and not getattr(self.server, "plain", False)
            data = gzip.compress(body) if gz else body
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            if gz:
                self.send_header("Content-Encoding", "gzip")
            self.send_header("Cache-Control", "max-age=600")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()


class Check(unittest.TestCase):
    def serve(self, plain=False):
        s = http.server.HTTPServer(("127.0.0.1", 0), H)
        s.plain = plain
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.shutdown)
        return f"http://127.0.0.1:{s.server_port}/"

    def test_a_healthy_site_is_ok_and_finds_a_launch_page(self):
        base = self.serve()
        m = cwv_check.measure(base, "main")
        self.assertEqual(m["problems"], [])
        self.assertEqual(m["encoding"], "gzip")
        self.assertLess(m["wire"], m["body"])
        self.assertEqual(cwv_check.a_launch_path(base, m["text"]), "/launch/abc1/")
        self.assertEqual(cwv_check.main(["--base", base]), 0)

    def test_an_uncompressed_big_page_and_a_missing_page_are_named(self):
        base = self.serve(plain=True)
        m = cwv_check.measure(base, "main")
        self.assertIn("not compressed", m["problems"])
        m2 = cwv_check.measure(base + "nope/", "launch")
        self.assertTrue(any("404" in p for p in m2["problems"]))
        self.assertEqual(cwv_check.main(["--base", base]), 1)

    def test_psi_numbers_come_only_from_the_answer(self):
        j = {"lighthouseResult": {"categories": {"performance": {"score": 0.91}}, "audits": {"largest-contentful-paint": {"numericValue": 2200.4},
             "cumulative-layout-shift": {"numericValue": 0.011}, "total-blocking-time": {"numericValue": 331}}},
             "loadingExperience": {"metrics": {"LARGEST_CONTENTFUL_PAINT_MS": {"percentile": 2100}, "CUMULATIVE_LAYOUT_SHIFT_SCORE": {"percentile": 4}}}}
        r = cwv_check.psi_numbers(j)
        self.assertEqual((r["score"], round(r["lcp"]), r["cls"], r["tbt"]), (0.91, 2200, 0.011, 331))
        self.assertEqual(r["field"], {"lcp": 2100, "cls": 0.04})
        self.assertEqual(cwv_check.psi_numbers({})["field"], {}, "no field data: nothing is filled in")
        self.assertEqual([cwv_check.rate("lcp", x) for x in (2000, 3000, 5000, None)], ["good", "needs work", "poor", "no data"])


if __name__ == "__main__":
    unittest.main()
