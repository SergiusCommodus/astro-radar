"""Screen reader pass (Phase 18 B1): no live region speaks something that changes every second.

Reads the sources only, so it needs no build. A countdown is a timer (role=timer, or aria-live="off"), never a live region; the text the
one second tick writes (app.js tick and what it calls, night.js tick) never lands in a live region, except through a speaker that holds
itself to one line per change (say in app.js, at most once a minute; say in night.js, once per phase). Status changes are polite;
role=alert is kept for real errors."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def is_live(attrs):
    a = dict(attrs)
    return (a.get("aria-live") or "").lower() in ("polite", "assertive") or (a.get("role") or "").lower() in ("status", "alert", "log")


class Live(HTMLParser):
    """every id inside a live region (the region's own id included)"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        inside = (self.stack[-1] if self.stack else False) or is_live(attrs)
        i = dict(attrs).get("id")
        if inside and i:
            self.ids.add(i)
        if tag not in VOID:
            self.stack.append(inside)

    def handle_startendtag(self, tag, attrs):
        i = dict(attrs).get("id")
        if i and ((self.stack[-1] if self.stack else False) or is_live(attrs)):
            self.ids.add(i)

    def handle_endtag(self, tag):
        if tag not in VOID and self.stack:
            self.stack.pop()


def live_ids(markup):
    p = Live()
    p.feed(markup)
    return p.ids


def body_of(js, name):
    """the source of `function name(...) {...}`, braces matched outside strings"""
    m = re.search(r"function " + re.escape(name) + r"\s*\(", js)
    assert m, name
    i = js.index("{", m.end())
    depth, q, k = 0, None, i
    while k < len(js):
        c = js[k]
        if q:
            if c == "\\":
                k += 2
                continue
            if c == q:
                q = None
        elif c in "'\"`":
            q = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return js[i:k + 1]
        k += 1
    raise AssertionError("unbalanced " + name)


def called(js, body):
    """the functions of this file a body calls"""
    return {n for n in re.findall(r"\b([A-Za-z_$][\w$]*)\s*\(", body) if re.search(r"function " + re.escape(n) + r"\s*\(", js)}


class MainPage(unittest.TestCase):
    T = (SRC / "template.html").read_text(encoding="utf-8")
    JS = (SRC / "app.js").read_text(encoding="utf-8")

    def tick_bodies(self):
        """tick and everything it calls, two levels down (liveTick, flyTick, momentTick, setLiveText, setDigit...)"""
        # say: the one speaker allowed in the tick, it holds itself to one line a minute (checked below); the rest run only when the set
        # of live launches changes, not each second
        skip = {"say", "renderRows", "applyLive", "updateRemind", "heroWatch", "liveOf", "L0", "$", "$$", "pad2", "distTxt"}
        seen, todo = {}, ["tick"]
        for _ in range(3):
            nxt = []
            for n in todo:
                if n in seen or n in skip:
                    continue
                seen[n] = body_of(self.JS, n)
                nxt += sorted(called(self.JS, seen[n]))
            todo = nxt
        self.assertTrue({"tick", "liveTick", "flyTick", "setLiveText"} <= set(seen), sorted(seen))
        return seen

    def test_tick_never_writes_a_live_region(self):
        ids = live_ids(self.T)
        self.assertIn("toast", ids)
        for name, b in self.tick_bodies().items():
            for i in ids:
                self.assertNotRegex(b, r"['\"]#" + re.escape(i) + r"\b", f"{name} (the 1 s tick) writes #{i}, inside a live region")

    def test_countdown_is_a_timer_not_live(self):
        m = re.search(r'<div class="count"[^>]*>', self.T)
        self.assertTrue(m)
        self.assertIn('role="timer"', m.group(0))
        self.assertNotRegex(m.group(0), r'aria-live="(polite|assertive)"')
        ids = live_ids(self.T)
        for i in ("cD", "cH", "cM", "cS", "ncTime", "heroLiveT", "heroLive", "flyH"):
            self.assertNotIn(i, ids, f"#{i} changes each second (or minute) and must not be in a live region")

    def test_say_is_throttled(self):
        b = body_of(self.JS, "say")
        self.assertIn("60000", b)
        self.assertIn("srSay", b)
        self.assertIn('id="srSay"', self.T)

    def test_toast_is_polite(self):
        self.assertRegex(self.T, r'<div class="toast" id="toast" role="status" aria-live="polite">')


class Sources(unittest.TestCase):
    def files(self):
        return list(SRC.glob("*.js")) + [SRC / "template.html"] + [p for p in ROOT.glob("*.py")]

    def test_no_assertive(self):
        for f in self.files():
            self.assertNotIn('aria-live="assertive"', f.read_text(encoding="utf-8"), f.name)
            self.assertNotIn("'aria-live', 'assertive'", f.read_text(encoding="utf-8"), f.name)

    def test_alert_only_for_errors(self):
        ok = {"zipErr", "bootFail", "siMsg"}
        for f in self.files():
            for m in re.finditer(r'<[a-z]+[^>]*role="alert"[^>]*>', f.read_text(encoding="utf-8")):
                i = re.search(r'id="(\w+)"', m.group(0))
                self.assertTrue(i and i.group(1) in ok, f"{f.name}: role=alert on {m.group(0)[:80]} (keep alerts for real errors)")

    def test_launch_page_countdown_not_live(self):
        lp = (ROOT / "launch_pages.py").read_text(encoding="utf-8")
        m = re.search(r"<p class=\"cd\" data-cd=[^\n]*", lp)
        self.assertTrue(m)
        self.assertIn('aria-live="off"', m.group(0))

    def test_embed_countdown_not_live(self):
        self.assertIn('<main class="em" id="em" aria-live="off">', (ROOT / "embed_page.py").read_text(encoding="utf-8"))


class NightMode(unittest.TestCase):
    JS = (SRC / "night.js").read_text(encoding="utf-8")

    def test_tick_writes_no_live_region(self):
        b = body_of(self.JS, "build")
        markup = "".join(re.findall(r"'((?:[^'\\]|\\.)*)'", b))
        ids = live_ids(markup)
        self.assertIn("nmSay", ids)
        self.assertNotIn("nmCd", ids)
        self.assertNotIn("nmSt", ids)
        t = body_of(self.JS, "tick")
        for i in ids:
            self.assertNotRegex(t, r"set\('" + re.escape(i) + r"'", f"night.js tick writes #{i}, a live region, each second")

    def test_say_once_per_phase(self):
        b = body_of(self.JS, "say")
        self.assertIn("said", b)
        self.assertIn("nmSay", b)


if __name__ == "__main__":
    unittest.main()
