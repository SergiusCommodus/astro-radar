/* The interaction effects (docs/FX.md). F1 to F5 (press and hover, the sliding pill, folds, toasts, the ripple; fxb.css and fxb.js) are on for
   every visitor since Phase 21; F6 to F13 (fx.css and fx.js) stay behind the preview switch: ?fx=1 turns them on in this browser (kept as
   radar.fx), and data-fxon on <html> (data/config.json fx.on) makes them the default. ?fx=0 turns every effect off. Here because every page
   loads this file. */
(function () {
  var d = document.documentElement, v = null;
  try { var q = /[?&]fx=([01])(?:&|$)/.exec(location.search); if (q) localStorage.setItem('radar.fx', q[1]); v = localStorage.getItem('radar.fx'); } catch (e) {}
  if (v === '0') { d.classList.remove('fxb', 'fx', 'fx-intro'); return; }
  var all = v === '1' || d.hasAttribute('data-fxon');
  d.classList.add('fxb');
  if (all) d.classList.add('fx'); else d.classList.remove('fx', 'fx-intro');
  // fetched after the page's load event, once the fonts are in and the main thread is idle, so no file competes with the first paint or the
  // title's repaint when its font arrives (the hero's intro is inline on the main page). Measured at 4x CPU on a phone: started at load,
  // fxb.js's first layout reads held the title's paint back (Phase 21 R3, docs/FX.md)
  var add = function (n) {
    if (document.querySelector('script[src="/' + n + '.js"]')) return;
    var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/' + n + '.css'; document.head.appendChild(l);
    var s = document.createElement('script'); s.src = '/' + n + '.js'; s.async = false; document.head.appendChild(s);
  };
  var get = function () { add('fxb'); if (all) add('fx'); };
  var idle = function () {
    var later = function () { if (window.requestIdleCallback) requestIdleCallback(get, { timeout: 3000 }); else setTimeout(get, 300); };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(later, later); else later();
  };
  if (document.readyState === 'complete') idle(); else window.addEventListener('load', idle);
})();
/* Site search (Phase 13 M1). One small index (search.json, or es/search.json for the Spanish pages) is fetched only when the box opens; nothing
   leaves the page. A dialog on every page, or inline on /search/. Type to filter, arrows and Enter, Escape closes; focus goes back to the opener. */
(function () {
  'use strict';
  var ES = document.documentElement.lang === 'es';
  var T = ES ? { ph: 'Buscar lanzamientos, lugares, cursos', lbl: 'Buscar', none: 'Sin resultados para', x: 'Cerrar', load: 'No se pudo cargar la búsqueda. Inténtalo de nuevo.', hint: 'Escribe para buscar, o elige uno de estos.' }
    : { ph: 'Search launches, places, courses', lbl: 'Search', none: 'No results for', x: 'Close', load: 'Search could not load. Try again.', hint: 'Type to search, or pick one of these.' };
  var data = null, wait = null;
  function load() {
    return wait || (wait = fetch((ES ? '/es' : '') + '/search.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
      d.e.forEach(function (x) { x.n = norm(x[0] + ' ' + x[3]); });
      data = d; return d;
    }).catch(function (e) { wait = null; throw e; }));
  }
  function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function find(q) {
    var t = norm(q).split(/\s+/).filter(Boolean), out = [];
    data.e.forEach(function (x, i) {
      var s = 0;
      for (var k = 0; k < t.length; k++) {
        var at = x.n.indexOf(t[k]);
        if (at < 0) return;
        s += at === 0 || x.n.charAt(at - 1) === ' ' ? 2 : 1;
      }
      out.push([s, i, x]);
    });
    out.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
    return out.map(function (o) { return o[2]; });
  }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  // builds the box in a root element; returns {input, focus}
  function build(root, onGo) {
    var form = el('div', 'sx-box'), input = el('input', 'sx-in'), list = el('div', 'sx-list'), live = el('p', 'sr'), cur = -1, opts = [];
    input.type = 'text'; input.setAttribute('enterkeyhint', 'search'); input.placeholder = T.ph; input.setAttribute('aria-label', T.lbl); input.autocomplete = 'off'; input.spellcheck = false;
    input.setAttribute('role', 'combobox'); input.setAttribute('aria-expanded', 'false'); input.setAttribute('aria-controls', 'sxList'); input.setAttribute('aria-autocomplete', 'list');
    list.id = 'sxList'; list.setAttribute('role', 'listbox'); list.setAttribute('aria-label', T.lbl);
    live.setAttribute('role', 'status'); live.setAttribute('aria-live', 'polite');
    form.appendChild(input); root.appendChild(form); root.appendChild(live); root.appendChild(list);
    function mark(n) {
      if (cur >= 0 && opts[cur]) { opts[cur].classList.remove('on'); opts[cur].setAttribute('aria-selected', 'false'); }
      cur = n;
      if (cur >= 0 && opts[cur]) { opts[cur].classList.add('on'); opts[cur].setAttribute('aria-selected', 'true'); input.setAttribute('aria-activedescendant', opts[cur].id); opts[cur].scrollIntoView({ block: 'nearest' }); }
      else input.removeAttribute('aria-activedescendant');
    }
    function draw() {
      var q = input.value.trim(), res = q ? find(q) : [], per = q ? 8 : 4, by = {}, n = 0;
      list.textContent = ''; opts = []; cur = -1;
      if (!q) { data.e.forEach(function (x) { if (x[2] < 4) (by[x[2]] = by[x[2]] || []).push(x); }); }
      else res.forEach(function (x) { (by[x[2]] = by[x[2]] || []).push(x); });
      data.g.forEach(function (g, gi) {
        var a = (by[gi] || []).slice(0, per);
        if (!a.length) return;
        var h = el('p', 'sx-h', g); h.setAttribute('role', 'presentation'); list.appendChild(h);
        a.forEach(function (x) {
          var o = el('a', 'sx-o'); o.href = x[1]; o.id = 'sxo' + n++; o.setAttribute('role', 'option'); o.setAttribute('aria-selected', 'false');
          o.appendChild(el('span', 'sx-t', x[0])); o.appendChild(el('span', 'sx-k', x[3]));
          o.addEventListener('click', function () { if (onGo) onGo(); });
          list.appendChild(o); opts.push(o);
        });
      });
      input.setAttribute('aria-expanded', opts.length ? 'true' : 'false');
      if (q && !opts.length) { list.appendChild(el('p', 'sx-none', T.none + ' “' + q + '”')); live.textContent = T.none + ' ' + q; }
      else if (!q) { live.textContent = T.hint; } else { live.textContent = opts.length + (ES ? ' resultados' : ' results'); }
    }
    input.addEventListener('input', draw);
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); if (opts.length) mark((cur + 1) % opts.length); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (opts.length) mark(cur <= 0 ? opts.length - 1 : cur - 1); }
      else if (e.key === 'Enter') { var t = opts[cur >= 0 ? cur : 0]; if (t) { e.preventDefault(); if (onGo) onGo(); location.href = t.href; } }
    });
    return { input: input, start: function (q) { input.value = q || ''; draw(); }, redraw: draw };
  }
  function css() {
    if (document.getElementById('sxCss')) return;
    var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/search.css'; l.id = 'sxCss'; document.head.appendChild(l);
  }
  var dlg = null, box = null, opener = null;
  function open(from) {
    opener = from || document.activeElement;
    css();
    if (!dlg) {
      dlg = document.createElement('dialog'); dlg.className = 'sx-dlg'; dlg.setAttribute('aria-label', T.lbl);
      var top = el('div', 'sx-top'), x = el('button', 'sx-x', T.x); x.type = 'button';
      x.addEventListener('click', function () { dlg.close(); });
      var body = el('div', 'sx-body'); top.appendChild(body); top.appendChild(x); dlg.appendChild(top);
      box = { root: body, ui: null };
      dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
      dlg.addEventListener('close', function () { if (opener && opener.focus) opener.focus(); });
      document.body.appendChild(dlg);
    }
    dlg.showModal();
    load().then(function () {
      if (!box.ui) box.ui = build(box.root, function () { dlg.close(); });
      box.ui.start(''); box.ui.input.focus();
    }, function () { if (!box.root.firstChild) box.root.appendChild(el('p', 'sx-none', T.load)); });
  }
  function inline(root) {
    css();
    load().then(function () {
      var ui = build(root, null), q = new URLSearchParams(location.search).get('q') || '';
      ui.start(q); ui.input.focus();
    }, function () { root.appendChild(el('p', 'sx-none', T.load)); });
  }
  // Escape folds an open menu of the header or the phone's bar (plain details elements; this script is on every page) and puts focus back on
  // its summary; a dialog open over it (this search, the alerts sheet) takes the Escape itself
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || document.querySelector('dialog[open]')) return;
    var ds = document.querySelectorAll('details.tmore[open], details.tb-more[open]');
    for (var i = 0; i < ds.length; i++) { var d = ds[i], had = d.contains(document.activeElement); d.open = false; if (had) d.querySelector('summary').focus(); }
  });
  var page = document.getElementById('srchPage');
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a.srch, a.srch-m');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    if (page) { e.preventDefault(); var i = page.querySelector('input'); if (i) i.focus(); return; }
    if (typeof HTMLDialogElement !== 'function') return;
    e.preventDefault();
    var more = a.closest('details'); if (more) more.open = false;
    open(more ? more.querySelector('summary') : a);
  });
  if (page) { page.textContent = ''; inline(page); }
})();
