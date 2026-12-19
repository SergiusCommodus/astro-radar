"""Performance budget: python3 -m unittest tests.test_budget   (after python3 build.py; CI runs it with the mock feed)
Fails when what a visitor downloads grows past these limits. Each limit is today's size (November 9, 2026, mock feed) plus about 15
percent, so ordinary edits pass and a real jump (a new library, a second font family, a video, an image left uncompressed) fails
and has to be argued for: raise a limit only together with the reason, in this file. Text is measured gzipped (as GitHub Pages serves
it); images, video and fonts as they are."""
import gzip
import pathlib
import re
import unittest

DIST = pathlib.Path(__file__).resolve().parent.parent / "dist"
KB = 1024

# name: (limit in KB, today in KB, why this limit)
BUDGET = {
    "main page, gzipped": (52, 41, "the HTML with its inline style and data (the script is its own file now): everything before the first paint"),
    "inline CSS, gzipped": (28, 20, "the whole stylesheet is inline, so it delays the first paint; its comments are left out (build.css_bare), which took it from 28 to 20 KB"),
    # November 10, 2026: app.js and model.js left the HTML for one deferred file (app-<hash>.js), so the poster is not queued behind them
    "main page script, gzipped": (82, 71, "app.js and model.js, parsed on every visit; the phone's main thread pays for every byte"),
    "inline JavaScript, gzipped": (4, 1, "only the head scripts and the countdown's first digits are left inline"),
    "satellite.js, gzipped": (12, 10, "the ISS pass card, Nerd mode only"),
    "zips.json, gzipped": (280, 252, "the ZIP table, fetched after the page has loaded"),
    "fonts": (125, 108, "Barlow and Barlow Condensed, the four the first screen uses preloaded"),
    "provider logos": (80, 63, "every logo the rows and cards can show"),
    # November 15, 2026: one design, mission control (docs/LOOKUP.md): the hero has no photo, so a phone downloads nothing for a planet
    # (the NASA night photo was 125 KB on a phone; it stays in assets/earth/ only as the share cards' source and is not published).
    # November 16 to 20, 2026: a small still planet on the hero (Earth from the Moon, then Terran Planet 10), 62 KB for every size.
    # November 21 (noplanet): George asked for it to go, so the hero downloads nothing for a planet again and its budget lines are gone.
    "launch area (largest)": (316, 274, "one site from space on its launch page, 1024 by 1024 at 250 m a pixel"),
    "launch areas (all)": (2915, 2534, "every site's area in the repository and on the site; a visitor downloads only the one for the launch on show"),
    "largest launch page": (23, 6, "the launch pages promise under 23 KB (raised 22 to 23 in Phase 19 C3: every footer gained Tell us what broke, about 45 bytes, and the local mock feed already put the largest page 37 bytes over 22; raised 21 to 22 in Phase 16 Part A: the More menu gained Corrections, three copies of its link on every page, and launch pages the calendar subscribe link; 20 until December 2026: the menu and footer on every page gained Sky events and Missions now, 17 bytes over)"),
    # November 11, 2026: Live from space and Space news (space_pages.py), real data with its source and time
    "live and news scripts, gzipped": (9, 6, "raised 8 to 9 KB in Phase 16 D2 for the Discuss on Astro link news.js writes under each headline (about 0.5 KB); live.js (the ISS, a fresh copy of space weather and Earth events) and news.js (a fresh copy of the headlines)"),
    "model.js, gzipped": (14, 13, "raised 13 to 14 KB for the flight path map (flightMap, 2026-12-11); the flight and visibility model, for the ISS pass on the Live page (the main page has its own copy in app-<hash>.js); 10.2 to 11.2 KB on 19 November for the REVIEW-FABLE.md fixes (the twilight ramp, the coast after cutoff, a time to be confirmed)"),
    "Live and News pages": (48, 35, "raised 46 to 48 in Phase 18 D3 for the Moon now card (its phase drawing, the moonrise line and its source); raised from 44 for one more More menu item on every page (Compare rockets, Phase 15), before that from 41 for the Who is in space now section (about 2 KB, the people with their days); the two pages' HTML with their cards and headlines written in, so the first paint is real data; the Live "
                            "dashboard (November 2026) adds its dial, asteroid chart and event bars as inline SVG"),
    # December 2, 2026 (nightmode): Launch night mode, loaded only from its button or in the half hour before a launch the visitor can see
    "night mode script and style, gzipped": (12, 10, "night.js and night.css: the full screen view, the compass, Look now and the share card; never on a first visit"),
    # December 2, 2026 (espanol): the Spanish site's words for the text the scripts write (the build translates the pages themselves)
    "Spanish words for the scripts, es.js, gzipped": (93, 71, "es.js on /es/ pages only: raised 85 to 93 in Phase 18 C1 for eight new Academy topics (their lesson and topic titles, which the certificate card writes in the browser, about 1 KB gzipped a topic) and the Moon card and sky event lines live.js and skyevent.js write; raised 80 to 85 in Phase 17 E1 for six new Academy topics (the certificate card writes each lesson and topic title in the browser, about 1.5 KB gzipped a topic; glossary names are kept out of es.js as static); raised 76 to 80 in Phase 16 for Part A (the share card and calendar words, the corrections page titles and the city page sentence, whose short texts every page script may write); raised 70 to 76 in Phase 14 for the five new Academy topics (their lesson titles and topic names, Save for later and the flashcards words, the certificate card writes them in the browser); the whole texts and patterns the page scripts may write, never the static prose; raised from 56 for the 29 Academy lesson titles and five topic names the certificate card writes in the browser; 64 for the release train of December 12, which carries every Academy topic\'s lesson titles and the sighting messages; 66 for Phase 11 M1, the course catalog's words that the scripts also write (levels, courses, Continue); raised from 66 to 70 in Phase 13 for the two Academy topics added in Phase 12 (eight lesson titles and two topic names on the certificate card), the calendar, the search box and the map page strings the scripts write"),
    "logbook scripts, gzipped": (11, 10, "logcore.js and logbook.js: I saw it on a launch page and Your launches (badges, export, import, the year card, and the opt in sighting box and its one request, December 2026)"),
    # November 16, 2026 (flowfix): the browser's own refresh from Launch Library 2 when the deploy's copy is old (the Worker's feed.js, wrapped),
    # loaded only then; and the page the service worker shows when a page cannot load
    "ll2.js, gzipped": (10, 8, "worker/src/feed.js with providers.json, for the browser; loaded only when launches.json is over 40 minutes old"),
    "Couldn't load page": (4, 2.3, "offline.html: the header, the bar, the message and Try again"),
    "Live world map": (25, 21, "the ISS card's world map: NASA Blue Marble, 960 by 360 WebP, darkened"),
    "EPIC picture": (80, 64, "Earth from a million miles on the Live page: 640 px, cropped to the disk"),
    "largest share card": (100, 49, "a link preview image; crawlers are impatient"),
    "largest square card": (135, 116, "a picture people save and post (share-square.jpg); only fetched when someone taps it"),
    # November 15, 2026: sign in with an Astro account (auth.py), only when it is on. supabase.js 2.118.0 (MIT) is downloaded only on
    # /signin/ and once someone has signed in; a signed out visitor gets the 3 KB account.js and nothing else
    "account and sign in scripts, gzipped": (8, 6, "account.js on every page (signed out it only reads one local key) and signin.js on /signin/"),
    "effects for everyone, fxb.js and fxb.css, gzipped": (7, 5.7, "Phase 21 R3 (docs/FX.md): F1 to F5, fetched after the page has loaded on every page, so never before the first paint"),
    "preview effects, fx.js and fx.css, gzipped": (10, 8.6, "Phase 20 (docs/FX.md): fetched only by a browser that turned the preview switch on (?fx=1), never by default; 7.4 KB grew to 8.6 with the fixes from the review and the animation based magnet, spotlight and tilt"),
    "supabase.js, gzipped": (64, 55, "Supabase's client (auth and the one profile read), never for a signed out visitor outside /signin/"),
}


def gz(b):
    return len(gzip.compress(b, 9))


def size(glob):
    return sum(p.stat().st_size for p in DIST.glob(glob))


def biggest(glob):
    return max((p.stat().st_size for p in DIST.glob(glob)), default=0)


@unittest.skipUnless((DIST / "index.html").exists(), "build first")
class Budget(unittest.TestCase):
    def measure(self):
        h = (DIST / "index.html").read_bytes()
        t = h.decode("utf-8")
        css = "".join(re.findall(r"<style[^>]*>(.*?)</style>", t, re.S)).encode()
        js = "".join(re.findall(r"<script>(.*?)</script>", t, re.S)).encode()
        m = {
            "main page, gzipped": gz(h),
            "inline CSS, gzipped": gz(css),
            "inline JavaScript, gzipped": gz(js),
            "main page script, gzipped": max((gz(p.read_bytes()) for p in DIST.glob("app-*.js")), default=0),
            "satellite.js, gzipped": gz((DIST / "vendor/satellite.min.js").read_bytes()) if (DIST / "vendor/satellite.min.js").exists() else 0,
            "zips.json, gzipped": gz((DIST / "zips.json").read_bytes()),
            "fonts": size("fonts/*.woff2"),
            "provider logos": size("providers/*.svg"),
            "launch area (largest)": biggest("earth/areas/*.webp"),
            "launch areas (all)": size("earth/areas/*.webp"),
            "largest launch page": biggest("launch/*/index.html"),
            "live and news scripts, gzipped": sum(gz((DIST / f).read_bytes()) for f in ("live.js", "news.js") if (DIST / f).exists()),
            "model.js, gzipped": gz((DIST / "model.js").read_bytes()) if (DIST / "model.js").exists() else 0,
            "Live and News pages": sum((DIST / p / "index.html").stat().st_size for p in ("live", "news") if (DIST / p / "index.html").exists()),
            "EPIC picture": size("nasa/epic-640.jpg"),
            "Live world map": size("live/world-960.webp"),
            "ll2.js, gzipped": gz((DIST / "ll2.js").read_bytes()) if (DIST / "ll2.js").exists() else 0,
            "Couldn't load page": size("offline.html"),
            "night mode script and style, gzipped": sum(gz((DIST / f).read_bytes()) for f in ("night.js", "night.css") if (DIST / f).exists()),
            "Spanish words for the scripts, es.js, gzipped": gz((DIST / "es.js").read_bytes()) if (DIST / "es.js").exists() else 0,
            "logbook scripts, gzipped": sum(gz((DIST / f).read_bytes()) for f in ("logcore.js", "logbook.js") if (DIST / f).exists()),
            "largest share card": biggest("launch/*/share.jpg"),
            "largest square card": biggest("launch/*/share-square.jpg"),
            "account and sign in scripts, gzipped": sum(gz((DIST / f).read_bytes()) for f in ("account.js", "signin.js") if (DIST / f).exists()),
            "effects for everyone, fxb.js and fxb.css, gzipped": sum(gz((DIST / f).read_bytes()) for f in ("fxb.js", "fxb.css") if (DIST / f).exists()),
            "preview effects, fx.js and fx.css, gzipped": sum(gz((DIST / f).read_bytes()) for f in ("fx.js", "fx.css") if (DIST / f).exists()),
            "supabase.js, gzipped": gz((DIST / "vendor/supabase.js").read_bytes()) if (DIST / "vendor/supabase.js").exists() else 0,
        }
        return m

    def test_within_budget(self):
        m = self.measure()
        over = []
        print("\n  budget                                   now      limit")
        for k, (limit, _, why) in BUDGET.items():
            now = m.get(k, 0) / KB
            print(f"  {k:<38} {now:7.0f} KB {limit:6d} KB")
            if now > limit:
                over.append(f"{k}: {now:.0f} KB over the {limit} KB budget ({why})")
        self.assertEqual(over, [], "\n".join(over))


if __name__ == "__main__":
    unittest.main()
