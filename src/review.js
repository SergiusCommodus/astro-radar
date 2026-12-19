/* George's review (Phase 21 R2, review_page.py): Keep, Change or Redo and a note per item, then Copy my answers writes one short text block
   to paste into the planner chat. Nothing is stored or sent: the answers live only in this page until it is closed. */
(function () {
  var items = [].slice.call(document.querySelectorAll('.rv-i'));
  if (!items.length) return;
  items.forEach(function (li) {
    var bs = [].slice.call(li.querySelectorAll('.rv-b'));
    bs.forEach(function (b) {
      b.addEventListener('click', function () {
        var on = b.getAttribute('aria-pressed') !== 'true';   // a second tap on the chosen answer clears it
        bs.forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        if (on) b.setAttribute('aria-pressed', 'true');
      });
    });
  });
  function text() {
    var done = 0, lines = items.map(function (li) {
      var b = li.querySelector('.rv-b[aria-pressed="true"]'), note = (li.querySelector('.rv-n input').value || '').replace(/\s+/g, ' ').trim();
      if (b) done++;
      return li.getAttribute('data-n') + '. ' + li.getAttribute('data-t') + ': ' + (b ? b.getAttribute('data-a') : 'no answer') + (note ? ' (' + note + ')' : '');
    });
    return 'Radar review, ' + done + ' of ' + items.length + ' answered\n' + lines.join('\n');
  }
  var go = document.getElementById('rvCopy'), out = document.getElementById('rvOut'), msg = document.getElementById('rvMsg');
  go.addEventListener('click', function () {
    var t = text();
    out.value = t; out.hidden = false; out.previousElementSibling.hidden = false;
    var said = function (m) { msg.textContent = ''; setTimeout(function () { msg.textContent = m; }, 60); };   // cleared first, so a second copy is announced again
    var by_hand = function () { out.focus(); out.select(); try { out.setSelectionRange(0, t.length); } catch (e) {} said('Select the text below and copy it.'); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(function () { said('Copied. Paste it into the planner chat.'); }, by_hand);
    else by_hand();
  });
})();
