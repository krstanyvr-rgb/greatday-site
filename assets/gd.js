/* Great Day Construction site behaviour: header, menu, reveals, hero drawing, gallery and forms. */
(function () {
  var doc = document, body = doc.body, top = doc.getElementById('top');

  // Header turns solid once the page moves.
  function onScroll() { if (top) top.classList.toggle('solid', window.scrollY > 24 || body.classList.contains('open')); }
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  // Mobile menu.
  var menu = doc.querySelector('.menu');
  if (menu) menu.addEventListener('click', function () {
    var open = body.classList.toggle('open');
    menu.setAttribute('aria-expanded', open ? 'true' : 'false');
    menu.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    onScroll();
  });
  doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && body.classList.contains('open')) menu.click(); });

  // Gentle reveals as sections arrive. Drawings ink themselves in when seen.
  var seen = doc.querySelectorAll('.reveal, .hero, svg.drawn');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add(en.target.classList.contains('reveal') ? 'in' : 'drawn');
        if (en.target.classList.contains('reveal')) en.target.querySelectorAll('svg').forEach(function (s) { s.classList.add('drawn'); });
        io.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
    seen.forEach(function (el) {
      if (el.matches('svg.drawn') && !el.closest('.hero')) el.classList.remove('drawn');
      io.observe(el);
    });
  } else {
    seen.forEach(function (el) { el.classList.add('in', 'drawn'); });
  }
  var hero = doc.getElementById('hero');
  if (hero) requestAnimationFrame(function () { hero.classList.add('drawn'); });

  // Build strips: one lot moves through four stages as it passes through the screen. The page never stops scrolling.
  var strips = doc.querySelectorAll('[data-scrub]');
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function scrub() {
    var vh = window.innerHeight;
    strips.forEach(function (s) {
      var r = s.getBoundingClientRect();
      var p = still ? 1 : Math.min(1, Math.max(0, (vh * 0.9 - r.top) / (r.height + vh * 0.45)));
      var stage = Math.min(3, Math.floor(p * 4.2));
      s.style.setProperty('--p', p.toFixed(3));
      s.querySelectorAll('.stage').forEach(function (g) { g.classList.toggle('on', Number(g.getAttribute('data-stage')) === stage); });
      s.querySelectorAll('[data-step]').forEach(function (li) { li.classList.toggle('on', Number(li.getAttribute('data-step')) <= stage); });
    });
  }
  if (strips.length) { scrub(); window.addEventListener('scroll', function () { requestAnimationFrame(scrub); }, { passive: true }); window.addEventListener('resize', scrub); }

  // Design study gallery buttons and arrow keys.
  var gal = doc.getElementById('gallery');
  if (gal) {
    var step = function (dir) { var card = gal.querySelector('.study'); if (card) gal.scrollBy({ left: dir * (card.getBoundingClientRect().width + 24), behavior: 'smooth' }); };
    doc.querySelectorAll('[data-gal]').forEach(function (b) { b.addEventListener('click', function () { step(Number(b.getAttribute('data-gal'))); }); });
    gal.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') { e.preventDefault(); step(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); } });
  }

  // Forms post to the Great Day inbox. In a private preview nothing is sent.
  var live = /(^|\.)github\.io$|(^|\.)greatdayconstruction\.ca$/.test(location.hostname);
  if (!live && body) { var bar = doc.createElement('div'); bar.className = 'preview-bar'; bar.textContent = 'Private preview. Forms do not send.'; body.appendChild(bar); }
  doc.querySelectorAll('form[data-form]').forEach(function (form) {
    var status = form.querySelector('.status');
    var say = function (t) { if (status) status.textContent = t; };
    var files = form.querySelector('input[type=file]');
    if (files) files.addEventListener('change', function () {
      var max = Number(files.getAttribute('data-max-files') || 5), mb = Number(files.getAttribute('data-max-mb') || 10), total = 0;
      for (var i = 0; i < files.files.length; i++) total += files.files[i].size;
      if (files.files.length > max) { files.value = ''; say('Please choose up to ' + max + ' photos.'); }
      else if (total > mb * 1024 * 1024) { files.value = ''; say('Those photos are over ' + mb + ' MB together. Please choose smaller ones.'); }
      else say(files.files.length ? files.files.length + ' photo' + (files.files.length === 1 ? '' : 's') + ' ready.' : '');
    });
    form.addEventListener('submit', function (e) {
      if (!form.checkValidity()) return;
      if (!live) { e.preventDefault(); say('This is a private preview, so nothing was sent. On the live site this goes straight to the Great Day inbox.'); return; }
      var btn = form.querySelector('button[type=submit]'); if (btn) { btn.disabled = true; btn.firstChild.textContent = 'Sending '; }
    });
  });
})();
