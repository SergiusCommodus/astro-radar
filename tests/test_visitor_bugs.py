"""Bugs a visitor could hit, found by the Phase 17 A1 crawl (tests/crawl.cjs). Each check fails on the code before its fix. Needs a build."""
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"
BUILT = (DIST / "index.html").exists()
PAGES = sorted(DIST.rglob("index.html")) if BUILT else []


@unittest.skipUnless(BUILT, "needs a build")
class VisitorBugs(unittest.TestCase):
    def test_no_inline_event_handler_on_any_page(self):
        # the pages' policy (script-src 'self' and hashes) refuses on*= attributes: /compare/ had onsubmit="return false" and logged a policy error
        bad = []
        for f in PAGES:
            h = f.read_text(encoding="utf-8", errors="replace")
            body = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", "", h, flags=re.S)
            for m in re.finditer(r"<[a-z][^>]*\s(on[a-z]+)=", body):
                bad.append(f"{f.relative_to(DIST)}: {m.group(1)}")
        self.assertEqual(bad[:5], [], "inline event handlers are blocked by the policy; attach them in a script file")

    def test_every_pad_link_has_a_page(self):
        # a rocket page linked pads that only had a past launch, which have no page (404 on /rocket/electron/)
        bad = []
        for f in PAGES:
            h = f.read_text(encoding="utf-8", errors="replace")
            for m in set(re.findall(r'href="(/(?:es/)?pad/[^"/#?]+/)"', h)):
                if not (DIST / m.strip("/") / "index.html").exists():
                    bad.append(f"{f.relative_to(DIST)} -> {m}")
        self.assertEqual(bad[:5], [], "a link to a pad page that was not written")

    def test_spanish_script_leaves_file_links_alone(self):
        js = (Path(__file__).resolve().parent.parent / "src/es.js").read_text(encoding="utf-8")
        self.assertIn("a file (launch.ics, share.jpg) is shared with the English site", js)


if __name__ == "__main__":
    unittest.main()
