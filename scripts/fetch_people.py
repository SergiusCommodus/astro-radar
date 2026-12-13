#!/usr/bin/env python3
"""Who is in space (Phase 10 M3): the people in space now, from Launch Library 2's astronaut records (one request, `in_space=true`, detailed).

    python3 scripts/fetch_people.py [--out data/people.json] [--from-file tests/people/ll2_astronauts.json] [--no-links]

Kept for each person: name, agency, nationality, the flight they are on (the flight whose liftoff is the record's `last_flight`: its mission name),
that liftoff, the career time in space Launch Library keeps, and a link to an official biography only when the page answered 200 when this ran
(NASA's people pages and the Canadian Space Agency's astronaut pages are tried; no other agency's address is guessed). Non human travellers
(the Roadster's Starman, Laika) and anyone not Active are left out. The list is Launch Library's: a crew it has not updated is not here, and the page says so.
"""
import argparse
import json
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://ll.thespacedevs.com/2.2.0/astronaut/?in_space=true&limit=50&mode=detailed"
UA = "AstroRadar/1.0 (+https://astroradar.io/data/)"
AGENCY = {"National Aeronautics and Space Administration": "NASA", "Canadian Space Agency": "CSA", "China National Space Administration": "CNSA",
          "Russian Federal Space Agency (ROSCOSMOS)": "Roscosmos", "European Space Agency": "ESA", "Japan Aerospace Exploration Agency": "JAXA"}


def get(url, timeout=40):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as r:
        return r.read()


def duration_days(iso):
    """an ISO 8601 duration such as P242DT12H45M40S in whole days (None when it is not one)"""
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?)?", iso or "")
    if not m or not iso or iso == "P":
        return None
    d, h, mi, s = (float(x or 0) for x in m.groups())
    return int(d + (h * 3600 + mi * 60 + s) / 86400)


def slug(name):
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")


def bio_link(p, check=None):
    """an official biography page, only one that answered 200: NASA's and the CSA's, by the person's name"""
    cand = {"NASA": f"https://www.nasa.gov/people/{slug(p['name'])}/",
            "CSA": f"https://www.asc-csa.gc.ca/eng/astronauts/canadian/active/bio-{slug(p['name'])}.asp"}.get(p["agency"])
    if not cand or not check:
        return None
    return cand if check(cand) else None


def head_ok(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 AstroRadar/1.0"}, method="HEAD")
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except Exception:
        return False


def people_from(raw, check=None):
    out = []
    for x in raw.get("results", []):
        if (x.get("type") or {}).get("name") == "Non-Human" or (x.get("status") or {}).get("name") != "Active" or not x.get("in_space"):
            continue
        ag = (x.get("agency") or {}).get("name") or ""
        cur = [f for f in x.get("flights", []) if f.get("net") == x.get("last_flight")]
        fl = cur[0] if cur else {}
        p = {"name": x["name"], "agency": AGENCY.get(ag, ag), "nationality": x.get("nationality") or "", "since": x.get("last_flight"),
             "flight": ((fl.get("mission") or {}).get("name") or fl.get("name") or "").strip(), "total_days": duration_days(x.get("time_in_space"))}
        p["bio"] = bio_link(p, check)
        out.append(p)
    return sorted(out, key=lambda p: (p["flight"], p["name"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/people.json"))
    ap.add_argument("--from-file")
    ap.add_argument("--no-links", action="store_true")
    a = ap.parse_args()
    raw = json.loads(Path(a.from_file).read_text(encoding="utf-8") if a.from_file else get(API).decode("utf-8"))
    people = people_from(raw, None if a.no_links else head_ok)
    if not people:
        sys.exit("Launch Library lists nobody in space; keeping the last record")
    rec = {"fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "source": "Launch Library 2, https://thespacedevs.com/llapi", "people": people}
    Path(a.out).write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(people)} people to {a.out}")


if __name__ == "__main__":
    main()
