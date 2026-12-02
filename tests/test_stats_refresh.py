"""The Statistics record refreshes itself at build time (stats_refresh.py): python3 -m unittest tests.test_stats_refresh
At most once a week, only where asked (GitHub Actions or STATS_FETCH=1), the published copy counted, a failure keeps the last copy, a new
year that has barely started does not replace the old one. No network: the live copy and the fetch are stand ins."""
import json, pathlib, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import stats_refresh as SR  # noqa: E402

COMMITTED = SR._read(SR.COMMITTED)


def rec(when, year=None, n=5):
    return {"source": "test", "fetched": when.strftime("%Y-%m-%dT%H:%M:%SZ"), "year": year or when.year, "count": n,
            "years": {}, "launches": [{"id": str(i), "status": "success"} for i in range(n)]}


class StatsRefresh(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dist = pathlib.Path(self.tmp.name)
        self.logs, self.calls = [], 0

    def tearDown(self):
        self.tmp.cleanup()

    def run_with(self, now, live=None, new=None, fail=False, fetch=True):
        def run(out):
            self.calls += 1
            if fail:
                raise RuntimeError("HTTP Error 429: Too Many Requests")
            return new
        p = SR.record(self.dist, now=now, fetch=fetch, live=lambda: live, run=run, log=self.logs.append)
        return json.loads(p.read_text(encoding="utf-8")) if p else None

    def test_off_locally_uses_the_committed_record(self):
        got = self.run_with(datetime.now(timezone.utc) + timedelta(days=400), fetch=False)
        self.assertEqual(self.calls, 0)
        self.assertEqual(got["fetched"], COMMITTED["fetched"], "the committed record, published as it is")

    def test_fresh_published_copy_means_no_fetch(self):
        now = SR._when(COMMITTED) + timedelta(days=30)
        live = rec(now - timedelta(days=2), year=COMMITTED["year"], n=300)
        got = self.run_with(now, live=live)
        self.assertEqual(self.calls, 0, "a copy under a week old is not fetched again")
        self.assertEqual(got["fetched"], live["fetched"])

    def test_old_copies_fetch_once(self):
        now = SR._when(COMMITTED) + timedelta(days=30)
        new = rec(now, year=COMMITTED["year"], n=310)
        got = self.run_with(now, live=None, new=new)
        self.assertEqual(self.calls, 1)
        self.assertEqual(got["count"], 310)

    def test_a_failed_fetch_keeps_the_last_copy(self):
        now = SR._when(COMMITTED) + timedelta(days=30)
        got = self.run_with(now, fail=True)
        self.assertEqual(got["fetched"], COMMITTED["fetched"])
        self.assertTrue(any(x.startswith("::warning::") and "429" in x for x in self.logs))

    def test_a_new_year_barely_started_keeps_last_year(self):
        y = COMMITTED["year"]
        now = datetime(y + 1, 1, 3, tzinfo=timezone.utc)
        got = self.run_with(now, new=rec(now, year=y + 1, n=2))
        self.assertEqual(got["year"], y, "two launches into the new year, the page keeps last year's")
        got = self.run_with(now, new=rec(now, year=y + 1, n=12))
        self.assertEqual(got["year"], y + 1)

    def test_a_bad_published_copy_is_ignored(self):
        now = SR._when(COMMITTED) + timedelta(days=1)
        got = self.run_with(now, live={"fetched": "soon", "launches": "x"})
        self.assertEqual(got["fetched"], COMMITTED["fetched"])
        self.assertEqual(self.calls, 0)

    def test_the_request_budget_is_stated(self):
        doc = (ROOT / "scripts/fetch_history.py").read_text(encoding="utf-8")
        self.assertIn("at most 11 requests", doc)
        self.assertEqual(SR.MAX_AGE, timedelta(days=7))


if __name__ == "__main__":
    unittest.main()
