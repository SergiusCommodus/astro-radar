#!/usr/bin/env python3
"""Rocket specs and flight counts from Launch Library 2's own record, for the rocket pages (/rocket/<slug>/, rocket_pages.py).

    python3 scripts/fetch_rockets.py [data/rockets.json] [--from-file raw.json] [--now ISO]

One request in detailed mode lists up to 100 active launcher configurations (/2.2.0/config/launcher/?active=true&ordering=-total_launch_count),
so the whole record is two requests (inside the free 15 an hour limit, with the feed's two and the history's eleven when they run in the same
hour: the deploy does not run this one, refresh it by hand now and then and commit it). Only what Launch Library says is kept: nothing is
estimated or added. A failed fetch exits with an error and leaves the last copy alone. Descriptions get the same cleanup as the feed's mission
descriptions (tags and runs of spaces removed, hyphens between letters and digits made spaces, placeholders left out, cut at a sentence or a
word), and only https links are kept.

--from-file reads a saved answer (one page, or a list of pages) in place of the network, for tests."""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://ll.thespacedevs.com/2.2.0/config/launcher/?mode=detailed&active=true&ordering=-total_launch_count&limit=100&format=json"
UA = "astro-radar-rockets (https://astroradar.io)"
DESC_MAX = 600
PAGES_MAX = 4


def clean(text, cap=DESC_MAX):
    if not isinstance(text, str):
        return None
    d = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", text)).strip()
    d = re.sub(r"(?<=[A-Za-z0-9])-(?=[A-Za-z0-9])", " ", d)
    d = re.sub(r"\s+[-–—]+\s+", ", ", d)  # a spaced dash, which the page's copy has none of
    d = re.sub(r"(?<=[A-Za-z])-(?= (?:or|and) )", "", d)  # "two- or three stage"
    if len(d) < 25:
        return None
    if len(d) > cap:
        cut = d[:cap]
        end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
        d = cut[:end + 1] if end >= 200 else cut[:cut.rfind(" ")].rstrip(",;: ") + "…"
    return d


def https(u):
    return u if isinstance(u, str) and re.fullmatch(r"https://[^\s\"'<>]+", u) else None


def num(v, lo=0, hi=1e9):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi else None


def rocket_of(c):
    """one launcher configuration as the small record the page needs, or None when it has no name"""
    if not isinstance(c, dict) or not isinstance(c.get("name"), str) or not c["name"].strip():
        return None
    m = c.get("manufacturer") if isinstance(c.get("manufacturer"), dict) else {}
    maiden = c.get("maiden_flight") if re.fullmatch(r"\d{4}-\d\d-\d\d", str(c.get("maiden_flight") or "")) else None
    r = {
        "id": c.get("id"), "name": c["name"].strip(), "full": (c.get("full_name") or "").strip() or None,
        "family": (c.get("family") or "").strip() or None, "variant": (c.get("variant") or "").strip() or None,
        "mf": (m.get("name") or "").strip() or None, "mfab": (m.get("abbrev") or "").strip() or None,
        "reusable": c.get("reusable") if isinstance(c.get("reusable"), bool) else None,
        "length": num(c.get("length"), 0, 200), "diameter": num(c.get("diameter"), 0, 30),
        "mass": num(c.get("launch_mass"), 0, 10000), "leo": num(c.get("leo_capacity"), 0, 300000), "gto": num(c.get("gto_capacity"), 0, 100000),
        "thrust": num(c.get("to_thrust"), 0, 100000), "stages": num(c.get("max_stage"), 0, 10),
        "maiden": maiden,
        "total": num(c.get("total_launch_count")), "ok": num(c.get("successful_launches")), "fail": num(c.get("failed_launches")),
        "pending": num(c.get("pending_launches")),
        "land_ok": num(c.get("successful_landings")), "land_try": num(c.get("attempted_landings")),
        "desc": clean(c.get("description")), "info": https(c.get("info_url")), "wiki": https(c.get("wiki_url")),
    }
    return {k: v for k, v in r.items() if v is not None}


def build(pages, now):
    seen, rockets = set(), []
    for pg in pages:
        for c in (pg.get("results") if isinstance(pg, dict) else None) or []:
            r = rocket_of(c)
            if r and r.get("id") not in seen:
                seen.add(r.get("id"))
                rockets.append(r)
    if not rockets:
        raise SystemExit("no launcher configurations in the answer: keeping the last copy")
    rockets.sort(key=lambda r: (-(r.get("total") or 0), r["name"]))
    return {"source": "Launch Library 2 (The Space Devs), /2.2.0/config/launcher/, active configurations", "fetched": now, "rockets": rockets}


def fetch():
    pages, url = [], URL
    for _ in range(PAGES_MAX):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        for attempt in range(2):  # a 429 names its wait: honor it once (up to two minutes), then give up and keep the last copy
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    d = json.loads(r.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as e:
                wait = int(e.headers.get("Retry-After") or 0) if e.code == 429 else 0
                if attempt or not 0 < wait <= 120:
                    raise
                time.sleep(wait + 1)
        pages.append(d)
        url = d.get("next")
        if not url:
            break
        time.sleep(1)
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=str(Path(__file__).resolve().parent.parent / "data/rockets.json"))
    ap.add_argument("--from-file")
    ap.add_argument("--now")
    a = ap.parse_args()
    now = a.now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if a.from_file:
        raw = json.loads(Path(a.from_file).read_text(encoding="utf-8"))
        pages = raw if isinstance(raw, list) else [raw]
    else:
        try:
            pages = fetch()
        except Exception as e:  # noqa: BLE001
            print(f"fetch failed: {e}; keeping the last copy", file=sys.stderr)
            return 1
    out = build(pages, now)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(out['rockets'])} rockets written to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
