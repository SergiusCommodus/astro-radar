#!/usr/bin/env python3
"""Missions now (Phase 10 M2): where each active mission is, from NASA JPL's Horizons system (https://ssd.jpl.nasa.gov/api/horizons.api, no key).

    python3 scripts/fetch_missions.py [--out data/missions.json] [--from-file tests/missions/horizons_-31.json] [--photos]

Distances: one request per mission for the geocentric vectors (range in km, range rate in km/s, one way light time), as of the minute asked. The page
shows them with the time and moves them on from the range rate in the visitor's browser, so the number keeps up between builds. A mission that fails
keeps its last good entry marked stale. `--photos` (run by hand, the result is committed) saves one NASA picture per mission from the NASA Image and
Video Library, the ones pinned in PHOTOS below, each checked by hand to show or name the mission; the picture's own title, date and credit are kept.
Mars has no rover target in Horizons, so its entry is the planet Mars (499), where Curiosity and Perseverance work.
"""
import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
UA = "AstroRadar/1.0 (+https://astroradar.io/data/)"

# key, name, Horizons target, one plain line (well documented facts only), NASA's page for it, a photo pin (NASA Image Library id) or None
MISSIONS = [
    ("webb", "James Webb Space Telescope", "-170", "NASA's infrared space telescope, working about 1.5 million km from Earth on the side away from the Sun.",
     "https://science.nasa.gov/mission/webb/", "PIA26702"),
    ("voyager1", "Voyager 1", "-31", "Launched in 1977 and now in interstellar space, the farthest spacecraft from Earth.",
     "https://science.nasa.gov/mission/voyager/", "PIA17464"),
    ("voyager2", "Voyager 2", "-32", "Launched in 1977, it passed Jupiter, Saturn, Uranus and Neptune and is now in interstellar space.",
     "https://science.nasa.gov/mission/voyager/", "PIA22921"),
    ("newhorizons", "New Horizons", "-98", "Flew past Pluto in 2015 and a small icy body, Arrokoth, in 2019, and is still sending data from the Kuiper Belt.",
     "https://science.nasa.gov/mission/new-horizons/", None),
    ("parker", "Parker Solar Probe", "-96", "Flies through the Sun's outer atmosphere, closer to the Sun than any other spacecraft.",
     "https://science.nasa.gov/mission/parker-solar-probe/", None),
    ("clipper", "Europa Clipper", "-159", "On its way to Jupiter to study the moon Europa, with arrival planned for 2030.",
     "https://science.nasa.gov/mission/europa-clipper/", "PIA26567"),
    ("lucy", "Lucy", "-49", "Visiting asteroids that share Jupiter's orbit, the first mission to go to the Trojan asteroids.",
     "https://science.nasa.gov/mission/lucy/", None),
    ("mars", "Mars rovers", "499", "Curiosity and Perseverance work on Mars; this is the distance to Mars itself.",
     "https://science.nasa.gov/mission/mars-2020-perseverance/", "PIA26632"),
]


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def parse_vectors(text):
    """the first row of a Horizons VECTORS table (output format 3, CSV) as {km, rr, lt}: range from Earth's centre (km), range rate (km/s), one way light time (s)"""
    m = re.search(r"\$\$SOE\s*\n(.*?)\n", text)
    if not m:
        raise ValueError("no ephemeris rows" + (": " + re.sub(r"\s+", " ", text)[:160] if text else ""))
    f = [x.strip() for x in m.group(1).split(",")]
    # JDTDB, Calendar Date, X, Y, Z, VX, VY, VZ, LT, RG, RR
    lt, rg, rr = float(f[8]), float(f[9]), float(f[10])
    if not (rg > 0 and lt > 0):
        raise ValueError("bad range in " + m.group(1)[:80])
    return {"km": rg, "rr": rr, "lt": lt}


def query(target, when):
    p = {"format": "json", "COMMAND": f"'{target}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'VECTORS'", "CENTER": "'500@399'",
         "START_TIME": f"'{when:%Y-%m-%d %H:%M}'", "STOP_TIME": f"'{when + timedelta(days=1):%Y-%m-%d %H:%M}'", "STEP_SIZE": "'1d'", "VEC_TABLE": "'3'",
         "CSV_FORMAT": "'YES'"}
    return json.loads(get(HORIZONS + "?" + urllib.parse.urlencode(p)).decode("utf-8"))["result"]


def build(now, old=None, text_for=None):
    """the record: every mission's range as of `now` (UTC, to the minute); a mission that fails keeps its entry from `old` marked stale"""
    now = now.replace(second=0, microsecond=0)
    old = {m["key"]: m for m in (old or {}).get("missions", [])}
    out = []
    for key, name, target, line, page, photo in MISSIONS:
        prev = old.get(key, {})
        e = {"key": key, "name": name, "target": target, "line": line, "page": page, "photo": prev.get("photo")}
        try:
            v = parse_vectors(text_for(target) if text_for else query(target, now))
            e.update(v, asof=now.strftime("%Y-%m-%dT%H:%MZ"), stale=False)
        except Exception as ex:
            print(f"::warning title=Missions::{name}: {str(ex)[:200]}", file=sys.stderr)
            if "km" not in prev:
                continue
            e.update({k: prev[k] for k in ("km", "rr", "lt", "asof")}, stale=True)
        out.append(e)
        if not text_for:
            time.sleep(0.3)
    return {"fetched": now.strftime("%Y-%m-%dT%H:%MZ"), "source": "NASA JPL Horizons System, https://ssd.jpl.nasa.gov/horizons/", "missions": out}


def photos(rec):
    """save each pinned NASA picture (640 px wide JPEG) to data/missions/ and record its title, date and credit"""
    from PIL import Image
    import io
    (ROOT / "data/missions").mkdir(parents=True, exist_ok=True)
    pins = {m[0]: m[5] for m in MISSIONS}
    for e in rec["missions"]:
        nid = pins.get(e["key"])
        if not nid:
            e["photo"] = None
            continue
        meta = json.loads(get("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"nasa_id": nid})))["collection"]["items"][0]["data"][0]
        assets = [i["href"] for i in json.loads(get(f"https://images-api.nasa.gov/asset/{nid}"))["collection"]["items"]]
        url = next((u for t in ("~medium", "~large", "~small", ".jpg") for u in assets if t in u and u.lower().endswith((".jpg", ".jpeg"))), None)
        if not url:
            raise SystemExit(f"{nid}: no JPEG in {assets}")
        img = Image.open(io.BytesIO(get(url.replace("http://", "https://")))).convert("RGB")
        img.thumbnail((640, 640))
        img.save(ROOT / f"data/missions/{e['key']}.jpg", "JPEG", quality=80, optimize=True)
        e["photo"] = {"file": f"{e['key']}.jpg", "id": nid, "title": meta["title"], "date": meta["date_created"][:10],
                      "credit": meta.get("secondary_creator") or meta.get("photographer") or "NASA", "w": img.width, "h": img.height,
                      "url": f"https://images.nasa.gov/details/{nid}"}
        time.sleep(0.3)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/missions.json"))
    ap.add_argument("--from-file", help="a saved Horizons answer (the result text) used for every mission, for tests")
    ap.add_argument("--now")
    ap.add_argument("--photos", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
    now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    text_for = (lambda t, p=a.from_file: json.loads(Path(p).read_text(encoding="utf-8"))["result"]) if a.from_file else None
    rec = build(now, old, text_for)
    if a.photos:
        rec = photos(rec)
    out.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(rec['missions'])} missions to {out}")


if __name__ == "__main__":
    main()
