"""Error log (Phase 8 M2, docs/ERRORS-SETUP.md): the page reports its script errors to the Worker, off until set up.

Off unless data/config.json has "errors": {"on": true, "url": "https://<the Worker>"} (url empty means the feed Worker, feedUrl) or the build has
ERRORS=on (ERRORS_URL overrides). Off, the build writes no script and no new origin in any policy. On, dist/errors.js (src/errors.js with the
address filled in) is loaded with defer on every built page, English and Spanish (not the artifact), and each page's policy may connect to the
Worker. What the Worker keeps: worker/src/errorlog.js; what the Privacy page says: info_pages.ERRORS."""
import os
import re
from pathlib import Path

ON = None  # {"url", "origin"} while a build with the error log writes its pages; None writes nothing


class ErrorsConfigError(ValueError):
    pass


def load(cfg, feed_url="", env=os.environ):
    a = (cfg or {}).get("errors") or {}
    on = str(env.get("ERRORS") or "").strip().lower()
    on = (on in ("on", "1", "true", "yes")) if on else bool(a.get("on"))
    if not on:
        return None
    url = (env.get("ERRORS_URL") or a.get("url") or feed_url or "").strip().rstrip("/")
    if not (re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d+)?", url) or re.fullmatch(r"http://(127\.0\.0\.1|localhost):\d{2,5}", url)):
        raise ErrorsConfigError(f"the error log is on but its url {url!r} is not an https origin (the Worker's address, no path)")
    return {"url": url, "origin": url}


def script(root, url):
    return (Path(root) / "src/errors.js").read_text(encoding="utf-8").replace("__ERRORS_URL__", url)


def allow(html, origin):
    """let a page's content security policy connect to the Worker"""
    def fix(m):
        p = m.group(0)
        if origin in p:
            return p
        if "connect-src " in p:
            return p.replace("connect-src ", "connect-src " + origin + " ", 1)
        return p.replace("default-src 'self';", "default-src 'self'; connect-src 'self' " + origin + ";", 1)
    return re.sub(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">', fix, html, count=1)


def inject(dist, origin):
    n = 0
    for f in Path(dist).rglob("*.html"):
        if f.name == "artifact.html":
            continue
        h = f.read_text(encoding="utf-8")
        if "</head>" not in h or 'src="/errors.js"' in h:
            continue
        f.write_text(allow(h, origin).replace("</head>", '<script defer src="/errors.js"></script>\n</head>', 1), encoding="utf-8")
        n += 1
    return n
