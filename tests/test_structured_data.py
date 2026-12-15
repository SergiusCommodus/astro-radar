"""Structured data, checked locally (Phase 16 A5): python3 -m unittest tests.test_structured_data   (after python3 build.py)
Every JSON LD block on every built page parses, uses schema.org, has only the types the site means to publish, and carries the properties search engines
ask for each type (Event: name, a start date with a zone, a place, a status and an attendance mode; ItemList: numbered items that point somewhere;
Course: name, description and provider; Organization: name and url). Pages that tell search engines not to index them are skipped. This stands in for
Google's Rich Results Test, which needs the live site: docs/SEARCH-CONSOLE.md says when George should run that one too."""
import json
import pathlib
import re
import unittest
from datetime import datetime

DIST = pathlib.Path(__file__).resolve().parent.parent / "dist"
ALLOWED = {"Event", "ItemList", "Course", "LearningResource", "Organization", "DefinedTermSet"}
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def blocks():
    for f in sorted(DIST.rglob("index.html")):
        t = f.read_text(encoding="utf-8")
        if re.search(r'<meta name="robots" content="[^"]*noindex', t):
            continue
        for m in LD.finditer(t):
            yield f.relative_to(DIST).as_posix(), m.group(1)


def objs(d):
    return d if isinstance(d, list) else d.get("@graph", [d])


class Structured(unittest.TestCase):
    def test_every_block_is_valid(self):
        n = 0
        for page, raw in blocks():
            try:
                d = json.loads(raw)
            except ValueError as ex:
                self.fail(f"{page}: JSON LD does not parse: {ex}")
            for o in objs(d):
                n += 1
                ctx = o.get("@context") or (d.get("@context") if isinstance(d, dict) else None)
                self.assertIn("schema.org", str(ctx), page)
                t = o.get("@type")
                self.assertIn(t, ALLOWED, f"{page}: a type the site does not mean to publish: {t}")
                getattr(self, "check_" + t)(page, o)
        self.assertGreater(n, 20, "the build wrote structured data")

    def check_Event(self, page, o):
        for k in ("name", "startDate", "location", "eventStatus", "eventAttendanceMode"):
            self.assertTrue(o.get(k), f"{page}: Event without {k}")
        self.assertRegex(o["startDate"], r"(Z|[+-]\d\d:?\d\d)$", f"{page}: startDate needs a zone")
        datetime.fromisoformat(o["startDate"].replace("Z", "+00:00"))
        for loc in o["location"] if isinstance(o["location"], list) else [o["location"]]:
            if loc.get("@type") == "VirtualLocation":
                self.assertTrue(str(loc.get("url", "")).startswith("https://"), page)
                continue
            self.assertTrue(loc.get("name") or loc.get("address"), f"{page}: Event place has no name")
        self.assertRegex(o["eventStatus"], r"^https://schema\.org/Event", page)
        if o["eventStatus"].endswith("EventRescheduled"):
            self.assertTrue(o.get("previousStartDate"), f"{page}: rescheduled without previousStartDate")

    def check_ItemList(self, page, o):
        items = o.get("itemListElement")
        self.assertTrue(items, f"{page}: empty ItemList")
        for i, it in enumerate(items, 1):
            self.assertEqual(it.get("@type"), "ListItem", page)
            self.assertEqual(it.get("position"), i, f"{page}: positions run 1, 2, 3")
            self.assertTrue(it.get("item") or it.get("url"), f"{page}: a list item points nowhere")
            if isinstance(it.get("item"), dict) and it["item"].get("@type") == "Event":
                self.check_Event(page, it["item"])

    def check_Course(self, page, o):
        for k in ("name", "description", "provider"):
            self.assertTrue(o.get(k), f"{page}: Course without {k}")

    def check_LearningResource(self, page, o):
        for k in ("name", "description"):
            self.assertTrue(o.get(k), f"{page}: LearningResource without {k}")

    def check_Organization(self, page, o):
        self.assertTrue(o.get("name"), f"{page}: Organization without name")
        if o.get("url"):   # Roscosmos has no verified link (providers.json notes), so a provider may have none
            self.assertTrue(str(o["url"]).startswith("https://"), page)

    def check_DefinedTermSet(self, page, o):
        self.assertTrue(o.get("name") and o.get("hasDefinedTerm"), page)


if __name__ == "__main__":
    unittest.main()
