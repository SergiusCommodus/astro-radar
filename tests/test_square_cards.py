"""The square share card (share-square.jpg, launch_pages.share_image(square=True)): 1080 by 1080 beside the 1200 by 630 one, for X and Instagram,
made for the same launches and linked from the launch page. Needs a build in dist/ made with Pillow."""
import re
import struct
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


def jpeg_size(p):
    b = p.read_bytes()
    i = 2
    while i < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    raise AssertionError("no size in " + str(p))


@unittest.skipUnless(list(DIST.glob("launch/*/share-square.jpg")), "needs a build with Pillow")
class Square(unittest.TestCase):
    def test_every_wide_card_has_a_square_one(self):
        wide = {p.parent.name for p in DIST.glob("launch/*/share.jpg")}
        sq = {p.parent.name for p in DIST.glob("launch/*/share-square.jpg")}
        self.assertTrue(wide)
        self.assertEqual(wide, sq)

    def test_sizes(self):
        for p in list(DIST.glob("launch/*/share-square.jpg"))[:6]:
            self.assertEqual(jpeg_size(p), (1080, 1080), p)
        self.assertEqual(jpeg_size(next(DIST.glob("launch/*/share.jpg"))), (1200, 630))

    def test_linked_from_the_page_and_small(self):
        for p in DIST.glob("launch/*/share-square.jpg"):
            h = (p.parent / "index.html").read_text(encoding="utf-8")
            self.assertRegex(h, r'<a class="q" href="share-square.jpg" download>Square card</a>')
            self.assertLess(p.stat().st_size, 135_000)

    def test_not_the_pages_open_graph_image(self):
        h = next(DIST.glob("launch/*/index.html")).read_text(encoding="utf-8")
        self.assertIn("share.jpg", re.search(r'og:image" content="([^"]+)"', h).group(1))


if __name__ == "__main__":
    unittest.main()
