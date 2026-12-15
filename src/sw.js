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
   - Trip plans (Phase 16 B2): trip.js, on the visitor's tap, saves a launch page and its region guide into radar-plans (at most 3 launches, dropped after
     the launch, removable); only when the network fails does this worker answer a launch page from it.
   - Lessons (Astro Academy): each lesson page opened (and the glossary and flashcards), and academy.js, are kept in their own bounded cache (radar-lessons: 60 pages
     and about 3 MB, the oldest dropped first) so a lesson reads offline; a saved copy says so at the top of the page (Phase 14 M7).
   Anything else (zips.json, the weather, the live feed Worker, other sites) goes to the network untouched. */
var V = '__VERSION__', SHELL = 'radar-shell-' + V, DATA = 'radar-data', LESSONS = 'radar-lessons', PLANS = 'radar-plans', LOOP = 'radar-earth-__LOOPV__', FILES = __SHELL__;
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
function lessonName(url) { var p = url.pathname.indexOf(BASE) === 0 ? url.pathname.slice(BASE.length) : ''; return /^(es\/)?academy\/[a-z0-9-]+\/$/.test(p) ? p : ''; }
// Phase 14 M7: capped by size as well as count (60 pages and about 3 MB, the oldest copy dropped first), each copy stamped with the day it was saved
var MAXN = 60, MAXB = 3000000;
function keep(name, res) {
  res.blob().then(function (b) {
    var h = new Headers(res.headers); h.set('X-Astro-Saved', String(Date.now()));
    return caches.open(LESSONS).then(function (c) {
      return c.put(name, new Response(b, { status: 200, headers: h })).then(function () { return c.keys(); }).then(function (ks) {
        return Promise.all(ks.map(function (k) { return c.match(k).then(function (m) { return m ? m.blob().then(function (x) { return x.size; }) : 0; }); })).then(function (sz) {
          var total = sz.reduce(function (a, n) { return a + n; }, 0), i = 0;
          while ((ks.length - i > MAXN || total > MAXB) && i < ks.length - 1) { total -= sz[i]; c.delete(ks[i]); i++; }
        });
      });
    });
  }).catch(function () {});
}
// a saved lesson copy says so, in the page's own language, with the day it was saved: it is never passed off as the live page
function noted(m, name) {
  var es = name.indexOf('es/') === 0, t = Number(m.headers.get('X-Astro-Saved')) || 0;
  var day = t ? new Date(t).toLocaleDateString(es ? 'es-US' : 'en-US', { month: 'short', day: 'numeric' }) : '';
  var msg = es ? 'Estás leyendo una copia guardada' + (day ? ' el ' + day : '') + '. Los horarios de lanzamiento pueden haber cambiado.' : 'You are reading a saved copy' + (day ? ' from ' + day : '') + '. Launch times may have changed.';
  return m.text().then(function (html) {
    var h = new Headers(m.headers); h.set('X-Astro-Offline', '1');
    return new Response(html.replace('<main class="info">', '<main class="info"><p class="offnote" role="status">' + msg + '</p>'), { status: 200, headers: h });
  });
}

function home(url) { var p = url.pathname; return p === BASE || p === BASE + 'index.html'; }

// a page: the network, the saved copy after 4 s (or when the network fails), the "Couldn't load" page as the last resort; key is where a
// good answer is saved (the main page only)
function page(r, key, lesson) {
  var saved = function () { return caches.open(lesson ? LESSONS : SHELL).then(function (c) { return c.match(lesson || key || r, { ignoreSearch: true }); }).then(function (m) { return m && lesson ? noted(m, lesson) : m; }).then(function (m) {
    // a trip plan the visitor chose to keep on this phone (Phase 16 B2, trip.js): a launch page and its region guide, in their own cache
    return m || lesson || key ? m : caches.open(PLANS).then(function (c) { return c.match(r, { ignoreSearch: true }); });
  }); };
  var down = function () { return caches.open(SHELL).then(function (c) { return c.match('offline.html'); }); };
  return new Promise(function (done) {
    var over = false;
    var give = function (res) { if (!over && res) { over = true; done(res); } };
    // a lesson is always asked of the network (no-cache: the browser's own HTTP cache may not answer for it), so offline the saved copy, which says so, is what shows
    fetch(lesson ? new Request(r, { cache: 'no-cache' }) : r).then(function (res) {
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
  if (name === 'academy.js' || name === 'flashcards.js') {
    e.respondWith(fetch(r).then(function (res) { if (res.ok) keep(name, res.clone()); return res; }, function () {
      return caches.open(LESSONS).then(function (c) { return c.match(name); }).then(function (m) { return m || Response.error(); });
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
