// Videos outside the home reel play while hovered, or while on screen on touch devices.
(function () {
  var vids = document.querySelectorAll('video:not([autoplay])');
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
