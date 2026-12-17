"""Phase 18 A1: the live crawl found the main page's data credit in English on /es/. app.js wrote it in pieces, so the whole
sentence was in no script and es_site.run_time left its Spanish out of es.js. Every sentence a script writes must be whole."""
import json
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import es_site  # noqa: E402

CREDIT = "Launch data from Launch Library 2 by The Space Devs, "


class RunTime(unittest.TestCase):
    def test_data_credit_reaches_es_js(self):
        exact = es_site.Dict().raw.get("exact", {})
        keys = [k for k in exact if k.startswith(CREDIT)]
        self.assertEqual(len(keys), 3, keys)
        rt = es_site.run_time(exact)
        for k in keys:
            self.assertIn(k, rt, "app.js must write this sentence whole, so its Spanish is in es.js: " + k)

    def test_built_es_js_has_it(self):
        es = HERE / "dist" / "es.js"
        if not es.exists():
            self.skipTest("no build")
        self.assertIn("refreshed every 30 minutes. Visibility", es.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
