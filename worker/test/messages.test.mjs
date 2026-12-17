// What each alert says (Task F3): message() and pushPayload() in src/alerts.js for every kind in KINDS (move as its four changes: scrub,
// later, earlier, hold), across zones, launch names and states. The rules:
//   the title fits a lock screen (50 characters at most) and the body iOS's four lines (178 characters at most)
//   no hyphen between letters or digits in our own words (a launch's own name, Crew-14 or Starlink 10-12, is the feed's and stays as it is)
//   no undefined, null or NaN
//   the launch's short name, and the time in the subscriber's zone with its label (hold and the result carry no time: the time is in doubt,
//   or past)
//   long names cut cleanly (ORB.shortName: at a word, 24 characters at most and an ellipsis)
//   a time to be confirmed is worded as one, never as a firm time
// A subscription made on the Spanish pages (lang es) gets the same kinds in Latin American Spanish (tú), times in es-US, the Spanish twin's
// link and the payload's lang es-US; the same rules apply to it.
// Run: cd worker && npm test (or node --test test/messages.test.mjs)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { KINDS, message, pushPayload, name, when } from '../src/alerts.js';
import { cleanPrefs } from '../src/alertstate.js';

const NOW = Date.parse('2026-12-03T23:04:00Z');
const ZONES = ['America/New_York', 'America/Chicago', 'America/Denver', 'America/Phoenix', 'America/Los_Angeles', 'America/Anchorage', 'Pacific/Honolulu',
  'America/Puerto_Rico', 'Europe/London', 'Europe/Berlin', 'America/Sao_Paulo', 'Asia/Kolkata', 'Pacific/Auckland', 'Asia/Tokyo'];
const PAD = { n: 'Space Launch Complex 40', full: 'SLC 40, Cape Canaveral SFS, FL, USA', lat: 28.5619, lon: -80.5774, st: 'FL' };
const LAUNCHES = [
  { id: 'a1', mis: 'Starlink Group 10-12', veh: 'Falcon 9', st: 'go' },
  { id: 'a2', mis: 'Crew-14', veh: 'Falcon 9', st: 'go', mt: 'Human Exploration' },
  { id: 'a3', mis: 'Unknown Payload', veh: 'Long March 2D', st: 'go' },
  { id: 'a4', mis: 'A Very Long Mission Name That Goes On And On Forever', veh: 'Falcon 9', st: 'go' },
  { id: 'a5', mis: 'Supercalifragilisticexpialidocious Demonstration', veh: 'Electron', st: 'go' },
  { id: 'a6', mis: 'Electron | Bandwagon 5 (BW-5)', veh: '', st: 'go' },
  { id: 'a7', mis: '', veh: 'Long March 3B/E', st: 'go' },
  { id: 'a8', mis: 'Transporter 99', veh: 'Falcon 9', st: 'tbd' },
].map((L) => ({ prov: 'spacex', site: 'pad80', utc: '2026-12-04T23:04:00Z', pad: PAD, ...L }));
// each kind with the extras the Worker passes it; move is told as one of its four changes
const CASES = [];
for (const k of KINDS) {
  if (k === 'move') { for (const c of ['scrub', 'later', 'earlier', 'hold']) CASES.push([c, { by: c === 'earlier' ? 47 * 60000 : 2 * 3600000 + 5 * 60000 }]); continue; }
  if (k === 'res') { for (const r of ['success', 'failure', 'partial']) CASES.push([k, { res: r }]); continue; }
  if (k === 'go') { CASES.push([k, { k: { dir: 'NNE', el: 12, at: 95 }, clouds: 10 }], [k, { k: { dir: 'WSW', el: null, at: null }, clouds: 45 }]); continue; }
  CASES.push([k, {}]);
}
const TIMED = new Set(['d1', 'h1', 'm30', 'm10', 'm5', 'scrub', 'later', 'earlier', 'lift', 'go']); // the kinds that say a time
const LABEL = /\b\d{1,2}:\d{2} (AM|PM) ([A-Z]{2,5}|GMT[+−]\d{1,2}(:\d{2})?)\b/;

test('every kind, zone and name: fits a lock screen, no hyphens of ours, nothing undefined, the short name and the time in the zone', () => {
  let n = 0;
  for (const L of LAUNCHES) for (const tz of ZONES) for (const [k, extra] of CASES) {
    if (L.st === 'tbd' && ['d1', 'h1', 'm30', 'm10', 'm5', 'go'].includes(k)) continue; // never sent for a time to be confirmed (due, goWindow)
    const sub = { tz, zip: { zip: '33196', lat: 25.6615, lon: -80.441 } };
    const m = message(k, L, sub, extra), nm = name(L), where = `${k} ${L.id} ${tz}: ${m.title} | ${m.body}`;
    n++;
    assert.ok(m.title.length <= 50, 'title over 50: ' + where);
    assert.ok(m.body.length <= 178, 'body over 178: ' + where);
    assert.doesNotMatch(m.title + ' ' + m.body + ' ' + m.url, /undefined|null|NaN/, where);
    assert.ok(m.title.includes(nm), 'the short name in the title: ' + where);
    assert.ok(nm.length <= 25, 'short name at most 24 characters and an ellipsis: ' + nm);
    const ours = (m.title + ' ' + m.body).split(nm).join(' ');
    assert.doesNotMatch(ours, /[A-Za-z0-9]-[A-Za-z0-9]/, 'a hyphen in our own words: ' + where);
    if (TIMED.has(k) && !(k === 'scrub' && L.st === 'tbd') && !(k === 'go' && extra.k.at == null)) {
      assert.match(m.body, LABEL, 'the time with its zone label: ' + where);
      const local = when(L.utc, tz, false);
      if (k !== 'go') assert.ok(m.body.includes(local.replace(/GMT-(?=\d)/, 'GMT−')), 'the time in the subscriber\'s zone (' + local + '): ' + where);
    }
    assert.equal(m.url, 'https://astroradar.io/launch/' + L.id + '/');
  }
  assert.ok(n > 1000, n + ' messages checked');
});

test('long names are cut at a word with an ellipsis, a single long word with one too', () => {
  assert.equal(name(LAUNCHES[3]), 'A Very Long Mission Name…');
  assert.match(name(LAUNCHES[4]), /^Supercalifragilistic\w*…$/);
  assert.equal(name(LAUNCHES[2]), 'Long March 2D Launch', 'a payload not disclosed is the rocket and the word Launch, never Unknown Payload');
  assert.equal(name(LAUNCHES[6]), 'Long March 3B/E Launch');
});

test('a time to be confirmed is worded as one', () => {
  const tbd = LAUNCHES[7], sub = { tz: 'America/New_York' };
  assert.equal(message('scrub', tbd, sub).body, 'It stood down. The new time is to be confirmed.');
  for (const k of ['later', 'earlier']) {
    const b = message(k, tbd, sub, { by: 3 * 3600000 }).body;
    assert.match(b, /^Now no earlier than Fri, Dec 4, 6:04 PM EST, 3 h (later|earlier)\. The time is to be confirmed\.$/, b);
  }
  // a firm time stays firm
  assert.equal(message('later', LAUNCHES[0], sub, { by: 12 * 60000 }).body, 'Now Fri, Dec 4, 6:04 PM EST, 12 min later.');
});

test('times: the subscriber\'s own zone with its label; an offset zone uses a minus sign; an unknown zone falls back to UTC', () => {
  const L = LAUNCHES[0];
  assert.equal(message('h1', L, { tz: 'America/Los_Angeles' }).body, 'Liftoff 3:04 PM PST. Watch live from the launch page.');
  assert.equal(message('d1', L, { tz: 'America/Chicago' }).body, 'Liftoff Fri, Dec 4, 5:04 PM CST from Space Launch Complex 40. Times can move: we will tell you if it does.');
  assert.equal(message('lift', L, { tz: 'America/Sao_Paulo' }).body, 'Liftoff at 8:04 PM GMT−3. Watch it live.');
  assert.equal(when(L.utc, 'Mars/Base', false), '11:04 PM UTC');
  assert.equal(when(L.utc, undefined, false), '6:04 PM EST', 'no zone: New York, the default the sign up gives');
});

test('the push payload: Declarative Web Push, the words and the link, sound unless quiet', () => {
  const m = message('m10', LAUNCHES[0], { tz: 'America/New_York' }, {});
  const p = pushPayload(m, 'launch-a1');
  assert.deepEqual(p, { web_push: 8030, notification: { title: 'Starlink 10-12: liftoff in 10 minutes', body: 'Liftoff 6:04 PM EST. Watch live from the launch page.',
    navigate: 'https://astroradar.io/launch/a1/', lang: 'en-US', dir: 'ltr', silent: false, tag: 'launch-a1' } });
  assert.equal(pushPayload(m, 'launch-a1', true).notification.silent, true);
  assert.ok(JSON.stringify(p).length < 3000, 'well under the 4 KB a push may carry');
  const t = message('test', { id: 'test', mis: '', veh: '' }, {}, { base: 'https://astroradar.io/' });
  assert.equal(t.url, 'https://astroradar.io/');
  assert.ok(t.title.length <= 50 && t.body.length <= 178);
  assert.doesNotMatch(t.title + t.body, /undefined|null|NaN|[A-Za-z0-9]-[A-Za-z0-9]/);
});

// ---- Spanish
const LABEL_ES = /\b\d{1,2}:\d{2}\s(a|p)\.\s?m\.\s([A-Z]{2,5}|GMT[+−]\d{1,2}(:\d{2})?)\b/;
const ENGLISH = /\b(Liftoff|liftoff|Watch|launch page|tomorrow|scrubbed|moved|holding|Forecast|modeled|look|from|degrees|the result|test)\b/;

test('Spanish: every kind, zone and name fits a lock screen, in Spanish, with the time in es-US in the zone and the Spanish link', () => {
  let n = 0;
  for (const L of LAUNCHES) for (const tz of ZONES) for (const [k, extra] of CASES) {
    if (L.st === 'tbd' && ['d1', 'h1', 'm30', 'm10', 'm5', 'go'].includes(k)) continue;
    const sub = { tz, lang: 'es', zip: { zip: '33196', lat: 25.6615, lon: -80.441 } };
    const m = message(k, L, sub, extra), nm = name(L), where = `${k} ${L.id} ${tz}: ${m.title} | ${m.body}`;
    n++;
    assert.ok(m.title.length <= 50, 'title over 50: ' + where);
    assert.ok(m.body.length <= 178, 'body over 178: ' + where);
    assert.doesNotMatch(m.title + ' ' + m.body + ' ' + m.url, /undefined|null|NaN/, where);
    assert.ok(m.title.includes(nm), 'the short name in the title: ' + where);
    const ours = (m.title + ' ' + m.body).split(nm).join(' ');
    assert.doesNotMatch(ours, /[A-Za-z0-9]-[A-Za-z0-9]/, 'a hyphen in our own words: ' + where);
    assert.doesNotMatch(ours.replace(/Astro Radar/g, ''), ENGLISH, 'English left: ' + where);
    if (TIMED.has(k) && !(k === 'scrub' && L.st === 'tbd') && !(k === 'go' && extra.k.at == null)) {
      assert.match(m.body, LABEL_ES, 'the time with its zone label: ' + where);
      if (k !== 'go') assert.ok(m.body.includes(when(L.utc, tz, false, 'es-US')), 'the time in the subscriber\'s zone: ' + where);
    }
    assert.equal(m.url, 'https://astroradar.io/es/launch/' + L.id + '/');
    assert.equal(m.lang, 'es');
    assert.equal(pushPayload(m, 'launch-' + L.id).notification.lang, 'es-US');
  }
  assert.ok(n > 1000, n + ' messages checked');
});

test('Spanish: the exact words, a time to be confirmed said as one, and the test message', () => {
  const L = LAUNCHES[0], sub = { tz: 'America/New_York', lang: 'es' };
  assert.deepEqual(message('h1', L, sub), { title: 'Starlink 10-12: despega en 1 hora', body: 'Despegue: ' + when(L.utc, sub.tz, false, 'es-US') + '. Míralo en vivo desde la página del lanzamiento.',
    url: 'https://astroradar.io/es/launch/a1/', lang: 'es' });
  assert.match(message('d1', L, sub).body, /^Despegue: vie, 4 de dic, 6:04\sp\.\s?m\.\sEST, desde Space Launch Complex 40\. Los horarios pueden cambiar: te avisaremos si pasa\.$/);
  assert.equal(message('scrub', LAUNCHES[7], sub).body, 'Se detuvo la cuenta regresiva. La nueva hora está por confirmarse.');
  assert.match(message('later', LAUNCHES[7], sub, { by: 3 * 3600000 }).body, /^Ahora no antes de .+, 3 h más tarde\. La hora está por confirmarse\.$/);
  assert.match(message('later', L, sub, { by: 12 * 60000 }).body, /^Ahora .+, 12 min más tarde\.$/);
  assert.match(message('lift', L, { tz: 'America/Sao_Paulo', lang: 'es' }).body, /GMT−3\. Míralo en vivo\.$/);
  const t = message('test', { id: 'test', mis: '', veh: '' }, sub, { base: 'https://astroradar.io/' });
  assert.match(when(L.utc, sub.tz, false, 'es-US'), /^6:04\sp\.\s?m\.\sEST$/);
  assert.equal(t.title, 'Prueba de Astro Radar');
  assert.equal(t.url, 'https://astroradar.io/es/');
  // English stays English, with no lang on the message
  const en = message('h1', L, { tz: 'America/New_York' });
  assert.equal(en.body, 'Liftoff 6:04 PM EST. Watch live from the launch page.');
  assert.equal(en.lang, undefined);
  assert.equal(pushPayload(en, 'x').notification.lang, 'en-US');
});

test('cleanPrefs keeps lang es, and anything else is en', () => {
  const base = { follows: { l: ['a1'] } };
  assert.equal(cleanPrefs({ ...base, lang: 'es' }).lang, 'es');
  for (const v of ['en', 'ES', 'fr', '', null, undefined, 5, ['es'], { es: 1 }, 'es-US']) assert.equal(cleanPrefs({ ...base, lang: v }).lang, 'en', String(v));
});
