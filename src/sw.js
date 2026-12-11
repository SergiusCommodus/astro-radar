/* Astro Radar service worker (build.py writes it to dist/sw.js with __VERSION__ and __SHELL__ filled in).
   It keeps these things, nothing else: the shell (the main page and the files it needs to draw), the hero's photo, and the last good
   launches.json. Every build has its own version, so a deploy installs a new worker that drops the old shell.
   - The main page: network first, so a deploy shows at once; the saved copy only when the network fails.
   - launches.json: network first; the saved copy only when the network fails, and then with X-Astro-Offline: 1 so the page says
     "Offline, showing last update" instead of passing old data off as live.
   - The shell files: from the saved copy (they are versioned with the worker).
   - The launch areas (earth/areas/: each launch site from space, shown on its launch page): saved the first time the page loads them, then served from the copy, in a cache named by a hash of those files, so a
     deploy that leaves them alone keeps it and one that changes them starts a new one. An older worker's world texture cache
     (radar-world-*) is dropped.
   - Every page of the site (a navigation): never a blank screen. A slow network (a phone on one bar) used to leave the screen empty until
     the request gave up, which on an iPhone can take minutes: after 4 seconds the saved copy is shown when there is one, and when the
     network fails, or takes over 20 seconds with nothing saved, the saved "Couldn't load" page (offline.html) is shown at that address,
     with Try again.
   - Lessons (Astro Academy): each lesson page opened, and academy.js, are kept in their own bounded cache (radar-lessons, 20 entries) so a
     lesson reads offline.
   Anything else (zips.json, the weather, the live feed Worker, other sites) goes to the network untouched. */
var V = '__VERSION__', SHELL = 'radar-shell-' + V, DATA = 'radar-data', LESSONS = 'radar-lessons', LOOP = 'radar-earth-__LOOPV__', FILES = __SHELL__;
var BASE = new URL(self.registration.scope).pathname;   // '/' on astroradar.io; paths below are relative to it

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(SHELL).then(function (c) {
    return c.addAll(['./'].concat(FILES).map(function (f) { return new Request(f, { cache: 'reload' }); }));
  }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return (k.indexOf('radar-shell-') === 0 && k !== SHELL) || k.indexOf('radar-world-') === 0 || (k.indexOf('radar-earth-') === 0 && k !== LOOP); }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

// a lesson (Astro Academy, /academy/<slug>/ and its Spanish twin) is kept the first time it is opened, so it reads offline: its own cache, not the
// shell, and bounded (the oldest copy goes after 20); academy.js goes with it
function lessonName(url) { var p = url.pathname.indexOf(BASE) === 0 ? url.pathname.slice(BASE.length) : ''; return /^(es\/)?academy\/[a-z-]+\/$/.test(p) ? p : ''; }
function keep(name, res) {
  caches.open(LESSONS).then(function (c) {
    c.put(name, res).then(function () { return c.keys(); }).then(function (ks) { ks.slice(0, Math.max(0, ks.length - 20)).forEach(function (k) { c.delete(k); }); });
  });
}

function home(url) { var p = url.pathname; return p === BASE || p === BASE + 'index.html'; }

// a page: the network, the saved copy after 4 s (or when the network fails), the "Couldn't load" page as the last resort; key is where a
// good answer is saved (the main page only)
function page(r, key, lesson) {
  var saved = function () { return caches.open(lesson ? LESSONS : SHELL).then(function (c) { return c.match(lesson || key || r, { ignoreSearch: true }); }); };
  var down = function () { return caches.open(SHELL).then(function (c) { return c.match('offline.html'); }); };
  return new Promise(function (done) {
    var over = false;
    var give = function (res) { if (!over && res) { over = true; done(res); } };
    fetch(r).then(function (res) {
      if (res.ok && key) { var copy = res.clone(); caches.open(SHELL).then(function (c) { c.put(key, copy); }); }
      if (res.ok && lesson) keep(lesson, res.clone());
      give(res);
    }, function () { saved().then(function (m) { return m || down(); }).then(function (m) { give(m || Response.error()); }); });
    setTimeout(function () { saved().then(give); }, 4000);
    setTimeout(function () { down().then(give); }, 20000);
  });
}

self.addEventListener('fetch', function (e) {
  var r = e.request;
  if (r.method !== 'GET') return;
  var url = new URL(r.url);
  if (url.origin !== location.origin) return;
  if (r.mode === 'navigate') {
    e.respondWith(page(r, home(url) ? './' : null, lessonName(url)));
    return;
  }
  if (url.pathname === BASE + 'launches.json') {
    // no-store: the browser's own HTTP cache must not answer for the network, or an offline visit gets a 200 without the offline mark
    e.respondWith(fetch(r, { cache: 'no-store' }).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(DATA).then(function (c) { c.put('launches.json', copy); }); }
      return res;
    }, function () {
      return caches.open(DATA).then(function (c) { return c.match('launches.json'); }).then(function (m) {
        if (!m) return Response.error();
        return m.blob().then(function (b) {
          var h = new Headers(m.headers); h.set('X-Astro-Offline', '1');
          return new Response(b, { status: 200, headers: h });
        });
      });
    }));
    return;
  }
  var name = url.pathname.indexOf(BASE) === 0 ? url.pathname.slice(BASE.length) : '';
  if (name === 'academy.js') {
    e.respondWith(fetch(r).then(function (res) { if (res.ok) keep('academy.js', res.clone()); return res; }, function () {
      return caches.open(LESSONS).then(function (c) { return c.match('academy.js'); }).then(function (m) { return m || Response.error(); });
    }));
    return;
  }
  if (name.indexOf('earth/') === 0) {
    e.respondWith(caches.open(LOOP).then(function (c) {
      return c.match(name).then(function (m) {
        return m || fetch(r).then(function (res) { if (res.ok) c.put(name, res.clone()); return res; });
      });
    }));
    return;
  }
  if (FILES.indexOf(name) >= 0) {
    e.respondWith(caches.open(SHELL).then(function (c) { return c.match(name); }).then(function (m) { return m || fetch(r); }));
  }
});

// Launch alerts (src/alerts.js, worker/src/alertstate.js): the Worker sends Declarative Web Push messages ({web_push: 8030, notification}).
// Safari 18.4 and later shows them by itself; everywhere else this shows the same notification. A push always shows one (Safari takes the
// permission away from a site whose push shows nothing). A tap opens the launch page, or focuses it if it is open.
self.addEventListener('push', function (e) {
  var d = {};
  try { d = e.data ? e.data.json() : {}; } catch (x) { d = {}; }
  var n = d.notification || {}, title = n.title || 'Astro Radar';
  e.waitUntil(self.registration.showNotification(title, { body: n.body || '', tag: n.tag || undefined, lang: n.lang || 'en-US',
    icon: BASE + 'icon-192.png', badge: BASE + 'favicon-32.png', data: { url: n.navigate || BASE } }));
});
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var u = (e.notification.data && e.notification.data.url) || BASE;
  try { var p = new URL(u, self.location.href); if (p.origin !== self.location.origin && p.hostname !== 'astroradar.io') u = BASE; } catch (x) { u = BASE; }
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (cs) {
    for (var i = 0; i < cs.length; i++) if (cs[i].url === u && 'focus' in cs[i]) return cs[i].focus();
    return self.clients.openWindow(u);
  }));
});
