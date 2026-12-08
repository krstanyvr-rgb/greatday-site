/*
 * Great Day developments. Add a project here and it appears on the Developments page.
 * Leave the list empty until a project is real. Never add a project, photo or result that does not exist.
 *
 * {
 *   slug: 'kensington-laneway',            // letters, numbers and hyphens; the project's address on the page (#slug)
 *   name: 'Kensington Laneway Home',
 *   status: 'upcoming',                     // 'upcoming', 'active' or 'completed'
 *   location: 'Burnaby, BC',
 *   description: 'Two short paragraphs about the home.',
 *   completion: 'Fall 2027',               // estimated completion
 *   availability: 'Register your interest', // or 'Available', 'Sold'
 *   cover: '../img/developments/kensington/cover.jpg',
 *   renderings: ['../img/developments/kensington/render-1.jpg'],  // label renderings as renderings
 *   floorplans: ['../img/developments/kensington/plan-main.jpg'],
 *   photos: [],                             // real photography only
 *   progress: [{ date: '2027-03-01', note: 'Demolition permit issued' }]
 * }
 */
window.GD_DEVELOPMENTS = [];

(function () {
  var list = window.GD_DEVELOPMENTS || [], doc = document;
  var grid = doc.getElementById('devlist'), empty = doc.getElementById('devempty'), detail = doc.getElementById('devdetail');
  if (!grid) return;
  var STATUS = { upcoming: 'Upcoming', active: 'Active', completed: 'Completed' };
  function el(tag, cls, text) { var n = doc.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; }
  function img(src, alt) { var i = el('img'); i.src = src; i.alt = alt; i.loading = 'lazy'; return i; }

  function render(filter) {
    grid.replaceChildren();
    var shown = list.filter(function (d) { return filter === 'all' || d.status === filter; });
    shown.forEach(function (d) {
      var a = el('a', 'dev'); a.href = '#' + d.slug;
      var ph = el('div', 'ph'); if (d.cover) ph.appendChild(img(d.cover, d.name)); a.appendChild(ph);
      a.appendChild(el('b', '', d.name));
      a.appendChild(el('span', '', [STATUS[d.status] || d.status, d.location, d.completion].filter(Boolean).join(' · ')));
      grid.appendChild(a);
    });
    if (empty) empty.hidden = shown.length > 0;
  }

  function section(title, items, maker) {
    if (!items || !items.length) return null;
    var s = el('section'); s.appendChild(el('h3', '', title));
    var box = maker(items); s.appendChild(box); return s;
  }

  function show(slug) {
    var d = list.find(function (x) { return x.slug === slug; });
    if (!d) { detail.hidden = true; grid.hidden = false; return; }
    detail.replaceChildren();
    var back = el('a', 'btn ghost', 'All developments'); back.href = '#'; detail.appendChild(back);
    var h = el('h2', '', d.name); h.style.marginTop = '28px'; detail.appendChild(h);
    var facts = el('dl', 'facts');
    [['Location', d.location], ['Status', STATUS[d.status] || d.status], ['Estimated completion', d.completion], ['Availability', d.availability]].forEach(function (f) {
      if (!f[1]) return; var w = el('div'); w.appendChild(el('dt', '', f[0])); w.appendChild(el('dd', '', f[1])); facts.appendChild(w);
    });
    detail.appendChild(facts);
    if (d.description) String(d.description).split(/\n{2,}/).forEach(function (p) { detail.appendChild(el('p', 'lead', p)); });
    var shots = function (alt) { return function (items) { var g = el('div', 'shots'); items.forEach(function (src, i) { g.appendChild(img(src, alt + ' ' + (i + 1))); }); return g; }; };
    [section('Architectural renderings', d.renderings, shots('Rendering')), section('Floor plans', d.floorplans, shots('Floor plan')),
     section('Construction progress', d.progress, function (items) { var o = el('ol', 'timeline'); items.forEach(function (p) { var li = el('li'); li.appendChild(el('b', '', p.date)); li.appendChild(el('p', '', p.note)); o.appendChild(li); }); return o; }),
     section('Photography', d.photos, shots('Photo'))].forEach(function (s) { if (s) detail.appendChild(s); });
    grid.hidden = true; if (empty) empty.hidden = true; detail.hidden = false;
    detail.scrollIntoView({ block: 'start' });
  }

  var current = 'all';
  doc.querySelectorAll('[data-filter]').forEach(function (b) {
    b.addEventListener('click', function () {
      current = b.getAttribute('data-filter');
      doc.querySelectorAll('[data-filter]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      location.hash = ''; detail.hidden = true; grid.hidden = false; render(current);
    });
  });
  window.addEventListener('hashchange', function () { var s = location.hash.slice(1); if (s) show(s); else { detail.hidden = true; grid.hidden = false; render(current); } });
  render(current);
  if (location.hash.length > 1) show(location.hash.slice(1));
})();
