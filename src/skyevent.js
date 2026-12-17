/* A sky event page (Phase 18 D2, skyevents_page.event_body): what to expect from the visitor's saved ZIP code, worked out here with
   moon.js (tested against the US Naval Observatory, tests/moon.test.mjs). A meteor shower: how much of the Moon is lit on the peak night
   and when it rises and sets. A lunar eclipse: how high the Moon is at greatest eclipse. Reads radar.zipinfo only; nothing is sent. */
(function () {
  'use strict';
  var box = document.getElementById('seZip'), M = window.MOON;
  if (!box || !M) return;
  var z = null;
  try { z = JSON.parse(localStorage.getItem('radar.zipinfo') || 'null'); } catch (e) { z = null; }
  if (!z || typeof z.lat !== 'number' || typeof z.lon !== 'number') return;
  var at = Date.parse(box.getAttribute('data-at')), where = String(z.zip || ''), line = document.getElementById('seZipLine');
  if (!isFinite(at) || !line) return;
  function day(d) { return d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }); }
  function time(d) { return d.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', timeZoneName: 'short' }); }
  function tm(t) { return day(new Date(t)) + ', ' + time(new Date(t)); }
  if (box.getAttribute('data-kind') === 'meteor') {
    var p = M.phase(at), r = M.next(at - 12 * 36e5, z.lat, z.lon), parts = [];
    if (r.rise) parts.push('rises ' + tm(r.rise));
    if (r.set) parts.push('sets ' + tm(r.set));
    line.textContent = 'The Moon is ' + Math.round(p.lit * 100) + ' percent lit. From ' + where + ': ' + (parts.length ? parts.join('; ') : 'it does not rise or set that night') + '.';
  } else {
    var h = M.altitude(at, z.lat, z.lon);
    line.textContent = h > 0
      ? 'From ' + where + ', the Moon is about ' + Math.round(h) + ' degrees above the horizon at greatest eclipse.'
      : 'From ' + where + ', the Moon is below the horizon at greatest eclipse, so you will not see it then.';
  }
})();
