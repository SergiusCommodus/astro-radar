"""The NASA gallery on a NASA launch page (launch_pages.nasa_photo): the first photo as before and up to two more, each with its credit and its
page in NASA's library, lazy loaded; nothing for another provider or a record that is not a saved photo."""
import html
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import launch_pages as lp  # noqa: E402

ONE = {"title": "Sun sets on the stack", "credit": "NASA, Joel Kowsky", "page": "https://images.nasa.gov/details/a", "img": ["nasa/m-x.jpg", 480, 320]}
TWO = {"title": "Moon behind the stack", "credit": "NASA", "page": "https://images.nasa.gov/details/b", "img": ["nasa/m-x-2.jpg", 480, 320]}
THREE = {"title": "Rollout", "credit": "NASA", "page": "https://images.nasa.gov/details/c", "img": ["nasa/m-x-3.jpg", 480, 270]}


class Gallery(unittest.TestCase):
    def tearDown(self):
        lp.NASA_PHOTOS = {}

    def test_first_alone_is_as_before(self):
        lp.NASA_PHOTOS = {"x": dict(ONE)}
        h = lp.nasa_photo({"id": "x", "prov": "nasa"}, html.escape)
        self.assertEqual(h.count("<figure"), 1)
        self.assertNotIn("More photos", h)

    def test_first_and_two_more(self):
        lp.NASA_PHOTOS = {"x": dict(ONE, more=[TWO, THREE, dict(THREE)])}
        h = lp.nasa_photo({"id": "x", "prov": "nasa"}, html.escape)
        self.assertEqual(h.count("<figure"), 3, "never more than three")
        self.assertIn("More photos", h)
        self.assertEqual(h.count('loading="lazy"'), 3)
        self.assertEqual(h.count("NASA Image and Video Library"), 3)
        self.assertIn("Photo: NASA, Joel Kowsky", h)

    def test_other_providers_and_bad_records_show_nothing(self):
        lp.NASA_PHOTOS = {"x": dict(ONE, more=[TWO])}
        self.assertEqual(lp.nasa_photo({"id": "x", "prov": "spacex"}, html.escape), "")
        lp.NASA_PHOTOS = {"x": dict(ONE, img=["elsewhere/a.jpg", 1, 1], more=[TWO])}
        self.assertEqual(lp.nasa_photo({"id": "x", "prov": "nasa"}, html.escape), "")
        lp.NASA_PHOTOS = {"x": dict(ONE, more=[{"title": "no image"}, TWO])}
        self.assertEqual(lp.nasa_photo({"id": "x", "prov": "nasa"}, html.escape).count("<figure"), 2)


if __name__ == "__main__":
    unittest.main()
