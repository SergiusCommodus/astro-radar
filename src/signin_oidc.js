/* Astro Radar: the sign in page, /signin/, for Sign in with Astro (signin_page.py, auth.py mode "astro", docs/SIGNIN-ASTRO.md). Runs after
   account.js, which provides radarAuth. Astro is an OpenID Connect provider; Radar is a public client: the authorization code flow with PKCE
   (S256), no client secret, `state` and `nonce` checked, the ID token's signature checked against Astro's published keys (Web Crypto, RS256 or
   ES256) with its issuer, audience, expiry and nonce. Radar asks for the scopes openid, profile and astro.plus and keeps only the name, whether
   Astro Plus is on, whether Astro confirmed 18 and over, the access token and when it ends (localStorage radar.auth); during the round trip the
   check values live in radar.authflow for ten minutes and are removed when the person comes back. Radar never sees an Astro password. After
   signing in it goes back where the person was (?next=, a path on this site only). No hyphens in copy. */
(function () {
  'use strict';
  var A = window.radarAuth, $ = function (id) { return document.getElementById(id); };
  if (!A || !A.oidc) return;
  var ISS = A.issuer, CID = A.clientId, FLOW = A.STORE + 'flow', SCOPE = 'openid profile astro.plus', TEN = 10 * 60 * 1000;
  var msg = $('siMsg'), out = $('siOut'), inn = $('siIn'), age = $('siAge');
  var q = new URLSearchParams(location.search);
  var NEXT = 'radar.next';
  var ssGet = function () { try { return sessionStorage.getItem(NEXT); } catch (e) { return null; } };
  var ssSet = function (v) { try { sessionStorage.setItem(NEXT, v); } catch (e) {} };
  var ssDel = function () { try { sessionStorage.removeItem(NEXT); } catch (e) {} };
  if (q.get('next')) ssSet(A.safeNext(q.get('next')));
  var next = function () { return A.safeNext(ssGet() || '/'); };
  $('siSkip').href = next();
  var ISSORIGIN = ISS.replace(/^(https?:\/\/[^\/]+).*$/, '$1');
  var REDIRECT = location.origin + location.pathname;  // exactly the registered return address: /signin/ or its Spanish twin

  function say(text, ok) { msg.textContent = text; msg.hidden = !text; msg.className = 'si-msg' + (ok ? ' ok' : ''); }
  function busy(on) { [].forEach.call(document.querySelectorAll('#siOut button'), function (b) { b.disabled = on; }); }
  var h1 = document.querySelector('main h1'), sub = document.querySelector('.si > .sub');
  function show(which) {
    out.hidden = which !== 'out'; inn.hidden = which !== 'in'; age.hidden = which !== 'age';
    h1.textContent = which === 'out' ? 'Sign in to Astro Radar' : 'Your account';
    sub.hidden = which !== 'out';
    document.title = h1.textContent + ' · Astro Radar';
  }
  function clean() { history.replaceState(null, '', location.pathname); }
  function dropFlow() { try { localStorage.removeItem(FLOW); } catch (e) {} }

  // what went wrong, in plain words. Errors from Astro are never shown as they came.
  function plain(err) {
    var m = String((err && (err.message || err.error || err)) || '');
    if (/access_denied|cancel/i.test(m)) return 'Sign in was cancelled. Nothing was changed.';
    if (/age_not_confirmed|under_?age|not_?18|^age$/i.test(m)) return 'Astro has not confirmed that you are 18 or older. Open Astro to confirm your age, then sign in again.';
    if (/state|expired|flow/i.test(m)) return 'That sign in link has expired or was opened in another browser. Start again here.';
    if (/network|fetch|load|discovery|endpoint/i.test(m)) return 'Astro could not be reached just now. Check your connection and try again.';
    if (/rate|too many|429/i.test(m)) return 'Too many tries. Wait a minute, then try again.';
    return 'Sign in did not work. Try again in a moment.';
  }

  function done() { var n = next(); ssDel(); location.replace(n); }

  function yours() {
    var ul = $('siYours'), rem = {};
    try { rem = JSON.parse(localStorage.getItem('radar.rem') || '{}') || {}; } catch (e) {}
    var ids = Object.keys(rem);
    ul.textContent = '';
    var empty = function (t) { var li = document.createElement('li'); li.className = 'si-empty'; li.textContent = t; ul.appendChild(li); };
    if (!ids.length) return empty('No reminders yet. Set a reminder on any launch and it shows here.');
    fetch('/launches.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (f) {
      var L = (f.launches || []).filter(function (l) { return rem[l.id]; });
      if (!L.length) return empty('The launches you set reminders for have flown or left the list.');
      L.forEach(function (l) {
        var li = document.createElement('li'), t = document.createElement('span'), a = document.createElement('a'), s = document.createElement('span');
        t.className = 't'; a.href = '/launch/' + encodeURIComponent(l.id) + '/'; a.textContent = l.mis || l.veh || 'Launch';
        var d = new Date(l.utc);
        s.textContent = (l.veh ? l.veh + ' · ' : '') + (isNaN(d) ? '' : d.toLocaleString([], { weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }));
        t.appendChild(a); t.appendChild(s); li.appendChild(t); ul.appendChild(li);
      });
    }).catch(function () { empty('The launch list could not be loaded just now.'); });
  }

  function draw() {
    var s = A.session();
    if (!s) { show('out'); return; }
    A.render(s);
    if (!s.age) { show('age'); return; }
    $('siName').textContent = (s.name || 'your Astro account').slice(0, 40);
    show('in'); yours();
    if (location.hash === '#yours') $('yours').scrollIntoView();
  }

  // ---- the round trip
  var b64 = function (buf) { var s = ''; new Uint8Array(buf).forEach(function (c) { s += String.fromCharCode(c); }); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
  var unb64 = function (t) { t = t.replace(/-/g, '+').replace(/_/g, '/'); while (t.length % 4) t += '='; var s = atob(t), a = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a; };
  var rand = function (n) { return b64(crypto.getRandomValues(new Uint8Array(n))); };
  var utf8 = function (s) { return new TextEncoder().encode(s); };
  var jget = function (u, o) { return fetch(u, o || { credentials: 'omit' }).then(function (r) { if (!r.ok) throw new Error('endpoint ' + r.status); return r.json(); }); };
  var onIssuer = function (u) { return typeof u === 'string' && u.indexOf(ISSORIGIN + '/') === 0; };  // every endpoint must be on the issuer's own origin

  function discover() {
    return jget(ISS + '/.well-known/openid-configuration').then(function (d) {
      if (!d || d.issuer !== ISS || !onIssuer(d.authorization_endpoint) || !onIssuer(d.token_endpoint) || !onIssuer(d.jwks_uri)) throw new Error('discovery');
      return d;
    });
  }

  function start() {
    say(''); busy(true);
    discover().then(function (d) {
      var verifier = rand(32), state = rand(16), nonce = rand(16);
      return crypto.subtle.digest('SHA-256', utf8(verifier)).then(function (h) {
        try { localStorage.setItem(FLOW, JSON.stringify({ v: verifier, s: state, n: nonce, exp: Date.now() + TEN })); } catch (e) { throw new Error('flow'); }
        var u = new URL(d.authorization_endpoint);
        u.searchParams.set('response_type', 'code'); u.searchParams.set('client_id', CID); u.searchParams.set('redirect_uri', REDIRECT);
        u.searchParams.set('scope', SCOPE); u.searchParams.set('state', state); u.searchParams.set('nonce', nonce);
        u.searchParams.set('code_challenge', b64(h)); u.searchParams.set('code_challenge_method', 'S256');
        location.assign(u.toString());
      });
    }).catch(function (e) { busy(false); say(plain(e)); });
  }

  // the ID token: its signature against the issuer's keys, then who it is for and whether it is fresh
  function verify(idt, nonce, d) {
    var parts = String(idt || '').split('.');
    if (parts.length !== 3) return Promise.reject(new Error('token'));
    var head, claims;
    try { head = JSON.parse(new TextDecoder().decode(unb64(parts[0]))); claims = JSON.parse(new TextDecoder().decode(unb64(parts[1]))); } catch (e) { return Promise.reject(new Error('token')); }
    var alg = head.alg, algo = alg === 'RS256' ? { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' } : alg === 'ES256' ? { name: 'ECDSA', namedCurve: 'P-256', hash: 'SHA-256' } : null;
    if (!algo) return Promise.reject(new Error('token'));
    return jget(d.jwks_uri).then(function (set) {
      var keys = (set.keys || []).filter(function (k) { return (!head.kid || k.kid === head.kid) && (k.use == null || k.use === 'sig') && k.kty === (alg === 'RS256' ? 'RSA' : 'EC'); });
      if (!keys.length) throw new Error('token');
      var jwk = { kty: keys[0].kty, n: keys[0].n, e: keys[0].e, crv: keys[0].crv, x: keys[0].x, y: keys[0].y, ext: true };
      Object.keys(jwk).forEach(function (k) { if (jwk[k] == null) delete jwk[k]; });
      var imp = alg === 'RS256' ? { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' } : { name: 'ECDSA', namedCurve: 'P-256' };
      return crypto.subtle.importKey('jwk', jwk, imp, false, ['verify']);
    }).then(function (key) {
      return crypto.subtle.verify(algo, key, unb64(parts[2]), utf8(parts[0] + '.' + parts[1]));
    }).then(function (ok) {
      var now = Date.now() / 1000, aud = claims.aud;
      if (!ok || claims.iss !== ISS || !(aud === CID || (Array.isArray(aud) && aud.indexOf(CID) >= 0)) || typeof claims.exp !== 'number' || claims.exp < now - 60
        || claims.nonce !== nonce || !claims.sub) throw new Error('token');
      return claims;
    });
  }

  function back(code, state) {
    var f = null;
    try { f = JSON.parse(localStorage.getItem(FLOW) || 'null'); } catch (e) {}
    dropFlow(); clean();
    if (!f || f.exp < Date.now() || !state || state !== f.s) { show('out'); say(plain('state')); return; }
    show('out'); busy(true); say('Signing you in…', true);
    discover().then(function (d) {
      var b = new URLSearchParams();
      b.set('grant_type', 'authorization_code'); b.set('code', code); b.set('redirect_uri', REDIRECT); b.set('client_id', CID); b.set('code_verifier', f.v);
      return jget(d.token_endpoint, { method: 'POST', credentials: 'omit', headers: { 'Content-Type': 'application/x-www-form-urlencoded', Accept: 'application/json' }, body: b.toString() })
        .then(function (t) { return verify(t.id_token, f.n, d).then(function (c) { return { t: t, c: c }; }); });
    }).then(function (r) {
      var exp = Math.min(Date.now() + (typeof r.t.expires_in === 'number' ? r.t.expires_in : 3600) * 1000, r.c.exp * 1000);
      var s = { name: String(r.c.name || '').slice(0, 80), plus: r.c.astro_plus === true, age: r.c.age_confirmed === true, at: typeof r.t.access_token === 'string' ? r.t.access_token : '', exp: exp };
      try { localStorage.setItem(A.STORE, JSON.stringify(s)); } catch (e) { throw new Error('flow'); }
      busy(false); say('');
      if (!s.age) { A.render(s); show('age'); return; }
      done();
    }).catch(function (e) { busy(false); say(plain(e)); });
  }

  var err = q.get('error'), code = q.get('code');
  if (err) { dropFlow(); clean(); show('out'); say(plain(err === 'access_denied' ? 'access_denied' : (q.get('error_description') && /18|age/i.test(q.get('error_description')) ? 'age' : err))); }
  else if (code) back(code, q.get('state'));
  else draw();

  $('siAstro').addEventListener('click', start);
  [].forEach.call(document.querySelectorAll('.si-signout'), function (b) {
    b.addEventListener('click', function () {
      b.disabled = true;
      A.clear().then(function () { b.disabled = false; show('out'); say('You are signed out on this browser.', true); A.render(null); });
    });
  });
})();
