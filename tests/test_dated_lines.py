"""Phase 17 E3: a line the build writes only on certain days (the Next tab's sky events line, for a meteor shower or eclipse within a week) must already have its Spanish,
so it never shows in English on the day it appears. This writes the line for every event in data/skyevents.json as it would be the day before the event and the day of
it, strips the markup and asks the Spanish dictionary for the whole text (the way es_site.py does)."""
import re
import unittest
from datetime import timedelta

import es_site
import skyevents_page as S


class DatedLines(unittest.TestCase):
    def test_every_sky_events_line_has_spanish(self):
        d = S.load()
        D = es_site.Dict()
        seen, missing = set(), []
        for v in S.events(d):
            if v["kind"] not in ("meteor", "eclipse") or v["title"] == "Penumbral lunar eclipse":
                continue
            for back in (6, 1, 0):
                now = v["when"] - timedelta(days=back)
                line = S.next_line(d, now)
                if not line:
                    continue
                text = re.sub(r"<[^>]+>", "", line).strip()
                if text in seen:
                    continue
                seen.add(text)
                if D.tr(text, note=False) is None:
                    missing.append(text)
        self.assertGreater(len(seen), 3, "the test saw too few dated lines")
        self.assertEqual(missing, [], "dated lines with no Spanish (add each to a data/es file, `exact`):\n" + "\n".join(missing))


if __name__ == "__main__":
    unittest.main()
