/* Launch sites map (Phase 13 M3, map_page.py): a tap on a marker shows its pads in a card under the map; the list below is the keyboard and screen reader way in. */
(function () {
  'use strict';
  var card = document.getElementById('mpCard'), svg = document.querySelector('.mp-svg');
  if (!card || !svg) return;
  function show(a) {
    var pads = (a.getAttribute('data-pads') || '').split(' '), ul = document.createElement('ul');
    ul.className = 'mp-cardlist';
    pads.forEach(function (id) { var li = document.getElementById('mp-' + id); if (li) ul.appendChild(li.cloneNode(true)); });
    card.textContent = ''; card.appendChild(ul);
    svg.querySelectorAll('.mp-pad.on').forEach(function (x) { x.classList.remove('on'); });
    a.classList.add('on');
  }
  // Escape empties the card (the markers are for a pointer only, so focus goes to the card's own place, which takes focus)
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || !card.firstChild) return;
    var inCard = card.contains(document.activeElement);
    card.textContent = '';
    svg.querySelectorAll('.mp-pad.on').forEach(function (x) { x.classList.remove('on'); });
    if (inCard) card.focus();
  });
  svg.addEventListener('click', function (e) {
    var a = e.target.closest('.mp-pad');
    if (!a) return;
    e.preventDefault(); show(a);
  });
})();
