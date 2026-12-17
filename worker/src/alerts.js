// What an alert says and when: the rules, with no storage or network, so the tests run them on a fake clock.
// Nine kinds (docs/ALERTS-SETUP.md lists them for George). The defaults for a new subscription (Phase 6): an hour before, ten minutes before,
// and scrub or slip or hold; the rest are choices (DEFAULT_ON). Phase 16 A3 added m30, m5 and res.
//   d1    a day before liftoff (sent between 24 and 23 hours before, never for a time still to be confirmed)
//   h1    an hour before (between 60 and 45 minutes before; not on hold or to be confirmed)
//   m30   thirty minutes before (between 30 and 25 minutes before; a launch that is go)
//   m10   ten minutes before (between 10 and 5 minutes before; a launch that is go)
//   m5    five minutes before (between 5 and 2 minutes before; a launch that is go)
//   move  a scrub, a slip later, a move earlier, or a hold (Launch Library has no scrub status: a scrub is a go or hold launch within a
//         day moving 15 minutes or more later, or back to a time to be confirmed; the page's diffEvents uses the same rule)
//   lift  liftoff (the status turns to in flight, or the launch leaves the list for the flown ones)
//   res   the result (success, failure or partial failure), when Launch Library has it: its own message, never part of the liftoff one
//   go    Go outside: only for a saved ZIP where Look Up (ORB.lookUp, the site's own model) says Yes or Likely and the National Weather
//         Service forecasts under 50 percent sky cover at liftoff; sent 35 to 10 minutes before a launch that is go
// Scope (Phase 6): scope "sky" (the default) sends the reminders only for launches the saved ZIP rates Yes, Likely or Maybe (mayBeSeen: the site's own
// model, clouds not counted); "all" sends every launch; with no ZIP there is nothing to rate, so all. A scrub, slip or hold is told only for a
// launch within 24 hours of liftoff that this subscription was alerted about (or followed by itself): moveOk.
// Which launches (Phase 16 A3): a subscription follows a launch, a pad, a provider or a region (fl, ca, tx, rest: by the pad's state), and may be held to
// crewed launches (crew). Quiet hours (qh: {from, to}, hours 0 to 23 in the subscriber's own zone): nothing before liftoff is sent inside them (it would be
// late when they end), liftoff is skipped, and a scrub, a move or a result is sent without a sound.
// A pre launch alert (d1, h1, m30, m10, m5, go) is never sent after liftoff: it carries exp, the liftoff time, and the sender drops it once that has
// passed or the launch is in flight (and the push TTL ends then too).
import ORB from '../../src/model.js';

export const KINDS = ['d1', 'h1', 'm30', 'm10', 'm5', 'move', 'lift', 'res', 'go'];
export const DEFAULT_ON = { d1: false, h1: true, m30: false, m10: true, m5: false, move: true, lift: false, res: false, go: false };
export const PRE = new Set(['d1', 'h1', 'm30', 'm10', 'm5', 'go']);
export const REGIONS = ['fl', 'ca', 'tx', 'rest'];
export const MOVE_HOLD_MS = 120000; // a scrub or move waits this long, so a second change in the window replaces it: one message with the new time
export const MOVES_MAX = 4; // at most this many scrub, slip or hold messages per subscription per launch
const MIN = 60000, HOUR = 3600000, DAY = 86400000;
export const CLOUD_MAX = 50;
export const GO_FROM = 35 * MIN, GO_TO = 10 * MIN;

// the small copy of each launch the alert object keeps between runs
export function snapshot(feed) {
  const s = { at: Date.parse(feed.generated) || null, l: {}, r: {} };
  for (const L of feed.launches || []) if (L && L.id) s.l[L.id] = { utc: L.utc, st: L.st || null, site: L.site || null, prov: L.prov || null, mis: L.mis || '', pst: (L.pad && L.pad.st) || null, crew: crewed(L.mt, L.mis) };
  for (const R of feed.recent || []) if (R && R.id) s.r[R.id] = { utc: R.utc, res: R.res || null, pst: (R.pad && R.pad.st) || null };
  return s;
}

// a crewed launch: the same rule as LOG.crewed in src/logcore.js and crewed in logbook_pages.py (change the three together)
export function crewed(mt, mis) {
  return /Human Exploration|Tourism/i.test(String(mt || '')) || /\b(Crew[ -]?\d+|Axiom|Ax ?\d+|Shenzhou ?\d+|Soyuz MS|Artemis II\b|Polaris|Fram2|Inspiration4)\b/i.test(String(mis || ''));
}
// the region a launch is in, by its pad's state: Florida, California, Texas, or the rest of the world
export function regionOf(L) {
  const st = L.pst || (L.pad && L.pad.st) || '';
  return st === 'FL' ? 'fl' : st === 'CA' ? 'ca' : st === 'TX' ? 'tx' : 'rest';
}
const isCrew = (L) => (typeof L.crew === 'boolean' ? L.crew : crewed(L.mt, L.mis));

// does this subscription want alerts about this launch? A launch followed by itself always counts, even with crewed only on (it is the person's
// own choice); a pad, provider or region follow skips Starlink when Starlink is muted, and is held to crewed launches when crew is on
export function wants(sub, L) {
  const f = sub.follows || {};
  if ((f.l || []).includes(L.id)) return true;
  if (sub.mute && /starlink/i.test(L.mis || '')) return false;
  if (sub.crew && !isCrew(L)) return false;
  return (f.p || []).includes(L.site) || (L.prov && L.prov !== 'other' && (f.v || []).includes(L.prov)) || (f.r || []).includes(regionOf(L));
}

// quiet hours: is it inside the subscriber's own quiet hours now? qh is {from, to}, hours 0 to 23 in their zone; from > to wraps midnight
export function inQuiet(sub, now) {
  const q = sub.qh;
  if (!q || q.from === q.to) return false;
  let h;
  try { h = Number(fmt(sub.tz, 'h').format(new Date(now))); } catch { return false; }
  return q.from < q.to ? h >= q.from && h < q.to : h >= q.from || h < q.to;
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
      if (R) {
        const L2 = { ...R, site: o.site, prov: R.prov || o.prov, pst: o.pst, crew: o.crew };
        if (o.st !== 'flight' && liftNow(R, now)) out.push({ k: 'lift', L: L2 });
        if (R.res && resNow(R, now)) out.push({ k: 'res', L: L2, res: R.res });
      }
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
  // a launch already among the flown ones whose result has just arrived
  for (const [id, R] of Object.entries(rec)) {
    const o = (prev.r || {})[id], was = (prev.l || {})[id];
    if (R.res && o && !o.res && resNow(R, now)) out.push({ k: 'res', L: { ...R, site: (was && was.site) || R.site, prov: R.prov || (was && was.prov), pst: R.pst || (was && was.pst), crew: was ? was.crew : undefined }, res: R.res });
  }
  return out;
}
function resNow(L, now) { const t = Date.parse(L.utc); return now - t < 2 * HOUR && t - now < 30 * MIN; } // a result first seen hours later is old news
// a liftoff seen within 2 hours of the launch time; an older one is news nobody needs any more
function liftNow(L, now) { const t = Date.parse(L.utc); return now - t < 2 * HOUR && t - now < 30 * MIN; }

// the reminders due now for one launch, given what was sent before (sent[kind] = the launch time it was sent for)
export function due(L, sent, now) {
  const t = Date.parse(L.utc), left = t - now, out = [];
  if (!(left > 0) || L.st === 'flight') return out;
  const moved = (k, gap) => sent[k] == null || Math.abs(Date.parse(sent[k]) - t) >= gap;
  if (L.st !== 'tbd' && left <= DAY && left > 23 * HOUR && moved('d1', 6 * HOUR)) out.push('d1');
  if (L.st === 'go' && left <= HOUR && left > 45 * MIN && moved('h1', 30 * MIN)) out.push('h1');
  if (L.st === 'go' && left <= 30 * MIN && left > 25 * MIN && moved('m30', 10 * MIN)) out.push('m30');
  if (L.st === 'go' && left <= 10 * MIN && left > 5 * MIN && moved('m10', 5 * MIN)) out.push('m10');
  if (L.st === 'go' && left <= 5 * MIN && left > 2 * MIN && moved('m5', 3 * MIN)) out.push('m5');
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
// The answer depends only on the launch and the ZIP, so it is worked out once per launch, time and ZIP and kept (F2: with thousands of
// subscribers the model ran once per subscriber and reminder, seconds of CPU in one minute's run)
const SEEN = new Map();
export function mayBeSeen(sub, L) {
  if (sub.scope === 'all' || !sub.zip || !hasPad(L, sub.zip)) return true;
  const k = [L.id, L.utc, L.v, L.az, L.pad.lat, L.pad.lon, sub.zip.lat, sub.zip.lon].join('|');
  let lv = SEEN.get(k);
  if (lv === undefined) { if (SEEN.size >= 5000) SEEN.clear(); lv = rate(L, sub.zip, null).level; SEEN.set(k, lv); }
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

// one formatter per zone and form, kept (F2: making one for every message of a fan out was most of a minute's CPU with 10,000 subscribers)
const FMT = new Map();
function fmt(tz, form, loc = 'en-US') {
  const k = (tz || 'America/New_York') + '|' + form + '|' + loc;
  let f = FMT.get(k);
  if (!f) {
    const o = form === 'h' ? { timeZone: tz || 'America/New_York', hour: 'numeric', hourCycle: 'h23' } : { timeZone: tz || 'America/New_York', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' };
    if (form === 'day') Object.assign(o, { weekday: 'short', month: 'short', day: 'numeric' });
    f = new Intl.DateTimeFormat(loc, o); // throws for an unknown zone, before anything is kept
    if (FMT.size >= 500) FMT.clear();
    FMT.set(k, f);
  }
  return f;
}
// a zone with no short name is written as an offset (GMT-3): its minus is the minus sign, not a hyphen (F3); an unknown zone falls back to UTC
// loc es-US for a Spanish subscription (vie, 4 de dic, 6:04 p.m. EST)
export function when(utc, tz, withDay = true, loc = 'en-US') {
  const form = withDay ? 'day' : 'time';
  let s;
  try { s = fmt(tz, form, loc).format(new Date(utc)); } catch { s = fmt('UTC', form, loc).format(new Date(utc)); }
  return s.replace(/GMT-(?=\d)/, 'GMT\u2212');
}
function dur(ms) { const m = Math.round(Math.abs(ms) / MIN), h = Math.floor(m / 60), r = m % 60; return h ? h + ' h' + (r ? ' ' + r + ' min' : '') : r + ' min'; }
const RES = { success: 'Liftoff, and the launch was a success.', failure: 'Liftoff, but the launch failed.', partial: 'Liftoff; the launch was a partial failure.' };

export function name(L) { return ORB.shortName(L.mis || '', L.veh || '') || L.veh || 'A launch'; }
export function link(L, base = 'https://astroradar.io/') { return base + 'launch/' + encodeURIComponent(L.id) + '/'; }
// the language a subscription signed up in: Spanish only for 'es' (the page on /es/), else English
export const langOf = (sub) => (sub && sub.lang === 'es' ? 'es' : 'en');

// Spanish (Latin American, tú), for a subscription made on the Spanish pages: the same kinds, facts and limits as the English below.
// The page's sheet shows the same words as its example (src/alerts.js paint, the M table): change the two together.
const DIRW_ES = { N: 'el norte', NNE: 'el nornoreste', NE: 'el noreste', ENE: 'el estenoreste', E: 'el este', ESE: 'el estesureste', SE: 'el sureste',
  SSE: 'el sursureste', S: 'el sur', SSW: 'el sursuroeste', SW: 'el suroeste', WSW: 'el oestesuroeste', W: 'el oeste', WNW: 'el oestenoroeste',
  NW: 'el noroeste', NNW: 'el nornoroeste' };
const RES_ES = { success: 'Despegó, y el lanzamiento fue un éxito.', failure: 'Despegó, pero el lanzamiento falló.', partial: 'Despegó; el lanzamiento fue una falla parcial.' };
function messageEs(k, L, sub, extra) {
  const tz = sub.tz, nm = name(L), w = (u, d = true) => when(u, tz, d, 'es-US'), at = L.utc ? w(L.utc) : '', pad = (L.pad && L.pad.n) || '';
  const soon = (n) => [nm + ': despega en ' + n, 'Despegue: ' + w(L.utc, false) + '. Míralo en vivo desde la página del lanzamiento.'];
  let t;
  switch (k) {
    case 'd1': t = [nm + ': despega mañana', 'Despegue: ' + at + (pad ? ', desde ' + pad : '') + '. Los horarios pueden cambiar: te avisaremos si pasa.']; break;
    case 'h1': t = soon('1 hora'); break;
    case 'm30': t = soon('30 minutos'); break;
    case 'm10': t = soon('10 minutos'); break;
    case 'm5': t = soon('5 minutos'); break;
    case 'scrub': t = [nm + ' se suspendió', L.st === 'tbd' ? 'Se detuvo la cuenta regresiva. La nueva hora está por confirmarse.' : 'Nueva hora: ' + at + '.']; break;
    case 'later': t = [nm + ' se retrasó', L.st === 'tbd' ? 'Ahora no antes de ' + at + ', ' + dur(extra.by) + ' más tarde. La hora está por confirmarse.' : 'Ahora ' + at + ', ' + dur(extra.by) + ' más tarde.']; break;
    case 'earlier': t = [nm + ' se adelantó', L.st === 'tbd' ? 'Ahora no antes de ' + at + ', ' + dur(extra.by) + ' antes. La hora está por confirmarse.' : 'Ahora ' + at + ', ' + dur(extra.by) + ' antes.']; break;
    case 'hold': t = [nm + ' está en pausa', 'La cuenta regresiva está en pausa. Te avisaremos cuando cambie.']; break;
    case 'lift': t = [nm + ' despegó', 'Despegue: ' + w(L.utc, false) + '. Míralo en vivo.']; break;
    case 'res': t = [nm + (extra.res === 'success' ? ': un éxito' : extra.res === 'failure' ? ': el lanzamiento falló' : ': una falla parcial'), RES_ES[extra.res] || 'Ya está el resultado.']; break;
    case 'test': t = ['Prueba de Astro Radar', 'Las alertas funcionan en este dispositivo. Es el único mensaje: no se envió nada más.']; break;
    case 'go': {
      const g = extra.k || {}, d = DIRW_ES[g.dir] || 'el sitio de lanzamiento', el = g.el != null ? ', a unos ' + g.el + ' grados de altura' : '';
      const from = g.at != null ? ', a partir de ' + w(new Date(Date.parse(L.utc) + g.at * 1000).toISOString(), false) : '';
      t = ['Sal a verlo: ' + nm, 'Desde ' + ((sub.zip && sub.zip.zip) || 'tu código postal') + ': mira hacia ' + d + el + from + '. Pronóstico: ' + extra.clouds + '% de nubes. Es una estimación del modelo.'];
      break;
    }
    default: t = [nm, at];
  }
  const base = (extra.base || 'https://astroradar.io/') + 'es/';
  return { title: t[0], body: t[1], url: k === 'test' ? base : link(L, base), lang: 'es' };
}

// The words of one alert, in the subscriber's zone (their browser's, sent with the subscription). k is a kind or a change.
export function message(k, L, sub, extra = {}) {
  if (langOf(sub) === 'es') return messageEs(k, L, sub, extra);
  const tz = sub.tz, nm = name(L), at = L.utc ? when(L.utc, tz) : '', pad = (L.pad && L.pad.n) || '';
  let title, body;
  switch (k) {
    case 'd1': title = nm + ': liftoff tomorrow'; body = 'Liftoff ' + at + (pad ? ' from ' + pad : '') + '. Times can move: we will tell you if it does.'; break;
    case 'm30': title = nm + ': liftoff in 30 minutes'; body = 'Liftoff ' + when(L.utc, tz, false) + '. Watch live from the launch page.'; break;
    case 'm5': title = nm + ': liftoff in 5 minutes'; body = 'Liftoff ' + when(L.utc, tz, false) + '. Watch live from the launch page.'; break;
    case 'm10': title = nm + ': liftoff in 10 minutes'; body = 'Liftoff ' + when(L.utc, tz, false) + '. Watch live from the launch page.'; break;
    case 'h1': title = nm + ': liftoff in 1 hour'; body = 'Liftoff ' + when(L.utc, tz, false) + '. Watch live from the launch page.'; break;
    case 'scrub': title = nm + ' scrubbed'; body = L.st === 'tbd' ? 'It stood down. The new time is to be confirmed.' : 'New target: ' + at + '.'; break;
    // a time still to be confirmed is said to be one (F3: a launch days out that moved and went back to to be confirmed was given a firm time)
    case 'later': title = nm + ' moved later'; body = L.st === 'tbd' ? 'Now no earlier than ' + at + ', ' + dur(extra.by) + ' later. The time is to be confirmed.' : 'Now ' + at + ', ' + dur(extra.by) + ' later.'; break;
    case 'earlier': title = nm + ' moved earlier'; body = L.st === 'tbd' ? 'Now no earlier than ' + at + ', ' + dur(extra.by) + ' earlier. The time is to be confirmed.' : 'Now ' + at + ', ' + dur(extra.by) + ' earlier.'; break;
    case 'hold': title = nm + ' is on hold'; body = 'The countdown is holding. We will tell you when it moves.'; break;
    case 'lift': title = nm + ' lifted off'; body = 'Liftoff at ' + when(L.utc, tz, false) + '. Watch it live.'; break;
    case 'res': title = nm + (extra.res === 'success' ? ': a success' : extra.res === 'failure' ? ': the launch failed' : ': a partial failure'); body = RES[extra.res] || 'The result is in.'; break;
    case 'test': title = 'Astro Radar test'; body = 'Alerts work on this device. This is the only message: nothing else was sent.'; break;
    case 'go': {
      const g = extra.k || {}, w = DIRW[g.dir] || 'the launch site', el = g.el != null ? ', about ' + g.el + ' degrees up' : '';
      const from = g.at != null ? ', from ' + when(new Date(Date.parse(L.utc) + g.at * 1000).toISOString(), tz, false) : '';
      title = 'Go outside: ' + nm;
      body = 'From ' + ((sub.zip && sub.zip.zip) || 'your ZIP') + ': look ' + w + el + from + '. Forecast ' + extra.clouds + '% cloud. A modeled estimate.';
      break;
    }
    default: title = nm; body = at;
  }
  return { title, body, url: k === 'test' ? extra.base || 'https://astroradar.io/' : link(L, extra.base) };
}

// the push message, in the Declarative Web Push format (Safari 18.4 shows it by itself; the service worker shows it elsewhere)
export function pushPayload(m, tag, silent = false) {
  return { web_push: 8030, notification: { title: m.title, body: m.body, navigate: m.url, lang: m.lang === 'es' ? 'es-US' : 'en-US', dir: 'ltr', silent: !!silent, tag } };
}
