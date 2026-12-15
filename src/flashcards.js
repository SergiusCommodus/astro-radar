/* Astro Academy flashcards (Phase 14 M6): a round of 10 words from the glossary, in this browser only.
   Review (Phase 16 C1): a card you say you knew comes back after 1, then 3, then 7, then 21 days; Again brings it back tomorrow. The schedule is a word, a step
   and a due day in radar.learn (rev), this browser only; "Due (N)" is a round of the words due today or earlier. No streak, level or score is kept.
   The words are in the page (#fcData); nothing is fetched or sent. "Only lessons I opened" reads the lessons this browser has opened
   (localStorage radar.learn, written by academy.js) and nothing else. Calm: no animation, the card swaps its face on a tap. */
(function () {
  'use strict';
  var data = document.getElementById('fcData'), app = document.getElementById('fcApp'), bar = document.getElementById('fcBar');
  if (!data || !app) return;
  var T = function (t) { return (window.ES_tr && window.ES_tr(t)) || t; };
  var all = [].map.call(data.children, function (li) { return { t: li.getAttribute('data-t'), l: li.getAttribute('data-l'), m: li.querySelector('span').textContent }; });
  var seen = {};
  try { var o = JSON.parse(localStorage.getItem('radar.learn') || '{}'); seen = (o && o.seen && typeof o.seen === 'object') ? o.seen : {}; } catch (e) {}
  var GAPS = [1, 3, 7, 21], rev = {};
  function day(add) { var d = new Date(); d.setDate(d.getDate() + add); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function readRev() {
    var out = {};
    try { var o = JSON.parse(localStorage.getItem('radar.learn') || '{}'), r = o && o.rev && typeof o.rev === 'object' && !Array.isArray(o.rev) ? o.rev : {};
      Object.keys(r).slice(0, 400).forEach(function (k) { var v = r[k]; if (k.length <= 80 && v && typeof v === 'object' && v.n >= 0 && v.n <= 4 && v.n === Math.floor(v.n) && /^\d{4}-\d\d-\d\d$/.test(v.d)) out[k] = { n: v.n, d: v.d }; });
    } catch (e) {}
    return out;
  }
  function saveRev() {
    try { var o = JSON.parse(localStorage.getItem('radar.learn') || '{}'); if (!o || typeof o !== 'object' || Array.isArray(o)) o = {}; o.rev = rev; localStorage.setItem('radar.learn', JSON.stringify(o)); } catch (e) {}
  }
  function dueCards() { var t = day(0); return all.filter(function (c) { return rev[c.t] && rev[c.t].d <= t; }); }
  // the answer to a card the first time it is shown in a round: Got it moves it one step on, Again sets it back to tomorrow
  function schedule(c, knew) {
    var n = rev[c.t] ? rev[c.t].n : 0;
    rev[c.t] = knew ? { n: Math.min(n + 1, 4), d: day(GAPS[Math.min(n, 3)]) } : { n: 0, d: day(1) };
    saveRev(); count();
  }
  function count() { var b = bar && bar.querySelector('[data-m="due"]'); if (b) b.textContent = T('Due for review') + ' (' + dueCards().length + ')'; }
  var mode = 'all', deck = [], i = 0, first = 0, again = [], flipped = false, n0 = 0;
  function pool() { return mode === 'seen' ? all.filter(function (c) { return seen[c.l]; }) : mode === 'due' ? dueCards() : all; }
  function pick() {
    var p = pool().slice(), out = [];
    while (out.length < 10 && p.length) out.push(p.splice(Math.floor(Math.random() * p.length), 1)[0]);
    return out;
  }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function start() {
    deck = pick(); n0 = deck.length; i = 0; first = 0; again = []; flipped = false; draw();
  }
  function draw() {
    app.textContent = '';
    if (!deck.length) {
      var e0 = el('div', 'fc-end'); e0.appendChild(el('p', '', mode === 'due' ? T('Nothing is due. Cards you know come back after 1, 3, 7 and 21 days. Choose All words for a round now.') : T('You have not opened a lesson yet. Open one, or choose All words.'))); app.appendChild(e0); return;
    }
    if (i >= deck.length) {
      var e = el('div', 'fc-end'); e.appendChild(el('p', '', 'Round done. ' + first + ' of ' + n0 + ' right the first time.'));
      var b = el('button', 'btn pri', T('Another round')); b.type = 'button'; b.addEventListener('click', start); e.appendChild(b); app.appendChild(e); return;
    }
    var c = deck[i];
    app.appendChild(el('p', 'fc-n', 'Card ' + (i + 1) + ' of ' + deck.length));
    var card = el('button', 'fc-card'); card.type = 'button';
    card.appendChild(el('b', '', c.t));
    if (flipped) card.appendChild(el('span', '', c.m));
    else card.appendChild(el('i', '', T('Tap to flip')));
    card.setAttribute('aria-label', c.t + '. ' + (flipped ? c.m : T('Tap to flip')));
    card.addEventListener('click', function () { flipped = true; draw(); var n = app.querySelector('.fc-act button'); if (n) n.focus(); });
    app.appendChild(card);
    if (flipped) {
      var row = el('div', 'fc-act'), got = el('button', 'btn pri', T('Got it')), ag = el('button', 'btn', T('Again'));
      got.type = ag.type = 'button';
      got.addEventListener('click', function () { if (!c.again) { first++; schedule(c, true); } i++; flipped = false; draw(); });
      ag.addEventListener('click', function () { if (!c.again) schedule(c, false); c.again = true; deck.push(c); again.push(c); i++; flipped = false; draw(); });
      row.appendChild(got); row.appendChild(ag); app.appendChild(row);
      var lp = el('p', 'fc-n'), a = el('a', 'fc-learn', T('Learn it in the lesson'));
      a.href = (document.documentElement.lang === 'es' ? '/es' : '') + '/academy/' + c.l + '/'; lp.appendChild(a); app.appendChild(lp);
    }
  }
  if (bar) {
    rev = readRev(); count();
    bar.hidden = false;
    bar.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b) return; mode = b.getAttribute('data-m');
      [].forEach.call(bar.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); start();
    });
  }
  rev = readRev(); app.hidden = false; start();
})();
