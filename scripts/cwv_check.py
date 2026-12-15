#!/usr/bin/env python3
"""A quick live speed check of the main page and one launch page (Phase 16 A5). Standard library only, no browser.

    python3 scripts/cwv_check.py [--base https://astroradar.io/] [--launch /launch/<id>/] [--psi] [--json]

By default it measures what a script can measure honestly from outside: for each page the status, the time to the first byte and to the whole page, the size
sent over the wire (gzip or brotli, as a browser asks) and uncompressed, and the caching headers; it then says "ok" or names what is over a limit
(TTFB 800 ms, page 150 KB over the wire for a launch page, 600 KB for the main page, compression on). It does not measure Core Web Vitals: those need a browser.

With --psi it also asks Google's PageSpeed Insights (a phone, Lighthouse in Google's data centre) for the page's LCP, CLS and total blocking time, and the real
visitor numbers (CrUX) when Google has enough of them for this site. PageSpeed Insights shares a free quota across people who use it without a key and often
answers 429: set PSI_KEY in the environment (a key made in Google Cloud, never written into the repository) or try again later. Without data it says so; it
never fills a number in. The monthly Lighthouse run that keeps the log is scripts/speed_check.py; this one is for a look right now.

Exit status: 0 all fine, 1 a limit is over, 2 a page could not be fetched."""
import argparse
import gzip
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib

TTFB_MS = 800
WIRE_KB = {"main": 600, "launch": 150}
CWV = {"lcp": (2500, 4000), "cls": (0.1, 0.25), "inp": (200, 500), "tbt": (200, 600)}   # Google's published good and poor limits (ms; CLS unitless)
UA = "AstroRadar-cwv-check/1.0 (+https://astroradar.io/)"


def fetch(url, timeout=30):
    """(status, headers, body bytes after decompression, wire bytes, ttfb ms, total ms)"""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip, deflate"})
    t0 = time.perf_counter()
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as ex:
        r = ex
    first = time.perf_counter()
    raw = r.read()
    total = time.perf_counter()
    enc = (r.headers.get("Content-Encoding") or "").lower()
    body = raw
    if enc == "gzip":
        body = gzip.decompress(raw)
    elif enc == "deflate":
        body = zlib.decompress(raw)
    return r.status if hasattr(r, "status") else r.code, dict(r.headers), body, len(raw), round((first - t0) * 1000), round((total - t0) * 1000)


def judge(kind, m):
    """what is over a limit, as short sentences; an empty list is fine"""
    bad = []
    if m["status"] != 200:
        bad.append(f"answered {m['status']}")
    if m["ttfb"] > TTFB_MS:
        bad.append(f"first byte took {m['ttfb']} ms (limit {TTFB_MS})")
    if m["wire"] / 1024 > WIRE_KB[kind]:
        bad.append(f"{m['wire'] / 1024:.0f} KB over the wire (limit {WIRE_KB[kind]})")
    if m["body"] > 20000 and not m["encoding"]:
        bad.append("not compressed")
    return bad


def measure(url, kind):
    status, h, body, wire, ttfb, total = fetch(url)
    h = {k.lower(): v for k, v in h.items()}
    m = {"url": url, "status": status, "ttfb": ttfb, "total": total, "wire": wire, "body": len(body), "encoding": h.get("content-encoding", ""),
         "cache": h.get("cache-control", ""), "text": body.decode("utf-8", "replace") if status == 200 else ""}
    m["problems"] = judge(kind, m)
    return m


def a_launch_path(base, main_text):
    """a launch page to check: the first launch link on the main page's inlined feed, else the first in the sitemap"""
    m = re.search(r'/launch/([A-Za-z0-9_-]+)/', main_text)
    if m:
        return f"/launch/{m.group(1)}/"
    try:
        st, _, body, *_ = fetch(urllib.parse.urljoin(base, "sitemap.xml"))
        m = re.search(r"<loc>[^<]*?(/launch/[A-Za-z0-9_-]+/)</loc>", body.decode("utf-8", "replace")) if st == 200 else None
        return m.group(1) if m else None
    except Exception:
        return None


def rate(metric, v):
    if v is None:
        return "no data"
    good, poor = CWV[metric]
    return "good" if v <= good else "poor" if v > poor else "needs work"


def psi_numbers(j):
    """LCP ms, CLS, TBT ms from a PageSpeed Insights answer (its lighthouseResult is a Lighthouse report), and CrUX's field numbers when it has them"""
    a = (j.get("lighthouseResult") or {}).get("audits") or {}
    num = lambda k: (a.get(k) or {}).get("numericValue")
    out = {"lcp": num("largest-contentful-paint"), "cls": num("cumulative-layout-shift"), "tbt": num("total-blocking-time"),
           "score": (((j.get("lighthouseResult") or {}).get("categories") or {}).get("performance") or {}).get("score"), "field": {}}
    fm = (j.get("loadingExperience") or {}).get("metrics") or {}
    for key, name, div in (("LARGEST_CONTENTFUL_PAINT_MS", "lcp", 1), ("CUMULATIVE_LAYOUT_SHIFT_SCORE", "cls", 100), ("INTERACTION_TO_NEXT_PAINT", "inp", 1)):
        p = (fm.get(key) or {}).get("percentile")
        if p is not None:
            out["field"][name] = p / div
    return out


def psi(url, key=None):
    q = {"url": url, "strategy": "mobile", "category": "performance"}
    if key:
        q["key"] = key
    api = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?" + urllib.parse.urlencode(q)
    try:
        with urllib.request.urlopen(urllib.request.Request(api, headers={"User-Agent": UA}), timeout=120) as r:
            return psi_numbers(json.load(r)), None
    except urllib.error.HTTPError as ex:
        return None, ("PageSpeed Insights said 429: its free quota is used up. Set PSI_KEY (a Google Cloud key, kept out of the repository) or try later."
                      if ex.code == 429 else f"PageSpeed Insights answered {ex.code}")
    except Exception as ex:  # noqa: BLE001
        return None, f"PageSpeed Insights could not be reached: {ex}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="https://astroradar.io/")
    ap.add_argument("--launch", help="the launch page's path, such as /launch/abc/ (default: the first one found)")
    ap.add_argument("--psi", action="store_true", help="also ask PageSpeed Insights for LCP, CLS and TBT")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    base = a.base if a.base.endswith("/") else a.base + "/"
    try:
        main_m = measure(base, "main")
    except Exception as ex:  # noqa: BLE001
        print(f"could not fetch {base}: {ex}")
        return 2
    lp = a.launch or a_launch_path(base, main_m["text"])
    pages = [("main page", "main", main_m)]
    if lp:
        try:
            pages.append(("launch page", "launch", measure(urllib.parse.urljoin(base, lp.lstrip("/")), "launch")))
        except Exception as ex:  # noqa: BLE001
            print(f"could not fetch {lp}: {ex}")
            return 2
    else:
        print("no launch page found (the feed may be empty); only the main page was checked")
    worst = 0
    rows = []
    for name, kind, m in pages:
        rows.append({k: v for k, v in m.items() if k != "text"} | {"page": name})
        print(f"{name}: {m['url']}\n  status {m['status']}, first byte {m['ttfb']} ms, whole page {m['total']} ms, {m['wire'] / 1024:.0f} KB over the wire "
              f"({m['body'] / 1024:.0f} KB uncompressed, {m['encoding'] or 'not compressed'}), cache: {m['cache'] or 'none stated'}")
        for p in m["problems"]:
            print("  OVER:", p)
            worst = max(worst, 1)
        if not m["problems"]:
            print("  ok")
        if a.psi:
            r, err = psi(m["url"], os.environ.get("PSI_KEY"))
            if err:
                print("  PageSpeed Insights:", err)
            else:
                f = r["field"]
                print(f"  PageSpeed Insights (a phone, Google's lab): score {round((r['score'] or 0) * 100)}, LCP {(r['lcp'] or 0) / 1000:.1f} s ({rate('lcp', r['lcp'])}), "
                      f"CLS {(r['cls'] or 0):.3f} ({rate('cls', r['cls'])}), total blocking time {round(r['tbt'] or 0)} ms ({rate('tbt', r['tbt'])})")
                print("  Real visitors (CrUX): " + (", ".join(f"{k.upper()} {v:g}" + (f" ({rate(k, v)})" if k in CWV else "") for k, v in f.items()) if f
                                                   else "not enough data for this page"))
                rows[-1]["psi"] = r
    if a.json:
        print(json.dumps(rows, indent=1))
    return worst


if __name__ == "__main__":
    sys.exit(main())
