// Review opt in sightings against Look Up (docs/SIGHTINGS-SETUP.md): node scripts/sightings_review.mjs sightings.json launches.json [zipdata.json]
// sightings.json is the rows of the D1 table as JSON ({launch, zip, seen, day}), or wrangler's own `d1 execute --json` output. For each sighting it runs
// the site's own model (ORB.lookUp, no clouds) for that launch from that ZIP and prints the two side by side; a person who SAW it where the model says
// Unlikely or Below horizon is the interesting line. A sighting is one person's report, not a measurement. Prints a markdown table and counts.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const ORB = createRequire(import.meta.url)('../src/model.js');

const ZIPS = (p) => { const d = JSON.parse(fs.readFileSync(p, 'utf8')), m = new Map(); for (let i = 0; i < d.a.length; i++) m.set(d.z.substr(i * 5, 5), { lat: d.a[i] / 100, lon: d.o[i] / 100, city: d.n[d.c[i]] }); return m; };
export function rowsOf(json) {
  const a = Array.isArray(json) ? json : [];
  const rows = a.length && a[0] && Array.isArray(a[0].results) ? a.flatMap((x) => x.results) : a;
  return rows.filter((r) => r && typeof r.launch === 'string' && /^\d{5}$/.test(r.zip || '') && typeof r.seen === 'string');
}
export function review(rows, feed, zips) {
  const byId = new Map([...(feed.launches || []), ...(feed.recent || [])].map((l) => [l.id, l]));
  const out = [];
  for (const r of rows) {
    const L = byId.get(r.launch), z = zips.get(r.zip);
    if (!L || !z || !L.v || typeof L.az !== 'number' || !L.pad || typeof L.pad.lat !== 'number' || !L.utc) { out.push({ ...r, level: null, why: !L ? 'launch not in the feed' : !z ? 'ZIP not in the table' : 'the model has no inputs for this launch' }); continue; }
    ORB.SITES.rv = { lat: L.pad.lat, lon: L.pad.lon };
    const LL = { id: L.id, v: L.v, az: L.az, utc: L.utc, st: L.st, site: 'rv' };
    const v = ORB.visibility(LL, ORB.track(LL, 2), z.lat, z.lon), k = ORB.lookUp(v, null, ORB.dist(z.lat, z.lon, L.pad.lat, L.pad.lon));
    out.push({ ...r, city: z.city, mis: L.mis, level: k.level, limit: k.limit, el: k.el, dir: k.dir });
  }
  return out;
}
const NO = new Set(['Unlikely', 'Below horizon']);
export function table(res) {
  const L = ['| Launch | From | Saw | Look Up said | Limit |', '|---|---|---|---|---|'];
  for (const r of res) L.push(`| ${r.mis || r.launch} (${r.day || ''}) | ${r.zip}${r.city ? ' ' + r.city : ''} | ${r.seen} | ${r.level || 'n/a: ' + r.why} | ${r.limit || ''} |`);
  const had = res.filter((r) => r.level), no = had.filter((r) => NO.has(r.level));
  L.push('', `${res.length} sightings, ${had.length} checked against the model, ${no.length} where the person saw it and Look Up said Unlikely or Below horizon.`);
  return L.join('\n');
}
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'))) {
  const [s, f, z] = process.argv.slice(2);
  if (!s || !f) { console.error('usage: node scripts/sightings_review.mjs sightings.json launches.json [zipdata.json]'); process.exit(2); }
  const zp = z || path.join(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '..', 'data', 'zipdata.json');
  console.log(table(review(rowsOf(JSON.parse(fs.readFileSync(s, 'utf8'))), JSON.parse(fs.readFileSync(f, 'utf8')), ZIPS(zp))));
}
