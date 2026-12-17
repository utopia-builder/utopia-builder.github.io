// Videos outside the home reel play while hovered, or while on screen on touch devices.
(function () {
  var vids = document.querySelectorAll('video:not([autoplay]):not([controls]):not([data-auto])');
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

// Flippable publication: a two-page spread; select the right page (or ›) to turn forward, the left page (or ‹) to turn back.
(function () {
  document.querySelectorAll('.book').forEach(function (bk) {
    var pages = JSON.parse(bk.getAttribute('data-pages')), n = pages.length;
    var stage = bk.querySelector('.book-stage'), L = bk.querySelector('.pg.L'), R = bk.querySelector('.pg.R');
    var prev = bk.querySelector('.prev'), next = bk.querySelector('.next');
    var s = 0, busy = false, last = Math.ceil(n / 2);  // spread s shows pages 2s-1 (left) and 2s (right); s = 0 is the cover alone
    function src(i) { return i >= 0 && i < n ? pages[i] : ''; }
    function show() {
      L.src = src(2 * s - 1); R.src = src(2 * s);
      if (!L.getAttribute('src')) L.removeAttribute('src'); if (!R.getAttribute('src')) R.removeAttribute('src');
      prev.disabled = s === 0; next.disabled = s >= last; bk.classList.toggle('closed', s === 0);
      [2 * s + 1, 2 * s + 2].forEach(function (i) { if (i < n) { var im = new Image(); im.src = pages[i]; } });
    }
    function turn(dir) {
      if (busy || (dir > 0 && s >= last) || (dir < 0 && s === 0)) return;
      busy = true;
      var leaf = document.createElement('div'), a = document.createElement('img'), b = document.createElement('img');
      leaf.className = 'leaf ' + (dir > 0 ? 'fwd' : 'back'); b.className = 'rear';
      if (dir > 0) { a.src = src(2 * s); b.src = src(2 * s + 1); R.src = src(2 * s + 2) || ''; if (!R.getAttribute('src')) R.removeAttribute('src'); }
      else { a.src = src(2 * s - 1); b.src = src(2 * s - 2); L.src = src(2 * s - 3) || ''; if (!L.getAttribute('src')) L.removeAttribute('src'); }
      if (!a.getAttribute('src')) a.style.visibility = 'hidden'; if (!b.getAttribute('src')) b.style.visibility = 'hidden';
      leaf.appendChild(a); leaf.appendChild(b); stage.appendChild(leaf);
      requestAnimationFrame(function () { requestAnimationFrame(function () { leaf.style.transform = 'rotateY(' + (dir > 0 ? -180 : 180) + 'deg)'; }); });
      setTimeout(function () { s += dir; show(); leaf.remove(); busy = false; }, 720);
    }
    var hint = bk.querySelector('.book-hint'); if (hint) hint.addEventListener('click', function () { turn(1); });
    R.addEventListener('click', function () { turn(1); }); L.addEventListener('click', function () { turn(-1); });
    next.addEventListener('click', function () { turn(1); }); prev.addEventListener('click', function () { turn(-1); });
    bk.addEventListener('keydown', function (ev) { if (ev.key === 'ArrowRight') turn(1); if (ev.key === 'ArrowLeft') turn(-1); });
    var x0 = null;
    bk.addEventListener('touchstart', function (ev) { x0 = ev.touches[0].clientX; }, { passive: true });
    bk.addEventListener('touchend', function (ev) { if (x0 === null) return; var dx = ev.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) turn(dx < 0 ? 1 : -1); x0 = null; });
    show();
  });
})();


// Silent loops below the fold load and play only while on screen.
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var vs = document.querySelectorAll('video[data-auto]');
  if (reduce || !('IntersectionObserver' in window)) { if (!reduce) vs.forEach(function (v) { v.preload = 'metadata'; v.play().catch(function () {}); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (x) { var v = x.target; if (x.isIntersecting) { v.play().catch(function () {}); } else { v.pause(); } });
  }, { rootMargin: '200px 0px', threshold: 0.15 });
  vs.forEach(function (v) { io.observe(v); });
})();

// Arrival: the page settles in once, then each image and block eases up as it enters the view.
(function () {
  var root = document.documentElement;
  if (!root.classList.contains('js')) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('img').forEach(function (im) {
    if (im.complete && im.naturalWidth) { im.classList.add('ld'); return; }
    var done = function () { im.classList.add('ld'); };
    im.addEventListener('load', done); im.addEventListener('error', done);
  });
  requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.add('ready'); }); });
  var sel = 'main figure, main .tile, main .site, main .fan-block, main .book-block, main .plate, main .row, main .band>.label, main .band>.content>p, main .mdoor, main .door';
  var els = Array.prototype.filter.call(document.querySelectorAll(sel), function (el) { return !el.closest('.hero') && !el.closest('.reel') && !el.parentElement.closest('.tile, .site, .door, .mdoor'); });
  if (reduce || !('IntersectionObserver' in window)) { els.forEach(function (el) { el.classList.add('in'); }); return; }
  els.forEach(function (el) {
    el.classList.add('rv');
    var sibs = Array.prototype.filter.call(el.parentElement.children, function (c) { return c.classList.contains('rv'); });
    el.style.setProperty('--rv', Math.min(sibs.indexOf(el) % 3, 2));
  });
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } });
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0.08 });
  els.forEach(function (el) { io.observe(el); });
  setTimeout(function () { els.forEach(function (el) { var r = el.getBoundingClientRect(); if (r.top < innerHeight) el.classList.add('in'); }); }, 1600);
})();


// Scroll cue on case studies: there until the reader moves, then it steps aside.
(function () {
  var cue = document.querySelector('.scroll-cue');
  if (!cue) return;
  function check() { cue.classList.toggle('gone', window.scrollY > 40); }
  window.addEventListener('scroll', check, { passive: true }); check();
})();


// Previous clients drop down: only while the mouse is over the intro text on desktop; first scroll on touch screens.
(function () {
  var hero = document.querySelector('.hero');
  if (!hero || !hero.querySelector('.clients')) return;
  var lede = hero.querySelector('.lede');
  if (window.matchMedia('(hover: hover)').matches) {
    if (!lede) return;
    lede.addEventListener('mouseenter', function () { hero.classList.add('show-clients'); });
    lede.addEventListener('mouseleave', function () { hero.classList.remove('show-clients'); });
  } else {
    var on = function () { if (window.scrollY > 12) { hero.classList.add('show-clients'); window.removeEventListener('scroll', on); } };
    window.addEventListener('scroll', on, { passive: true }); on();
  }
})();


// Header: narrows once the page moves, stays on screen; re-measured on resize and when fonts land.
(function () {
  var t = document.querySelector('.top');
  if (!t) return;
  function check() { t.classList.toggle('slim', window.scrollY > 8); }
  window.addEventListener('scroll', check, { passive: true }); check();
  var r; window.addEventListener('resize', function () { clearTimeout(r); r = setTimeout(function () { window.__head && window.__head(); }, 150); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { window.__head && window.__head(); });
})();
