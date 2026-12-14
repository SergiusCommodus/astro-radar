/* Astro Academy flashcards (Phase 14 M6): a round of 10 words from the glossary, in this browser only.
   The words are in the page (#fcData); nothing is fetched, scored or kept. "Only lessons I opened" reads the lessons this browser has opened
   (localStorage radar.learn, written by academy.js) and nothing else. Calm: no animation, the card swaps its face on a tap. */
(function () {
  'use strict';
  var data = document.getElementById('fcData'), app = document.getElementById('fcApp'), bar = document.getElementById('fcBar');
  if (!data || !app) return;
  var T = function (t) { return (window.ES_tr && window.ES_tr(t)) || t; };
  var all = [].map.call(data.children, function (li) { return { t: li.getAttribute('data-t'), l: li.getAttribute('data-l'), m: li.querySelector('span').textContent }; });
  var seen = {};
  try { var o = JSON.parse(localStorage.getItem('radar.learn') || '{}'); seen = (o && o.seen && typeof o.seen === 'object') ? o.seen : {}; } catch (e) {}
  var mode = 'all', deck = [], i = 0, first = 0, again = [], flipped = false, n0 = 0;
  function pool() { return mode === 'seen' ? all.filter(function (c) { return seen[c.l]; }) : all; }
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
      var e0 = el('div', 'fc-end'); e0.appendChild(el('p', '', T('You have not opened a lesson yet. Open one, or choose All words.'))); app.appendChild(e0); return;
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
      got.addEventListener('click', function () { if (!c.again) first++; i++; flipped = false; draw(); });
      ag.addEventListener('click', function () { c.again = true; deck.push(c); again.push(c); i++; flipped = false; draw(); });
      row.appendChild(got); row.appendChild(ag); app.appendChild(row);
      var lp = el('p', 'fc-n'), a = el('a', 'fc-learn', T('Learn it in the lesson'));
      a.href = (document.documentElement.lang === 'es' ? '/es' : '') + '/academy/' + c.l + '/'; lp.appendChild(a); app.appendChild(lp);
    }
  }
  if (bar) {
    bar.hidden = false;
    bar.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b) return; mode = b.getAttribute('data-m');
      [].forEach.call(bar.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); start();
    });
  }
  app.hidden = false; start();
})();
