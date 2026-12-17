"""Keyboard pass (Phase 18 B2): a skip link first on every page, and every sheet and menu closes with Escape and gives focus back.

Reads the page writers and scripts, so it needs no build (tests/audit.cjs and tests/flow.cjs check the built pages in a browser)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SKIP = 'class="skip"'
# pages with a <body> but no navigation to skip: the embed (an iframe countdown) and a moved page (a refresh to its new address)
NO_NAV = ("embed_page.py", "This page moved")


class SkipLink(unittest.TestCase):
    def test_every_body_writer_has_the_skip_link(self):
        """each <body> a page writer opens is followed by the skip link, or by top_nav, whose first thing is the skip link"""
        for f in sorted(ROOT.glob("*.py")):
            s = f.read_text(encoding="utf-8")
            for m in re.finditer(r"<body[ >]", s):
                after = s[m.end():m.end() + 500]
                if f.name in NO_NAV or any(x in after for x in NO_NAV):
                    continue
                if f.name == "build.py":  # the main page: src/template.html follows the <body>, checked in test_main_page_skip_is_first
                    continue
                self.assertTrue(SKIP in after or 'class=\\"skip\\"' in after or "top_nav" in after,
                                f"{f.name}: a <body> with no skip link or top_nav after it")

    def test_top_nav_starts_with_skip(self):
        import launch_pages as lp
        self.assertTrue(lp.top_nav("").startswith(lp.SKIP))
        self.assertIn('href="#main"', lp.SKIP)
        self.assertIn(">Skip to content<", lp.SKIP)

    def test_main_has_the_target(self):
        lp = (ROOT / "launch_pages.py").read_text(encoding="utf-8")
        self.assertIn('<main id=\\"main\\" class=\\"lp', lp)            # a launch page
        self.assertIn('<main class=\\"info oops\\" id=\\"main\\">', lp)  # the offline page
        self.assertIn('<main id="main">', lp)                            # 404
        self.assertIn('<main class=\\"info\\" id=\\"main\\">', (ROOT / "info_pages.py").read_text(encoding="utf-8"))

    def test_skip_style(self):
        import launch_pages as lp
        self.assertRegex(lp.A11Y_CSS, r"\.skip\{[^}]*min-height:44px")
        self.assertRegex(lp.A11Y_CSS, r"\.skip:focus\{transform:none\}")

    def test_main_page_skip_is_first(self):
        t = (SRC / "template.html").read_text(encoding="utf-8")
        start, sk = t.index('<canvas id="stars"'), t.index('<a class="skip"')
        self.assertLess(start, sk)
        self.assertLess(sk, t.index('<header class="nav">'))
        self.assertNotRegex(t[start:sk], r"<(a|button|input|select|textarea|summary)\b|tabindex=\"0\"")
        self.assertRegex(t, r"\.skip:focus\{[^}]*min-height:44px")

    def test_spanish(self):
        self.assertIn('"Skip to content": "Ir al contenido"', (ROOT / "data/es/00-core.json").read_text(encoding="utf-8"))


class Escape(unittest.TestCase):
    def src(self, name):
        return (SRC / name).read_text(encoding="utf-8")

    def test_main_page_menus(self):
        js = self.src("app.js")
        for sel in ("#navMore", "#heroMore", "#pfD", "#see"):
            i = js.index("$('" + sel + "')")
            near = js[i:i + 900]
            self.assertIn("Escape", near, f"{sel} has no Escape handler")
            self.assertIn(".focus()", near, f"{sel} does not give focus back")

    def test_every_page_menus(self):
        """the header's More and the phone bar's More (plain details elements) on every page: search.js is loaded by every header"""
        js = self.src("search.js")
        self.assertIn("details.tmore[open], details.tb-more[open]", js)
        self.assertIn("'Escape'", js)
        self.assertIn("dialog[open]", js)
        self.assertIn('<script src="/search.js" defer>', (ROOT / "launch_pages.py").read_text(encoding="utf-8"))

    def test_dialogs(self):
        a = self.src("alerts.js")
        self.assertIn("addEventListener('cancel'", a)       # Escape on the modal dialog
        self.assertRegex(a, r"function close\(\)[^\n]*opener\.focus\(\)")
        s = self.src("search.js")
        self.assertIn("showModal", s)                         # Escape is the dialog's own
        self.assertIn("opener.focus()", s)

    def test_night_calendar_map(self):
        n = self.src("night.js")
        self.assertRegex(n, r"function esc\(e\) \{ if \(e\.key === 'Escape'")
        self.assertIn("opener.focus()", n)
        c = self.src("calendar.js")
        self.assertIn("'Escape'", c)
        self.assertIn("t.focus()", c)
        m = self.src("map.js")
        self.assertIn("'Escape'", m)


if __name__ == "__main__":
    unittest.main()
