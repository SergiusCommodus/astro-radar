"""The known passes for tests/sats.test.mjs, computed with Skyfield (its own SGP4 and the JPL ephemeris) from the saved CelesTrak stations group in
tests/sats/stations.txt, for the two stations Astro Radar lists (the ISS, 25544, and Tiangong's core module, 48274), over Miami (33130) and New York (10001)
for 72 hours. Run it again only when stations.txt is replaced:
    pip install skyfield && python3 tests/sats/make_expected.py > tests/sats/expected.json
Visible means the object is sunlit while the sun is 6 degrees or more below the observer's horizon for at least a minute (six 10 s samples), as ORB.issPasses counts it."""
import json
import pathlib

from skyfield.api import EarthSatellite, load, wgs84

HERE = pathlib.Path(__file__).resolve().parent
raw = [l.rstrip() for l in (HERE / "stations.txt").read_text().splitlines() if l.strip()]
sets = {}
for i in range(0, len(raw) - 2, 3):
    sets[int(raw[i + 1][2:7])] = (raw[i].strip(), raw[i + 1], raw[i + 2])
ts = load.timescale()
eph = load("de421.bsp")
PLACES = {"33130": (25.7743, -80.1937), "10001": (40.7506, -73.9972)}
t0, t1 = ts.utc(2026, 12, 14, 12), ts.utc(2026, 12, 17, 12)
out = {"from": "2026-12-14T12:00:00Z", "hours": 72, "sats": {}}
for nid in (25544, 48274):
    name, l1, l2 = sets[nid]
    sat = EarthSatellite(l1, l2, name, ts)
    res = {}
    for zip_code, (lat, lon) in PLACES.items():
        obs = wgs84.latlon(lat, lon)
        t, ev = sat.find_events(obs, t0, t1, altitude_degrees=10.0)
        passes, cur = [], None
        for ti, e in zip(t, ev):
            if e == 0:
                cur = {"rise": ti}
            elif e == 1 and cur is not None:
                cur["max_t"] = ti
                cur["max"] = (sat - obs).at(ti).altaz()[0].degrees
            elif e == 2 and cur is not None:
                cur["set"] = ti
                n = max(2, int(round((cur["set"] - cur["rise"]) * 86400 / 10)) + 1)
                samples = ts.linspace(cur["rise"], cur["set"], n)
                sunlit = sat.at(samples).is_sunlit(eph)
                sun_alt = (eph["earth"] + obs).at(samples).observe(eph["sun"]).apparent().altaz()[0].degrees
                vis = sum(1 for s, a in zip(sunlit, sun_alt) if s and a <= -6) >= 6
                if "max_t" in cur:
                    passes.append({"rise": cur["rise"].utc_strftime("%Y-%m-%dT%H:%M:%SZ"), "max_t": cur["max_t"].utc_strftime("%Y-%m-%dT%H:%M:%SZ"),
                                   "set": cur["set"].utc_strftime("%Y-%m-%dT%H:%M:%SZ"), "max": round(cur["max"], 1), "vis": vis})
                cur = None
        res[zip_code] = {"lat": lat, "lon": lon, "passes": passes}
    out["sats"][str(nid)] = {"name": name, "tle": [l1, l2], "places": res}
print(json.dumps(out, indent=1))
