"""Reference planet positions for tests/tonight.test.mjs, from Skyfield with the JPL DE421 ephemeris (apparent topocentric, no refraction).
Run again only to change the grid:  python3 tests/tonight/make_expected.py path/to/de421.bsp > tests/tonight/expected.json"""
import json, sys
from skyfield.api import Loader, wgs84
from skyfield.timelib import Time
ld = Loader(sys.argv[2] if len(sys.argv) > 2 else '.'); eph = ld(sys.argv[1] if len(sys.argv) > 1 else 'de421.bsp'); ts = ld.timescale()
places = {'Miami': (25.77, -80.19), 'New York': (40.71, -74.0), 'Los Angeles': (34.05, -118.24), 'Seattle': (47.6, -122.33)}
names = {'mercury': 'mercury barycenter', 'venus': 'venus barycenter', 'mars': 'mars barycenter', 'jupiter': 'jupiter barycenter', 'saturn': 'saturn barycenter'}
times = [(2026, 12, 12, 1, 0), (2026, 12, 12, 23, 30), (2027, 3, 20, 2, 0), (2027, 6, 21, 5, 0), (2027, 9, 22, 1, 30), (2025, 8, 15, 3, 0), (2024, 9, 8, 4, 0), (2023, 11, 3, 3, 0)]
out = []
for (y, mo, d, h, mi) in times:
    t = ts.utc(y, mo, d, h, mi)
    for pn, (lat, lon) in places.items():
        obs = eph['earth'] + wgs84.latlon(lat, lon)
        for k, v in names.items():
            alt, az, _ = obs.at(t).observe(eph[v]).apparent().altaz()
            out.append({'t': f'{y:04d}-{mo:02d}-{d:02d}T{h:02d}:{mi:02d}:00Z', 'place': pn, 'lat': lat, 'lon': lon, 'planet': k, 'el': round(alt.degrees, 3), 'az': round(az.degrees, 3)})
print(json.dumps({'source': 'Skyfield with JPL DE421, apparent altitude and azimuth, no refraction', 'rows': out}, indent=0))
