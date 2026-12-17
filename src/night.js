/* Launch night mode (docs/NIGHTMODE.md): a full screen, dark, calm view for the minutes around a launch you can see.
   Loaded only when wanted (lookup.js loads it from the Launch night mode button, or by itself from 30 minutes before liftoff to 15 after
   when the visitor's ZIP rates Yes, Likely or Maybe), so a launch page stays small. Uses model.js (ORB) and lookup.js's hooks (LU).
   - A big countdown; "Look toward ENE, 20 degrees up" with an arrow: a fixed diagram (north up) until the visitor taps Use compass, then
     the arrow turns with the phone (iOS: webkitCompassHeading after DeviceOrientationEvent.requestPermission; Android: the absolute
     orientation event). Never asked for without a tap.
   - At the model's first visible second: Look now, the arrow following the rocket second by second (the model's own samples, one a
     second, interpolated), then "You'll hear it in about N seconds" within 60 km.
   - After the view: Did you see it? (I saw it on this page, then a share card of the launch: no ZIP, no notes).
   - It asks the site's launches.json each minute while open and retimes when the launch moved (a late liftoff moves Launch Library's
     time to the real one). Wake lock where the browser has it, a Red mode, sound only after a tap (off by default), no vibration. One line says it is an estimate.
   Nothing is stored. The functions under NM are plain, so tests/night.test.mjs runs them in Node. */
(function (root) {
  var ORB = root.ORB || (typeof require === 'function' ? require('./model.js') : null);
  var NM = {};
  var W16 = { N: 'north', NNE: 'north northeast', NE: 'northeast', ENE: 'east northeast', E: 'east', ESE: 'east southeast', SE: 'southeast', SSE: 'south southeast', S: 'south', SSW: 'south southwest', SW: 'southwest', WSW: 'west southwest', W: 'west', WNW: 'west northwest', NW: 'northwest', NNW: 'north northwest' };
  NM.W16 = W16;
  NM.BEFORE = 30 * 60, NM.AFTER = 15 * 60;   // the window it opens by itself, seconds around liftoff

  // ------------------------------------------------------------------------------------------------ the rules (no page needed)
  // the compass heading of the phone's top edge (flat) or its back (held up), in degrees from north, or null. iOS gives it directly;
  // Android's absolute alpha runs the other way; screenAngle is the screen's rotation (landscape turns the top edge 90 degrees)
  NM.heading = function (ev, screenAngle) {
    if (!ev) return null;
    var h = null;
    if (typeof ev.webkitCompassHeading === 'number' && isFinite(ev.webkitCompassHeading) && ev.webkitCompassHeading >= 0) h = ev.webkitCompassHeading;
    else if (ev.absolute === true && typeof ev.alpha === 'number' && isFinite(ev.alpha)) {
      var b = typeof ev.beta === 'number' ? ev.beta : 0, g = typeof ev.gamma === 'number' ? ev.gamma : 0;
      if (Math.abs(b) < 45) h = 360 - ev.alpha;               // flat or nearly: the top edge
      else {                                                  // held up: the direction the back of the phone faces (W3C example)
        var d = Math.PI / 180, x = b * d, y = g * d, z = ev.alpha * d, cX = Math.cos(x), cY = Math.cos(y), cZ = Math.cos(z), sX = Math.sin(x), sY = Math.sin(y), sZ = Math.sin(z);
        var vx = -cZ * sY - sZ * sX * cY, vy = -sZ * sY + cZ * sX * cY;
        h = Math.atan2(vx, vy) / d;
      }
      h += screenAngle || 0;
    } else return null;
    return ((h % 360) + 360) % 360;
  };
  // the arrow's turn on screen (clockwise, -180 to 180) to point at azimuth az with the phone facing heading (null: a fixed diagram,
  // north up)
  NM.turn = function (az, heading) {
    var a = az - (heading == null ? 0 : heading);
    a = ((a % 360) + 540) % 360 - 180;
    return Math.round(a * 10) / 10;
  };
  // the model for one observer: the flight second by second (step 1), the visibility samples and the Look Up verdict
  NM.plan = function (LL, lat, lon, clouds, padLat, padLon) {
    var trk = ORB.track(LL, 1), v = ORB.visibility(LL, trk, lat, lon), padKm = ORB.dist(lat, lon, padLat, padLon);
    return { v: v, r: ORB.lookUp(v, clouds, padKm), padKm: padKm, t0: Date.parse(LL.utc) };
  };
  // where the rocket is s seconds after liftoff, from the samples (interpolated between seconds; azimuth the short way round)
  NM.at = function (v, s) {
    var S = v.samples, n = S.length;
    if (!n || s < S[0].t) return null;
    if (s >= S[n - 1].t) return S[n - 1];
    var i = Math.min(n - 2, Math.max(0, Math.floor((s - S[0].t) / ((S[1] || S[0]).t - S[0].t || 1))));
    while (i > 0 && S[i].t > s) i--;
    while (i < n - 2 && S[i + 1].t <= s) i++;
    var a = S[i], b = S[i + 1], f = (s - a.t) / (b.t - a.t), d = ((b.az - a.az) % 360 + 540) % 360 - 180;
    return { t: s, az: (a.az + d * f + 360) % 360, el: a.el + (b.el - a.el) * f, vis: a.vis && b.vis, range: a.range + (b.range - a.range) * f };
  };
  // what to show at time now (ms): before liftoff, rising (launched, not in view yet), look (in view), gone (after the view), or out
  // (never in view from here). first and last are the model's first and last visible seconds
  NM.phase = function (p, now) {
    var s = (now - p.t0) / 1000, v = p.v;
    if (s < 0) return 'before';
    if (v.first == null) return s > NM.AFTER ? 'gone' : 'out';
    if (s < v.first) return 'rising';
    if (s <= v.last) return 'look';
    return 'gone';
  };
  // the sound (off by default, only after a tap): within 60 km the low rumble when the sound would reach you (pad distance over 343 m/s after liftoff),
  // else one soft tone at liftoff. Returns {kind, at (ms)}; due says whether to play now (up to 4 s late, once)
  NM.soundPlan = function (p) {
    var km = p && p.padKm; if (!p || !(km >= 0)) return null;
    return km <= NM.SOUNDKM ? { kind: 'rumble', at: p.t0 + km / 0.343 * 1000 } : { kind: 'tone', at: p.t0 };
  };
  NM.SOUNDKM = 60;
  NM.soundDue = function (plan, now, played) { return !!plan && !played && now >= plan.at && now - plan.at <= 4000; };
  NM.inWindow = function (t0, now) { var s = (now - t0) / 1000; return s >= -NM.BEFORE && s <= NM.AFTER; };
  NM.OPEN_LEVELS = ['Yes', 'Likely', 'Maybe'];
  // the countdown: 12:04 before, T+ 0:42 after (minutes and seconds; hours when over one)
  NM.clock = function (sec) {
    var a = Math.abs(Math.round(sec)), h = Math.floor(a / 3600), m = Math.floor(a % 3600 / 60), x = a % 60;
    var t = (h ? h + ':' + (m < 10 ? '0' : '') + m : m) + ':' + (x < 10 ? '0' : '') + x;
    return sec > 0 ? t : 'T+ ' + t;
  };

  if (typeof module !== 'undefined' && module.exports) { module.exports = NM; return; }
  root.NM = NM;
  if (!root.document) return;

  // ------------------------------------------------------------------------------------------------ the view
  var doc = root.document, box = null, P = null, LUx = null, obs = null, cl = null, timer = 0, poll = 0, lock = null, hd = null, compassOn = false, gotHd = 0, red = false, opener = null, ac = null, sndOn = false, sndDone = false;
  function el(tag, cls, txt) { var x = doc.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; }
  function $(id) { return doc.getElementById(id); }
  function set(id, t) { var x = $(id); if (x && x.textContent !== t) x.textContent = t; }
  // what a screen reader hears: the status line counts seconds, so it is not live; #nmSay speaks once when the phase changes (before,
  // rising, look, out, gone) and never more than once in 10 seconds unless it is Look now (tests/test_a11y_live.py)
  var said = '', saidAt = 0;
  function say(k, t) { var n = Date.now(); if (k === said || (k !== 'look' && n - saidAt < 10000)) return; said = k; saidAt = n; set('nmSay', t); }
  function hm(ms) { return new Date(ms).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' }); }
  function css() {
    if (doc.querySelector('link[href="/night.css"]')) return;
    var l = doc.createElement('link'); l.rel = 'stylesheet'; l.href = '/night.css'; doc.head.appendChild(l);
  }
  // the arrow: a ring with N at the top (turned with the compass), the arrow pointing at the target
  var SVG = 'http://www.w3.org/2000/svg';
  function svg(tag, at) { var x = doc.createElementNS(SVG, tag); for (var k in at) x.setAttribute(k, at[k]); return x; }
  function dial() {
    var s = svg('svg', { viewBox: '0 0 200 200', 'class': 'nm-dial', 'aria-hidden': 'true' });
    var ring = svg('g', { id: 'nmRing' });
    ring.appendChild(svg('circle', { cx: 100, cy: 100, r: 88, 'class': 'nm-ring' }));
    (window.ES_tr ? ['N', 'E', 'S', 'O'] : ['N', 'E', 'S', 'W']).forEach(function (c, i) {   // O for oeste on the Spanish site
      var a = i * 90 * Math.PI / 180, t = svg('text', { x: 100 + 74 * Math.sin(a), y: 100 - 74 * Math.cos(a) + 6, 'class': 'nm-card' + (c === 'N' ? ' nm-n' : ''), 'text-anchor': 'middle' });
      t.textContent = c; ring.appendChild(t);
    });
    for (var i = 0; i < 16; i++) { var a = i * 22.5 * Math.PI / 180; if (i % 4) ring.appendChild(svg('line', { x1: 100 + 84 * Math.sin(a), y1: 100 - 84 * Math.cos(a), x2: 100 + 88 * Math.sin(a), y2: 100 - 88 * Math.cos(a), 'class': 'nm-tick' })); }
    s.appendChild(ring);
    var arr = svg('g', { id: 'nmArr', transform: 'rotate(0 100 100)' });
    arr.appendChild(svg('path', { d: 'M100 46 L114 78 L105 75 L105 124 L95 124 L95 75 L86 78 Z', 'class': 'nm-arrow' }));
    s.appendChild(arr);
    return s;
  }
  // how high: a quarter circle from the horizon to straight up, with a dot at the elevation
  function alt() {
    var s = svg('svg', { viewBox: '0 0 120 120', 'class': 'nm-alt', 'aria-hidden': 'true' });
    s.appendChild(svg('path', { d: 'M10 110 L110 110 M10 110 L10 10 M10 10 A100 100 0 0 1 110 110', 'class': 'nm-ring' }));
    s.appendChild(svg('line', { id: 'nmAltL', x1: 10, y1: 110, x2: 110, y2: 110, 'class': 'nm-altl' }));
    s.appendChild(svg('circle', { id: 'nmAltD', cx: 110, cy: 110, r: 7, 'class': 'nm-arrow' }));
    return s;
  }
  function setAlt(e) {
    var a = Math.max(0, Math.min(90, e)) * Math.PI / 180, x = 10 + 100 * Math.cos(a), y = 110 - 100 * Math.sin(a), l = $('nmAltL'), d = $('nmAltD');
    if (l) { l.setAttribute('x2', x.toFixed(1)); l.setAttribute('y2', y.toFixed(1)); }
    if (d) { d.setAttribute('cx', x.toFixed(1)); d.setAttribute('cy', y.toFixed(1)); }
  }
  function build() {
    css();
    box = el('div', 'nm'); box.id = 'nm'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-labelledby', 'nmT');
    box.innerHTML = '<div class="nm-top"><p class="nm-k" id="nmT">Launch night mode</p><div class="nm-tools">' +
      '<button class="nm-q" type="button" id="nmSnd" aria-pressed="false">Sound off</button><button class="nm-q" type="button" id="nmRed" aria-pressed="false">Red mode</button><button class="nm-q" type="button" id="nmX">Close</button></div></div>' +
      '<p class="nm-name" id="nmName"></p><p class="nm-cd" id="nmCd" aria-live="off"></p><p class="nm-st" id="nmSt" aria-live="off"></p><p class="sr" id="nmSay" role="status" aria-live="polite"></p>' +
      '<div class="nm-zip" id="nmZip" hidden><form id="nmZipF" novalidate><label for="nmZipI">Your ZIP code, to work out where to look</label>' +
      '<div class="nm-in"><input id="nmZipI" inputmode="numeric" autocomplete="off" maxlength="10" placeholder="ZIP code"><button class="nm-b" type="submit">Check</button></div></form>' +
      '<p class="nm-msg" id="nmZipM" role="status"></p></div>' +
      '<div class="nm-look" id="nmLook" hidden><div class="nm-diag" id="nmDiag"></div><p class="nm-dir" id="nmDir"></p><p class="nm-sub" id="nmSub"></p>' +
      '<button class="nm-b" type="button" id="nmComp">Use compass</button><p class="nm-msg" id="nmCompM" role="status"></p></div>' +
      '<div class="nm-after" id="nmAfter" hidden><p class="nm-dir">Did you see it?</p><div class="nm-acts"><button class="nm-b nm-pri" type="button" id="nmSaw">I saw it</button>' +
      '<button class="nm-b" type="button" id="nmCard">Share card</button></div><div class="nm-cardbox" id="nmCardBox" hidden></div></div>' +
      '<p class="nm-est">An estimate from the flight path and the sun, not a promise.</p>';
    doc.body.appendChild(box);
    var d = $('nmDiag'); d.appendChild(dial()); d.appendChild(alt());
    doc.documentElement.classList.add('nm-on');
    $('nmX').addEventListener('click', NM.close);
    $('nmRed').addEventListener('click', function () { red = !red; box.classList.toggle('nm-red', red); this.setAttribute('aria-pressed', String(red)); });
    $('nmSnd').addEventListener('click', toggleSound);
    $('nmComp').addEventListener('click', compass);
    $('nmSaw').addEventListener('click', sawIt);
    $('nmCard').addEventListener('click', card);
    $('nmZipF').addEventListener('submit', zipIn);
    doc.addEventListener('keydown', esc);
  }
  function esc(e) { if (e.key === 'Escape' && box) NM.close(); }

  // the observer: the home ZIP saved in this browser (radar.zipinfo), else ask
  function home() {
    var z = null; try { z = JSON.parse(localStorage.getItem('radar.zipinfo')); } catch (e) {}
    return z && typeof z.lat === 'number' && typeof z.lon === 'number' && /^\d{5}$/.test(z.zip || '') ? { zip: z.zip, lat: z.lat, lon: z.lon, city: (z.city || '').split(',')[0] } : null;
  }
  function zipIn(ev) {
    ev.preventDefault();
    var code = ($('nmZipI').value || '').replace(/\D/g, '');
    if (code.length === 9) code = code.slice(0, 5);   // a ZIP+4 is its first five digits
    if (!/^\d{5}$/.test(code)) { set('nmZipM', 'Enter a five digit US ZIP code.'); return; }
    set('nmZipM', 'Looking up ' + code + '…');
    LUx.place(code).then(function (o) {
      if (!o) { set('nmZipM', 'ZIP ' + code + ' is not in our table. Try a nearby one.'); return; }
      try { localStorage.setItem('radar.zip', JSON.stringify(code)); localStorage.setItem('radar.zipinfo', JSON.stringify({ zip: o.zip, lat: o.lat, lon: o.lon, city: o.city })); } catch (e) {}
      if (LUx.use) LUx.use(o);
      setObs(o);
    }, function () { set('nmZipM', navigator.onLine === false ? 'You are offline, so the ZIP table cannot load.' : 'The ZIP table did not load. Try again.'); });
  }
  function setObs(o) {
    obs = o; cl = null;
    replan();
    $('nmZip').hidden = true;
    if (LUx.clouds) LUx.clouds(o).then(function (c) { if (obs === o && typeof c === 'number') { cl = c; replan(); } });
  }
  function replan() {
    if (!obs) { P = null; return; }
    P = NM.plan(LUx.LL, obs.lat, obs.lon, cl, LUx.L.lat, LUx.L.lon);
    tick();
  }

  // the compass: one tap, then the arrow turns with the phone. iOS asks once (requestPermission); Android needs no prompt
  function onOri(e) {
    var a = (screen.orientation && typeof screen.orientation.angle === 'number') ? screen.orientation.angle : (typeof root.orientation === 'number' ? root.orientation : 0);
    var h = NM.heading(e, a);
    if (h == null) return;
    hd = h; gotHd = Date.now();
    draw();
  }
  function compass() {
    var b = $('nmComp'), m = 'nmCompM';
    if (compassOn) { stopCompass(); return; }
    var go = function () {
      compassOn = true; b.textContent = 'Stop compass'; set(m, 'Hold the phone flat, top edge forward. Wave it in a figure eight if the arrow wanders.');
      if ('ondeviceorientationabsolute' in root) root.addEventListener('deviceorientationabsolute', onOri);
      root.addEventListener('deviceorientation', onOri);
      setTimeout(function () { if (compassOn && !gotHd) { stopCompass(); set(m, 'No compass reading on this device. Use the direction and the diagram: north is up.'); } }, 3000);
    };
    var D = root.DeviceOrientationEvent;
    if (D && typeof D.requestPermission === 'function') {
      D.requestPermission().then(function (s) { if (s === 'granted') go(); else set(m, 'Compass not allowed. Use the direction and the diagram: north is up.'); },
        function () { set(m, 'Compass not available. Use the direction and the diagram: north is up.'); });
    } else if (D) go();
    else set(m, 'This browser has no compass. Use the direction and the diagram: north is up.');
  }
  function stopCompass() {
    compassOn = false; hd = null; gotHd = 0;
    root.removeEventListener('deviceorientationabsolute', onOri); root.removeEventListener('deviceorientation', onOri);
    var b = $('nmComp'); if (b) b.textContent = 'Use compass';
    set('nmCompM', '');
    draw();
  }

  // what to point at now: the rocket in view, else where it first shows, else the best moment's direction
  var cur = null;
  function target(now) {
    if (!P || !P.r) return null;
    var v = P.v, s = (now - P.t0) / 1000, ph = NM.phase(P, now), x = null;
    if (ph === 'look') x = NM.at(v, s);
    else if (v.first != null && ph !== 'gone') x = NM.at(v, v.first);
    else if (P.r.az != null) x = { az: P.r.az, el: P.r.el || 0 };
    return x;
  }
  function draw() {
    if (!box) return;
    var x = cur;
    var a = $('nmArr'), r = $('nmRing');
    if (!x) return;
    var t = NM.turn(x.az, hd);
    if (a) { a.setAttribute('transform', 'rotate(' + t + ' 100 100)'); a.setAttribute('data-az', x.az.toFixed(1)); }
    if (r) r.setAttribute('transform', 'rotate(' + (hd == null ? 0 : -hd).toFixed(1) + ' 100 100)');
    setAlt(x.el);
  }
  // sound: the audio is made only inside the tap that turns it on (a browser refuses it otherwise), and never before. Web Audio follows an iPhone's
  // silent switch (audioSession is asked for ambient where Safari has it); a low rumble is noise through a low pass filter, the tone a short sine
  function toggleSound() {
    var b = $('nmSnd');
    if (sndOn) { sndOn = false; b.setAttribute('aria-pressed', 'false'); b.textContent = 'Sound off'; return; }
    try {
      var AC = root.AudioContext || root.webkitAudioContext; if (!AC) { b.textContent = 'No sound here'; return; }
      if (root.navigator && root.navigator.audioSession) { try { root.navigator.audioSession.type = 'ambient'; } catch (e) {} }
      if (!ac) ac = new AC(); if (ac.resume) ac.resume();
    } catch (e) { b.textContent = 'No sound here'; return; }
    sndOn = true; b.setAttribute('aria-pressed', 'true'); b.textContent = 'Sound on';
  }
  function play(kind) {
    if (!ac) return; var t = ac.currentTime, g = ac.createGain(); g.connect(ac.destination);
    if (kind === 'rumble') {
      var n = Math.floor(ac.sampleRate * 4), buf = ac.createBuffer(1, n, ac.sampleRate), d = buf.getChannelData(0), q = 0;
      for (var i = 0; i < n; i++) { q = 0.97 * q + 0.03 * (Math.random() * 2 - 1); d[i] = q * 6; }
      var src = ac.createBufferSource(), f = ac.createBiquadFilter(); src.buffer = buf; f.type = 'lowpass'; f.frequency.value = 140;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.5, t + 0.8); g.gain.exponentialRampToValueAtTime(0.0001, t + 4);
      src.connect(f); f.connect(g); src.start(t); src.stop(t + 4);
    } else {
      var o = ac.createOscillator(); o.type = 'sine'; o.frequency.value = 392;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.18, t + 0.05); g.gain.exponentialRampToValueAtTime(0.0001, t + 1.2);
      o.connect(g); o.start(t); o.stop(t + 1.3);
    }
  }
  function soundTick(now) {
    if (!sndOn || sndDone || !P) return;
    var plan = NM.soundPlan(P);
    if (NM.soundDue(plan, now, false)) { sndDone = true; play(plan.kind); }
  }
  function tick() {
    if (!box) return;
    clearTimeout(timer);
    var now = Date.now();
    set('nmName', LUx.name || '');
    if (!P) {   // no ZIP yet: the countdown, and the question
      set('nmCd', LUx.L.utc ? NM.clock((LUx.t0() - now) / 1000) : '');
      set('nmSt', 'Where to look needs your ZIP code.'); say('zip', 'Where to look needs your ZIP code.');
      $('nmZip').hidden = false; $('nmLook').hidden = true; $('nmAfter').hidden = true;
      timer = setTimeout(tick, 1000 - now % 1000);
      return;
    }
    var s = (now - P.t0) / 1000, ph = NM.phase(P, now), r = P.r, v = P.v;
    soundTick(now);
    box.setAttribute('data-phase', ph);
    set('nmCd', NM.clock(-s));
    var see = r.best != null, st = '', dir = '', sub = '';
    if (ph === 'before') {
      st = 'Liftoff at ' + hm(P.t0) + (LUx.L.st === 'tbd' ? ', time to be confirmed' : '') + '. From ' + obs.zip + ': ' + r.level + '.';
    } else if (ph === 'rising') {
      st = 'Liftoff. It rises into view in about ' + Math.max(1, Math.round(v.first - s)) + ' s.';
    } else if (ph === 'look') {
      st = 'Look now';
    } else if (ph === 'out') {
      st = 'Liftoff. ' + (r.reason || 'Not in view from here.');
    } else st = 'The view is over.';
    if (r.sound && s >= 0 && s < (P.padKm / 0.343) + 5) {
      var left = Math.round(P.padKm / 0.343 - s);
      st += left > 0 ? ' You’ll hear it in about ' + left + ' seconds.' : ' You should hear it now.';
    }
    cur = target(now);
    if (cur && ph !== 'gone') {
      var d = ORB.dir16(cur.az), e = Math.max(0, Math.round(cur.el));
      dir = ph === 'look' ? d + ', ' + e + '° up' : 'Look toward ' + d + ', ' + e + ' degrees up';
      sub = W16[d] + ', ' + Math.round(cur.az) + '° from north' + (hd == null ? ' · the diagram has north up' : '');
      if (!see) sub += '. ' + r.reason;
    }
    set('nmSt', st);
    set('nmDir', dir); set('nmSub', sub);
    say(ph, ph === 'rising' ? 'Liftoff.' : ph === 'look' ? 'Look now. ' + dir : st);
    var after = ph === 'gone';
    $('nmLook').hidden = after || !cur; $('nmAfter').hidden = !after; $('nmZip').hidden = true;
    box.classList.toggle('nm-now', ph === 'look');
    draw();
    // once a second; ten times a second while the rocket is in view, so the arrow moves smoothly
    timer = setTimeout(tick, ph === 'look' ? 100 : 1000 - now % 1000);
  }

  // retime: the site's own feed each minute while open (Launch Library moves the time with each slip and to the real liftoff)
  function refresh() {
    clearTimeout(poll);
    poll = setTimeout(refresh, 60000);
    if (navigator.onLine === false) return;
    fetch('/launches.json', { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      if (!j) return;
      var all = (j.launches || []).concat(j.recent || []), f = null;
      for (var i = 0; i < all.length; i++) if (all[i] && all[i].id === LUx.L.id) { f = all[i]; break; }
      if (f && f.utc) NM.retime(f.utc, f.st);
    }).catch(function () {});
  }
  NM.retime = function (utc, st) {
    if (!LUx || !isFinite(Date.parse(utc)) || utc === LUx.LL.utc) return false;
    sndDone = false; LUx.LL.utc = utc; LUx.L.utc = utc; if (st) { LUx.LL.st = st; LUx.L.st = st; }
    replan(); if (!P) tick();
    return true;
  };

  // after the view: I saw it on the page, and a share card of the launch
  function sawIt() {
    var o = opener;
    NM.close();
    if (root.sawInit) root.sawInit();
    var s = $('saw'), k = 0;
    if (!s) { if (o) o.focus(); return; }
    s.scrollIntoView({ block: 'start' });
    // the log is read first (IndexedDB): then the form, or the entry already kept
    (function go() {
      var b = $('sawOpen');
      if (!s.hasAttribute('data-ready') && k++ < 40) { setTimeout(go, 50); return; }
      if (b && !b.hidden) b.click(); else { var x = $('sawEdit') || b; if (x) x.focus(); }
    })();
  }
  function card() {
    var sd = null; try { sd = JSON.parse($('sawData').textContent); } catch (e) {}
    var c = doc.createElement('canvas'); c.width = 1080; c.height = 1350;
    var g = c.getContext('2d'), F = '"Barlow Condensed","Barlow",system-ui,sans-serif', B = '"Barlow",system-ui,sans-serif';
    g.fillStyle = '#04050C'; g.fillRect(0, 0, 1080, 1350);
    // a few still stars, seeded from the launch id so the same launch gives the same card
    var seed = 0, id = LUx.L.id || 'x'; for (var i = 0; i < id.length; i++) seed = (seed * 31 + id.charCodeAt(i)) >>> 0;
    function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
    for (i = 0; i < 140; i++) { g.fillStyle = 'rgba(220,230,255,' + (0.25 + rnd() * 0.6).toFixed(2) + ')'; g.fillRect(Math.floor(rnd() * 1080), Math.floor(rnd() * 1350), rnd() < 0.15 ? 3 : 2, rnd() < 0.15 ? 3 : 2); }
    g.fillStyle = '#9FB4FF'; g.font = '600 40px ' + B; g.fillText((window.ES_tr && window.ES_tr('LAUNCH NIGHT')) || 'LAUNCH NIGHT', 90, 190);
    g.fillStyle = '#FFFFFF'; g.font = '600 104px ' + F;
    var words = String(LUx.name || '').split(' '), line = '', y = 330;
    for (i = 0; i < words.length; i++) { var tt = line ? line + ' ' + words[i] : words[i]; if (g.measureText(tt).width > 900 && line) { g.fillText(line, 90, y); y += 112; line = words[i]; } else line = tt; }
    if (line) g.fillText(line, 90, y);
    g.fillStyle = '#C9D3F2'; g.font = '500 46px ' + B;
    var when = new Date(P ? P.t0 : Date.parse(LUx.L.utc));
    g.fillText(when.toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }), 90, y + 110);
    if (sd) { g.fillText(sd.veh || '', 90, y + 180); g.font = '400 38px ' + B; g.fillText(String(sd.pad || '').slice(0, 52), 90, y + 240); }
    g.fillStyle = '#FFFFFF'; g.font = '600 52px ' + F; g.fillText('ASTRO RADAR', 90, 1240);
    g.fillStyle = '#9FB4FF'; g.font = '500 36px ' + B; g.fillText('astroradar.io', 90, 1290);
    var bx = $('nmCardBox'); bx.textContent = ''; bx.hidden = false;
    c.className = 'nm-canvas'; c.setAttribute('role', 'img'); c.setAttribute('aria-label', 'Share card: ' + (LUx.name || 'this launch') + ', on Astro Radar');
    bx.appendChild(c);
    var acts = el('div', 'nm-acts'); bx.appendChild(acts);
    c.toBlob(function (blob) {
      if (!blob) return;
      var name = 'astro-radar-' + (LUx.L.id || 'launch').slice(0, 12) + '.png', file = null;
      try { file = new File([blob], name, { type: 'image/png' }); } catch (e) {}
      if (file && navigator.share && navigator.canShare && navigator.canShare({ files: [file] })) {
        var sb = el('button', 'nm-b nm-pri', 'Share'); sb.type = 'button';
        sb.addEventListener('click', function () { navigator.share({ files: [file], title: LUx.name || (window.ES_tr && ES_tr('Launch night')) || 'Launch night' }).catch(function () {}); });
        acts.appendChild(sb);
      }
      var a = el('a', 'nm-b', 'Save the picture'); a.href = URL.createObjectURL(blob); a.download = name; acts.appendChild(a);
    }, 'image/png');
  }

  // wake lock: kept while the view is open and visible (the browser drops it when the tab hides; ask again when it comes back)
  function wake() {
    if (!box || !navigator.wakeLock || doc.visibilityState !== 'visible') return;
    navigator.wakeLock.request('screen').then(function (l) { lock = l; }, function () {});
  }
  function vis() { if (doc.visibilityState === 'visible') { wake(); if (box) tick(); } }

  // open: lu is lookup.js's hook (the launch, its ZIP place lookup and clouds); auto is true when it opened itself
  NM.open = function (lu, auto) {
    LUx = lu;
    if (box) return;
    opener = doc.activeElement;
    build();
    var o = (lu.obs && lu.obs()) || home();
    if (o) setObs(o); else tick();
    if (o && lu.cloudsNow && typeof lu.cloudsNow() === 'number') { cl = lu.cloudsNow(); replan(); }
    if (!auto && box.requestFullscreen) { try { box.requestFullscreen().catch(function () {}); } catch (e) {} }
    wake(); doc.addEventListener('visibilitychange', vis);
    refresh();
    ($('nmX')).focus();
  };
  NM.close = function () {
    if (!box) return;
    clearTimeout(timer); clearTimeout(poll); stopCompass();
    if (lock) { try { lock.release(); } catch (e) {} lock = null; }
    doc.removeEventListener('visibilitychange', vis); doc.removeEventListener('keydown', esc);
    if (doc.fullscreenElement) { try { doc.exitFullscreen(); } catch (e) {} }
    if (ac) { try { ac.close(); } catch (e) {} ac = null; }
    sndOn = false; sndDone = false;
    said = ''; saidAt = 0;
    box.remove(); box = null; P = null; cur = null;
    doc.documentElement.classList.remove('nm-on');
    if (opener && opener.focus && doc.contains(opener)) opener.focus();
    if (LUx && LUx.closed) LUx.closed();
  };
  NM.state = function () { return { open: !!box, phase: box && box.getAttribute('data-phase'), heading: hd, target: cur, plan: P && { t0: P.t0, first: P.v.first, last: P.v.last, level: P.r.level, padKm: P.padKm } }; };
})(typeof window !== 'undefined' ? window : globalThis);
