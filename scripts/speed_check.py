#!/usr/bin/env python3
"""The monthly speed check (Phase 8 M5): runs Lighthouse as a phone on the live main page and on one launch page, appends the scores to
docs/SPEED-LOG.md and fails only on a big drop.

    python3 scripts/speed_check.py [--base https://astroradar.io/] [--chrome PATH] [--no-log] [--note TEXT]
    python3 scripts/speed_check.py --file main=run1.json --file launch=run2.json --no-log      (saved Lighthouse answers, for tests)

Needs Node (npx fetches Lighthouse, pinned below) and Chrome (`--chrome` or CHROME_PATH). Lighthouse's default is a phone (Moto G Power size, a
slow 4G and a 4x slower CPU, simulated), so the numbers are comparable from month to month, not with a real device. A row is the performance score
(0 to 100), the largest contentful paint, total blocking time, layout shift and the page's transfer size. The check fails (exit 1) when a page's
score is 15 or more points under the median of its last three logged scores, or its LCP is both 50 percent and a full second over their median;
with fewer than three rows nothing can fail. Exit 2: Lighthouse could not run. Standard library only."""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "docs" / "SPEED-LOG.md"
LIGHTHOUSE = "lighthouse@12.6.1"
SCORE_DROP = 15
LCP_FACTOR = 1.5
LCP_MIN_MS = 1000
HEADER = ("| Date | Page | Score | LCP | TBT | CLS | Transfer | Note |\n|---|---|---|---|---|---|---|---|\n")


def extract(j):
    """the numbers a row keeps, from one Lighthouse JSON answer"""
    a = j.get("audits") or {}
    num = lambda k: (a.get(k) or {}).get("numericValue")
    score = ((j.get("categories") or {}).get("performance") or {}).get("score")
    if score is None or num("largest-contentful-paint") is None:
        raise ValueError("the answer has no performance score or LCP (the page did not load?)")
    return {"score": round(score * 100), "lcp": round(num("largest-contentful-paint")), "tbt": round(num("total-blocking-time") or 0),
            "cls": round(num("cumulative-layout-shift") or 0, 3), "bytes": round(num("total-byte-weight") or 0), "url": j.get("finalDisplayedUrl") or j.get("finalUrl") or ""}


def row(date, page, m, note=""):
    return (f"| {date} | {page} | {m['score']} | {m['lcp'] / 1000:.1f} s | {m['tbt']} ms | {m['cls']:.3f} | {m['bytes'] / 1024:.0f} KB | {note.replace('|', '/')} |")


def history(text, page):
    """(score, lcp seconds) of each logged row for a page, oldest first"""
    out = []
    for line in text.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 7 and c[1] == page and re.fullmatch(r"\d+", c[2]):
            m = re.match(r"([\d.]+) s", c[3])
            if m:
                out.append((int(c[2]), float(m.group(1)) * 1000))
    return out


def verdict(page, m, past):
    """a list of problems: empty unless this run is a big drop from the median of the last three logged runs"""
    last = past[-3:]
    if len(last) < 3:
        return []
    s, l = statistics.median(x[0] for x in last), statistics.median(x[1] for x in last)
    bad = []
    if m["score"] <= s - SCORE_DROP:
        bad.append(f"{page}: performance {m['score']} is {s - m['score']:.0f} under the median {s:.0f} of the last three runs")
    if m["lcp"] >= l * LCP_FACTOR and m["lcp"] - l >= LCP_MIN_MS:
        bad.append(f"{page}: LCP {m['lcp'] / 1000:.1f} s against a median of {l / 1000:.1f} s")
    return bad


def sitemap_launch(base):
    """the first launch page the live sitemap lists"""
    with urllib.request.urlopen(urllib.request.Request(base.rstrip("/") + "/sitemap.xml", headers={"User-Agent": "astro-radar-speed-check"}), timeout=30) as r:
        locs = re.findall(r"<loc>([^<]+)</loc>", r.read().decode("utf-8"))
    for u in locs:
        if re.search(r"/launch/[^/]+/$", u) and "/es/" not in u:
            return u
    raise ValueError("the sitemap lists no launch page")


def lighthouse(url, chrome):
    env = dict(os.environ)
    if chrome:
        env["CHROME_PATH"] = chrome
    cmd = ["npx", "--yes", LIGHTHOUSE, url, "--output=json", "--output-path=stdout", "--quiet", "--only-categories=performance",
           "--chrome-flags=--headless=new --no-sandbox"]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=300, shell=(os.name == "nt"))
    if r.returncode != 0 or not r.stdout.strip().startswith("{"):
        raise RuntimeError("Lighthouse failed: " + (r.stderr or r.stdout)[-300:])
    return json.loads(r.stdout)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://astroradar.io/")
    ap.add_argument("--chrome", default=os.environ.get("CHROME_PATH", ""))
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--note", default="")
    ap.add_argument("--file", action="append", default=[], help="page=saved Lighthouse JSON, instead of running it (page is main or launch)")
    ap.add_argument("--log", default=str(LOG))
    a = ap.parse_args(argv)
    runs = {}
    try:
        if a.file:
            for f in a.file:
                k, p = f.split("=", 1)
                runs[k] = extract(json.load(open(p, encoding="utf-8")))
        else:
            runs["main"] = extract(lighthouse(a.base, a.chrome))
            runs["launch"] = extract(lighthouse(sitemap_launch(a.base), a.chrome))
    except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as e:
        print("speed check could not run: " + str(e), file=sys.stderr)
        return 2
    log = Path(a.log)
    text = log.read_text(encoding="utf-8") if log.exists() else ""
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    problems, rows = [], []
    names = {"main": "Main page", "launch": "A launch page"}
    for k, m in runs.items():
        problems += verdict(names[k], m, history(text, names[k]))
        rows.append(row(date, names[k], m, a.note))
    print("\n".join(rows))
    for p in problems:
        print("FAIL " + p)
    if not a.no_log:
        if not text:
            text = "# Speed log\n\nLighthouse as a phone (simulated slow 4G, 4x slower CPU), run by `scripts/speed_check.py`, newest at the bottom. Compare month to month, not with a real phone.\n\n" + HEADER
        log.write_text(text.rstrip("\n") + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
