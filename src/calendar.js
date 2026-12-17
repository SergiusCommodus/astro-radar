/* Launch calendar (Phase 13 M2): the Launches tab's Calendar view. Loaded only when Calendar is first chosen. A month grid from 768 px, an agenda
   by day on a phone. Reads the page's launches through window.RC (app.js): the feed's upcoming launches and the last 7 days, times in the
   visitor's zone, the Look Up verdict dot only when a ZIP is set. A redraw (a feed update) changes nothing when the days did not change. */
(function () {
  'use strict';
  var RC = window.RC, root = document.getElementById('calView');
  if (!RC || !root) return;
  var st = { y: 0, m: 0, day: '', sig: '' }, wide = matchMedia('(min-width:768px)');
  var DAY = 864e5, esc = RC.esc;
  function key(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function all() {
    var seen = {}, out = [];
    RC.launches().concat(RC.recent()).forEach(function (L) { if (seen[L.id] || !isFinite(Date.parse(L.utc))) return; seen[L.id] = 1; out.push(L); });
    out.sort(function (a, b) { return Date.parse(a.utc) - Date.parse(b.utc); });
    return out;
  }
  function byDay(list) { var d = {}; list.forEach(function (L) { var k = key(new Date(L.utc)); (d[k] = d[k] || []).push(L); }); return d; }
  function bounds(list) {
    var a = new Date(Date.now() - 7 * DAY), b = list.length ? new Date(list[list.length - 1].utc) : new Date();
    if (b < new Date()) b = new Date();
    return { lo: a.getFullYear() * 12 + a.getMonth(), hi: b.getFullYear() * 12 + b.getMonth() };
  }
  function fmt(d, o) { return d.toLocaleDateString(undefined, o); }
  function row(L) {
    var r = RC.rate(L), v = r ? '<span class="cv-v cv-v' + Math.max(0, Math.min(4, r.score | 0)) + '">' + esc(r.row) + '</span>' : '';
    var t = RC.time(L), name = esc(RC.short(L)), inner = '<span class="cv-logo">' + RC.logo(L) + '</span><span class="cv-main"><b>' + name + '</b><span>' + esc(L.veh) + '</span></span><span class="cv-t">' + esc(t) + '</span>' + v;
    return RC.pages[L.id] ? '<a class="cv-row" href="launch/' + esc(L.id) + '/">' + inner + '</a>' : '<span class="cv-row">' + inner + '</span>';
  }
  function best(list) {
    var b = null;
    list.forEach(function (L) { var r = RC.rate(L); if (r && (b === null || r.score > b)) b = r.score; });
    return b;
  }
  function dayPanel(list, k) {
    var L = list[k] || [];
    if (!st.day) return '';
    var d = new Date(st.day + 'T12:00:00');
    return '<div class="cv-day" id="cvDay" tabindex="-1" aria-live="polite"><h3>' + esc(fmt(d, { weekday: 'long', month: 'long', day: 'numeric' })) + '</h3>' + (L.length ? L.map(row).join('') : '<p class="cv-none">No launches this day</p>') + '</div>';
  }
  function draw() {
    var list = all(), days = byDay(list), bd = bounds(list), cur = st.y * 12 + st.m;
    if (!st.y) { var n = new Date(); st.y = n.getFullYear(); st.m = n.getMonth(); cur = st.y * 12 + st.m; }
    cur = Math.max(bd.lo, Math.min(bd.hi, cur)); st.y = Math.floor(cur / 12); st.m = cur % 12;
    var first = new Date(st.y, st.m, 1), nd = new Date(st.y, st.m + 1, 0).getDate(), today = key(new Date());
    if (!st.day || st.day.slice(0, 7) !== st.y + '-' + ('0' + (st.m + 1)).slice(-2)) {
      var inMonth = Object.keys(days).filter(function (x) { return x.slice(0, 7) === st.y + '-' + ('0' + (st.m + 1)).slice(-2); }).sort();
      st.day = today.slice(0, 7) === st.y + '-' + ('0' + (st.m + 1)).slice(-2) && days[today] ? today : (inMonth[0] || '');
    }
    var sig = [wide.matches, cur, st.day, RC.noZip(), list.map(function (L) { var r = RC.rate(L); return L.id + L.utc + (L.st || '') + (r ? r.score : ''); }).join(',')].join('|');
    if (sig === st.sig) return;
    st.sig = sig;
    var head = '<div class="cv-nav"><button type="button" class="cv-b" id="cvPrev" aria-label="Previous month"' + (cur <= bd.lo ? ' disabled' : '') + '>‹</button><h3 class="cv-m" aria-live="polite">' + esc(fmt(first, { month: 'long', year: 'numeric' })) + '</h3><button type="button" class="cv-b" id="cvNext" aria-label="Next month"' + (cur >= bd.hi ? ' disabled' : '') + '>›</button></div>';
    var body = '';
    if (wide.matches) {
      var wk = '';
      for (var i = 0; i < 7; i++) wk += '<span class="cv-wd" aria-hidden="true">' + esc(fmt(new Date(2023, 0, 1 + i, 12), { weekday: 'short' })) + '</span>';
      var cells = '', lead = first.getDay();
      for (var p = 0; p < lead; p++) cells += '<span class="cv-c cv-pad" aria-hidden="true"></span>';
      for (var d = 1; d <= nd; d++) {
        var k = st.y + '-' + ('0' + (st.m + 1)).slice(-2) + '-' + ('0' + d).slice(-2), L = days[k] || [], cls = 'cv-c' + (k === today ? ' cv-today' : '') + (k === st.day ? ' cv-sel' : '') + (L.length ? ' cv-has' : '');
        if (!L.length) { cells += '<span class="' + cls + '"><i class="cv-n">' + d + '</i></span>'; continue; }
        var b = best(L), logos = L.slice(0, 1).map(function (x) { return '<span class="cv-lg">' + RC.logo(x) + '</span>'; }).join('');
        cells += '<button type="button" class="' + cls + '" data-day="' + k + '" aria-pressed="' + (k === st.day) + '" aria-label="' + esc(fmt(new Date(k + 'T12:00:00'), { weekday: 'long', month: 'long', day: 'numeric' })) + ', ' + L.length + (L.length === 1 ? ' launch' : ' launches') + '">' +
          '<i class="cv-n">' + d + '</i><span class="cv-logos">' + logos + '</span><span class="cv-cnt">' + L.length + (b === null ? '' : '<s class="cv-dot cv-v' + Math.max(0, Math.min(4, b | 0)) + '"></s>') + '</span></button>';
      }
      body = '<div class="cv-grid" role="group" aria-label="Calendar">' + wk + cells + '</div>' + dayPanel(days, st.day);
    } else {
      var keys = Object.keys(days).filter(function (x) { return x.slice(0, 7) === st.y + '-' + ('0' + (st.m + 1)).slice(-2); }).sort();
      body = keys.length ? keys.map(function (k) {
        var d = new Date(k + 'T12:00:00');
        return '<section class="cv-ag' + (k === today ? ' cv-today' : '') + '"><h3>' + esc(k === today ? 'Today' : fmt(d, { weekday: 'short', month: 'short', day: 'numeric' })) + '</h3>' + days[k].map(row).join('') + '</section>';
      }).join('') : '<p class="cv-none">No launches this month</p>';
    }
    root.innerHTML = head + body;
  }
  root.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    if (b.id === 'cvPrev' || b.id === 'cvNext') { var c = st.y * 12 + st.m + (b.id === 'cvNext' ? 1 : -1); st.y = Math.floor(c / 12); st.m = c % 12; st.day = ''; st.sig = ''; draw(); var f = root.querySelector('#' + b.id + ':not([disabled])') || root.querySelector('.cv-m'); if (f && f.focus) f.focus(); return; }
    if (b.dataset.day) { st.day = b.dataset.day; st.sig = ''; draw(); var t = root.querySelector('[data-day="' + st.day + '"]'); if (t) t.focus(); }
  });
  // Escape closes the day panel and puts focus back on its day in the grid
  root.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || !st.day) return;
    var k = st.day; st.day = ''; st.sig = ''; draw();
    var t = root.querySelector('[data-day="' + k + '"]'); if (t) t.focus();
  });
  wide.addEventListener('change', function () { st.sig = ''; draw(); });
  RC.redraw = draw;
  RC.today = function () { var n = new Date(); st.y = n.getFullYear(); st.m = n.getMonth(); st.day = ''; st.sig = ''; draw(); };
  draw();
})();
