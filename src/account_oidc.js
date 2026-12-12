/* Astro Radar: the account control in the header for Sign in with Astro (auth.py mode "astro", docs/SIGNIN-ASTRO.md). Built in only when sign in
   is on in that mode, as dist/account.js. Astro is an OpenID Connect provider and Radar is a public client (authorization code with PKCE, no
   secret). This file only reads what the sign in page (signin.js) kept in this browser (localStorage radar.auth: the name, whether Astro Plus
   is on, whether Astro confirmed 18 and over, the access token and when it ends), shows the name with a small menu (Your launches, Open Astro,
   Sign out) and signs out. Signed out it is a Sign in link and nothing is sent anywhere. Someone Astro has not confirmed as 18 or over sees
   none of their account: only a note to finish in Astro, and Sign out. Text goes in with textContent only. No hyphens in copy. */
(function () {
  'use strict';
  var box = document.getElementById('acct'), cfg = box || document.getElementById('authcfg');  // /signin/ has no header control, only its config
  if (!cfg) return;
  var ISS = cfg.getAttribute('data-iss'), CID = cfg.getAttribute('data-cid'), STORE = 'radar.auth', ASTRO = 'https://astrosocial.io/app/';
  var lsGet = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var lsDel = function (k) { try { localStorage.removeItem(k); } catch (e) {} };

  // where to come back to after signing in: a path on this site only (never another site, never //host, never back to /signin/)
  function safeNext(s) {
    return typeof s === 'string' && /^\/(?![\/\\])[^\s\\]*$/.test(s) && !/^\/(es\/)?signin(\/|$|\?|#)/.test(s) ? s : '/';
  }

  // the saved session, or null when there is none or it has ended (an ended one is removed). Nothing is asked of the network.
  function session() {
    var raw = lsGet(STORE), s = null;
    if (!raw) return null;
    try { s = JSON.parse(raw); } catch (e) { s = null; }
    if (!s || typeof s.name !== 'string' || typeof s.exp !== 'number' || s.exp <= Date.now()) { forget(); return null; }
    return s;
  }
  function forget() {
    try { Object.keys(localStorage).forEach(function (k) { if (k === STORE || k.indexOf(STORE) === 0) lsDel(k); }); sessionStorage.removeItem('radar.next'); } catch (e) {}
  }

  // the issuer's own address for ending a token, from its discovery document (best effort: the browser's copy is removed either way)
  function revoke(token) {
    if (!token) return Promise.resolve();
    return fetch(ISS + '/.well-known/openid-configuration', { credentials: 'omit' }).then(function (r) { return r.json(); }).then(function (d) {
      if (!d || typeof d.revocation_endpoint !== 'string' || d.revocation_endpoint.indexOf(ISS.replace(/^(https?:\/\/[^\/]+).*$/, '$1')) !== 0) return;
      var b = new URLSearchParams(); b.set('token', token); b.set('client_id', CID);
      return fetch(d.revocation_endpoint, { method: 'POST', credentials: 'omit', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: b.toString() });
    }).catch(function () {});
  }
  function clear() {
    var s = null; try { s = JSON.parse(lsGet(STORE) || 'null'); } catch (e) {}
    forget();  // gone from this browser first, so a slow network never leaves it signed in
    return revoke(s && s.at);
  }

  function item(tag, text, href) {
    var a = document.createElement(tag); a.textContent = text;
    if (href) { a.href = href; if (/^https:/.test(href)) { a.target = '_blank'; a.rel = 'noopener'; } }
    if (tag === 'button') a.type = 'button';
    return a;
  }
  function here() { return '/signin/?next=' + encodeURIComponent(safeNext(location.pathname + location.search + location.hash)); }
  function signedOut() {
    if (!box) return;
    box.textContent = '';
    var a = item('a', 'Sign in', here()); a.className = 'acct-in'; box.appendChild(a);
  }

  function render(s) {
    if (!box) return;
    if (!s) return signedOut();
    box.textContent = '';
    var d = document.createElement('details'); d.className = 'acct-m';
    var sm = document.createElement('summary'), n = document.createElement('span'), p = document.createElement('div');
    n.className = 'acct-n'; p.className = 'acct-p'; d.appendChild(sm);
    if (s.age) {
      var name = (s.name || 'Your account').slice(0, 40);
      sm.setAttribute('aria-label', 'Account: ' + name);
      n.textContent = name; sm.appendChild(n);
      if (s.plus) { var pl = document.createElement('p'); pl.className = 'acct-who'; pl.textContent = 'Astro Plus'; p.appendChild(pl); }
      p.appendChild(item('a', 'Your launches', '/signin/#yours'));
      p.appendChild(item('a', 'Open Astro', ASTRO));
    } else {
      sm.setAttribute('aria-label', 'Account');
      n.textContent = 'Account'; sm.appendChild(n);
      var who = document.createElement('p'); who.className = 'acct-who';
      who.textContent = 'Confirm in Astro that you are 18 or older to finish signing in.';
      p.appendChild(who); p.appendChild(item('a', 'Open Astro', ASTRO));
    }
    var out = item('button', 'Sign out'); p.appendChild(out);
    out.addEventListener('click', function () { out.disabled = true; clear().then(function () { location.reload(); }); });
    d.appendChild(p); box.appendChild(d);
    document.addEventListener('click', function (e) { if (d.open && !d.contains(e.target)) d.open = false; });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && d.open) { d.open = false; sm.focus(); } });
  }

  window.radarAuth = { oidc: true, issuer: ISS, clientId: CID, session: session, forget: forget, clear: clear, safeNext: safeNext, render: render, STORE: STORE };

  if (!box) return;
  var s = session();
  if (!s) {
    var a = box.querySelector('.acct-in');
    if (a && !/^\/(es\/)?signin\//.test(location.pathname)) a.href = here();
    return;
  }
  if (/^\/(es\/)?signin\//.test(location.pathname)) return;  // signin.js draws this page's state itself
  render(s);
})();
