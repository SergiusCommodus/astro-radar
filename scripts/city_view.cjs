// The Look Up verdict of every launch from each city of data/cities.json, with the site's own model (src/model.js, ORB.lookUp), for the
// city pages and the What was that in the sky? pages (cities.py runs it at build time; node scripts/city_view.cjs < in.json > out.json).
// In: {"cities": [{"key", "lat", "lon"}], "launches": [feed launches]}. Out: {"<launch id>": {"<city key>": {level, limit, reason, dir,
// az, el, from, to, at, padKm}}}, times in seconds after liftoff. Clouds are not counted (a build cannot know the sky at launch time).
'use strict';
const ORB = require('../src/model.js');
let raw = '';
process.stdin.on('data', (d) => { raw += d; });
process.stdin.on('end', () => {
  const inp = JSON.parse(raw || '{}'), out = {};
  for (const f of inp.launches || []) {
    if (!f || !f.id || !f.pad || !isFinite(f.pad.lat) || !isFinite(f.pad.lon) || !ORB.PROF[f.v] || !isFinite(Date.parse(f.utc))) continue;
    const site = '_' + f.id;
    ORB.SITES[site] = { n: f.pad.n, full: f.pad.full, lat: f.pad.lat, lon: f.pad.lon, st: f.pad.st };
    const LL = { id: f.id, v: f.v, az: f.az, utc: f.utc, site, st: f.st === 'tbd' ? 'tbd' : 'go', mis: f.mis, veh: f.veh };
    let trk;
    try { trk = ORB.track(LL, 1); } catch (e) { continue; }
    const row = {};
    for (const c of inp.cities || []) {
      const v = ORB.visibility(LL, trk, c.lat, c.lon), padKm = ORB.dist(c.lat, c.lon, f.pad.lat, f.pad.lon), r = ORB.lookUp(v, null, padKm);
      row[c.key] = { level: r.level, limit: r.limit, reason: r.reason, dir: r.dir || null, az: isFinite(r.az) ? r.az : null, el: isFinite(r.el) ? r.el : null,
        from: v.first, to: v.last, at: isFinite(r.at) ? r.at : null, padKm: Math.round(padKm) };
    }
    out[f.id] = row;
  }
  process.stdout.write(JSON.stringify(out));
});
