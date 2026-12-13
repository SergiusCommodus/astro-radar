// What an alert says and when: the rules, with no storage or network, so the tests run them on a fake clock.
// Six kinds (docs/ALERTS-SETUP.md lists them for George). The defaults for a new subscription (Phase 6): an hour before, ten minutes before,
// and scrub or slip or hold; a day before, liftoff and Go outside are choices (DEFAULT_ON).
//   d1    a day before liftoff (sent between 24 and 23 hours before, never for a time still to be confirmed)
//   h1    an hour before (between 60 and 45 minutes before; not on hold or to be confirmed)
//   m10   ten minutes before (between 10 and 5 minutes before; a launch that is go)
//   move  a scrub, a slip later, a move earlier, or a hold (Launch Library has no scrub status: a scrub is a go or hold launch within a
//         day moving 15 minutes or more later, or back to a time to be confirmed; the page's diffEvents uses the same rule)
//   lift  liftoff (the status turns to in flight, or the launch leaves the list for the flown ones with a result)
//   go    Go outside: only for a saved ZIP where Look Up (ORB.lookUp, the site's own model) says Yes or Likely and the National Weather
//         Service forecasts under 50 percent sky cover at liftoff; sent 35 to 10 minutes before a launch that is go
// Scope (Phase 6): scope "sky" (the default) sends the reminders only for launches the saved ZIP rates Yes, Likely or Maybe (mayBeSeen: the site's own
// model, clouds not counted); "all" sends every launch; with no ZIP there is nothing to rate, so all. A scrub, slip or hold is told only for a
// launch within 24 hours of liftoff that this subscription was alerted about (or followed by itself): moveOk.
// A pre launch alert (d1, h1, m10, go) is never sent after liftoff: it carries exp, the liftoff time, and the sender drops it once that has
// passed or the launch is in flight (and the push TTL ends then too).
import ORB from '../../src/model.js';

export const KINDS = ['d1', 'h1', 'm10', 'move', 'lift', 'go'];
export const DEFAULT_ON = { d1: false, h1: true, m10: true, move: true, lift: false, go: false };
export const PRE = new Set(['d1', 'h1', 'm10', 'go']);
const MIN = 60000, HOUR = 3600000, DAY = 86400000;
export const CLOUD_MAX = 50;
export const GO_FROM = 35 * MIN, GO_TO = 10 * MIN;

// the small copy of each launch the alert object keeps between runs
export function snapshot(feed) {
  const s = { at: Date.parse(feed.generated) || null, l: {}, r: {} };
  for (const L of feed.launches || []) if (L && L.id) s.l[L.id] = { utc: L.utc, st: L.st || null, site: L.site || null, prov: L.prov || null, mis: L.mis || '' };
  for (const R of feed.recent || []) if (R && R.id) s.r[R.id] = { utc: R.utc, res: R.res || null };
  return s;
}

// does this subscription want alerts about this launch? A launch followed by itself always counts; a pad or provider follow skips
// Starlink when Starlink is muted
export function wants(sub, L) {
  const f = sub.follows || {};
  if ((f.l || []).includes(L.id)) return true;
  if (sub.mute && /starlink/i.test(L.mis || '')) return false;
  return (f.p || []).includes(L.site) || (L.prov && L.prov !== 'other' && (f.v || []).includes(L.prov));
}

// what changed between the last copy and this one: [{k, L, from, by}]. k is scrub, later, earlier, hold or lift.
export function changes(prev, feed, now) {
  const out = [];
  if (!prev) return out;
  const by = {}, rec = {};
  for (const L of feed.launches || []) by[L.id] = L;
  for (const R of feed.recent || []) rec[R.id] = R;
  for (const [id, o] of Object.entries(prev.l || {})) {
    const n = by[id], ot = Date.parse(o.utc);
    if (!n) {
      // left the list: liftoff if it is now among the flown ones, near its time
      const R = rec[id];
      if (R && o.st !== 'flight' && liftNow(R, now)) out.push({ k: 'lift', L: { ...R, site: o.site, prov: R.prov || o.prov }, res: R.res });
      continue;
    }
    const nt = Date.parse(n.utc);
    if (n.st === 'flight') { if (o.st !== 'flight' && liftNow(n, now)) out.push({ k: 'lift', L: n }); continue; }
    if (o.st === 'flight') continue;
    const soon = ot - now < DAY && ot - now > -30 * MIN;
    if ((o.st === 'go' || o.st === 'hold') && soon && (nt - ot >= 15 * MIN || (n.st === 'tbd' && o.st !== 'tbd'))) { out.push({ k: 'scrub', L: n, from: o.utc }); continue; }
    if (nt - ot >= 10 * MIN && ot > now && (soon || nt - ot >= DAY)) { out.push({ k: 'later', L: n, from: o.utc, by: nt - ot }); continue; }
    if (ot - nt >= 10 * MIN && nt > now && ot - now < 3 * DAY) { out.push({ k: 'earlier', L: n, from: o.utc, by: ot - nt }); continue; }
    if (n.st === 'hold' && o.st !== 'hold' && soon) out.push({ k: 'hold', L: n });
  }
  return out;
}
// a liftoff seen within 2 hours of the launch time; an older one is news nobody needs any more
function liftNow(L, now) { const t = Date.parse(L.utc); return now - t < 2 * HOUR && t - now < 30 * MIN; }

// the reminders due now for one launch, given what was sent before (sent[kind] = the launch time it was sent for)
export function due(L, sent, now) {
  const t = Date.parse(L.utc), left = t - now, out = [];
  if (!(left > 0) || L.st === 'flight') return out;
  const moved = (k, gap) => sent[k] == null || Math.abs(Date.parse(sent[k]) - t) >= gap;
  if (L.st !== 'tbd' && left <= DAY && left > 23 * HOUR && moved('d1', 6 * HOUR)) out.push('d1');
  if (L.st === 'go' && left <= HOUR && left > 45 * MIN && moved('h1', 30 * MIN)) out.push('h1');
  if (L.st === 'go' && left <= 10 * MIN && left > 5 * MIN && moved('m10', 5 * MIN)) out.push('m10');
  return out;
}

// the model's answer for a launch from a ZIP (clouds null when not counted)
function rate(L, zip, clouds) {
  const key = '_al_' + L.site;
  ORB.SITES[key] = { n: L.pad.n, full: L.pad.full, lat: L.pad.lat, lon: L.pad.lon, st: L.pad.st };
  const LL = { id: L.id, v: L.v || 'GEN', az: L.az, utc: L.utc, site: key };
  const v = ORB.visibility(LL, ORB.track(LL, 2), zip.lat, zip.lon);
  return ORB.lookUp(v, clouds, ORB.dist(zip.lat, zip.lon, L.pad.lat, L.pad.lon));
}
const hasPad = (L, zip) => !!zip && !!L.pad && typeof L.pad.lat === 'number';
// Go outside: the site's own model from this ZIP, with the forecast clouds. clouds null (no forecast) never passes.
export function goOutside(L, zip, clouds) {
  if (!hasPad(L, zip)) return { ok: false };
  const k = rate(L, zip, clouds);
  const clear = typeof clouds === 'number' && clouds < CLOUD_MAX;
  return { ok: (k.level === 'Yes' || k.level === 'Likely') && clear, k, clouds };
}
// the scope test for a reminder: true for every launch when the subscription asked for all, has no ZIP, or the pad is unknown; else
// whether the ZIP rates the launch Yes, Likely or Maybe (clouds not counted: the forecast does not reach a day out)
export function mayBeSeen(sub, L) {
  if (sub.scope === 'all' || !sub.zip || !hasPad(L, sub.zip)) return true;
  const lv = rate(L, sub.zip, null).level;
  return lv === 'Yes' || lv === 'Likely' || lv === 'Maybe';
}
// a scrub, slip or hold is told only within 24 hours of liftoff (the old or the new time), and only for a launch this subscription follows by
// itself or was already alerted about (alerted: the reminder that was sent for it)
export function moveOk(sub, L, from, alerted, now) {
  const t = Math.min(Date.parse(L.utc), from ? Date.parse(from) : Infinity);
  if (!(t - now < DAY)) return false;
  return ((sub.follows || {}).l || []).includes(L.id) || !!alerted;
}
export function goWindow(L, now) { const left = Date.parse(L.utc) - now; return L.st === 'go' && left <= GO_FROM && left > GO_TO; }

const DIRW = { N: 'north', NNE: 'north northeast', NE: 'northeast', ENE: 'east northeast', E: 'east', ESE: 'east southeast', SE: 'southeast',
  SSE: 'south southeast', S: 'south', SSW: 'south southwest', SW: 'southwest', WSW: 'west southwest', W: 'west', WNW: 'west northwest',
  NW: 'northwest', NNW: 'north northwest' };

export function when(utc, tz, withDay = true) {
  const o = { timeZone: tz || 'America/New_York', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' };
  if (withDay) Object.assign(o, { weekday: 'short', month: 'short', day: 'numeric' });
  try { return new Intl.DateTimeFormat('en-US', o).format(new Date(utc)); } catch { return new Date(utc).toISOString().slice(0, 16).replace('T', ' ') + ' UTC'; }
}
function dur(ms) { const m = Math.round(Math.abs(ms) / MIN), h = Math.floor(m / 60), r = m % 60; return h ? h + ' h' + (r ? ' ' + r + ' min' : '') : r + ' min'; }
const RES = { success: 'Liftoff, and the launch was a success.', failure: 'Liftoff, but the launch failed.', partial: 'Liftoff; the launch was a partial failure.' };

export function name(L) { return ORB.shortName(L.mis || '', L.veh || '') || L.veh || 'A launch'; }
export function link(L, base = 'https://astroradar.io/') { return base + 'launch/' + encodeURIComponent(L.id) + '/'; }

// The words of one alert, in the subscriber's zone (their browser's, sent with the subscription). k is a kind or a change.
export function message(k, L, sub, extra = {}) {
  const tz = sub.tz, nm = name(L), at = L.utc ? when(L.utc, tz) : '', pad = (L.pad && L.pad.n) || '';
  let title, body;
  switch (k) {
    case 'd1': title = nm + ' launches tomorrow'; body = 'Liftoff ' + at + (pad ? ' from ' + pad : '') + '. Times can move: we will tell you if it does.'; break;
    case 'm10': title = nm + ': liftoff in 10 minutes'; body = 'Liftoff ' + when(L.utc, tz, false) + '. Watch live from the launch page.'; break;
    case 'h1': title = nm + ': liftoff in 1 hour'; body = 'Liftoff ' + when(L.utc, tz, false) + '. Watch live from the launch page.'; break;
    case 'scrub': title = nm + ' scrubbed'; body = L.st === 'tbd' ? 'It stood down. The new time is to be confirmed.' : 'New target: ' + at + '.'; break;
    case 'later': title = nm + ' moved later'; body = 'Now ' + at + ', ' + dur(extra.by) + ' later.'; break;
    case 'earlier': title = nm + ' moved earlier'; body = 'Now ' + at + ', ' + dur(extra.by) + ' earlier.'; break;
    case 'hold': title = nm + ' is on hold'; body = 'The countdown is holding. We will tell you when it moves.'; break;
    case 'lift': title = nm + ' lifted off'; body = extra.res ? RES[extra.res] || 'Liftoff.' : 'Liftoff at ' + when(L.utc, tz, false) + '. Watch it live.'; break;
    case 'go': {
      const g = extra.k || {}, w = DIRW[g.dir] || 'the launch site', el = g.el != null ? ', about ' + g.el + ' degrees up' : '';
      const from = g.at != null ? ', from ' + when(new Date(Date.parse(L.utc) + g.at * 1000).toISOString(), tz, false) : '';
      title = 'Go outside: ' + nm;
      body = 'From ' + ((sub.zip && sub.zip.zip) || 'your ZIP') + ': look ' + w + el + from + '. Forecast ' + extra.clouds + '% cloud. A modeled estimate.';
      break;
    }
    default: title = nm; body = at;
  }
  return { title, body, url: link(L, extra.base) };
}

// the push message, in the Declarative Web Push format (Safari 18.4 shows it by itself; the service worker shows it elsewhere)
export function pushPayload(m, tag) {
  return { web_push: 8030, notification: { title: m.title, body: m.body, navigate: m.url, lang: 'en-US', dir: 'ltr', silent: false, tag } };
}
