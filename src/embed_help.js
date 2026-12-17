/* Embed builder (Phase 17 D1, Phase 18 G1): chooses the options, writes the iframe code, previews it. Nothing is sent or stored. */
(function () {
  'use strict';
  var $ = function (i) { return document.getElementById(i); }, W = $('ehW'); if (!W) return;
  var data = []; // the launch list for "one launch" comes from the embed page's own data, read once
  // width and height of the frame for each size: the countdown, and the ticker (one line). tests/embed.cjs keeps a copy: change the two together
  var SIZES = { c: { s: [300, 200], '': [360, 230], l: [480, 300] }, t: { s: [480, 56], '': [600, 64], l: [760, 80] } };
  function qs() {
    var p = [], w = W.value;
    if (w === 'provider' && $('ehP').value) p.push('provider=' + encodeURIComponent($('ehP').value));
    if (w === 'pad' && $('ehD').value) p.push('pad=' + encodeURIComponent($('ehD').value));
    if (w === 'launch' && $('ehX').value) p.push('launch=' + encodeURIComponent($('ehX').value));
    if (w === 'ticker') p.push('view=ticker');
    if ($('ehG').value) p.push('lang=' + $('ehG').value);
    if ($('ehT').value) p.push('theme=' + $('ehT').value);
    if ($('ehZ').value) p.push('size=' + $('ehZ').value);
    return p.length ? '?' + p.join('&') : '';
  }
  function dims() { return SIZES[W.value === 'ticker' ? 't' : 'c'][$('ehZ').value] || SIZES.c['']; }
  function code() {
    var d = dims(), t = W.value === 'ticker' ? 'Astro Radar next launches' : 'Astro Radar launch countdown';
    return '<iframe src="https://astroradar.io/embed/' + qs().replace(/&/g, '&amp;') + '" width="' + d[0] + '" height="' + d[1] + '" style="border:0;max-width:100%" title="' + t + '" loading="lazy"></iframe>';
  }
  function upd() {
    $('ehPL').hidden = W.value !== 'provider'; $('ehDL').hidden = W.value !== 'pad'; $('ehLL').hidden = W.value !== 'launch';
    var d = dims(), I = $('ehI');
    $('ehC').value = code(); I.width = d[0]; I.height = d[1]; I.src = '/embed/' + qs();
  }
  fetch('/embed/').then(function (r) { return r.text(); }).then(function (h) {
    var m = /id="emD">([^<]*)</.exec(h); if (m) data = JSON.parse(m[1]).l || [];
    var s = $('ehX'); data.forEach(function (l) { var o = document.createElement('option'); o.value = l.id; o.textContent = l.n + ' · ' + l.v; s.appendChild(o); });
    upd();
  }).catch(function () { upd(); });
  ['ehW', 'ehP', 'ehD', 'ehX', 'ehG', 'ehT', 'ehZ'].forEach(function (i) { $(i).addEventListener('change', upd); });
  $('ehB').addEventListener('click', function () {
    var t = $('ehC'); t.select();
    var ok = false; try { ok = navigator.clipboard ? (navigator.clipboard.writeText(t.value), true) : document.execCommand('copy'); } catch (e) { ok = false; }
    $('ehM').textContent = ok ? 'Copied' : 'Press Ctrl+C or Cmd+C to copy';
  });
  upd();
})();
