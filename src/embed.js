/* Embeddable countdown (Phase 17 D1, Phase 18 G1). No storage, no cookies, no requests: the launches are in the page (#emD).
   ?launch=<id> ?provider=<key> ?pad=<slug> ?view=ticker ?lang=es ?theme=light ?size=s|m|l */
(function () {
  'use strict';
  var q = new URLSearchParams(location.search), ES = q.get('lang') === 'es', $ = function (i) { return document.getElementById(i); }, H = document.documentElement;
  var clean = function (k, n) { return (q.get(k) || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, n); };
  if (q.get('theme') === 'light') H.classList.add('light');
  var sz = q.get('size'); if (sz === 's' || sz === 'l') H.classList.add('sz-' + sz);
  var TK = q.get('view') === 'ticker'; if (TK) H.classList.add('tkv');
  if (ES) H.lang = 'es';
  var T = ES ? { next: 'Próximo lanzamiento', one: 'Lanzamiento', none: 'No hay lanzamientos próximos', soon: 'Despegue', go: 'Despegó', look: '¿Lo ves desde tu código postal?', d: 'd', h: 'h', m: 'min', s: 's', tbc: 'Hora por confirmar', gone: 'Ya despegó', at: 'Despegue', list: 'Próximos lanzamientos' }
    : { next: 'Next launch', one: 'Launch', none: 'No upcoming launches', soon: 'Liftoff', go: 'Launched', look: 'Can you see it from your ZIP?', d: 'd', h: 'h', m: 'm', s: 's', tbc: 'Time to be confirmed', gone: 'Launched', at: 'Liftoff', list: 'Next launches' };
  var data; try { data = JSON.parse($('emD').textContent).l || []; } catch (e) { data = []; }
  var id = clean('launch', 64), pv = clean('provider', 40), pk = clean('pad', 80), now0 = Date.now();
  function fits(l) { return (!pv || l.p === pv) && (!pk || l.pk === pk) && Date.parse(l.u) > now0 - 30 * 60000; }
  var base = ES ? 'https://astroradar.io/es/' : 'https://astroradar.io/';
  var page = function (l) { return base + 'launch/' + encodeURIComponent(l.id) + '/'; };
  function fmt(o) { try { return new Intl.DateTimeFormat(ES ? 'es-US' : undefined, o); } catch (e) { return null; } }
  var L = null, i;
  if (TK) {   // the ticker: the next three launches (of the provider or pad when one is given), each its name, day and time, linking its page
    $('emTkR').href = base; $('emTkW').setAttribute('aria-label', T.list);
    var ol = $('emTk'), f3 = fmt({ month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' }), fd = fmt({ month: 'short', day: 'numeric' }), n = 0;
    for (i = 0; i < data.length && n < 3; i++) {
      var l = data[i]; if (!fits(l)) continue; n++;
      var li = document.createElement('li'), a = document.createElement('a'), sn = document.createElement('span'), st = document.createElement('span'), d0 = new Date(Date.parse(l.u));
      a.href = page(l); a.target = '_blank'; a.rel = 'noopener'; sn.className = 'tn'; st.className = 'tt';
      sn.textContent = l.n;
      st.textContent = l.s === 'tbd' ? (fd ? fd.format(d0) + ' · ' : '') + T.tbc : (f3 ? f3.format(d0) : d0.toUTCString());
      a.appendChild(sn); a.appendChild(st); li.appendChild(a); ol.appendChild(li);
    }
    if (!n) { var e0 = document.createElement('li'), s0 = document.createElement('span'); s0.className = 'none'; s0.textContent = T.none; e0.appendChild(s0); ol.appendChild(e0); }
    return;
  }
  if (id) { for (i = 0; i < data.length; i++) if (data[i].id === id) L = data[i]; }
  else for (i = 0; i < data.length && !L; i++) if (fits(data[i])) L = data[i];
  $('emR').href = base; $('emL').textContent = T.look;
  if (!L) { $('emK').textContent = ''; $('emN').textContent = T.none; $('emC').textContent = ''; $('emL').href = base; return; }
  $('emK').textContent = id ? T.one : T.next; $('emN').textContent = L.n;
  $('emS').textContent = (L.v || '') + (L.pd ? (L.v ? ' · ' : '') + L.pd : '');
  $('emL').href = page(L);
  var ut = Date.parse(L.u), f = fmt({ weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' });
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
