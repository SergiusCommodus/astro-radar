/* Phase 20: interaction effects behind the preview switch (docs/FX.md). search.js loads this file and fx.css only when the switch is on
   (?fx=1 kept as radar.fx, or data-fxon from the build); with the switch off neither is fetched. Our own small script, no library.
   Motion uses transform and opacity, nothing runs per frame unless the pointer moves, every pointer effect needs a fine pointer that can
   hover, and reduced motion turns the motion off (the toast stack and its Undo stay, since they are how a message is read). */
(function () {
  'use strict';
  if (window.FX) return;
  var D = document, H = D.documentElement, ES = H.lang === 'es';
  var mm = function (q) { return window.matchMedia && window.matchMedia(q).matches; };
  var CALM = mm('(prefers-reduced-motion: reduce)');
  var FINE = mm('(hover: hover) and (pointer: fine)');
  var $$ = function (s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); };
  var raf = window.requestAnimationFrame || function (f) { return setTimeout(f, 16); };
  var FX = window.FX = { calm: CALM, fine: FINE };

  /* F4: one toast stack in a polite live region; app.js and logbook.js call FX.toast when it exists */
  var stack = null;
  function region() {
    if (stack) return stack;
    stack = D.createElement('div'); stack.className = 'fx-toasts'; stack.setAttribute('role', 'status'); stack.setAttribute('aria-live', 'polite');
    D.body.appendChild(stack); return stack;
  }
  // made now, empty, so a screen reader is already watching it when the first message arrives
  if (D.body) region(); else D.addEventListener('DOMContentLoaded', region);
  FX.toast = function (msg, ms, undo, kind) {
    var s = region(), t = D.createElement('div'); t.className = 'fx-t';
    var txt = D.createElement('span');
    if (kind) { var b = D.createElement('b'); b.className = 'tk tk-' + kind; b.textContent = kind === 'more' ? (ES ? 'Novedades' : 'Updates') : kind; txt.appendChild(b); }
    txt.appendChild(D.createTextNode(msg)); t.appendChild(txt);
    var gone = false, h, wait = Math.max(typeof undo === 'function' ? 5000 : 2600, ms || 0);
    function leave() { if (gone) return; gone = true; clearTimeout(h); t.classList.add('out'); setTimeout(function () { t.remove(); }, CALM ? 0 : 260); }
    // the clock stops while the pointer or the keyboard is on the toast, so Undo can be reached
    function hold() { clearTimeout(h); }
    function go() { if (!gone && !t.matches(':hover') && !t.contains(D.activeElement)) { clearTimeout(h); h = setTimeout(leave, 2000); } }
    t.addEventListener('pointerenter', hold); t.addEventListener('focusin', hold);
    t.addEventListener('pointerleave', go); t.addEventListener('focusout', function () { setTimeout(go, 0); });
    if (typeof undo === 'function') {
      var u = D.createElement('button'); u.type = 'button'; u.textContent = ES ? 'Deshacer' : 'Undo';
      u.addEventListener('click', function () { leave(); try { undo(); } catch (e) {} });
      t.appendChild(u);
    }
    while (s.children.length >= 3) s.firstChild.remove();
    s.appendChild(t);
    h = setTimeout(leave, wait);
    return t;
  };

  /* F5: a ripple from the press point, drawn on a fixed layer over the control so the control itself is untouched */
  if (!CALM) D.addEventListener('pointerdown', function (e) {
    if (e.button) return;
    var el = e.target.closest && e.target.closest('.btn,button,.pf-chip,.sw2 a');
    if (!el || el.closest('.tabbar,.fx-toasts') || el.disabled) return;
    var r = el.getBoundingClientRect(); if (!r.width) return;
    var w = D.createElement('span'); w.className = 'fx-rw';
    w.style.left = r.left + 'px'; w.style.top = r.top + 'px'; w.style.width = r.width + 'px'; w.style.height = r.height + 'px';
    w.style.borderRadius = getComputedStyle(el).borderRadius;
    var d = 2 * Math.max(Math.hypot(e.clientX - r.left, e.clientY - r.top), Math.hypot(r.right - e.clientX, r.bottom - e.clientY));
    var c = D.createElement('span'); c.className = 'fx-rip';
    c.style.width = c.style.height = d + 'px'; c.style.left = (e.clientX - r.left - d / 2) + 'px'; c.style.top = (e.clientY - r.top - d / 2) + 'px';
    w.appendChild(c); D.body.appendChild(w);
    setTimeout(function () { w.remove(); }, 700);
  }, { passive: true });

  /* F1: the secondary buttons' wipe, a layer added on the first hover (the button keeps its own background) */
  if (FINE && !CALM) D.addEventListener('pointerover', function (e) {
    var b = e.target.closest && e.target.closest('.btn:not(.btn-solid):not(.pri)');
    if (!b || b.classList.contains('fx-wiped') || b.closest('.hero-actions.is-live') && b.id === 'heroRemind') return;
    if (getComputedStyle(b).position === 'static') b.style.position = 'relative';
    var w = D.createElement('span'); w.className = 'fx-wipe'; w.setAttribute('aria-hidden', 'true'); b.appendChild(w);
    void w.offsetWidth; b.classList.add('fx-wiped');
  }, { passive: true });

  /* F2: the sliding pill. One per group; it copies the chosen item's own fill, then the item's fill is cleared (fx.css) */
  function pill(box, items, isCur) {
    if (!box || box.fxPill) return;
    var p = D.createElement('span'); p.className = 'fx-pill'; p.setAttribute('aria-hidden', 'true');
    box.fxPill = p; box.classList.add('fx-pill-on');
    var styled = false, last = null, own = false;
    function cur() { var a = $$(items, box).filter(function (x) { return isCur(x) && x.offsetWidth; }); return a[0] || null; }
    function place(anim, to) {
      if (p.parentNode !== box) box.appendChild(p);
      var c = to || cur();
      $$('.fx-cur', box).forEach(function (x) { if (x !== c) x.classList.remove('fx-cur'); });
      if (!c) { p.classList.remove('ready'); last = null; return; }
      if (!styled) {
        var cs = getComputedStyle(c), bg = cs.backgroundColor;
        if (bg && bg !== 'transparent' && !/rgba\(.*,\s*0\)$/.test(bg)) { p.style.background = bg; own = true; }
        p.style.borderRadius = cs.borderRadius !== '0px' ? cs.borderRadius : '10px';
        styled = true;
      }
      c.classList.add('fx-cur');
      var x = c.offsetLeft, y = c.offsetTop, w = c.offsetWidth, h = c.offsetHeight;
      // an item with no fill of its own (the top bar's links) gets room around its words, at most 36 px tall
      if (!own) { var hh = Math.min(h, 36); x -= 12; w += 24; y += (h - hh) / 2; h = hh; }
      if (!anim || !last) p.classList.remove('ready');
      p.style.width = w + 'px'; p.style.height = h + 'px'; p.style.transform = 'translate(' + x + 'px,' + y + 'px)';
      last = c;
      if (!p.classList.contains('ready')) { void p.offsetWidth; p.classList.add('ready'); }
    }
    place(false);
    var q = 0;
    new MutationObserver(function () { if (q) return; q = 1; raf(function () { q = 0; place(true); }); })
      .observe(box, { subtree: true, childList: true, attributes: true, attributeFilter: ['aria-current', 'aria-pressed', 'aria-selected'] });
    window.addEventListener('resize', function () { place(false); });
    // a link to another page: move the pill on the press, before the next page loads (not for a new tab or window)
    box.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
      var a = e.target.closest('a'); if (!a || $$(items, box).indexOf(a) < 0 || a.target === '_blank' || a.dataset.tab) return;
      if ((a.getAttribute('href') || '#').charAt(0) !== '#') place(true, a);
    });
  }
  function pills() {
    var curA = function (x) { return x.hasAttribute('aria-current'); };
    $$('.nav-links,.tnav').forEach(function (n) { pill(n, ':scope>a', curA); });
    $$('.sw2').forEach(function (n) { pill(n, 'a', curA); });
    $$('.tabbar-in').forEach(function (n) { pill(n, 'a.ptab', curA); });
    var pf = D.getElementById('pfilter');
    if (pf) pill(pf, '.pf-chip', function (x) { return x.getAttribute('aria-pressed') === 'true'; });
  }

  /* F3: folds animate (CSS) when nothing in them is a floating panel; the About FAQ is shown by fx.css */
  function folds() {
    $$('details').forEach(function (d) {
      if (d.closest('.tabbar,.nav,header.top') || d.classList.contains('fx-fold')) return;
      var floats = $$(':scope>:not(summary)', d).some(function (c) { var p = getComputedStyle(c).position; return p === 'absolute' || p === 'fixed'; });
      if (!floats) d.classList.add('fx-fold');
    });
  }

  /* F6: the magnetic main button (desktop) */
  // every solid hero button (Watch while live, Remind before), since the main page shows one and hides the other
  function magnet() { $$('.hero-actions .btn-solid').forEach(mag); }
  // moved with the Web Animations API, not the style attribute: an attribute written every frame made the hero's :has() rules restyle
  // the whole hero each move (about 4 s of main thread in a 3 s sweep at 4x CPU, docs/FX.md)
  var SPRING = 'cubic-bezier(.22,1,.36,1)';
  function kf(p, v) { var o = {}; o[p] = v; return o; }
  function holdP(el, a, p, v) { if (a) { a.effect.setKeyframes([kf(p, v)]); return a; } return el.animate([kf(p, v)], { duration: 1, fill: 'forwards' }); }
  function backP(el, a, p, v, to, ms) { if (!a) return null; a.cancel(); el.animate([kf(p, v), kf(p, to)], { duration: ms, easing: SPRING }); return null; }
  function mag(b) {
    if (b.fxMag || !b.animate) return; b.fxMag = 1; b.classList.add('fx-mag');
    var l = b.querySelector('.w-main,span'); if (l) l.classList.add('fx-mag-l');
    var q = 0, ev = null, ab = null, al = null, vb = '0px -3px', vl = '0px 0px';
    function hold(el, a, v) { return holdP(el, a, 'translate', v); }
    function back(el, a, v, to) { return backP(el, a, 'translate', v, to, 400); }
    b.addEventListener('pointermove', function (e) {
      ev = e; if (q) return; q = 1;
      raf(function () {
        q = 0; var r = b.getBoundingClientRect(), dx = ev.clientX - (r.left + r.width / 2), dy = ev.clientY - (r.top + r.height / 2);
        vb = (dx * 0.35).toFixed(1) + 'px ' + (dy * 0.35 - 3).toFixed(1) + 'px'; ab = hold(b, ab, vb);
        if (l) { vl = (dx * 0.18).toFixed(1) + 'px ' + (dy * 0.18).toFixed(1) + 'px'; al = hold(l, al, vl); }
      });
    });
    b.addEventListener('pointerleave', function () { ab = back(b, ab, vb, '0px 0px'); if (l) al = back(l, al, vl, '0px 0px'); });
  }

  /* F7: spotlight borders; F8: tilt on the Academy catalog. One pointermove listener per grid, once a frame: every rect is read first, then
     only the cards within reach of the light are written, and the light's place goes on the card's two small layers, not the card (a custom
     property on the card would restyle its whole picture). The light is a soft disc drawn once and moved with a transform inside a clipped
     layer (the ring's is masked to its 1 px edge), so a move repaints nothing. The first try wrote all 41 Academy cards each move and
     repainted their gradients: 11 s of main thread in a 3 s sweep at 4x CPU (docs/FX.md). */
  var REACH = 200;
  function spot(gridSel, cardSel, tilt) {
    $$(gridSel).forEach(function (g) {
      if (g.fxSpot || !g.animate) return; g.fxSpot = 1; g.classList.add('fx-spot-grid');
      var cards = $$(cardSel, g).map(function (c) {
        c.classList.add('fx-spot-card');
        var blobs = ['fx-ring', 'fx-glow'].map(function (k) {
          var l = D.createElement('span'); l.className = k; l.setAttribute('aria-hidden', 'true');
          var d = D.createElement('span'); d.className = 'fx-blob'; l.appendChild(d); c.appendChild(l); return d;
        });
        if (tilt) c.classList.add('fx-tilt');
        return { c: c, blobs: blobs, an: [], near: false, ta: null, tv: 'none' };
      });
      var q = 0, ev = null, on = null;
      // animations, not style attributes: an attribute written every frame restyles far more than the layer (see the magnet above)
      function put(k, x, y) { var v = 'translate(' + x + 'px,' + y + 'px)'; k.blobs.forEach(function (d, i) { k.an[i] = holdP(d, k.an[i], 'transform', v); }); }
      g.addEventListener('pointermove', function (e) {
        ev = e; if (q) return; q = 1;
        raf(function () {
          q = 0; var rs = cards.map(function (k) { return k.c.getBoundingClientRect(); }), hit = null;
          cards.forEach(function (k, i) {
            var r = rs[i], x = Math.round(ev.clientX - r.left), y = Math.round(ev.clientY - r.top);
            var dx = Math.max(r.left - ev.clientX, 0, ev.clientX - r.right), dy = Math.max(r.top - ev.clientY, 0, ev.clientY - r.bottom);
            var near = dx * dx + dy * dy < REACH * REACH;
            if (near) put(k, x, y);
            if (near !== k.near) { k.near = near; k.c.classList.toggle('fx-near', near); }
            if (tilt && dx === 0 && dy === 0) hit = { k: k, r: r, x: x, y: y };
          });
          if (!tilt) return;
          if (on && (!hit || hit.k !== on)) reset(on);
          if (hit) {
            var c = hit.k.c, px = hit.x / hit.r.width - 0.5, py = hit.y / hit.r.height - 0.5;
            if (on !== hit.k) c.classList.add('fx-in');
            hit.k.tv = 'perspective(800px) rotateX(' + (-py * 22).toFixed(2) + 'deg) rotateY(' + (px * 22).toFixed(2) + 'deg) scale(1.03)';
            hit.k.ta = holdP(c, hit.k.ta, 'transform', hit.k.tv);
            on = hit.k;
          } else on = null;
        });
      });
      g.addEventListener('pointerleave', function () { if (on) reset(on); on = null; cards.forEach(function (k) { if (k.near) { k.near = false; k.c.classList.remove('fx-near'); } }); });
      function reset(k) { k.c.classList.remove('fx-in'); k.ta = backP(k.c, k.ta, 'transform', k.tv, 'perspective(800px) rotateX(0deg) rotateY(0deg) scale(1)', 500); }
    });
  }

  /* F11 and F12: the shine on the LIVE word and the breathing glow on the main button; both run only in CSS, only while live */
  function live() {
    var b = D.getElementById('heroLive');
    if (b && !b.querySelector('.fx-shine-w')) {
      if (getComputedStyle(b).position === 'static') b.style.position = 'relative';
      var w = D.createElement('span'); w.className = 'fx-shine-w'; w.setAttribute('aria-hidden', 'true');
      var s = D.createElement('span'); s.className = 'fx-shine'; w.appendChild(s); b.appendChild(w);
    }
    var m = D.querySelector('.hero-actions .btn-solid');
    if (m && !m.querySelector('.fx-breathe')) {
      if (getComputedStyle(m).position === 'static') m.style.position = 'relative';
      var g = D.createElement('span'); g.className = 'fx-breathe'; g.setAttribute('aria-hidden', 'true'); m.appendChild(g);
    }
  }

  /* F13: the six steps of the first launch guide stack while the page scrolls (desktop) */
  function stackSteps() {
    var h = D.getElementById('first'); if (!h) return;
    var top = (D.querySelector('header.top') || { offsetHeight: 64 }).offsetHeight + 12, i = 0, el = h.nextElementSibling;
    while (el && el.matches('details.fold')) { el.classList.add('fx-stack'); el.style.top = (top + i * 14) + 'px'; el.style.zIndex = String(1 + i); i++; el = el.nextElementSibling; }
  }

  function go() {
    pills(); folds(); live();
    if (FINE && !CALM) { magnet(); spot('.ac-c-grid', ':scope>.ac-c', true); spot('.spots', ':scope>.spot'); spot('.lvgrid', ':scope>.lvc'); spot('ul.prov', ':scope>li'); stackSteps(); }
    // the main page writes its filter and hero after boot: try those once more when it has finished
    if (!window.__ok && D.getElementById('pfilter')) { var n = 0, t = setInterval(function () { if (window.__ok || ++n > 40) { clearInterval(t); pills(); live(); if (FINE && !CALM) magnet(); } }, 250); }
  }
  // start once fx.css applies (search.js adds it just before this file), so the pill measures the items as styled
  var css = D.querySelector('link[href="/fx.css"]');
  if (css && !css.sheet) css.addEventListener('load', function () { setTimeout(go, 0); }); else if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', go); else go();
})();
