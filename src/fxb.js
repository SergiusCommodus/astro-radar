/* Phase 21 R3: the phone safe effects, on for every visitor (docs/FX.md): F1 press and hover, F2 the sliding pill, F3 folds, F4 toasts with
   Undo, F5 the ripple. search.js loads this file and fxb.css after the page has loaded, unless the visitor turned the effects off (?fx=0, kept
   as radar.fx). Our own small script, no library. Motion uses transform and opacity, nothing runs per frame, the hover parts need a fine pointer
   that can hover, and reduced motion turns the motion off (the toast stack and its Undo stay, since they are how a message is read). */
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
    if (kind) { var b = D.createElement('b'); b.className = 'tk tk-' + kind; b.textContent = kind === 'more' ? (ES ? 'Novedades' : 'Updates') : kind; txt.appendChild(b); txt.appendChild(D.createTextNode(' ')); }   // a space, as #toast has: a screen reader reads "scrub Atlas V", not "scrubAtlas V"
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

  /* F2: the sliding pill. One per group; it copies the chosen item's own fill, then the item's fill is cleared (fxb.css) */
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

  /* F3: folds animate (CSS) when nothing in them is a floating panel; the About FAQ is plain content (one open at a time by its name) */
  function folds() {
    $$('details').forEach(function (d) {
      if (d.closest('.tabbar,.nav,header.top') || d.classList.contains('fx-fold')) return;
      var floats = $$(':scope>:not(summary)', d).some(function (c) { var p = getComputedStyle(c).position; return p === 'absolute' || p === 'fixed'; });
      if (!floats) d.classList.add('fx-fold');
    });
  }

  function go() {
    pills(); folds();
    FX.ready = true;   // the pills and folds are in place (tests wait for it before they measure the page)
    // the main page writes its filter after boot: try the pills once more when it has finished
    if (!window.__ok && D.getElementById('pfilter')) { var n = 0, t = setInterval(function () { if (window.__ok || ++n > 40) { clearInterval(t); pills(); } }, 250); }
  }
  // start once fxb.css applies (search.js adds it just before this file), so the pill measures the items as styled
  var css = D.querySelector('link[href="/fxb.css"]');
  if (css && !css.sheet) css.addEventListener('load', function () { setTimeout(go, 0); }); else if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', go); else go();
})();
