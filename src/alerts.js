/* Launch alerts in the browser (docs/ALERTS-SETUP.md; the Worker's side is worker/src/alertstate.js). build.py writes it to dist/alerts.js
   with the alert Worker's address in place of __ALERTS_URL__, only when alerts are on (data/config.json "alerts", or ALERTS=on).
   Every "Get alerts" button (.al-bell) carries what it can follow: data-al-l (a launch id) with its name, data-al-p (a pad) with its
   name, data-al-v (a provider) with its name. A tap opens one sheet: what to follow, which alerts, and how (notifications or email).
   - Notifications: on an iPhone or iPad only from the Home Screen app (iOS 16.4 and later), so in Safari the sheet first explains Add to
     Home Screen; elsewhere the permission is asked on the tap itself, never on load. The browser's subscription goes to the Worker, which
     answers with a token this browser keeps (radar.alerts, with what it follows), and on each visit (once a day) the page sends its current
     subscription and choices again, since browsers do not reliably say when a subscription changes.
   - Email: the address goes to the Worker, which sends a confirmation; nothing is followed until it is confirmed. Nothing is kept here.
   Go outside, and the default "only launches I may see from my ZIP" (Worker: scope sky), need the home ZIP this browser saved (radar.zipinfo); only its ZIP, latitude and longitude are sent, and only then. */
(function () {
  'use strict';
  var API = '__ALERTS_URL__'.replace(/\/$/, ''), K = 'radar.alerts', DAY = 86400000;
  // the defaults for a new subscription (the Worker's DEFAULT_ON): an hour and ten minutes before, and a scrub, slip or hold
  var KINDS = [['h1', '1 hour before'], ['m10', '10 minutes before'], ['move', 'Scrub, slip or hold'], ['d1', '24 hours before'], ['m30', '30 minutes before'], ['m5', '5 minutes before'],
    ['lift', 'Liftoff'], ['res', 'The result'], ['go', 'Go outside, when your ZIP can likely see it and the sky is clear enough']];
  var DEF = { d1: false, h1: true, m30: false, m10: true, m5: false, move: true, lift: false, res: false, go: false };
  var REGIONS = [['fl', 'Florida'], ['ca', 'California'], ['tx', 'Texas'], ['rest', 'Everywhere else']];
  var cfg = null, cfgP = null;

  function get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
  function put(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function el(t, a, kids) {
    var n = document.createElement(t);
    if (a) Object.keys(a).forEach(function (k) { if (k === 'text') n.textContent = a[k]; else if (k === 'cls') n.className = a[k]; else if (a[k] != null && a[k] !== false) n.setAttribute(k, a[k] === true ? '' : a[k]); });
    (kids || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }
  function config() {
    if (!cfgP) cfgP = fetch(API + '/alerts/config', { cache: 'no-store' }).then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) { cfg = j; return j; }, function () { cfgP = null; return null; });
    return cfgP;
  }
  function zipinfo() { var z = get('radar.zipinfo'), s = get('radar.zip'); return z && s && z.zip && typeof z.lat === 'number' && typeof z.lon === 'number' ? { zip: z.zip, lat: z.lat, lon: z.lon } : null; }
  function tz() { try { return Intl.DateTimeFormat().resolvedOptions().timeZone || 'America/New_York'; } catch (e) { return 'America/New_York'; } }
  var ua = navigator.userAgent || '', IOS = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var STANDALONE = (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
  var CAN_PUSH = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window && window.isSecureContext;
  var ROOT = (function () { var s = document.currentScript && document.currentScript.getAttribute('src') || '/alerts.js'; return s.replace(/alerts\.js.*$/, ''); })();
  function sw() {
    return navigator.serviceWorker.getRegistration(ROOT || '/').then(function (r) { return r || navigator.serviceWorker.register(ROOT + 'sw.js'); })
      .then(function () { return navigator.serviceWorker.ready; });
  }
  function key(b64) { var s = atob(b64.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((b64.length + 3) % 4)), u = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; }
  function call(path, method, body, token) {
    var h = { 'Content-Type': 'application/json' };
    if (token) h.Authorization = 'Bearer ' + token;
    return fetch(API + '/alerts/' + path, { method: method, headers: h, body: body ? JSON.stringify(body) : undefined, cache: 'no-store' });
  }

  // what this browser follows by push (radar.alerts): { t: token, f: {l, p, v}, ty: {...}, mute, zip: bool, at: last sync }
  function mine() { var s = get(K); return s && s.t && s.f ? s : null; }
  function follows(s, what) { if (!s) return false; return (what.l && s.f.l.indexOf(what.l) >= 0) || (what.p && s.f.p.indexOf(what.p) >= 0) || (what.v && s.f.v.indexOf(what.v) >= 0); }
  function label() {
    var s = mine();
    [].forEach.call(document.querySelectorAll('.al-bell'), function (b) {
      var on = follows(s, what(b));
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.classList.toggle('on', on);
      var t = b.querySelector('.al-t') || b;
      t.textContent = on ? 'Alerts on' : 'Get alerts';
    });
  }
  function what(b) { var d = b.dataset; return { l: d.alL || null, ln: d.alLn || '', p: d.alP || null, pn: d.alPn || '', v: d.alV || null, vn: d.alVn || '' }; }

  var dlg = null, opener = null;
  // Escape (the dialog's cancel), the Close button and a tap outside all come here; focus goes back to the button that opened the sheet
  function close() { if (dlg) { if (dlg.close) dlg.close(); dlg.remove(); dlg = null; if (opener && opener.focus && document.contains(opener)) opener.focus(); opener = null; } }

  function open(b) {
    close();
    opener = b;
    var w = what(b), s = mine(), z = zipinfo();
    var msg = el('p', { cls: 'al-msg', role: 'status', 'aria-live': 'polite' });
    function say(t) { msg.textContent = t; }
    var box = function (name, text, on, dis) {
      var i = el('input', { type: 'checkbox', name: name, checked: on, disabled: dis });
      return el('label', { cls: 'al-c' }, [i, el('span', { text: text })]);
    };
    // what to follow: what this button offers, ticked; and what this browser already follows, kept
    var fol = el('fieldset', { cls: 'al-f' }, [el('legend', { text: 'Follow' })]);
    if (w.l) fol.appendChild(box('l', 'This launch' + (w.ln ? ': ' + w.ln : ''), true));
    if (w.p) fol.appendChild(box('p', 'Every launch from ' + (w.pn || 'this pad'), !w.l || (s && s.f.p.indexOf(w.p) >= 0)));
    if (w.v) fol.appendChild(box('v', 'Every ' + (w.vn || 'provider') + ' launch', !w.l && !w.p || (s && s.f.v.indexOf(w.v) >= 0)));
    if (w.p || w.v) fol.appendChild(box('mute', 'Mute Starlink', s ? !!s.mute : false));
    var more = el('details', { cls: 'al-more' }, [el('summary', { text: 'More choices' })]);
    var rg = el('fieldset', { cls: 'al-f' }, [el('legend', { text: 'Every launch in' })]);
    REGIONS.forEach(function (r) { rg.appendChild(box('r-' + r[0], r[1], !!(s && s.f.r && s.f.r.indexOf(r[0]) >= 0))); });
    more.appendChild(rg);
    more.appendChild(box('crew', 'Only crewed launches (for pads, providers and regions)', !!(s && s.crew)));
    var qhv = (s && s.qh) || null, hrs = function (n, cur) {
      var sel = el('select', { name: n, cls: 'al-sel', 'aria-label': n === 'qf' ? 'Quiet from' : 'Quiet until' }, [el('option', { value: '', text: 'none' })]);
      for (var h = 0; h < 24; h++) { var o = el('option', { value: String(h), text: h + ':00' }); if (cur === h) o.selected = true; sel.appendChild(o); }
      return sel;
    };
    more.appendChild(el('p', { cls: 'al-note', text: 'Quiet hours, in the time zone of this device: reminders are skipped, and a scrub or result comes without a sound.' }));
    more.appendChild(el('div', { cls: 'al-row' }, [el('span', { text: 'From' }), hrs('qf', qhv && qhv.from), el('span', { text: 'to' }), hrs('qt', qhv && qhv.to)]));
    var ty = el('fieldset', { cls: 'al-f' }, [el('legend', { text: 'Tell me' })]);
    KINDS.forEach(function (k) { ty.appendChild(box('t-' + k[0], k[1], s && s.ty && typeof s.ty[k[0]] === 'boolean' ? s.ty[k[0]] && (k[0] !== 'go' || !!z) : DEF[k[0]], k[0] === 'go' && !z)); });
    if (!z) ty.appendChild(el('p', { cls: 'al-note', text: 'Go outside needs your ZIP code: set it under Can you see it? on the Next tab.' }));
    // which launches: with a ZIP, the reminders can be held to launches it may see from there (the Worker rates them with the site's own model)
    var sc = (s && s.sc) || 'sky', scope = el('fieldset', { cls: 'al-f' }, [el('legend', { text: 'Which launches' })]);
    [['sky', 'Only launches I may see from my ZIP'], ['all', 'Every launch I follow']].forEach(function (o) {
      var i = el('input', { type: 'radio', name: 'scope', value: o[0], checked: sc === o[0] || (o[0] === 'sky' && sc !== 'all') });
      i.checked = sc === o[0] || (o[0] === 'sky' && sc !== 'all');
      scope.appendChild(el('label', { cls: 'al-c' }, [i, el('span', { text: o[1] })]));
    });
    if (!z) scope.appendChild(el('p', { cls: 'al-note', text: 'With no ZIP set, every launch you follow is sent. Set your ZIP under Can you see it? on the Next tab.' }));
    // quiet hours made easy (Phase 18 F1): one box for the night, 10 PM to 7 AM on this device; other hours stay under More choices
    var night = box('night', 'Quiet at night, 10 PM to 7 AM', !!(qhv && qhv.from === 22 && qhv.to === 7));
    var sum = el('p', { cls: 'al-sum', 'aria-live': 'polite' }), pre = el('div', { cls: 'al-pre' });
    var form = el('form', { cls: 'al-form', novalidate: true }, [fol, ty, scope, night, sum, pre, more]);
    function prefs() {
      var f = { l: [], p: [], v: [], r: [] }, ty2 = {}, q = function (n) { var i = form.querySelector('[name="' + n + '"]'); return i ? i.checked : null; };
      if (s) { f.l = s.f.l.slice(); f.p = s.f.p.slice(); f.v = s.f.v.slice(); }
      REGIONS.forEach(function (r) { if (q('r-' + r[0])) f.r.push(r[0]); });
      var qf = form.querySelector('[name=qf]').value, qt = form.querySelector('[name=qt]').value;
      var qh = qf !== '' && qt !== '' && qf !== qt ? { from: +qf, to: +qt } : null;
      if (q('night')) qh = { from: 22, to: 7 };
      [['l', w.l], ['p', w.p], ['v', w.v]].forEach(function (x) {
        var on = q(x[0]); if (on == null || !x[1]) return;
        var a = f[x[0]], i = a.indexOf(x[1]);
        if (on && i < 0) a.push(x[1]); if (!on && i >= 0) a.splice(i, 1);
      });
      KINDS.forEach(function (k) { ty2[k[0]] = !!q('t-' + k[0]); });
      var mute = q('mute');
      var sk = form.querySelector('[name=scope]:checked');
      return { follows: f, types: ty2, mute: mute == null ? !!(s && s.mute) : mute, crew: !!q('crew'), qh: qh, zip: ty2.go || !sk || sk.value === 'sky' ? zipinfo() : null, scope: sk ? sk.value : 'sky', tz: tz(), lang: lang() };
    }
    // what you get, in one line, and an example of the first alert you would get (the Worker's own wording, worker/src/alerts.js message)
    // in the page's language: the summary is put together from parts, so it carries both (es.js translates whole lines only)
    var ES = document.documentElement.lang === 'es';
    var KW = ES ? { d1: 'un día antes', h1: 'una hora antes', m30: '30 minutos antes', m10: '10 minutos antes', m5: '5 minutos antes', move: 'una suspensión, un retraso o una pausa',
      lift: 'el despegue', res: 'el resultado', go: 'Sal a verlo' }
      : { d1: 'a day before', h1: 'an hour before', m30: '30 minutes before', m10: '10 minutes before', m5: '5 minutes before', move: 'a scrub, slip or hold',
      lift: 'liftoff', res: 'the result', go: 'Go outside' };
    var RG = ES ? { fl: 'Florida', ca: 'California', tx: 'Texas', rest: 'el resto del mundo' } : { fl: 'Florida', ca: 'California', tx: 'Texas', rest: 'the rest of the world' };
    function list(a) { var y = ES ? ' y ' : ' and '; return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + y + a[a.length - 1]; }
    function paint() {
      var p = prefs(), f = p.follows, who = [];
      if (w.l && f.l.indexOf(w.l) >= 0) who.push(w.ln || (ES ? 'este lanzamiento' : 'this launch'));
      if (w.p && f.p.indexOf(w.p) >= 0) who.push((ES ? 'cada lanzamiento desde ' : 'every launch from ') + (w.pn || (ES ? 'esta plataforma' : 'this pad')));
      if (w.v && f.v.indexOf(w.v) >= 0) who.push((ES ? 'cada lanzamiento de ' : 'every ') + (w.vn || (ES ? 'este proveedor' : 'provider')) + (ES ? '' : ' launch'));
      var nOther = f.l.length + f.p.length + f.v.length - who.length;
      if (nOther > 0) who.push(ES ? (nOther === 1 ? 'uno más que sigues' : nOther + ' más que sigues') : (nOther === 1 ? 'one more you follow' : nOther + ' more you follow'));
      REGIONS.forEach(function (r) { if (f.r.indexOf(r[0]) >= 0) who.push((ES ? 'cada lanzamiento en ' : 'every launch in ') + RG[r[0]]); });
      var kinds = KINDS.filter(function (k) { return p.types[k[0]]; }).map(function (k) { return KW[k[0]]; });
      if (!who.length || !kinds.length) { sum.textContent = ES ? 'Elige qué seguir y al menos una alerta.' : 'Pick something to follow and at least one alert.'; pre.hidden = true; return; }
      var zp = p.scope === 'sky' && p.zip ? p.zip.zip : '';
      sum.textContent = (ES ? 'Recibes alertas de ' : 'You get alerts for ') + list(who) + ': ' + list(kinds) + '.'
        + (zp ? (ES ? ' Solo lanzamientos que quizá veas desde ' : ' Only launches you may see from ') + zp + '.' : '')
        + (p.qh ? (ES ? ' En silencio de ' : ' Quiet from ') + p.qh.from + ':00' + (ES ? ' a ' : ' to ') + p.qh.to + ':00.' : '');
      // an example of the first alert you would get, in the Worker's own words (worker/src/alerts.js message, and messageEs on the Spanish
      // pages: change them together)
      var k = ['h1', 'm10', 'm30', 'd1', 'm5', 'move', 'lift', 'res', 'go'].filter(function (x) { return p.types[x]; })[0], nm = w.ln || (ES ? 'Próximo lanzamiento' : 'Next launch');
      var at = new Date(Date.UTC(2027, 0, 15, 0, 15)).toLocaleTimeString(ES ? 'es-US' : 'en-US', { hour: 'numeric', minute: '2-digit', timeZoneName: 'short' });
      if (ES) at = at.replace(/GMT-(?=\d)/, 'GMT\u2212');
      var soon = function (n) { return [nm + ': despega en ' + n, 'Despegue: ' + at + '. Míralo en vivo desde la página del lanzamiento.']; };
      var M = ES ? { h1: soon('1 hora'), m10: soon('10 minutos'), m30: soon('30 minutos'), m5: soon('5 minutos'),
        d1: [nm + ': despega mañana', 'Despegue: ' + at + '. Los horarios pueden cambiar: te avisaremos si pasa.'], move: [nm + ' se retrasó', 'Ahora ' + at + ', 2 h más tarde.'],
        lift: [nm + ' despegó', 'Despegue: ' + at + '. Míralo en vivo.'], res: [nm + ': un éxito', 'Despegó, y el lanzamiento fue un éxito.'],
        go: ['Sal a verlo: ' + nm, 'Mira hacia el este, a unos 20 grados de altura. Es una estimación del modelo.'] }[k] : { h1: [nm + ': liftoff in 1 hour', 'Liftoff ' + at + '. Watch live from the launch page.'], m10: [nm + ': liftoff in 10 minutes', 'Liftoff ' + at + '. Watch live from the launch page.'],
        m30: [nm + ': liftoff in 30 minutes', 'Liftoff ' + at + '. Watch live from the launch page.'], m5: [nm + ': liftoff in 5 minutes', 'Liftoff ' + at + '. Watch live from the launch page.'],
        d1: [nm + ': liftoff tomorrow', 'Liftoff ' + at + '. Times can move: we will tell you if it does.'], move: [nm + ' moved later', 'Now ' + at + ', 2 h later.'],
        lift: [nm + ' lifted off', 'Liftoff at ' + at + '. Watch it live.'], res: [nm + ': a success', 'Liftoff, and the launch was a success.'],
        go: ['Go outside: ' + nm, 'Look east, about 20 degrees up. A modeled estimate.'] }[k];
      pre.hidden = false; pre.textContent = '';
      pre.appendChild(el('small', { text: ES ? 'Ejemplo' : 'Example' }));
      pre.appendChild(el('b', { text: M[0], lang: ES ? 'es' : 'en' })); pre.appendChild(el('span', { text: M[1], lang: ES ? 'es' : 'en' }));
    }
    form.addEventListener('change', paint);
    paint();
    var how = el('div', { cls: 'al-how' });
    var head = el('div', { cls: 'al-top' }, [el('h2', { cls: 'al-h', id: 'alH', text: s ? 'Your alerts' : 'Get alerts' }),
      el('button', { type: 'button', cls: 'al-x', 'aria-label': 'Close', text: '×' })]);
    dlg = el('dialog', { cls: 'al-dlg', 'aria-labelledby': 'alH' }, [head, form, how, msg]);
    head.querySelector('.al-x').addEventListener('click', close);
    dlg.addEventListener('cancel', function (e) { e.preventDefault(); close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    document.body.appendChild(dlg);
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');

    // notifications
    var pushPart = el('div', { cls: 'al-part' });
    how.appendChild(pushPart);
    if (s) {
      var save = el('button', { type: 'button', cls: 'al-btn', text: 'Save' }), off = el('button', { type: 'button', cls: 'al-lnk', text: 'Turn off all alerts' }),
        tst = el('button', { type: 'button', cls: 'al-btn al-ghost', text: 'Send a test' });
      pushPart.appendChild(el('p', { cls: 'al-note', text: 'Notifications are on in this browser.' }));
      pushPart.appendChild(el('div', { cls: 'al-row' }, [save, tst, off]));
      tst.addEventListener('click', function () {
        tst.disabled = true; say('Sending a test…');
        call('test', 'POST', null, mine().t).then(function (r) { say(r.status === 429 ? 'Three tests an hour is the limit. Try again later.' : r.ok ? 'A test is on its way. It says it is a test.' : 'Could not send a test.'); }, function () { say('Could not send a test. Check your connection.'); })
          .then(function () { tst.disabled = false; });
      });
      save.addEventListener('click', function () {
        var p = prefs(), cur = mine();
        say('Saving…');
        call('me', 'PUT', p, cur.t).then(function (r) { if (r.status === 404) { put(K, null); throw 'gone'; } if (!r.ok) throw 0; return r.json(); }).then(function (j) {
          if (j.deleted) { put(K, null); say('Nothing left to follow, so alerts are off in this browser.'); }
          else { put(K, { t: cur.t, f: p.follows, ty: p.types, mute: p.mute, crew: p.crew, qh: p.qh, sc: p.scope, at: Date.now() }); say('Saved.'); }
          label();
        }, function (e) { say(e === 'gone' ? 'These alerts were turned off. Tap Get alerts to turn them on again.' : 'Could not save. Check your connection and try again.'); label(); });
      });
      off.addEventListener('click', function () {
        var cur = mine();
        say('Turning off…');
        call('me', 'DELETE', null, cur.t).then(function (r) { if (!r.ok && r.status !== 404) throw 0; put(K, null); label(); say('All alerts are off. Nothing about this browser is kept.'); off.disabled = save.disabled = true;
          if (CAN_PUSH) sw().then(function (reg) { return reg.pushManager.getSubscription(); }).then(function (x) { if (x) x.unsubscribe(); }).catch(function () {}); },
        function () { say('Could not turn them off. Check your connection and try again.'); });
      });
    } else if (IOS && !STANDALONE) {
      pushPart.appendChild(el('h3', { cls: 'al-h3', text: 'Notifications on iPhone' }));
      pushPart.appendChild(el('p', { cls: 'al-note', text: 'An iPhone shows alerts from Astro Radar once it is on your Home Screen:' }));
      pushPart.appendChild(el('ol', { cls: 'al-steps' }, [el('li', { text: 'Tap Share at the bottom of Safari.' }), el('li', { text: 'Tap Add to Home Screen, then Add.' }),
        el('li', { text: 'Open Astro Radar from your Home Screen and tap Get alerts again.' })]));
    } else if (CAN_PUSH) {
      var on = el('button', { type: 'button', cls: 'al-btn', text: 'Turn on notifications' });
      pushPart.appendChild(on);
      if (window.Notification && Notification.permission === 'denied') { on.disabled = true; pushPart.appendChild(el('p', { cls: 'al-note', text: 'Notifications are blocked for this site in your browser settings.' })); }
      var ready = Promise.all([config(), sw()]);
      on.addEventListener('click', function () {
        var p = prefs();
        if (!p.follows.l.length && !p.follows.p.length && !p.follows.v.length && !p.follows.r.length) { say('Pick something to follow first.'); return; }
        on.disabled = true; say('Asking your browser…');
        // the permission is asked by subscribe itself, inside this tap (Safari needs it there)
        ready.then(function (x) {
          var c = x[0], reg = x[1];
          if (!c || !c.push || !c.key) throw 'off';
          return reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key(c.key) });
        }).then(function (sub) {
          p.sub = sub.toJSON();
          return call('push', 'POST', p);
        }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
          put(K, { t: j.token, f: p.follows, ty: p.types, mute: p.mute, crew: p.crew, qh: p.qh, sc: p.scope, at: Date.now() });
          label(); say('Alerts are on. We will notify you here.');
          on.textContent = 'Notifications on';
        }, function (e) {
          on.disabled = false;
          say(e === 'off' ? 'Notifications are not available right now.' + (EM ? ' Try email instead.' : '')
            : window.Notification && Notification.permission === 'denied' ? 'Notifications are blocked for this site in your browser settings.'
              : EM ? 'Could not turn on notifications. Try again, or use email.' : 'Could not turn on notifications. Try again.');
        });
      });
    } else {
      var noPush = el('p', { cls: 'al-note', text: 'This browser cannot show notifications.' });
      pushPart.appendChild(noPush);
      config().then(function (c) { if (c && c.email) noPush.textContent = 'This browser cannot show notifications. Email works anywhere.'; });
    }

    // email: shown only when the Worker says it can send (no sending key, no form: push only)
    var EM = false;
    var em = el('input', { type: 'email', name: 'email', id: 'alEm', autocomplete: 'email', inputmode: 'email', placeholder: 'you@example.com', required: true, maxlength: '254' });
    var send = el('button', { type: 'submit', cls: 'al-btn al-ghost', text: 'Email me' });
    var ef = el('form', { cls: 'al-em', novalidate: true }, [el('label', { 'for': 'alEm', cls: 'al-h3', text: 'Or by email' }), el('div', { cls: 'al-row' }, [em, send]),
      el('p', { cls: 'al-note', text: 'We email you a link to confirm first. Every email has a one tap unsubscribe that deletes your address, and a link to see and change what you get.' })]);
    ef.hidden = true;
    how.appendChild(ef);
    config().then(function (c) { if (c && c.email) { EM = true; ef.hidden = false; } });
    ef.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = em.value.trim(), p = prefs();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) { say('Enter your email address.'); em.focus(); return; }
      if (!p.follows.l.length && !p.follows.p.length && !p.follows.v.length && !p.follows.r.length) { say('Pick something to follow first.'); return; }
      if (s) { p.follows = { l: w.l && form.querySelector('[name=l]') && form.querySelector('[name=l]').checked ? [w.l] : [], p: [], v: [], r: p.follows.r };
        if (w.p && form.querySelector('[name=p]') && form.querySelector('[name=p]').checked) p.follows.p = [w.p];
        if (w.v && form.querySelector('[name=v]') && form.querySelector('[name=v]').checked) p.follows.v = [w.v]; }
      p.email = v;
      send.disabled = true; say('Sending…');
      config().then(function (c) { if (!c || !c.email) throw 'off'; return call('email', 'POST', p); }).then(function (r) {
        if (r.status === 429) throw 'many'; if (!r.ok) throw 0;
        say('Check your inbox: we sent a link to confirm. Nothing is sent until you do.'); em.value = '';
      }).catch(function (e2) { say(e2 === 'off' ? 'Email alerts are not available right now.' : e2 === 'many' ? 'Too many tries. Try again in an hour.' : 'Could not send. Check the address and your connection.'); })
        .then(function () { send.disabled = false; });
    });
    var first = form.querySelector('input'); if (first) first.focus();
  }

  // on every visit, at most once a day: send this browser's current subscription and choices again (and forget them if the Worker has)
  // the page's language: the Worker writes this subscription's alerts in it (worker/src/alerts.js messageEs)
  function lang() { return document.documentElement.lang === 'es' ? 'es' : 'en'; }

  function sync() {
    var s = mine();
    if (!s || !CAN_PUSH || (s.at && Date.now() - s.at < DAY)) return;
    navigator.serviceWorker.getRegistration(ROOT || '/').then(function (reg) { return reg && reg.pushManager.getSubscription(); }).then(function (sub) {
      if (!sub) return;
      var p = { follows: s.f, types: s.ty, mute: s.mute, crew: !!s.crew, qh: s.qh || null, scope: s.sc || 'sky', zip: (s.ty && s.ty.go) || s.sc !== 'all' ? zipinfo() : null, tz: tz(), lang: lang(), sub: sub.toJSON() };
      return call('me', 'PUT', p, s.t).then(function (r) {
        if (r.status === 404) { put(K, null); label(); return; }
        if (r.ok) { s.at = Date.now(); put(K, s); }
      });
    }).catch(function () {});
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.al-bell');
    if (!b) return;
    e.preventDefault();
    open(b);
  });
  window.radarAlerts = { label: label, open: open };
  label();
  if (document.readyState === 'complete') setTimeout(sync, 2000); else window.addEventListener('load', function () { setTimeout(sync, 2000); });
})();
