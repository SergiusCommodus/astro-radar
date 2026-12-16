/* Satellites tonight (Phase 15 M6, satellites_page.py): the next visible passes of the stations in #satData over the saved ZIP code, worked out here with satellite.js and
   ORB.issPasses. The orbit data is in the page; nothing is fetched except the site's own ZIP table (only for a ZIP typed that is not the saved one), nothing is sent. */
(function () {
  'use strict';
  var dEl = document.getElementById('satData'), form = document.getElementById('stForm'), out = document.getElementById('stOut'), inp = document.getElementById('stZip');
  if (!dEl || !form || !out) return;
  var D; try { D = JSON.parse(dEl.textContent); } catch (e) { return; }
  var T = function (t) { return (window.ES_tr && window.ES_tr(t)) || t; };
  var DIRW = { N: 'north', NNE: 'north northeast', NE: 'northeast', ENE: 'east northeast', E: 'east', ESE: 'east southeast', SE: 'southeast', SSE: 'south southeast', S: 'south', SSW: 'south southwest', SW: 'southwest', WSW: 'west southwest', W: 'west', WNW: 'west northwest', NW: 'northwest', NNW: 'north northwest' };
  var ZP = null, Z = null, libs = null;
  function el(tag, cls, txt) { var x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; }
  function say(msg) { out.textContent = ''; out.appendChild(el('p', '', T(msg))); }
  function load(src) { return new Promise(function (ok, no) { var s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s); }); }
  function needLibs() { return libs || (libs = (window.satellite && window.ORB ? Promise.resolve() : load('/vendor/satellite.min.js').then(function () { return load('/model.js'); }))); }
  function undelta(s) { var o = [], p = 0, a = s.split(','); for (var i = 0; i < a.length; i++) { p += parseInt(a[i], 36); o.push(p); } return o; }
  function zips() {
    if (ZP) return ZP;
    ZP = fetch('/zips.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
      if (j.v === 2) { j.z = undelta(j.z).map(function (n) { return String(n).padStart(5, '0'); }).join(''); j.a = undelta(j.a); j.o = undelta(j.o); j.c = undelta(j.c); }
      Z = j; return j;
    });
    ZP.then(null, function () { ZP = null; });
    return ZP;
  }
  function find(code) { var lo = 0, hi = Z.a.length - 1; while (lo <= hi) { var m = (lo + hi) >> 1, v = Z.z.substr(m * 5, 5); if (v === code) return m; if (v < code) lo = m + 1; else hi = m - 1; } return -1; }
  function place(code) { return zips().then(function () { var i = find(code); if (i < 0) return null; return { zip: code, lat: Z.a[i] / 100, lon: Z.o[i] / 100, city: Z.n[Z.c[i]].split(',')[0] }; }); }
  function day(ms) {
    var d = new Date(ms), t = new Date(), s0 = new Date(t.getFullYear(), t.getMonth(), t.getDate()).getTime(), k = Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime() - s0) / 864e5);
    return k === 0 ? T('Today') : k === 1 ? T('Tomorrow') : d.toLocaleDateString(undefined, { weekday: 'long', month: 'short', day: 'numeric' });
  }
  function zone(ms) { try { return new Date(ms).toLocaleTimeString(undefined, { timeZoneName: 'short' }).split(' ').pop(); } catch (e) { return ''; } }
  function run(o) {
    say('Working out the passes…');
    needLibs().then(function () {
      var now = Date.now(), all = [], old = [];
      D.list.forEach(function (s) {
        if (now - Date.parse(s.epoch) > 10 * 864e5) { old.push(s.name); return; }
        var ps = []; try { ps = window.ORB.issPasses(window.satellite, s.tle, o.lat, o.lon, now, 72); } catch (e) { ps = []; }
        ps.filter(function (p) { return p.vis && p.end > now; }).forEach(function (p) { p.name = s.name; all.push(p); });
      });
      all.sort(function (a, b) { return a.tmax - b.tmax; });
      out.textContent = '';
      var where = o.city + ' ' + o.zip;
      if (!all.length) {
        out.appendChild(el('p', '', old.length === D.list.length ? T('The orbit data is more than ten days old, so no passes are shown.') : T('No visible passes in the next 3 days from') + ' ' + where + '. ' + T('An object has to be in sunlight while your sky is dark.')));
      } else {
        out.appendChild(el('p', '', T('Visible passes in the next 3 days from') + ' ' + where));
        var ul = el('ul', 'st-pass');
        all.slice(0, 8).forEach(function (p) {
          var li = el('li');
          li.appendChild(el('b', '', p.name));
          li.appendChild(el('span', '', day(p.tmax) + ', ' + new Date(p.tmax).toLocaleTimeString(undefined, { hour: 'numeric', minute: 'numeric' }) + ' ' + zone(p.tmax)));
          li.appendChild(el('span', '', T('Rises in the ' + DIRW[window.ORB.dir16(p.az0)] + ', sets in the ' + DIRW[window.ORB.dir16(p.az1)] + ', up to ' + Math.round(p.max) + '° high')));
          ul.appendChild(li);
        });
        out.appendChild(ul);
      }
      if (old.length && old.length < D.list.length) out.appendChild(el('p', 'note', old.join(', ') + ': ' + T('orbit data more than ten days old, not shown.')));
    }, function () { say('The calculation did not load. Try again.'); });
  }
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var code = (inp.value || '').replace(/\D/g, '');
    if (code.length === 9) code = code.slice(0, 5);   // a ZIP+4 is its first five digits
    if (!/^\d{5}$/.test(code)) { say('Enter a five digit US ZIP code.'); inp.focus(); return; }
    say('Looking up ' + code + '…');
    place(code).then(function (o) {
      if (!o) { say('That ZIP code is not in our table. Try a nearby one.'); return; }
      try { localStorage.setItem('radar.zip', JSON.stringify(code)); localStorage.setItem('radar.zipinfo', JSON.stringify({ zip: o.zip, lat: o.lat, lon: o.lon, city: o.city })); } catch (e) {}
      run(o);
    }, function () { say(navigator.onLine === false ? 'You are offline, so the ZIP table cannot load.' : 'The ZIP table did not load. Try again.'); });
  });
  var z; try { z = JSON.parse(localStorage.getItem('radar.zipinfo')); } catch (e) { z = null; }
  if (z && typeof z.lat === 'number' && typeof z.lon === 'number' && /^\d{5}$/.test(z.zip || '')) { inp.value = z.zip; run({ zip: z.zip, lat: z.lat, lon: z.lon, city: String(z.city || '').split(',')[0] }); }
})();
