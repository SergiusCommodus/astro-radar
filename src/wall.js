/* Printable launch calendar (Phase 17 D3). Draws one month grid per month the feed covers, in the visitor's zone or the chosen one. All words come from #wlT and the page. */
(function () {
  'use strict';
  var $ = function (i) { return document.getElementById(i); }, W = $('wall'); if (!W) return;
  var data; try { data = JSON.parse($('wlD').textContent).l || []; } catch (e) { data = []; }
  var tpl = {}; [].forEach.call($('wlT').content.querySelectorAll('[data-k]'), function (s) { tpl[s.getAttribute('data-k')] = s.textContent; });
  var lang = document.documentElement.lang === 'es' ? 'es-US' : undefined, mine = 'UTC';
  try { mine = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'; } catch (e) {}
  function el(t, c, x) { var n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; }
  function parts(ms, tz) {   // the calendar day and clock time of an instant in a zone
    var f = new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }), o = {};
    f.formatToParts(new Date(ms)).forEach(function (p) { o[p.type] = p.value; });
    return { y: +o.year, m: +o.month, d: +o.day, hh: +o.hour, mm: +o.minute };
  }
  function draw() {
    var reg = $('wlR').value, tz = $('wlZ').value || mine, list = data.filter(function (l) { return reg === 'all' || l.r === reg; });
    W.textContent = '';
    var tf = new Intl.DateTimeFormat(lang, { timeZone: tz, hour: 'numeric', minute: '2-digit' }), zn = '';
    try { zn = new Intl.DateTimeFormat(lang, { timeZone: tz, timeZoneName: 'short' }).formatToParts(new Date()).filter(function (p) { return p.type === 'timeZoneName'; })[0].value; } catch (e) {}
    $('wlNote').textContent = tpl['in'] + ' ' + zn + ' (' + tz.replace(/_/g, ' ') + '). ' + tpl.rule;
    var now = Date.now(), p0 = parts(now, tz), months = [];
    var first = list.length ? parts(Date.parse(list[0].u), tz) : p0, last = list.length ? parts(Date.parse(list[list.length - 1].u), tz) : p0;
    var s = Math.min(p0.y * 12 + p0.m, first.y * 12 + first.m), e = Math.max(p0.y * 12 + p0.m, last.y * 12 + last.m);
    for (var k = s; k <= Math.min(e, s + 2); k++) months.push([Math.floor((k - 1) / 12), ((k - 1) % 12) + 1]);
    var byDay = {};
    list.forEach(function (l) { var t = Date.parse(l.u), p = parts(t, tz), key = p.y + '-' + p.m + '-' + p.d; (byDay[key] = byDay[key] || []).push([t, l, p]); });
    months.forEach(function (ym) {
      var y = ym[0], m = ym[1], sec = el('section', 'wl-m'), mf = new Intl.DateTimeFormat(lang, { month: 'long', year: 'numeric', timeZone: 'UTC' });
      var any = false, grid = el('div', 'wl-g'), dow0 = new Date(Date.UTC(y, m - 1, 1)).getUTCDay(), dim = new Date(Date.UTC(y, m, 0)).getUTCDate();
      sec.appendChild(el('h2', '', mf.format(new Date(Date.UTC(y, m - 1, 1)))));
      var wf = new Intl.DateTimeFormat(lang, { weekday: 'short', timeZone: 'UTC' });
      for (var d = 0; d < 7; d++) grid.appendChild(el('div', 'wl-h', wf.format(new Date(Date.UTC(2023, 0, 1 + d)))));
      for (var b = 0; b < dow0; b++) grid.appendChild(el('div', 'wl-c e'));
      for (var day = 1; day <= dim; day++) {
        var items = byDay[y + '-' + m + '-' + day] || [], c = el('div', 'wl-c' + (items.length ? '' : ' z'));
        c.appendChild(el('span', 'wl-d', '' + day));
        items.forEach(function (it) {
          any = true; var row = el('span', 'wl-l' + (it[1].k === 're' ? ' f' : '')), a = el('a', '', it[1].n); a.href = (document.documentElement.lang === 'es' ? '/es' : '') + '/launch/' + encodeURIComponent(it[1].id) + '/';
          a.title = it[1].v + (it[1].pd ? ' · ' + it[1].pd : '');
          row.appendChild(el('time', '', it[1].tbc ? '~' + tf.format(new Date(it[0])) : tf.format(new Date(it[0])))); row.appendChild(a); c.appendChild(row);
        });
        grid.appendChild(c);
      }
      sec.appendChild(grid);
      if (!any) sec.appendChild(el('p', 'muted', tpl.none));
      W.appendChild(sec);
    });
  }
  ['wlR', 'wlZ'].forEach(function (i) { $(i).addEventListener('change', draw); });
  $('wlP').addEventListener('click', function () { window.print(); });
  var q = new URLSearchParams(location.search).get('r'); if (q && /^(all|FL|CA|TX)$/.test(q)) $('wlR').value = q;
  draw();
})();
