/* Launch replays (Phase 18 E3): the provider filter. The buttons are hidden in the markup, so with no script every replay shows. */
(function () {
  'use strict';
  var f = document.getElementById('rpFilter'), list = document.getElementById('rpList');
  if (!f || !list) return;
  f.hidden = false;
  f.addEventListener('click', function (ev) {
    var b = ev.target.closest ? ev.target.closest('button[data-prov]') : null;
    if (!b) return;
    var k = b.getAttribute('data-prov');
    [].forEach.call(f.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    [].forEach.call(list.children, function (li) { li.hidden = !!k && li.getAttribute('data-prov') !== k; });
  });
})();
