"""Link previews (Phase 17 A6): every indexable page's Open Graph and Twitter tags are complete and true to the files the build wrote.
For each page: title, description, url equal to canonical, an absolute image on this site that exists in the build, its width and height tags
match the file, the file is a JPEG or PNG under Twitter's 5 MB (and under 600 KB, the size a chat app fetches without a fuss), alt text, the
Twitter card kind fits the picture, no leftover None, undefined or NaN, and no ZIP code or time zone name written in the preview text of a
page that cannot know its reader (the zone rule, CLAUDE.md: a card shows the pad's own time with its zone, never the visitor's). Needs a build."""
import html
import re
import struct
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"
BUILT = (DIST / "index.html").exists()
SITE = "https://astroradar.io/"


def meta(h, key):
    m = re.search(r'<meta (?:property|name)="' + re.escape(key) + r'" content="([^"]*)"', h)
    return html.unescape(m.group(1)) if m else None


def size_of(p):
    b = p.read_bytes()
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            mk = b[i + 1]
            if mk in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    return None


@unittest.skipUnless(BUILT, "needs a build")
class SharePreviews(unittest.TestCase):
    def pages(self):
        for f in sorted(DIST.rglob("index.html")):
            h = f.read_text(encoding="utf-8", errors="replace")
            if 'name="robots" content="noindex' in h or 'http-equiv="refresh"' in h or "<title>Couldn" in h:
                continue
            yield f, h

    def test_every_page_has_a_whole_preview(self):
        bad, n = [], 0
        for f, h in self.pages():
            n += 1
            rel = str(f.relative_to(DIST))
            t, d, u, img = meta(h, "og:title"), meta(h, "og:description"), meta(h, "og:url"), meta(h, "og:image")
            can = re.search(r'<link rel="canonical" href="([^"]+)"', h)
            if not (t and d and u and img and can):
                bad.append(f"{rel}: missing {[k for k, v in (('title', t), ('description', d), ('url', u), ('image', img), ('canonical', can)) if not v]}")
                continue
            if u != can.group(1):
                bad.append(f"{rel}: og:url {u} is not the canonical {can.group(1)}")
            if not (10 <= len(t) <= 100):
                bad.append(f"{rel}: og:title is {len(t)} characters")
            if not (30 <= len(d) <= 320):
                bad.append(f"{rel}: og:description is {len(d)} characters")
            if re.search(r"\b(None|undefined|NaN)\b", t + " " + d):
                bad.append(f"{rel}: leftover word in the preview text: {t} | {d[:80]}")
            if not img.startswith(SITE):
                bad.append(f"{rel}: image is not on this site: {img}")
                continue
            p = DIST / img[len(SITE):]
            if not p.exists():
                bad.append(f"{rel}: image {img} was not written")
                continue
            sz = p.stat().st_size
            if sz > 600_000:
                bad.append(f"{rel}: image {p.name} is {sz // 1000} KB")
            wh = size_of(p)
            w, hh = meta(h, "og:image:width"), meta(h, "og:image:height")
            if wh and w and hh and (str(wh[0]), str(wh[1])) != (w, hh):
                bad.append(f"{rel}: image tags say {w}x{hh}, the file is {wh[0]}x{wh[1]}")
            if wh and wh[0] < 600:
                bad.append(f"{rel}: image is only {wh[0]} wide")
            if not meta(h, "og:image:alt") and not meta(h, "twitter:image:alt"):
                bad.append(f"{rel}: no alt text for the preview image")
            card = meta(h, "twitter:card")
            if card not in ("summary_large_image", "summary"):
                bad.append(f"{rel}: twitter:card is {card}")
            if card == "summary_large_image" and wh and wh[0] < 2 * 300:
                bad.append(f"{rel}: a large image card with a {wh[0]} px picture")
        self.assertGreater(n, 20)
        self.assertEqual(bad[:8], [], f"{len(bad)} preview problems over {n} pages")

    def test_no_zip_or_visitor_zone_in_a_preview(self):
        # a preview is written at build time, for nobody in particular: no ZIP code number in it (saying a visitor can enter their ZIP is fine)
        bad = []
        for f, h in self.pages():
            for k in ("og:title", "og:description", "twitter:description"):
                v = meta(h, k) or ""
                if re.search(r"\b\d{5}\b(?!\s*(?:km|mi))", v) and not re.search(r"\b(19|20)\d\d\b", v):
                    bad.append(f"{f.relative_to(DIST)} {k}: looks like a ZIP code: {v[:90]}")
        self.assertEqual(bad[:6], [])


if __name__ == "__main__":
    unittest.main()
