/* "This day in space": one quiet line for today's date, from /thisday.json (data/thisday.json at build time). Each entry is one sentence a NASA page
   states, with its link; the Spanish page uses the Spanish sentence. No entry for today: nothing is shown. Nothing is sent: it reads one file from this site.
   Loaded on the Academy home and, once the main page has loaded, on the main page (src/app.js). */
(function () {
  var box = document.getElementById('thisDay');
  if (!box || !window.fetch) return;
  var es = /^es\b/i.test(document.documentElement.lang || '');
  var d = new Date(), md = ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  fetch('/thisday.json', { credentials: 'omit' }).then(function (r) { return r.ok ? r.json() : []; }).then(function (list) {
    var e = null; for (var i = 0; i < list.length; i++) if (list[i].md === md) { e = list[i]; break; }
    if (!e) return;
    var lead = document.createElement('b'); lead.textContent = (es ? 'Hoy en el espacio' : 'This day in space') + ', ' + e.year + ': ';
    var a = document.createElement('a'); a.href = e.url; a.target = '_blank'; a.rel = 'noopener'; a.lang = 'en'; a.textContent = 'NASA'; a.title = e.title;
    box.textContent = ''; box.appendChild(lead); box.appendChild(document.createTextNode((es ? e.es : e.text) + ' ')); box.appendChild(a);
    box.hidden = false;
  }).catch(function () {});
})();
