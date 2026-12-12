"""Page counts (Phase 8 M1): Cloudflare Web Analytics, the cookie free counter, off until it is set up.

Off unless data/config.json has "analytics": {"on": true, "token": "<the site token>"} or the build has ANALYTICS=on (ANALYTICS_TOKEN overrides).
Off, the build writes nothing of it: no script, no origin in any policy, and the Privacy page still says there are no analytics scripts.
On, `inject` adds Cloudflare's beacon to every built page (the English pages and the Spanish twins; not dist/artifact.html) and lets each
page's content security policy load it (script-src static.cloudflareinsights.com, connect-src cloudflareinsights.com), and the Privacy page
says so (info_pages.COUNTS). The token is the public site token Cloudflare puts in the page, not a secret; a 32 character hex string is the
only thing accepted. Cloudflare's own description: no cookies, no local storage, no fingerprinting, no cross site tracking."""
import os
import re
from pathlib import Path

ON = None  # {"token"} while a build with page counts writes its pages; None writes nothing
SCRIPT_HOST = "https://static.cloudflareinsights.com"
CONNECT_HOST = "https://cloudflareinsights.com"


class AnalyticsConfigError(ValueError):
    pass


def load(cfg, env=os.environ):
    a = (cfg or {}).get("analytics") or {}
    on = str(env.get("ANALYTICS") or "").strip().lower()
    on = (on in ("on", "1", "true", "yes")) if on else bool(a.get("on"))
    if not on:
        return None
    token = (env.get("ANALYTICS_TOKEN") or a.get("token") or "").strip()
    if not re.fullmatch(r"[0-9a-f]{32}", token):
        raise AnalyticsConfigError("page counts are on but the token is not Cloudflare's 32 character site token (letters a to f and digits)")
    return {"token": token}


def beacon(token):
    return f'<script defer src="{SCRIPT_HOST}/beacon.min.js" data-cf-beacon=\'{{"token": "{token}"}}\'></script>\n'


def allow(html):
    """add the beacon's two hosts to a page's content security policy (script-src and connect-src), if it has one"""
    def fix(m):
        p = m.group(0)
        if SCRIPT_HOST in p:
            return p
        p = re.sub(r"script-src ", "script-src " + SCRIPT_HOST + " ", p, count=1)
        if "connect-src " in p:
            p = p.replace("connect-src ", "connect-src " + CONNECT_HOST + " ", 1)
        else:
            p = p.replace("default-src 'self';", "default-src 'self'; connect-src 'self' " + CONNECT_HOST + ";", 1)
        return p
    return re.sub(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">', fix, html, count=1)


def inject(dist, token):
    """write the beacon into every built page (not the artifact) and open each page's policy to it; returns the number of pages changed"""
    n = 0
    for f in Path(dist).rglob("*.html"):
        if f.name == "artifact.html":
            continue
        h = f.read_text(encoding="utf-8")
        if "</head>" not in h or SCRIPT_HOST in h:
            continue
        h = allow(h).replace("</head>", beacon(token) + "</head>", 1)
        f.write_text(h, encoding="utf-8")
        n += 1
    return n
