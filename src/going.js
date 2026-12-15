/* Why does the sound come late (Phase 16 B4, /going/): the visitor types how far they will stand from the pad, in miles, and the page says how long after
   they see liftoff they will hear it, from the speed of sound the model uses (343 metres a second). Nothing is kept or sent. */
(function () {
  'use strict';
  var inp = document.getElementById('gdMi'), out = document.getElementById('gdOut');
  if (!inp || !out) return;
  inp.addEventListener('input', function () {
    var mi = parseFloat(inp.value);
    if (!(mi > 0 && mi <= 200)) { out.textContent = ''; return; }
    var s = Math.round(mi * 1609.344 / 343);
    out.textContent = 'From ' + (mi % 1 ? mi.toFixed(1) : String(mi)) + ' ' + (mi === 1 ? 'mile' : 'miles') + ', the sound arrives about ' + s + ' seconds after you see liftoff.';
  });
})();
