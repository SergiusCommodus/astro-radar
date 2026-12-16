/* Compare rockets (Phase 15 M5, compare_page.py): three native selects fill the table from the page's own data (#cmpData); the choice lives in the address (?r=a,b,c).
   Nothing is fetched or kept. */
(function () {
  'use strict';
  var dEl = document.getElementById('cmpData'), tbl = document.getElementById('cmpT'), form = document.getElementById('cmpP');
  if (!dEl || !tbl || !form) return;
  var D; try { D = JSON.parse(dEl.textContent); } catch (e) { return; }
  var by = {}; D.rockets.forEach(function (r) { by[r.s] = r; });
  var sels = [].slice.call(form.querySelectorAll('select'));
  var T = function (t) { return (window.ES_tr && window.ES_tr(t)) || t; };
  var copy = document.getElementById('cmpCopy'), msg = document.getElementById('cmpMsg');
  function safeDecode(v) { try { return decodeURIComponent(v); } catch (e) { return ''; } }   // /compare/?r=%E0%A4%A is a bad link, not a broken page (Phase 17 C1)
  function fromUrl() {
    var m = /[?&]r=([^&]*)/.exec(location.search), out = [];
    if (m) safeDecode(m[1]).split(',').forEach(function (s) { if (by[s] && out.indexOf(s) < 0 && out.length < 3) out.push(s); });
    return out.length >= 2 ? out : D['default'].slice(0, 3);
  }
  function chosen() { var o = []; sels.forEach(function (s) { if (s.value && by[s.value] && o.indexOf(s.value) < 0) o.push(s.value); }); return o; }
  function draw(list) {
    var rs = list.map(function (s) { return by[s]; }), p = (document.documentElement.lang === 'es') ? '/es' : '';
    var hr = tbl.tHead.rows[0]; while (hr.cells.length > 1) hr.deleteCell(1);
    rs.forEach(function (r) {
      var th = document.createElement('th'); th.scope = 'col';
      var a = document.createElement('a'); a.href = p + '/rocket/' + r.s + '/'; a.textContent = r.n; th.appendChild(a); hr.appendChild(th);
    });
    [].forEach.call(tbl.tBodies[0].rows, function (row, i) {
      while (row.cells.length > 1) row.deleteCell(1);
      rs.forEach(function (r) { var td = row.insertCell(-1); td.textContent = T(r.c[i]); });
    });
  }
  function sync(list) {
    sels.forEach(function (s, i) { s.value = list[i] || ''; });
    draw(list);
  }
  function url(list) { return location.pathname + (list.length ? '?r=' + list.join(',') : ''); }
  sync(fromUrl());
  form.addEventListener('submit', function (e) { e.preventDefault(); });   // no inline onsubmit: the page's policy blocks it
  form.addEventListener('change', function () {
    var l = chosen();
    if (l.length < 2) { sync(fromUrl()); return; }
    draw(l);
    try { history.replaceState(null, '', url(l)); } catch (e) {}
  });
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener('click', function () {
      navigator.clipboard.writeText(location.origin + url(chosen())).then(function () { msg.textContent = T('Link copied'); }, function () { msg.textContent = ''; });
    });
  }
})();
