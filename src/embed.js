/* Embeddable countdown (Phase 17 D1). No storage, no cookies, no requests: the launches are in the page (#emD). ?launch=<id> ?provider=<key> ?lang=es ?theme=light */
(function () {
  'use strict';
  var q = new URLSearchParams(location.search), ES = q.get('lang') === 'es', $ = function (i) { return document.getElementById(i); };
  if (q.get('theme') === 'light') document.documentElement.classList.add('light');
  if (ES) document.documentElement.lang = 'es';
  var T = ES ? { next: 'Próximo lanzamiento', one: 'Lanzamiento', none: 'No hay lanzamientos próximos', soon: 'Despegue', go: 'Despegó', look: '¿Lo ves desde tu código postal?', d: 'd', h: 'h', m: 'min', s: 's', tbc: 'Hora por confirmar', gone: 'Ya despegó', at: 'Despegue' }
    : { next: 'Next launch', one: 'Launch', none: 'No upcoming launches', soon: 'Liftoff', go: 'Launched', look: 'Can you see it from your ZIP?', d: 'd', h: 'h', m: 'm', s: 's', tbc: 'Time to be confirmed', gone: 'Launched', at: 'Liftoff' };
  var data; try { data = JSON.parse($('emD').textContent).l || []; } catch (e) { data = []; }
  var id = (q.get('launch') || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 64), pv = (q.get('provider') || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 40), now0 = Date.now();
  var L = null, i;
  if (id) { for (i = 0; i < data.length; i++) if (data[i].id === id) L = data[i]; }
  else for (i = 0; i < data.length && !L; i++) { var t = Date.parse(data[i].u); if ((!pv || data[i].p === pv) && t > now0 - 30 * 60000) L = data[i]; }
  var base = ES ? 'https://astroradar.io/es/' : 'https://astroradar.io/';
  $('emR').href = base; $('emL').textContent = T.look;
  if (!L) { $('emK').textContent = ''; $('emN').textContent = T.none; $('emC').textContent = ''; $('emL').href = base; return; }
  $('emK').textContent = id ? T.one : T.next; $('emN').textContent = L.n;
  $('emS').textContent = (L.v || '') + (L.pd ? (L.v ? ' · ' : '') + L.pd : '');
  $('emL').href = base + 'launch/' + encodeURIComponent(L.id) + '/';
  var ut = Date.parse(L.u), f; try { f = new Intl.DateTimeFormat(ES ? 'es-US' : undefined, { weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' }); } catch (e) { f = null; }
  $('emT').textContent = T.at + ': ' + (f ? f.format(new Date(ut)) : new Date(ut).toUTCString());
  var C = $('emC'), last = '';
  function two(n) { return n < 10 ? '0' + n : '' + n; }
  function tick() {
    var ms = ut - Date.now(), s = Math.floor(Math.abs(ms) / 1000), t;
    if (ms <= 0) { t = s < 1800 ? T.go : T.gone; C.classList.add('go'); }
    else { var d = Math.floor(s / 86400); t = (d ? d + T.d + ' ' : '') + two(Math.floor(s % 86400 / 3600)) + T.h + ' ' + two(Math.floor(s % 3600 / 60)) + T.m + ' ' + two(s % 60) + T.s; }
    if (L.s === 'tbd' && ms > 0) t = T.tbc;
    if (t !== last) { C.textContent = t; last = t; }
  }
  tick(); setInterval(tick, 1000);
  document.addEventListener('visibilitychange', tick);
})();
