"""Press (Phase 16 E1, /press/, tests/test_press_page.py): what Astro Radar is in two sentences, the numbers that are true today (from the feed the page was built
with), what is free, the data sources, our own logo files to use and how to reach us. Nothing here is a claim the site cannot show: no user counts, no awards,
no quotes, and the providers' logos are not offered (they are their owners' trademarks). Our own files only: the mark and the app icon, and the site's picture."""
import html
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://astroradar.io/"
e = html.escape


def facts(feed, now):
    up = [f for f in (feed or {}).get("launches") or [] if isinstance(f, dict) and f.get("utc")]
    provs = {f.get("prov") for f in up if f.get("prov")}
    pads = {((f.get("pad") or {}).get("n") or "").strip() for f in up if (f.get("pad") or {}).get("n")}
    return len(up), len(provs), len(pads)


def page_html(ctx, page, feed, now):
    import info_pages as IP
    n, p, d = facts(feed, now)
    nums = ""
    if n:
        nums = ('<h2>The numbers today</h2><ul class="pr-n">'
                f'<li><b>{n}</b><span>launches listed in the next 30 days</span></li><li><b>{p}</b><span>launch providers with a launch listed</span></li>'
                f'<li><b>{d}</b><span>launch pads with a launch listed</span></li></ul>'
                f'<p class="muted">Counted from the launch feed this page was built with ({IP._a("https://thespacedevs.com/llapi", "Launch Library 2")}), which changes every day.</p>\n')
    body = (
        '<p class="sub">For writers, guides and anyone who wants to tell people about Astro Radar.</p>\n'
        "<h2>What it is</h2><p>Astro Radar tracks every rocket launch in the next 30 days and tells you whether you can see it from your ZIP code, with where and when to look. "
        "It is free, has no ads, and works without an account.</p>\n"
        + nums +
        "<h2>What is true about it</h2><ul>"
        "<li>It is free to use. There are no ads and no paid placements.</li>"
        "<li>You do not need an account. Your ZIP code stays in your own browser.</li>"
        "<li>The view from your ZIP is a modeled estimate, not a promise; the page says when clouds are not counted.</li>"
        '<li>Launch times and statuses come from Launch Library 2; the other data comes from NASA, NOAA and CelesTrak. Every source is listed on <a href="/data/">Data sources</a>.</li>'
        '<li>It is independent: it is not affiliated with, endorsed by or sponsored by any launch provider or space agency. It is a product of '
        + IP._a("https://astrosocial.io", "Astro") + ".</li></ul>\n"
        '<h2>Files you may use</h2><p>Our own files only. Please do not alter them. Provider and agency logos are their owners\' trademarks and are not offered here.</p>'
        '<ul class="pr-f"><li><a href="/press/astro-mark.svg" download>The Astro mark (SVG)</a></li><li><a href="/press/astro-radar-icon.png" download>The app icon (PNG, 512 by 512)</a></li>'
        '<li><a href="/og-image.jpg" download>The site picture (JPEG, 1200 by 630): our design over a NASA photograph, public domain</a></li></ul>'
        '<p>For a screenshot, take your own from <a href="/">astroradar.io</a>: it always shows today\'s real launches.</p>\n'
        "<h2>Contact</h2><p>Questions, corrections or a request for a different file: open an issue on " + IP._a(IP.ISSUES, "GitHub") + ".</p>\n")
    return page("press", "Press", "What Astro Radar is, the numbers that are true today, what is free and where the data comes from, with our own logo files and how to reach us.",
                body, ctx)


CSS = """
.pr-n{list-style:none;margin:0 0 var(--s3);padding:0;display:flex;flex-wrap:wrap;gap:var(--s4)}.pr-n li{display:grid;gap:2px}.pr-n b{font:600 var(--t-xl)/1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif}.pr-n span{color:var(--fg-2)}
.pr-f{margin:0 0 var(--s3);padding-left:1.2em}.pr-f li{padding:var(--s2) 0}
"""


def write_all(dist, ctx, page, feed, now):
    (dist / "press").mkdir(parents=True, exist_ok=True)
    (dist / "press" / "index.html").write_text(page_html(ctx, page, feed, now), encoding="utf-8")
    shutil.copyfile(HERE / "assets" / "astro-mark.svg", dist / "press" / "astro-mark.svg")
    shutil.copyfile(HERE / "assets" / "icon-512.png", dist / "press" / "astro-radar-icon.png")
    return [SITE + "press/"]
