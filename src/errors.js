/* Astro Radar: sends the script errors this page hits to the site's error log (worker/src/errorlog.js, Phase 8 M2). Only when the build turned
   it on (errorlog.py fills in the address). What leaves the page: the error's message, the script's file, the line and column and this page's
   path (the Worker cuts addresses to paths and hides emails and ZIP codes). No cookie, no stored identifier, nothing you typed. At most three
   different errors a page load, each once. */
(function () {
  var URL_ = "__ERRORS_URL__", seen = {}, n = 0;
  function send(msg, src, line, col) {
    msg = String(msg || "");
    if (!msg || n >= 3 || seen[msg + src + line]) return;
    if (/^script error\.?$/i.test(msg)) return; // an error from a script that is not ours (an extension): nothing to act on
    seen[msg + src + line] = 1;
    n += 1;
    var body = JSON.stringify({ msg: msg.slice(0, 200), src: String(src || "").slice(0, 200), line: line | 0, col: col | 0, page: location.pathname });
    try {
      fetch(URL_ + "/errors", { method: "POST", body: body, headers: { "Content-Type": "text/plain" }, keepalive: true, credentials: "omit" }).catch(function () {});
    } catch (e) {}
  }
  addEventListener("error", function (e) {
    var f = e.filename || "";
    if (f && f.indexOf(location.origin) !== 0) return; // not this site's script
    send(e.message, f, e.lineno, e.colno);
  });
  addEventListener("unhandledrejection", function (e) {
    var r = e.reason;
    send("Unhandled rejection: " + (r && r.message ? r.message : r), "", 0, 0);
  });
})();
