// Videos outside the home reel play while hovered, or while on screen on touch devices.
(function () {
  var vids = document.querySelectorAll('video:not([autoplay]):not([controls])');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) { document.querySelectorAll('video[autoplay]').forEach(function (v) { v.removeAttribute('autoplay'); v.pause(); }); return; }
  var touch = window.matchMedia('(hover: none)').matches;
  if (touch && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) { x.target.play().catch(function () {}); } else { x.target.pause(); } });
    }, { threshold: 0.6 });
    vids.forEach(function (v) { io.observe(v); });
  } else {
    vids.forEach(function (v) {
      var host = v.closest('a, .door') || v;
      host.addEventListener('mouseenter', function () { v.play().catch(function () {}); });
      host.addEventListener('mouseleave', function () { v.pause(); });
    });
  }
})();

// Fanned brand-guide pages: tap or click a page to bring it forward; again, or outside, to put it back.
(function () {
  document.querySelectorAll('.fan').forEach(function (fan) {
    var pages = fan.querySelectorAll('.fan-page');
    function set(el) { pages.forEach(function (p) { var on = p === el && !p.classList.contains('on'); p.classList.toggle('on', on); p.setAttribute('aria-pressed', on); }); }
    fan.addEventListener('click', function (ev) { set(ev.target.closest('.fan-page')); });
    fan.addEventListener('keydown', function (ev) {
      var i = Array.prototype.indexOf.call(pages, document.activeElement);
      if (ev.key === 'Escape') { set(null); }
      if (i > -1 && (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft')) { var n = pages[i + (ev.key === 'ArrowRight' ? 1 : -1)]; if (n) { n.focus(); ev.preventDefault(); } }
    });
    document.addEventListener('click', function (ev) { if (!fan.contains(ev.target)) { set(null); } });
  });
})();
