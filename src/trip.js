/* Leave by (Phase 16 B1): on an upcoming launch page's Plan your trip, the visitor types how many minutes the drive takes and the page says when to
   leave: the arrive by time (two hours before liftoff, from the page) minus those minutes. Nothing is assumed: with no number typed there is no
   leave by time, no routing service is asked and no location is read. The number is kept only in this browser (radar.trip, local storage) so the
   next launch page has it. Times are in the visitor's own zone. */
(function () {
  'use strict';
  var host = document.getElementById('leaveBy');
  if (!host) return;
  var arrive = new Date(host.getAttribute('data-arrive') || '');
  if (isNaN(arrive.getTime())) return;
  var KEY = 'radar.trip';
  var saved = '';
  try { saved = localStorage.getItem(KEY) || ''; } catch (e) { saved = ''; }
  host.innerHTML = '<label for="lbMin">How long is your drive, in minutes?</label>' +
    '<input id="lbMin" type="number" inputmode="numeric" min="1" max="1440" step="1" autocomplete="off">' +
    '<p id="lbOut" class="lb-out" aria-live="polite"></p>' +
    '<p class="lb-note">Your own number, kept only in this browser. Add time for traffic and parking: roads near the pads fill before liftoff.</p>';
  var inp = document.getElementById('lbMin'), out = document.getElementById('lbOut');
  function fmt(d) { return d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }); }
  function show() {
    var n = parseInt(inp.value, 10);
    if (!(n >= 1 && n <= 1440)) { out.textContent = ''; return; }
    var leave = new Date(arrive.getTime() - n * 60000);
    out.textContent = 'Leave by ' + fmt(leave) + ' to arrive by ' + fmt(arrive) + '.';
  }
  if (/^\d{1,4}$/.test(saved)) inp.value = saved;
  inp.addEventListener('input', function () {
    var n = parseInt(inp.value, 10);
    try { if (n >= 1 && n <= 1440) localStorage.setItem(KEY, String(n)); else localStorage.removeItem(KEY); } catch (e) { /* storage may be off */ }
    show();
  });
  show();

  /* Keep this plan on my phone (Phase 16 B2): the visitor's tap saves this launch page and its region guide (the place cards, parking and fees)
     into the browser's own cache radar-plans, so the plan reads with no signal at the beach (sw.js answers from it when the network fails).
     At most three launches are kept, the oldest goes first, a plan is dropped six hours after liftoff and Remove takes it out at once. */
  if (!window.caches || !/^(https:|http:\/\/(localhost|127\.0\.0\.1))/.test(location.protocol + '//' + location.hostname)) return;
  var NAME = 'radar-plans', MAXL = 3, until = arrive.getTime() + 8 * 3600000;   // arrive is 2 h before liftoff, so this is 6 h after it
  var guide = (document.querySelector('.trip-more a') || {}).href || '';
  var here = location.origin + location.pathname;
  var box = document.createElement('div'); box.className = 'lb';
  box.innerHTML = '<button type="button" id="kpBtn" class="lb-btn"></button><p class="lb-note" id="kpNote"></p>';
  host.parentNode.insertBefore(box, host.nextSibling);
  var btn = document.getElementById('kpBtn'), note = document.getElementById('kpNote');
  function list() { return caches.open(NAME).then(function (c) { return c.keys().then(function (ks) { return { c: c, ks: ks }; }); }); }
  function paint() {
    caches.open(NAME).then(function (c) { return c.match(here); }).then(function (m) {
      if (m) {
        btn.textContent = 'Remove the saved plan'; btn.setAttribute('data-kept', '1');
        note.textContent = 'Kept on this phone. Times can change: open the page with a signal to refresh it.';
      } else {
        btn.textContent = 'Keep this plan on my phone'; btn.removeAttribute('data-kept');
        note.textContent = 'Saves this page and its place guide to read with no signal. Up to three launches; each goes six hours after liftoff.';
      }
    }).catch(function () { box.hidden = true; });
  }
  function drop() {   // expired plans go, then the oldest launches past the limit (a launch's pages carry the same X-Plan-Until)
    return list().then(function (o) {
      return Promise.all(o.ks.map(function (k) { return o.c.match(k).then(function (m) { return { k: k, u: m ? Number(m.headers.get('X-Plan-Until')) || 0 : 0, s: m ? Number(m.headers.get('X-Plan-Saved')) || 0 : 0, l: m ? m.headers.get('X-Plan-Launch') || '' : '' }; }); })).then(function (it) {
        var live = it.filter(function (x) { if (x.u && x.u < Date.now()) { o.c.delete(x.k); return false; } return true; });
        var ids = []; live.sort(function (a, b) { return b.s - a.s; }).forEach(function (x) { if (ids.indexOf(x.l) < 0) ids.push(x.l); });
        var keep = ids.slice(0, MAXL); live.forEach(function (x) { if (keep.indexOf(x.l) < 0) o.c.delete(x.k); });
      });
    });
  }
  btn.addEventListener('click', function () {
    caches.open(NAME).then(function (c) {
      if (btn.getAttribute('data-kept')) return Promise.all([c.delete(here), guide ? c.delete(guide) : 0]);
      btn.disabled = true; btn.textContent = 'Saving';
      var save = function (u) {
        return fetch(u, { cache: 'no-cache' }).then(function (r) {
          if (!r.ok) throw new Error('not saved');
          return r.blob().then(function (b) {
            var h = new Headers(r.headers); h.set('X-Plan-Until', String(until)); h.set('X-Plan-Saved', String(Date.now())); h.set('X-Plan-Launch', here);
            return c.put(u, new Response(b, { status: 200, headers: h }));
          });
        });
      };
      return save(here).then(function () { return guide ? save(guide).catch(function () {}) : 0; }).then(drop).catch(function () { note.textContent = 'Could not save it. Try again with a signal.'; });
    }).then(function () { btn.disabled = false; paint(); });
  });
  drop().then(paint);
  // with no signal the page is the kept copy (sw.js): say so, in the page's own words, and never pass it off as live
  var say = function () {
    var off = document.createElement('p'); off.className = 'lb-note'; off.setAttribute('role', 'status');
    off.textContent = 'You are offline, so this is the copy you kept. Launch times may have changed.'; box.appendChild(off);
  };
  if (navigator.onLine === false) say(); else fetch(here, { method: 'HEAD', cache: 'no-store' }).catch(say);
})();
