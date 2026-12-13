// Missions now: moves each distance on from the range rate NASA's Horizons system gave for the time shown, while the page is open.
// The same straight line as missions_page.km_at, and the same rounding as launch_pages.mi (whole miles from km x 0.621371, whole km, half up).
(function () {
  var nodes = document.querySelectorAll('.msn-km[data-km]');
  if (!nodes.length) return;
  var HOURS = 6;
  function fmt(km) {
    var f = function (n) { return Math.floor(n + 0.5).toLocaleString('en-US'); };
    return f(km * 0.621371) + ' mi (' + f(km) + ' km)';
  }
  function tick() {
    var now = Date.now() / 1000, live = false;
    nodes.forEach(function (n) {
      var t = +n.getAttribute('data-t');
      if (now - t > HOURS * 3600) return;
      live = true;
      var s = fmt(+n.getAttribute('data-km') + +n.getAttribute('data-rr') * (now - t));
      if (n.textContent !== s) n.textContent = s;
    });
    return live;
  }
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!tick()) return;
  // a distance that changes every second is a number, not an animation, but a screen reader should not hear it each time: update quietly every 5 seconds
  setInterval(function () { if (!document.hidden) tick(); }, reduce ? 30000 : 5000);
})();
