"""Support Radar (Phase 8 M6): a quiet page, "Keep the radar running", under More. Hidden until George gives it a payment link.

Off unless data/config.json has "support": {"url": "https://..."} or the build has SUPPORT_URL. Off, the build writes no page, no More item and no
sitemap entry. The link must be https on a host in HOSTS (Stripe Payment Links, Buy Me a Coffee, Ko-fi, GitHub Sponsors); anything else stops
the build. The page says what is true and no more: the free plans it runs on, that there are no ads or sponsors, that nothing extra is
given, and that the button leaves the site. Nothing is sent from the page; no script."""
import html
import os
import re
from urllib.parse import urlparse

ON = None  # {"url"} while a build with the support page writes its pages; None writes nothing
HOSTS = ("buy.stripe.com", "donate.stripe.com", "buymeacoffee.com", "www.buymeacoffee.com", "ko-fi.com", "github.com")
LABEL = "Keep the radar running"


class SupportConfigError(ValueError):
    pass


def load(cfg, env=os.environ):
    url = (env.get("SUPPORT_URL") or ((cfg or {}).get("support") or {}).get("url") or "").strip()
    if not url:
        return None
    u = urlparse(url)
    if u.scheme != "https" or u.hostname not in HOSTS or re.search(r"[\s\"'<>]", url) or (u.hostname == "github.com" and not u.path.startswith("/sponsors/")):
        raise SupportConfigError(f"the support link {url!r} must be an https link on one of {', '.join(HOSTS)} (GitHub only under /sponsors/)")
    return {"url": url}


def apply(launch_pages):
    """add the page to More (the top bar, the phone's sheet and the footer all read MORE); nothing when off"""
    if ON and not any(k == "support" for k, _, _ in launch_pages.MORE):
        m = list(launch_pages.MORE)
        i = next((n for n, x in enumerate(m) if x[0] == "about"), len(m))
        m.insert(i, ("support", "/support/", LABEL))
        launch_pages.MORE = tuple(m)


def page(ctx, info_page):
    e = html.escape
    body = (
        '<p class="sub">Astro Radar is free, with no ads and no sponsors. If it is useful to you, you can help keep it running.</p>\n'
        "<h2>What it costs</h2>\n"
        "<p>Today the site runs on the free plans of GitHub Pages, and the live feed on Cloudflare's. What it costs to keep going is the domain name "
        "astroradar.io, and the time to look after it.</p>\n"
        "<h2>What you get</h2>\n"
        "<p>Nothing extra. Astro Radar stays free for everyone, whether or not you give, and giving is never needed to use any part of it.</p>\n"
        f'<p><a class="btn pri" href="{e(ON["url"], quote=True)}" target="_blank" rel="noopener noreferrer">Give</a></p>\n'
        '<p class="muted">The button opens a payment page outside Astro Radar, only when you press it. Nothing is sent from here, and the payment '
        "page has its own terms and fees.</p>\n")
    return info_page("support", LABEL, "Keep the radar running: what it costs to run Astro Radar, and one button to give. No ads, no sponsors.", body, ctx, here="support")
