/* The Moon now (Phase 18 D3): its phase, how much of it is lit and when it rises and sets at a place, worked out in the browser.
   Position: Paul Schlyter's "How to compute planetary positions" (the Moon with its twelve largest longitude, five latitude and two
   distance terms, good to a few arcminutes), the Sun from the same page. Rise and set: the geocentric altitude of the Moon's center
   crosses +0.125 degrees (the US Naval Observatory's rule: parallax less refraction and the half width), found on a 10 minute grid and
   refined by halving, inside the asked UT day, the way the Naval Observatory's "oneday" service lists them with tz=0.
   tests/moon.test.mjs compares 40 days at Miami and Denver with the Naval Observatory's own answers (tests/moon/usno_ref.json).
   No request, nothing kept. In a page: window.MOON; in node: module.exports. */
(function (root) {
  'use strict';
  var R = Math.PI / 180;
  function rev(x) { return ((x % 360) + 360) % 360; }
  function sin(d) { return Math.sin(d * R); }
  function cos(d) { return Math.cos(d * R); }
  function dayNo(t) { return t / 864e5 + 2440587.5 - 2451543.5; }   // Schlyter's day number: 2000 Jan 0.0 UT is 0

  function sun(d) {
    var w = 282.9404 + 4.70935e-5 * d, e = 0.016709 - 1.151e-9 * d, M = rev(356.0470 + 0.9856002585 * d);
    var E = M + e / R * sin(M) * (1 + e * cos(M));
    var x = cos(E) - e, y = Math.sqrt(1 - e * e) * sin(E);
    var v = Math.atan2(y, x) / R;
    return { lon: rev(v + w), M: M, L: rev(w + M) };
  }

  function moonEcl(d) {
    var N = 125.1228 - 0.0529538083 * d, i = 5.1454, w = 318.0634 + 0.1643573223 * d, a = 60.2666, e = 0.054900;
    var M = rev(115.3654 + 13.0649929509 * d);
    var E = M + e / R * sin(M) * (1 + e * cos(M));
    for (var k = 0; k < 6; k++) E = E - (E - e / R * sin(E) - M) / (1 - e * cos(E));
    var x = a * (cos(E) - e), y = a * Math.sqrt(1 - e * e) * sin(E);
    var r = Math.sqrt(x * x + y * y), v = Math.atan2(y, x) / R;
    var xh = r * (cos(N) * cos(v + w) - sin(N) * sin(v + w) * cos(i));
    var yh = r * (sin(N) * cos(v + w) + cos(N) * sin(v + w) * cos(i));
    var zh = r * sin(v + w) * sin(i);
    var lon = Math.atan2(yh, xh) / R, lat = Math.atan2(zh, Math.sqrt(xh * xh + yh * yh)) / R;
    var S = sun(d), Ms = S.M, L = rev(N + w + M), D = L - S.L, F = L - N;
    lon += -1.274 * sin(M - 2 * D) + 0.658 * sin(2 * D) - 0.186 * sin(Ms) - 0.059 * sin(2 * M - 2 * D) - 0.057 * sin(M - 2 * D + Ms)
      + 0.053 * sin(M + 2 * D) + 0.046 * sin(2 * D - Ms) + 0.041 * sin(M - Ms) - 0.035 * sin(D) - 0.031 * sin(M + Ms)
      - 0.015 * sin(2 * F - 2 * D) + 0.011 * sin(M - 4 * D);
    lat += -0.173 * sin(F - 2 * D) - 0.055 * sin(M - F - 2 * D) - 0.046 * sin(M + F - 2 * D) + 0.033 * sin(F + 2 * D) + 0.017 * sin(2 * M + F);
    r += -0.58 * cos(M - 2 * D) - 0.46 * cos(2 * D);
    return { lon: rev(lon), lat: lat, r: r, sunLon: S.lon };
  }

  // the Moon's geocentric altitude in degrees at time t (ms) for a place
  function altitude(t, lat, lon) {
    var d = dayNo(t), m = moonEcl(d), ecl = 23.4393 - 3.563e-7 * d;
    var xe = cos(m.lon) * cos(m.lat), ye = sin(m.lon) * cos(m.lat), ze = sin(m.lat);
    var yq = ye * cos(ecl) - ze * sin(ecl), zq = ye * sin(ecl) + ze * cos(ecl);
    var ra = Math.atan2(yq, xe) / R, dec = Math.atan2(zq, Math.sqrt(xe * xe + yq * yq)) / R;
    var jd = t / 864e5 + 2440587.5, gmst = rev(280.46061837 + 360.98564736629 * (jd - 2451545));
    var H = rev(gmst + lon - ra);
    return Math.asin(sin(lat) * sin(dec) + cos(lat) * cos(dec) * cos(H)) / R;
  }

  var H0 = 0.125;
  // rise and set inside the UT day that holds t: {rise: ms or null, set: ms or null}
  function riseSet(t, lat, lon) {
    var d0 = Math.floor(t / 864e5) * 864e5, step = 6e5, out = { rise: null, set: null };
    var a0 = altitude(d0, lat, lon) - H0;
    for (var s = d0 + step; s <= d0 + 864e5; s += step) {
      var a1 = altitude(s, lat, lon) - H0;
      if ((a0 < 0) !== (a1 < 0)) {
        var lo = s - step, hi = s, up = a1 > a0;
        for (var k = 0; k < 20; k++) { var mid = (lo + hi) / 2, am = altitude(mid, lat, lon) - H0; if ((am < 0) === up) lo = mid; else hi = mid; }
        var at = (lo + hi) / 2;
        if (up && out.rise === null) out.rise = at;
        if (!up && out.set === null) out.set = at;
      }
      a0 = a1;
    }
    return out;
  }

  // the phase at time t: how much is lit (0 to 1), the age along the cycle (0 new, 0.5 full) and a plain name
  function phase(t) {
    var m = moonEcl(dayNo(t)), el = rev(m.lon - m.sunLon);
    var lit = (1 - cos(el)) / 2, age = el / 360;
    var name = age < 0.0339 || age > 0.9661 ? 'New Moon' : age < 0.2161 ? 'Waxing crescent' : age < 0.2839 ? 'First quarter' : age < 0.4661 ? 'Waxing gibbous'
      : age < 0.5339 ? 'Full Moon' : age < 0.7161 ? 'Waning gibbous' : age < 0.7839 ? 'Last quarter' : 'Waning crescent';
    return { lit: lit, age: age, name: name };
  }

  // the next rise and the next set after t (within two days): {rise, set}, ms or null
  function next(t, lat, lon) {
    var out = { rise: null, set: null };
    for (var k = 0; k < 3; k++) {
      var r = riseSet(t + k * 864e5, lat, lon);
      if (out.rise === null && r.rise !== null && r.rise > t) out.rise = r.rise;
      if (out.set === null && r.set !== null && r.set > t) out.set = r.set;
    }
    return out;
  }
  // the lit part as an SVG path on a disc of radius r at (c, c), as seen from the north (waxing: lit on the right)
  function litPath(p, c, r) {
    var k = p.lit, wax = p.age < 0.5, rx = (r * Math.abs(1 - 2 * k)).toFixed(2), top = c + ',' + (c - r), bot = c + ',' + (c + r);
    if (k < 0.005) return '';
    var s1 = wax ? 1 : 0, s2 = wax ? (k < 0.5 ? 0 : 1) : (k < 0.5 ? 1 : 0);
    return 'M' + top + ' A' + r + ',' + r + ' 0 0,' + s1 + ' ' + bot + ' A' + rx + ',' + r + ' 0 0,' + s2 + ' ' + top + 'Z';
  }

  var MOON = { altitude: altitude, riseSet: riseSet, phase: phase, next: next, litPath: litPath };
  if (typeof module !== 'undefined' && module.exports) module.exports = MOON; else root.MOON = MOON;
})(typeof window !== 'undefined' ? window : this);
