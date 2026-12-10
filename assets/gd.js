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
  var seen;
  function observeAll() {
  seen = doc.querySelectorAll('.reveal, svg.drawn');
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
  }
  // The opening: the logo's sun rises, rays burst, then the curtain lifts onto the home page. Once per visit.
  var hero = doc.getElementById('hero'), intro = doc.getElementById('intro');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function startHero() { if (hero) { hero.classList.add('drawn'); hero.classList.add('go'); }
    // The before and after picture starts its loop once the visitor can actually see it.
    setTimeout(function () { doc.querySelectorAll('.morph animate').forEach(function (a) { try { a.beginElement(); } catch (e) { /* old browser: the finished home simply shows */ } }); }, 900);
  }
  var seenIntro = false;
  try { seenIntro = sessionStorage.getItem('gd-intro') === '1'; } catch (e) { seenIntro = false; }
  if (intro && !reduce && !seenIntro) {
    body.classList.add('intro-on');
    var done = false;
    var finish = function () {
      if (done) return; done = true;
      intro.classList.add('out');
      try { sessionStorage.setItem('gd-intro', '1'); } catch (e) { /* private browsing: show it again next time */ }
      setTimeout(startHero, 250);
      setTimeout(function () { intro.remove(); body.classList.remove('intro-on'); }, 950);
    };
    setTimeout(finish, 1900);
    var skip = doc.getElementById('introSkip'); if (skip) skip.addEventListener('click', finish);
    intro.addEventListener('click', finish);
  } else {
    if (intro) intro.remove();
    requestAnimationFrame(startHero);
  }

  // Section headings rise word by word.
  doc.querySelectorAll('main h2').forEach(function (h) {
    if (h.closest('.hero')) return;
    var k = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (c) {
        if (c.nodeType === 3) {
          var frag = doc.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(doc.createTextNode(part)); return; }
            var sp = doc.createElement('span'); sp.className = 'sw'; sp.style.setProperty('--k', k++); sp.textContent = part; frag.appendChild(sp);
          });
          node.replaceChild(frag, c);
        } else if (c.nodeType === 1 && c.tagName !== 'BR') walk(c);
      });
    })(h);
    h.classList.add('split-h');
    if (!h.closest('.reveal')) h.classList.add('reveal');
  });
  // Figures wipe in from the left.
  doc.querySelectorAll('.concept, .siteplan, .cut, .buildart').forEach(function (f) { f.setAttribute('data-wipe', ''); f.classList.add('reveal'); });
  observeAll();

  // Scroll driven motion: hero parallax, drawings that draw as you scroll, lots lighting up, the sign rising, the phone number sliding in.
  var par = doc.querySelectorAll('[data-par]'), scrubs = doc.querySelectorAll('[data-scrubdraw]'), lots = doc.querySelector('[data-lots]'),
      rises = doc.querySelectorAll('[data-rise]'), slides = doc.querySelectorAll('.huge.slide'), bar = doc.querySelector('.progress');
  var prog = function (el, start, span) { var r = el.getBoundingClientRect(), vh = innerHeight; return Math.min(1, Math.max(0, (vh * start - r.top) / (r.height * span + vh * 0.35))); };
  var ticking = false;
  function motion() {
    ticking = false;
    var y = window.scrollY, max = doc.documentElement.scrollHeight - innerHeight;
    if (bar) bar.style.setProperty('--sp', max > 0 ? (y / max).toFixed(4) : 0);
    if (reduce) return;
    if (y < innerHeight * 1.2) par.forEach(function (g) { g.setAttribute('transform', 'translate(0 ' + (y * Number(g.getAttribute('data-par'))).toFixed(1) + ')'); });
    scrubs.forEach(function (f) { f.style.setProperty('--d', prog(f, 0.95, 0.55).toFixed(3)); });
    if (lots) { var p = prog(lots, 0.9, 0.5), n = Math.round(p * 11); lots.querySelectorAll('.lotglow').forEach(function (r) { r.classList.toggle('on', Number(r.getAttribute('data-i')) < n && r.getAttribute('data-i') !== '5'); }); lots.classList.toggle('picked', p > 0.85); }
    rises.forEach(function (f) { f.style.setProperty('--r', prog(f, 1, 0.35).toFixed(3)); });
    slides.forEach(function (f) { f.style.setProperty('--s', prog(f, 1.05, 0.4).toFixed(3)); });
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(motion); } }, { passive: true });
  window.addEventListener('resize', motion);
  motion();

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
