/* Astro Academy lessons (academy_lessons.py writes the pages). One file, no outside request:
   - the diagram follows the scroll: the step nearest the middle of the screen decides what shows (data-from appears from that step on,
     data-move toggles a class). Nothing moves until the lesson is on screen; with reduced motion the finished picture shows at once.
   - the quiz is checked here, in the browser; finishing (every answer right) keeps the lesson's slug and the day in this browser
     (localStorage radar.lessons, nothing sent anywhere, no score);
   - Listen reads the lesson aloud with the browser's own speech (speechSynthesis), in the page's language, and stops when the page is left;
   - every lesson of a topic finished gives a certificate card (1080 by 1350 on a canvas, the topic and the day, no name). */
(function () {
  'use strict';
  var KEY = 'radar.lessons', SLUGS = [];
  // Save for later and the lessons opened (for Flashcards): one more key, radar.learn, this browser only
  var KEY2 = 'radar.learn';
  function readL() { try { var o = JSON.parse(localStorage.getItem(KEY2) || '{}'); return { saved: Array.isArray(o.saved) ? o.saved.filter(function (x) { return typeof x === 'string'; }).slice(0, 200) : [], seen: o.seen && typeof o.seen === 'object' && !Array.isArray(o.seen) ? o.seen : {}, rev: o.rev && typeof o.rev === 'object' && !Array.isArray(o.rev) ? o.rev : undefined, final: o.final && typeof o.final === 'object' && !Array.isArray(o.final) ? o.final : undefined }; } catch (e) { return { saved: [], seen: {} }; } }
  // the course final check (Phase 18 C2): radar.learn.final keeps the topic and the day it was passed, this browser only
  function passed(k) { var f = readL().final; return !!(k && f && typeof f[k] === 'string'); }
  function writeL(o) { try { localStorage.setItem(KEY2, JSON.stringify(o)); } catch (e) {} }
  function read() { try { var o = JSON.parse(localStorage.getItem(KEY) || '{}'); return o && typeof o === 'object' && !Array.isArray(o) ? o : {}; } catch (e) { return {}; } }
  // the Academy home: a Done mark beside each lesson this browser has finished
  [].forEach.call(document.querySelectorAll('.ac-ok'), function (el) { if (read()[el.getAttribute('data-slug')]) el.hidden = false; });
  // the course catalog: a progress ring on each course, the Continue card, the level filter (all from this browser's own list, nothing sent)
  var grid = document.getElementById('acGrid');
  if (grid) (function () {
    var done = read(), cards = [].slice.call(grid.querySelectorAll('.ac-c')), best = null;
    function setRing(svg, p) { var f = svg && svg.querySelector('.rf'); if (f) f.setAttribute('stroke-dashoffset', (94.25 * (1 - p)).toFixed(2)); }
    cards.forEach(function (c) {
      var sl = c.getAttribute('data-slugs').split(' '), n = sl.filter(function (s) { return done[s]; }).length, last = '';
      sl.forEach(function (s) { if (done[s] && done[s] > last) last = done[s]; });
      c.setAttribute('data-p', n ? (n === sl.length ? 'done' : 'part') : 'none');
      setRing(c.querySelector('.ring'), n / sl.length);
      if (n && n < sl.length && (!best || last > best.last)) best = { c: c, sl: sl, n: n, last: last };
    });
    if (best) {
      var box = document.getElementById('acCont'), a = best.c.querySelectorAll('.ac-c-d li a'), nx = a[best.n];
      for (var i = 0; i < best.sl.length; i++) if (!done[best.sl[i]]) { nx = a[i]; break; }
      box.querySelector('strong').textContent = best.c.querySelector('.ac-c-code').textContent + ' · ' + best.c.querySelector('h3').textContent;
      box.querySelector('span').textContent = nx.textContent;
      box.querySelector('a').setAttribute('href', nx.getAttribute('href'));
      setRing(box.querySelector('.ring'), best.n / best.sl.length);
      box.hidden = false;
    }
    var lr = document.getElementById('acLearn');   // Your learning: lessons finished (a lesson is finished by passing its quiz), kept only in this browser
    if (lr) { var all = 0, dn = 0; cards.forEach(function (c) { var sl = c.getAttribute('data-slugs').split(' '); all += sl.length; dn += sl.filter(function (s) { return done[s]; }).length; });
      if (dn) { lr.textContent = 'Your learning: ' + dn + ' of ' + all + ' lessons done, each by passing its quiz'; lr.hidden = false; } }
    // Your year in the Academy (Phase 16 C2): a card for this calendar year from the days radar.lessons already keeps; the number of lessons, the topics
    // finished and the courses with the most lessons. No name, no place, no day of the month, nothing sent; Share where the browser can, else Save.
    if (lr && !document.getElementById('acYear')) (function () {
      var T = function (t) { return (window.ES_tr && window.ES_tr(t)) || t; };
      var yr = String(new Date().getFullYear()), rows = [], n = 0, topics = 0;
      cards.forEach(function (c) {
        var sl = c.getAttribute('data-slugs').split(' '), k = sl.filter(function (x) { return done[x] && String(done[x]).slice(0, 4) === yr; }).length;
        if (k) { n += k; rows.push([c.querySelector('h3').textContent, k]); }
        if (sl.every(function (x) { return done[x]; }) && sl.some(function (x) { return String(done[x]).slice(0, 4) === yr; })) topics++;
      });
      if (!n) return;
      rows.sort(function (x, y) { return y[1] - x[1]; });
      var b = document.createElement('button'); b.type = 'button'; b.className = 'btn'; b.id = 'acYear'; b.textContent = T('Make my year card');
      lr.parentNode.insertBefore(b, lr.nextSibling);
      b.addEventListener('click', function () {
        var cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1350;
        var c = cv.getContext('2d'), W = 1080, H = 1350, g = c.createLinearGradient(0, 0, 0, H);
        g.addColorStop(0, '#04050C'); g.addColorStop(0.6, '#0A1430'); g.addColorStop(1, '#04050C'); c.fillStyle = g; c.fillRect(0, 0, W, H);
        var seed = 11, rnd = function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
        for (var i = 0; i < 200; i++) { c.fillStyle = 'rgba(255,255,255,' + (0.15 + rnd() * 0.6).toFixed(2) + ')'; c.fillRect(rnd() * W, rnd() * H, rnd() < 0.08 ? 2.2 : 1.2, rnd() < 0.08 ? 2.2 : 1.2); }
        c.textAlign = 'center';
        c.font = '600 44px Barlow, sans-serif'; c.fillStyle = '#9FB4D6'; c.fillText(T('ASTRO ACADEMY'), W / 2, 200);
        c.font = '600 110px "Barlow Condensed", sans-serif'; c.fillStyle = '#fff'; c.fillText(T('MY YEAR'), W / 2, 330);
        c.font = '600 150px "Barlow Condensed", sans-serif'; c.fillStyle = '#7C98FF'; c.fillText(yr, W / 2, 480);
        c.font = '600 190px "Barlow Condensed", sans-serif'; c.fillStyle = '#fff'; c.fillText(String(n), W / 2, 680);
        c.font = '500 46px Barlow, sans-serif'; c.fillStyle = '#CFE0FF'; c.fillText(T(n === 1 ? 'lesson finished' : 'lessons finished'), W / 2, 750);
        var y = 860;
        if (topics) { c.fillStyle = '#fff'; c.fillText(topics + ' ' + T(topics === 1 ? 'topic completed' : 'topics completed'), W / 2, y); y += 90; }
        c.font = '500 44px Barlow, sans-serif'; c.fillStyle = '#9FB4D6';
        rows.slice(0, 3).forEach(function (r) { c.fillText(r[0] + ' · ' + r[1], W / 2, y); y += 70; });
        c.font = '600 40px Barlow, sans-serif'; c.fillStyle = '#fff'; c.fillText('ASTRO RADAR', W / 2, 1250);
        c.font = '500 32px Barlow, sans-serif'; c.fillStyle = '#9FB4D6'; c.fillText('astroradar.io/academy', W / 2, 1296);
        cv.toBlob(function (blob) {
          if (!blob) return;
          var file = null; try { file = new File([blob], 'astro-academy-year.png', { type: 'image/png' }); } catch (e) {}
          if (file && navigator.share && navigator.canShare && navigator.canShare({ files: [file] }) && matchMedia('(pointer:coarse)').matches) navigator.share({ files: [file], title: T('Astro Academy, my year') }).catch(function () {});
          else { var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'astro-academy-year.png'; document.body.appendChild(a); a.click(); a.remove(); }
        }, 'image/png');
      });
    })();
    var sv = document.getElementById('acSaved'), L = readL();   // Saved for later: the lessons saved on their pages, linked from the course lists
    if (sv && L.saved.length) {
      var ul = sv.querySelector('ul'), shown = 0;
      L.saved.forEach(function (sl) {
        var a = grid.querySelector('.ac-c-d li a[href$="/academy/' + sl + '/"]'); if (!a) return;
        var li = document.createElement('li'), l = document.createElement('a'); l.href = a.getAttribute('href'); l.textContent = a.textContent; li.appendChild(l); ul.appendChild(li); shown++;
      });
      if (shown) sv.hidden = false;
    }
    var bar = document.getElementById('acF');
    if (bar) {
      bar.hidden = false;
      bar.addEventListener('click', function (ev) {
        var b = ev.target.closest('button'); if (!b) return;
        var f = b.getAttribute('data-f');
        [].forEach.call(bar.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        cards.forEach(function (c) { c.hidden = !(f === 'all' || (f === 'prog' ? c.getAttribute('data-p') === 'part' : c.getAttribute('data-level') === f)); });
      });
    }
  })();
  // learning paths (Phase 18 C3): each path's ring and its count of lessons done, from radar.lessons
  [].forEach.call(document.querySelectorAll('.ac-path'), function (pa) {
    var sl = pa.getAttribute('data-slugs').split(' '), dn = read(), n = sl.filter(function (s) { return dn[s]; }).length, f = pa.querySelector('.rf'), c = pa.querySelector('.ac-pn');
    if (f) f.setAttribute('stroke-dashoffset', (94.25 * (1 - n / sl.length)).toFixed(2));
    if (c && n) c.textContent = n + ' of ' + sl.length + ' lessons done';
  });
  // a lesson page: the course dots, the reading bar and the outline follow this browser's list and the scroll (nothing is sent)
  [].forEach.call(document.querySelectorAll('.ls-dots a'), function (a) { if (read()[a.getAttribute('data-slug')]) a.classList.add('done'); });
  var bar = document.getElementById('acBar');
  if (bar) {
    var tick = 0, area = document.getElementById('acLesson');
    var upd = function () {
      tick = 0;
      var r = area.getBoundingClientRect(), span = r.height - innerHeight;
      bar.style.transform = 'scaleX(' + Math.max(0, Math.min(1, span > 0 ? -r.top / span : 1)).toFixed(3) + ')';
    };
    addEventListener('scroll', function () { if (!tick) tick = requestAnimationFrame(upd); }, { passive: true });
    upd();
  }
  // a course page: Start becomes Continue, the ring fills, and the certificate button shows when every lesson is done (all from this browser)
  var cp = document.getElementById('acCourse'), done, NAMES, TOPIC, SLUGS, $, T;
  if (cp) {
    $ = function (id) { return document.getElementById(id); };
    T = function (t) { return (window.ES_tr && window.ES_tr(t)) || t; };
    SLUGS = cp.getAttribute('data-slugs').split(' '); NAMES = cp.getAttribute('data-names').split('|'); TOPIC = cp.getAttribute('data-topic'); done = $('acCourseCert');
    var dn = read(), n = SLUGS.filter(function (s) { return dn[s]; }).length, f = document.querySelector('.cp-go .rf');
    if (f) f.setAttribute('stroke-dashoffset', (94.25 * (1 - n / SLUGS.length)).toFixed(2));
    if (n && n < SLUGS.length) {
      var go = $('cpGo'), nx = SLUGS.filter(function (s) { return !dn[s]; })[0];
      go.textContent = T('Continue'); go.setAttribute('href', (document.documentElement.lang === 'es' ? '/es' : '') + '/academy/' + nx + '/');
    }
    var fin = $('acFinal'), TKEY = cp.getAttribute('data-key');
    if (fin) {
      var paintF = function () { var ok = passed(TKEY); $('acFinalOk').hidden = !ok; };
      fin.addEventListener('submit', function (ev) {
        ev.preventDefault();
        var all = true;
        [].forEach.call(fin.querySelectorAll('.ac-q'), function (q) {
          var pick = q.querySelector('input:checked'), out = q.querySelector('.ac-fb'), right = +q.getAttribute('data-right');
          out.classList.remove('ok');
          if (pick && +pick.value === right) { out.textContent = T('Right.') + ' ' + q.getAttribute('data-why'); out.classList.add('ok'); }
          else { all = false; out.textContent = T('Not quite. Try again.'); }
        });
        if (all) { var o = readL(); o.final = o.final || {}; if (!o.final[TKEY]) o.final[TKEY] = new Date().toISOString().slice(0, 10); writeL(o); }
        paintF(); certButton();
      });
      paintF();
    }
    certButton();
    return;
  }
  var root = document.getElementById('acLesson');
  if (root) {
    var Ls = readL(), sl0 = root.getAttribute('data-slug'), sb = document.getElementById('acSave');
    if (sl0 && !Ls.seen[sl0]) { Ls.seen[sl0] = 1; writeL(Ls); }
    if (sb && sl0) {
      var paint = function () { var on = readL().saved.indexOf(sl0) >= 0; sb.textContent = sb.getAttribute(on ? 'data-on' : 'data-off'); sb.setAttribute('aria-pressed', on ? 'true' : 'false'); };
      sb.hidden = false; paint();
      sb.addEventListener('click', function () { var o = readL(), k = o.saved.indexOf(sl0); if (k >= 0) o.saved.splice(k, 1); else o.saved.unshift(sl0); writeL(o); paint(); });
    }
  }
  // share: the browser's share sheet where there is one, else the link is copied (nothing is sent anywhere by us)
  [].forEach.call(document.querySelectorAll('[data-sharebtn]'), function (b) {
    var can = !!navigator.share;
    b.textContent = b.getAttribute(can ? 'data-share' : 'data-copy'); b.hidden = false;
    b.addEventListener('click', function () {
      var url = location.origin + location.pathname, title = document.querySelector('h1').textContent;
      if (can) { navigator.share({ title: title, url: url }).catch(function () {}); return; }
      var done = function () { b.textContent = b.getAttribute('data-copied'); setTimeout(function () { b.textContent = b.getAttribute('data-copy'); }, 2500); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () {});
    });
  });
  if (!root) return;
  var $ = function (id) { return document.getElementById(id); };
  var T = function (t) { return (window.ES_tr && window.ES_tr(t)) || t; };
  var reduce = matchMedia('(prefers-reduced-motion:reduce)').matches;
  function write(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} }
  SLUGS = (root.getAttribute('data-slugs') || '').split(' ').filter(Boolean);
  var NAMES = (root.getAttribute('data-names') || '').split('|'), TOPIC = root.getAttribute('data-topic') || '';
  var slug = root.getAttribute('data-slug'), n = +root.getAttribute('data-n') || 0;
  var fig = $('acFig'), steps = [].slice.call(root.querySelectorAll('.ac-step'));

  // the diagram
  fig.classList.add('acjs');
  function show(k) {
    [].forEach.call(fig.querySelectorAll('[data-from]'), function (el) { el.classList.toggle('on', +el.getAttribute('data-from') <= k); });
    [].forEach.call(fig.querySelectorAll('[data-move]'), function (el) { el.classList.toggle('on', +el.getAttribute('data-move') <= k); });
    steps.forEach(function (s, i) { s.classList.toggle('cur', i + 1 === k); });
    [].forEach.call(document.querySelectorAll('.ls-out a'), function (a, i) { if (i + 1 === k) a.setAttribute('aria-current', 'step'); else a.removeAttribute('aria-current'); });
  }
  if (reduce || !('IntersectionObserver' in window)) { fig.classList.add('still'); show(n); }
  else {
    show(0);
    var cur = 0;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { cur = +e.target.getAttribute('data-step'); show(cur); } });
    }, { rootMargin: '-40% 0px -50% 0px' });
    steps.forEach(function (s) { io.observe(s); });
  }
  var fb = $('acForces');
  if (fb) fb.addEventListener('click', function () {
    var on = !fig.classList.contains('q-on'); fig.classList.toggle('q-on', on); fb.setAttribute('aria-pressed', on ? 'true' : 'false');
    fb.textContent = T(on ? 'Hide the forces' : 'Show the forces');
  });
  var svg = fig.querySelector('svg');
  if (fb && svg) svg.addEventListener('click', function () { fb.click(); });

  // the quiz and the badge
  var quiz = $('acQuiz'), done = $('acDone');
  function finished() { done.hidden = false; certButton(); }
  quiz.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var all = true;
    [].forEach.call(quiz.querySelectorAll('.ac-q'), function (q) {
      var pick = q.querySelector('input:checked'), out = q.querySelector('.ac-fb'), right = +q.getAttribute('data-right');
      out.classList.remove('ok');
      if (!pick) { all = false; out.textContent = T('Not quite. Try again.'); return; }
      if (+pick.value === right) { out.textContent = T('Right.') + ' ' + q.getAttribute('data-why'); out.classList.add('ok'); }
      else { all = false; out.textContent = T('Not quite. Try again.'); }
    });
    if (all) {
      var o = read(); if (!o[slug]) { o[slug] = new Date().toISOString().slice(0, 10); write(o); }
      finished();
    }
  });
  if (read()[slug]) done.hidden = false;

  // the certificate: every lesson of the topic finished
  function certButton() {
    var o = read(), every = SLUGS.every(function (s) { return o[s]; }), key = cp ? cp.getAttribute('data-key') : (root && root.getAttribute('data-topic-key'));
    var b = $('acCert'), fl = $('acFinalGo');
    if (!every) { if (b) b.hidden = true; return; }
    if (key && !passed(key)) {   // every lesson done: the certificate waits for the course's final check
      if (b) b.hidden = true;
      if (!fl && !cp && done) { fl = document.createElement('a'); fl.className = 'btn pri'; fl.id = 'acFinalGo'; fl.href = (document.documentElement.lang === 'es' ? '/es' : '') + '/academy/course/' + key + '/#final'; fl.textContent = T('Take the final check'); done.appendChild(fl); }
      return;
    }
    if (fl) fl.hidden = true;
    if (!b) {
      b = document.createElement('button'); b.type = 'button'; b.className = 'btn pri'; b.id = 'acCert'; b.textContent = T('Make my certificate');
      done.appendChild(b);
      b.addEventListener('click', makeCert);
    }
    b.hidden = false;
  }
  function makeCert() {
    var cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1350;
    var c = cv.getContext('2d'), W = 1080, H = 1350, o = read(), last = SLUGS.map(function (s) { return o[s]; }).sort().pop();
    var g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#04050C'); g.addColorStop(0.6, '#0A1430'); g.addColorStop(1, '#04050C');
    c.fillStyle = g; c.fillRect(0, 0, W, H);
    var seed = 7; var rnd = function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    for (var i = 0; i < 200; i++) { c.fillStyle = 'rgba(255,255,255,' + (0.15 + rnd() * 0.6).toFixed(2) + ')'; c.fillRect(rnd() * W, rnd() * H, rnd() < 0.08 ? 2.2 : 1.2, rnd() < 0.08 ? 2.2 : 1.2); }
    c.textAlign = 'center';
    c.font = '600 44px Barlow, sans-serif'; c.fillStyle = '#9FB4D6'; c.fillText(T('ASTRO ACADEMY'), W / 2, 200);
    c.font = '600 110px "Barlow Condensed", sans-serif'; c.fillStyle = '#fff'; c.fillText(T('CERTIFICATE'), W / 2, 330);
    c.font = '500 46px Barlow, sans-serif'; c.fillStyle = '#CFE0FF'; c.fillText(T('Passed the final check in'), W / 2, 430);
    c.font = '600 96px "Barlow Condensed", sans-serif'; c.fillStyle = '#fff'; c.fillText(T(TOPIC).toUpperCase(), W / 2, 540);
    var names = NAMES.map(function (x) { return [x]; }), y = 680;
    c.font = '500 50px Barlow, sans-serif';
    names.forEach(function (nm) { c.fillStyle = '#7C98FF'; c.fillText('✓', W / 2 - 330, y); c.fillStyle = '#fff'; c.textAlign = 'left'; c.fillText(T(nm[0]), W / 2 - 280, y); c.textAlign = 'center'; y += 84; });
    var d = last ? new Date(last + 'T12:00:00') : new Date();
    c.font = '500 44px Barlow, sans-serif'; c.fillStyle = '#9FB4D6';
    c.fillText(d.toLocaleDateString(document.documentElement.lang === 'es' ? 'es-US' : 'en-US', { year: 'numeric', month: 'long', day: 'numeric' }), W / 2, 1150);
    c.font = '600 40px Barlow, sans-serif'; c.fillStyle = '#fff'; c.fillText('ASTRO RADAR', W / 2, 1250);
    c.font = '500 32px Barlow, sans-serif'; c.fillStyle = '#9FB4D6'; c.fillText('astroradar.io/academy', W / 2, 1296);
    cv.toBlob(function (blob) {
      if (!blob) return;
      var file = null; try { file = new File([blob], 'astro-academy-certificate.png', { type: 'image/png' }); } catch (e) {}
      if (file && navigator.share && navigator.canShare && navigator.canShare({ files: [file] }) && matchMedia('(pointer:coarse)').matches) {
        navigator.share({ files: [file], title: T('Astro Academy certificate') }).catch(function () {});
      } else {
        var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'astro-academy-certificate.png'; document.body.appendChild(a); a.click(); a.remove();
      }
    }, 'image/png');
  }
  if (read()[slug]) certButton();

  // read aloud
  var lb = $('acListen');
  if (lb && 'speechSynthesis' in window && window.SpeechSynthesisUtterance) {
    lb.hidden = false;
    var speaking = false;
    var stop = function () { try { speechSynthesis.cancel(); } catch (e) {} speaking = false; lb.textContent = lb.getAttribute('data-listen'); };
    lb.addEventListener('click', function () {
      if (speaking) { stop(); return; }
      var parts = [document.querySelector('h1').textContent, (document.querySelector('.sub') || {}).textContent];
      steps.forEach(function (s) { parts.push(s.querySelector('h3').textContent + '.', s.querySelector('p').textContent); });
      var lang = document.documentElement.lang === 'es' ? 'es-US' : 'en-US';
      parts.filter(Boolean).forEach(function (t, i, a) {
        var u = new SpeechSynthesisUtterance(t); u.lang = lang; u.rate = 0.95;
        if (i === a.length - 1) u.onend = function () { speaking = false; lb.textContent = lb.getAttribute('data-listen'); };
        speechSynthesis.speak(u);
      });
      speaking = true; lb.textContent = lb.getAttribute('data-stop');
    });
    window.addEventListener('pagehide', stop);
  }
})();
