(function () {
  'use strict';
  var root = document.documentElement;
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var total = slides.length;
  if (!total || !document.body.classList.contains('desktop')) { return; }
  root.classList.add('js');
  var position = document.querySelector('[data-position]');
  var previous = document.querySelector('[data-flip="prev"]');
  var next = document.querySelector('[data-flip="next"]');
  var wide = window.matchMedia('(min-width: 721px)');
  var current = 1;

  function fromHash() {
    var match = /^#s(\d+)$/.exec(window.location.hash);
    var number = match ? parseInt(match[1], 10) : 0;
    return number >= 1 && number <= total ? number : 0;
  }
  function show(number, record) {
    current = Math.max(1, Math.min(total, number));
    var flipping = wide.matches;
    slides.forEach(function (slide, index) { slide.hidden = flipping && index + 1 !== current; });
    if (position) { position.textContent = current + ' of ' + total; }
    if (previous) { previous.disabled = current === 1; }
    if (next) { next.disabled = current === total; }
    if (flipping && record && window.location.hash !== '#s' + current) { window.history.replaceState(null, '', '#s' + current); }
  }
  function flip(step) {
    if (!wide.matches) { return; }
    var target = current + step;
    if (target < 1 || target > total) { return; }
    show(target, true);
    if (window.scrollY > 0) { window.scrollTo(0, 0); }
  }

  if (previous) { previous.addEventListener('click', function () { flip(-1); }); }
  if (next) { next.addEventListener('click', function () { flip(1); }); }
  document.addEventListener('keydown', function (event) {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) { return; }
    var tag = event.target && event.target.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') { return; }
    if (event.key === 'ArrowRight') { flip(1); } else if (event.key === 'ArrowLeft') { flip(-1); }
  });
  slides.forEach(function (slide) {
    slide.addEventListener('click', function (event) {
      if (!wide.matches) { return; }
      var box = slide.getBoundingClientRect();
      flip(event.clientX - box.left > box.width / 2 ? 1 : -1);
    });
  });
  var startX = null, startY = null;
  document.addEventListener('touchstart', function (event) {
    if (event.touches.length === 1) { startX = event.touches[0].clientX; startY = event.touches[0].clientY; }
  }, { passive: true });
  document.addEventListener('touchend', function (event) {
    if (startX === null || !wide.matches || window.scrollY > 40) { startX = null; return; }
    var dx = event.changedTouches[0].clientX - startX, dy = event.changedTouches[0].clientY - startY;
    startX = null;
    if (Math.abs(dx) > 60 && Math.abs(dx) > 2 * Math.abs(dy)) { flip(dx < 0 ? 1 : -1); }
  }, { passive: true });
  window.addEventListener('hashchange', function () {
    var number = fromHash();
    if (number) { show(number, false); if (wide.matches) { window.scrollTo(0, 0); } }
  });
  var onWidth = function () { show(current, false); };
  if (wide.addEventListener) { wide.addEventListener('change', onWidth); } else if (wide.addListener) { wide.addListener(onWidth); }
  show(fromHash() || 1, false);
})();
