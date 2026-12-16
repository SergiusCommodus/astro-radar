/* The Spanish site in the browser (es_site.py writes it to dist/es.js with the words of data/es.json in place of __ES__): the build turns
   every page's own text into Spanish; this turns what the page's scripts write later (the countdown, Look Up, the rows, night mode, the
   log) as they write it, with the same table, and shows dates and times in Spanish. It is the first deferred script on an /es/ page, so it
   runs before the page's own. Names and text the site shows in English as its source wrote it (lang="en") are left alone. */
(function () {
  'use strict';
  var ES = __ES__, LOC = 'es-US', PAGES = __PAGES__;
  // dates, times and numbers: the browser's own Spanish (es-US: 12 hour clock with a. m. and p. m., as in the United States)
  function wrap(o, m) {
    var f = o[m];
    if (!f) return;
    o[m] = function (l, opt) { return f.call(this, l === undefined || l === null || /^en\b/.test(String(l)) ? LOC : l, opt); };
  }
  wrap(Date.prototype, 'toLocaleDateString'); wrap(Date.prototype, 'toLocaleTimeString'); wrap(Date.prototype, 'toLocaleString');
  wrap(Number.prototype, 'toLocaleString');
  var DTF = Intl.DateTimeFormat;
  try {
    var NDTF = function (l, opt) { return new DTF(l === undefined || /^en\b/.test(String(l)) ? LOC : l, opt); };
    NDTF.prototype = DTF.prototype; NDTF.supportedLocalesOf = DTF.supportedLocalesOf;
    Intl.DateTimeFormat = NDTF;
  } catch (e) {}

  var exact = {}, pats = [], words = ES.words || {};
  function norm(s) { return String(s).replace(/\s+/g, ' ').trim(); }
  Object.keys(ES.exact || {}).forEach(function (k) { exact[norm(k)] = ES.exact[k]; });
  Object.keys(words).forEach(function (k) { var w = {}; Object.keys(words[k]).forEach(function (a) { w[norm(a)] = words[k][a]; }); words[k] = w; });
  (ES.patterns || []).forEach(function (p) {
    var names = [], src = p[0].replace(/\(\?P<(\w+)>/g, function (m, n) { names.push(n); return '('; });
    try { pats.push({ rx: new RegExp('^' + src + '$'), names: names, t: p[1] }); } catch (e) {}
  });
  var SPANISH = {};   // what we wrote, so a text already in Spanish is never looked up again
  function part(n, v) {
    var b = n.replace(/\d+$/, '');
    if (words[b]) return words[b][norm(v)] || v;
    if (b === 't') return tr(v) || v;
    if (b === 'time') return String(v).replace(/\s*\b(AM|PM|a\.m\.|p\.m\.)/g, function (x, y) { return y.charAt(0) === 'A' || y.charAt(0) === 'a' ? ' a. m.' : ' p. m.'; });
    return v;
  }
  function tr(s) {
    var k = norm(s);
    if (!k || SPANISH[k] || !/[A-Za-z]{2}/.test(k)) return null;
    if (Object.prototype.hasOwnProperty.call(exact, k)) return exact[k];
    for (var i = 0; i < pats.length; i++) {
      var m = pats[i].rx.exec(k);
      if (m) {
        var g = {};
        pats[i].names.forEach(function (n, j) { if (m[j + 1] !== undefined) g[n] = part(n, m[j + 1]); });
        return pats[i].t.replace(/\{(\w+)\}/g, function (x, n) { return g[n] != null ? g[n] : ''; });
      }
    }
    return null;
  }
  window.ES_tr = tr;
  function skip(n) {
    for (var e = n.nodeType === 1 ? n : n.parentNode; e && e.nodeType === 1; e = e.parentNode) {
      var t = e.tagName;
      if (t === 'SCRIPT' || t === 'STYLE' || t === 'TEXTAREA' || t === 'CODE') return true;
      if (e.getAttribute('lang') === 'en' || e.getAttribute('translate') === 'no') return true;
      if (t === 'HTML') return false;
    }
    return false;
  }
  function text(n) {
    var v = n.nodeValue;
    if (!v || !/[A-Za-z]{2}/.test(v) || skip(n)) return;
    var t = tr(v);
    if (t == null) return;
    var a = v.match(/^\s*/)[0], b = v.match(/\s*$/)[0];
    SPANISH[norm(t)] = 1;
    if (n.nodeValue !== a + t + b) n.nodeValue = a + t + b;
  }
  var ATTRS = ['title', 'alt', 'aria-label', 'placeholder', 'data-label'];
  function link(a) {
    var h = a.getAttribute('href');
    if (!h || h.charAt(0) !== '/' || h.indexOf('/es/') === 0 || h.charAt(1) === '/') return;
    if (/\.[A-Za-z0-9]{2,5}$/.test(h.split(/[?#]/)[0])) return;   // a file (launch.ics, share.jpg) is shared with the English site
    var top = h.slice(1).split(/[/?#]/)[0];
    if (top === '' || PAGES.indexOf(top) >= 0) a.setAttribute('href', '/es' + h);
  }
  function el(e) {
    if (skip(e)) return;
    for (var i = 0; i < ATTRS.length; i++) {
      var v = e.getAttribute(ATTRS[i]);
      if (v && /[A-Za-z]{2}/.test(v)) { var t = tr(v); if (t != null && t !== v) { SPANISH[norm(t)] = 1; e.setAttribute(ATTRS[i], t); } }
    }
    if (e.tagName === 'A') link(e);
  }
  function walk(r) {
    if (r.nodeType === 3) { text(r); return; }
    if (r.nodeType !== 1) return;
    el(r);
    var w = document.createTreeWalker(r, 5, null), n;   // elements and text
    while ((n = w.nextNode())) { if (n.nodeType === 3) text(n); else el(n); }
  }
  walk(document.documentElement);
  new MutationObserver(function (ms) {
    for (var i = 0; i < ms.length; i++) {
      var m = ms[i];
      if (m.type === 'characterData') text(m.target);
      else if (m.type === 'attributes') { if (m.target.nodeType === 1) el(m.target); }
      else for (var j = 0; j < m.addedNodes.length; j++) walk(m.addedNodes[j]);
    }
  }).observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS.concat(['href']) });
})();
