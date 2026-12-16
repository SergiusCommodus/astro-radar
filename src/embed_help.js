/* Embed builder (Phase 17 D1): chooses the options, writes the iframe code, previews it. Nothing is sent or stored. */
(function () {
  'use strict';
  var $ = function (i) { return document.getElementById(i); }, W = $('ehW'); if (!W) return;
  var data = []; // the launch list for "one launch" comes from the embed page's own data, read once
  function qs() {
    var p = [], w = W.value;
    if (w === 'provider' && $('ehP').value) p.push('provider=' + encodeURIComponent($('ehP').value));
    if (w === 'launch' && $('ehX').value) p.push('launch=' + encodeURIComponent($('ehX').value));
    if ($('ehG').value) p.push('lang=' + $('ehG').value);
    if ($('ehT').value) p.push('theme=' + $('ehT').value);
    return p.length ? '?' + p.join('&') : '';
  }
  function code() { return '<iframe src="https://astroradar.io/embed/' + qs().replace(/&/g, '&amp;') + '" width="360" height="230" style="border:0;max-width:100%" title="Astro Radar launch countdown" loading="lazy"></iframe>'; }
  function upd() {
    $('ehPL').hidden = W.value !== 'provider'; $('ehLL').hidden = W.value !== 'launch';
    $('ehC').value = code(); $('ehI').src = '/embed/' + qs();
  }
  fetch('/embed/').then(function (r) { return r.text(); }).then(function (h) {
    var m = /id="emD">([^<]*)</.exec(h); if (m) data = JSON.parse(m[1]).l || [];
    var s = $('ehX'); data.forEach(function (l) { var o = document.createElement('option'); o.value = l.id; o.textContent = l.n + ' · ' + l.v; s.appendChild(o); });
    upd();
  }).catch(function () { upd(); });
  ['ehW', 'ehP', 'ehX', 'ehG', 'ehT'].forEach(function (i) { $(i).addEventListener('change', upd); });
  $('ehB').addEventListener('click', function () {
    var t = $('ehC'); t.select();
    var ok = false; try { ok = navigator.clipboard ? (navigator.clipboard.writeText(t.value), true) : document.execCommand('copy'); } catch (e) { ok = false; }
    $('ehM').textContent = ok ? 'Copied' : 'Press Ctrl+C or Cmd+C to copy';
  });
  upd();
})();
