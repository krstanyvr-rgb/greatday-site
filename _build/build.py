"""Builds the Great Day Developments website (residential development direction, 2026-12-07).

Run:  python3 _build/build.py
Writes every page into the repository root, which GitHub Pages serves as is. All links are relative so the
site works on GitHub Pages, on the future greatdayconstruction.ca domain and in a private preview.

Content rules from the owner: no invented projects, testimonials, experience or completed homes; design
studies are labelled as inspiration; partnership enquiries are exploratory and never solicit investment.
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import art

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://krstanyvr-rgb.github.io/greatday-site/'   # change to https://greatdayconstruction.ca/ when the domain is live
EMAIL = 'greatdayconstructionn@gmail.com'
PHONE, PHONE_TEL = '604 832 9720', '+16048329720'
FORM = f'https://formsubmit.co/{EMAIL}'
V = '9'
NAV = [('index.html', 'Home'), ('about/index.html', 'About'), ('developments/index.html', 'Developments'),
       ('land/index.html', 'Land Acquisitions'), ('partnerships/index.html', 'Partnerships'), ('contact/index.html', 'Contact')]
e = html.escape


def page(path, title, desc, body, current='', noindex=False, schema=None, intro=False):
    depth = path.count('/')
    up = '../' * depth
    url = BASE + (path[:-10] if path.endswith('index.html') else path)
    nav = ''.join(f'<a href="{up}{href}"{" aria-current=page" if href == current else ""}>{label}</a>' for href, label in NAV[1:])
    ld = ''
    if schema:
        ld = f'<script type="application/ld+json">{json.dumps(schema, separators=(",", ":"))}</script>'
    head = f'''<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<meta name="theme-color" content="#FBF8F2">
<meta property="og:type" content="website"><meta property="og:site_name" content="Great Day Developments"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}img/og-development.jpg"><meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; script-src 'self' 'unsafe-inline'; form-action 'self' https://formsubmit.co; base-uri 'self'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="icon" href="{up}img/icon.png"><link rel="apple-touch-icon" href="{up}img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,500..800&family=Inter:wght@400..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/gd.css?v={V}">
<script>document.documentElement.classList.add('js')</script>
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top" id="top"><div class="wrap">
<a class="brand" href="{up}index.html" aria-label="Great Day Developments home"><img src="{up}img/logo-navy.webp" alt="Great Day Developments" width="720" height="355"></a>
<button class="menu" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
<nav class="nav" id="nav" aria-label="Main">{nav}<a class="btn sun" href="{up}land/index.html">Submit a property</a></nav>
</div></header>
{intro_html(up) if intro else ''}
<main id="main">'''
    foot = f'''</main>
<footer class="foot"><div class="wrap">
<div class="foot-top">
<div><img class="footlogo" src="{up}img/logo.webp" alt="Great Day Developments" width="720" height="355" loading="lazy"><p class="footline">New homes for the Vancouver area.</p></div>
<div><h4>Great Day</h4><ul>{''.join(f'<li><a href="{up}{h}">{l}</a></li>' for h, l in NAV)}</ul></div>
<div><h4>Talk to us</h4><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="tel:{PHONE_TEL}">{PHONE}</a></li><li>Burnaby, British Columbia</li><li><a href="https://www.instagram.com/greatdayconstruction/" rel="noopener">Instagram</a></li></ul></div>
</div>
<div class="foot-base"><span>© 2026 Great Day Developments. Vancouver area, British Columbia.</span><p>Great Day works with licensed general contractors, architects and engineers. Nothing on this site is an offer of investment or securities.</p></div>
</div></footer>
<script src="{up}assets/gd.js?v={V}" defer></script>
</body>
</html>
'''
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(head + body + foot)
    return path


def intro_html(up):
    return ('<div class="intro-screen io" id="intro" aria-hidden="true"><div class="io-in">'
            '<div class="io-swap"><span class="io-old">Old house</span><span class="io-new">New home</span><i class="io-bar"></i></div>'
            f'<img class="io-logo" src="{up}img/logo.webp" alt="" width="720" height="355"></div>'
            '<button type="button" class="intro-skip" id="introSkip">Skip</button></div>')


def hidden(subject, depth):
    return (f'<input type="hidden" name="_subject" value="{e(subject)}">'
            '<input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false">'
            f'<input type="hidden" name="_next" value="{BASE}thanks/">'
            '<input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off" aria-hidden="true">')


def field(name, label, kind='text', req=False, full=False, opt=False, extra=''):
    star = '' if req else (' <i>(optional)</i>' if opt else '')
    cls = 'field full' if full else 'field'
    if kind == 'textarea':
        ctrl = f'<textarea name="{name}" id="f-{name}"{" required" if req else ""} {extra}></textarea>'
    elif kind.startswith('select:'):
        opts = ''.join(f'<option>{e(o)}</option>' for o in kind[7:].split('|'))
        ctrl = f'<select name="{name}" id="f-{name}"{" required" if req else ""}><option value="">Choose one</option>{opts}</select>'
    else:
        ctrl = f'<input type="{kind}" name="{name}" id="f-{name}"{" required" if req else ""} {extra}>'
    return f'<label class="{cls}" for="f-{name}"><span>{e(label)}{star}</span>{ctrl}</label>'


ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Great Day Developments", "slogan": "Building better days.",
       "url": BASE, "logo": BASE + "img/logo-navy.webp", "email": EMAIL, "telephone": PHONE_TEL,
       "description": "Vancouver area residential development company focused on thoughtful homes.",
       "address": {"@type": "PostalAddress", "addressLocality": "Burnaby", "addressRegion": "BC", "addressCountry": "CA"},
       "areaServed": "Greater Vancouver", "sameAs": ["https://www.instagram.com/greatdayconstruction/"]}

STEPS = [
    ('Acquire', 'We find the right property.'),
    ('Design', 'Architects shape a better home.'),
    ('Develop', 'Licensed builders bring it to life.'),
    ('Deliver', 'A new home and a great day.'),
]
STUDIES = [('laneway', 'Laneway home'), ('family', 'Modern family home'), ('duplex', 'Side by side duplex'), ('townhomes', 'Garden townhomes')]
PARTNERS = [
    ('Landowners', 'Properties with potential'),
    ('Experienced developers', 'Collaboration and mentorship'),
    ('Licensed general contractors', 'Quality residential builds'),
    ('Architects and designers', 'Thoughtful, livable homes'),
    ('Engineers', 'Structure, civil, envelope'),
    ('Financing professionals', 'Construction lending'),
    ('Potential capital partners', 'Conversations for later'),
]


def build_section():
    labels = ''.join(f'<li data-step="{i}"><b>{t}</b><span>{d}</span></li>' for i, (t, d) in enumerate(STEPS))
    return f"""<section class="band paper" id="approach"><div class="wrap">
  <div class="intro reveal"><h2>Old houses.<br>New homes.</h2><p class="lead">We buy tired homes on good lots and replace them with homes people love.</p></div>
  <div class="buildstrip" data-scrub><div class="buildart">{art.build_stages2()}</div>
  <div class="stagebar"><i class="fill"></i><ol>{labels}</ol></div></div>
</div></section>"""


def home():
    whats = [('buy', 'We buy', 'Older houses on good lots across the Vancouver area. Fair, simple and private.'),
             ('build', 'We build', 'Beautiful new homes, designed by architects and built by licensed general contractors.'),
             ('sell', 'We sell', 'Brand new homes to families who want to live here. Then we do it again.')]
    cards = ''.join(f'<article class="what-card reveal{" d" + str(i) if i else ""}">{art.what_icon(k)}<h3>{t}</h3><p>{d}</p></article>' for i, (k, t, d) in enumerate(whats))
    grow = [('One home', 'Where we start'), ('Duplexes', 'Two homes, one lot'), ('Townhomes', 'A row of new homes'), ('Communities', 'Where we are going')]
    labels = ''.join(f'<li data-step="{i}"><b>{t}</b><span>{d}</span></li>' for i, (t, d) in enumerate(grow))
    body = f"""
<section class="hx" id="hero">
  <div class="wrap">
    <div class="hx-copy">
      <p class="hx-kicker">Great Day Developments</p>
      <h1><span class="hl">We buy old houses.</span> <span class="hl sunline">We build new homes.</span></h1>
      <p class="lead">A Vancouver area home builder and developer. We turn tired houses into beautiful new homes and sell them to the people who will love them.</p>
      <div class="actions"><a class="btn sun" href="land/index.html">Selling an older home? <span class="arr" aria-hidden="true">→</span></a><a class="btn ghost" href="#what">See what we do</a></div>
    </div>
    <figure class="hx-art">{art.hero_morph()}</figure>
  </div>
</section>

<section class="band" id="what"><div class="wrap">
  <div class="intro reveal"><h2>What we do.</h2><p class="lead">It is simple. Three things, done really well.</p></div>
  <div class="what-grid">{cards}</div>
</div></section>

<section class="band paper" id="grow"><div class="wrap">
  <div class="intro reveal"><h2>One home first.<br>Then whole communities.</h2><p class="lead">Every home we sell funds the next one. Bigger lots, more homes, whole neighbourhoods.</p></div>
  <div class="buildstrip grow" data-scrub><div class="buildart">{art.community()}</div>
  <div class="stagebar"><i class="fill"></i><ol>{labels}</ol></div></div>
</div></section>

<section class="band ink" id="land"><div class="wrap">
  <div class="intro reveal"><h2>Got an old house<br>on a good lot?</h2><p class="lead muted">That is exactly what we are looking for. Tell us about it privately. No pressure and no obligation.</p></div>
  <figure class="siteplan reveal" data-lots>{art.block_map()}</figure>
  <div class="actions reveal"><a class="btn sun" href="land/index.html">Tell us about your property <span class="arr" aria-hidden="true">→</span></a></div>
</div></section>

<section class="band" id="partnerships"><div class="wrap signrow">
  <div class="reveal"><h2>Build with us.</h2><p class="lead">Architects, licensed builders, engineers and lenders. We are putting our team together now.</p>
  <p class="muted">Great Day is new. Our first home is on the way, and we will show every step honestly.</p>
  <div class="actions"><a class="btn" href="partnerships/index.html">Partner with us <span class="arr" aria-hidden="true">→</span></a></div></div>
  <figure class="sign reveal d1" data-rise>{art.project_sign()}</figure>
</div></section>

<section class="band paper" id="contact"><div class="wrap callus reveal">
  <p class="muted">Talk to Great Day</p>
  <a class="huge" href="tel:{PHONE_TEL}">{PHONE}</a>
  <a class="huge small" href="mailto:{EMAIL}">{EMAIL}</a>
  <div class="actions"><a class="btn" href="contact/index.html">Send a message <span class="arr" aria-hidden="true">→</span></a></div>
</div></section>"""
    return page('index.html', 'Great Day Developments | We Buy Old Houses and Build New Homes in Vancouver', 'Great Day Developments buys older houses on good lots across the Vancouver area, builds beautiful new homes and sells them. One home first, then whole communities. Building better days.', body, 'index.html', schema=ORG, intro=True)


def contact_form(depth, subject):
    return (f'<form class="form" action="{FORM}" method="POST" data-form>{hidden(subject, depth)}'
            + field('name', 'Name', req=True) + field('email', 'Email', 'email', req=True)
            + field('phone', 'Phone', 'tel', opt=True) + field('topic', 'What is this about', 'select:A property I own|A partnership|Buying a future home|Something else')
            + field('message', 'Message', 'textarea', req=True, full=True)
            + '<div class="full"><button class="btn" type="submit">Send message <span class="arr" aria-hidden="true">→</span></button></div><p class="fine full status" role="status"></p></form>')


def about():
    body = f"""
<section class="phero"><div class="wrap split center"><div><h1>We build homes<br>we would live in.</h1>
<p class="lead">Great Day buys properties, designs with architects, builds with licensed general contractors, sells and reinvests.</p></div>
<figure class="cut">{art.cutaway()}</figure></div></section>
<section class="band"><div class="wrap">
<ul class="bigwords reveal"><li>Thoughtful architecture</li><li>Responsible development</li><li>Quality construction</li><li>Honest progress</li></ul>
<p class="note reveal" style="margin-top:48px">Great Day is new. We have not completed a development yet, and we will show every step honestly as we go.</p></div></section>"""
    return page('about/index.html', 'About Great Day Developments | Vancouver Residential Development', 'Great Day acquires properties, designs beautiful homes with architects, builds with licensed general contractors and reinvests in future developments across the Vancouver area.', body, 'about/index.html', schema=ORG)


def developments():
    fields = [('Location', 'City and neighbourhood'), ('Development status', 'Upcoming, active or completed'), ('Estimated completion', 'Season and year'), ('Availability', 'Homes available or sold')]
    sections = [('Architectural renderings', 'How the finished home will look'), ('Floor plans', 'Every level, room by room'), ('Construction progress', 'Dated updates from site'), ('Photography', 'Real photos as it is built')]
    body = f'''
<section class="phero"><div class="wrap"><h1>Developments</h1>
<p class="lead">Renderings, floor plans, progress and real photos, all in one place.</p>
<div class="filters" role="group" aria-label="Show developments"><button type="button" aria-pressed="true" data-filter="all">All</button><button type="button" aria-pressed="false" data-filter="upcoming">Upcoming</button><button type="button" aria-pressed="false" data-filter="active">Active</button><button type="button" aria-pressed="false" data-filter="completed">Completed</button></div></div></section>
<section class="band" style="padding-top:0"><div class="wrap">
  <div id="devlist" class="devlist" aria-live="polite"></div>
  <div class="empty" id="devempty">
    <div><h3 style="font-size:clamp(28px,3vw,40px)">Our first development<br>is in planning.</h3>
    <p class="muted" style="margin-top:16px">It will appear here the moment it is confirmed.</p>
    <div class="actions"><a class="btn sun" href="../land/index.html">Have a property? Talk to us</a></div></div>
    {art.board()}
  </div>
  <div id="devdetail" class="detail" hidden></div>
  <div class="reveal" style="margin-top:clamp(64px,8vw,120px)"><h3>What every project page will show</h3>
  <div class="spec" aria-label="Layout preview with no project shown">
    <div class="spec-top"><div class="spec-img">Architectural rendering<br>Layout preview. No project shown.</div>
    <dl class="spec-facts">{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in fields)}</dl></div>
    <div class="spec-sections">{''.join(f'<div>{a}<small>{b}</small></div>' for a, b in sections)}</div>
  </div></div>
</div></section>
<script src="../assets/developments.js?v={V}" defer></script>'''
    return page('developments/index.html', 'Developments | Great Day Developments', 'Upcoming, active and completed Great Day residential developments across the Vancouver area, with renderings, floor plans, construction progress and photography.', body, 'developments/index.html')


def land():
    types = 'Single family home|Older home on a larger lot|Vacant land|Duplex or multiplex|Estate or family property|Other'
    body = f"""
<section class="phero"><div class="wrap"><h1>Your lot.<br>Our next home.</h1>
<p class="lead">Thinking about selling an older home or land? Tell us about it.</p>
<figure class="siteplan panel">{art.site_plan()}</figure></div></section>
<section class="band"><div class="wrap contact-grid">
  <div class="reveal"><ul class="flow"><li>Send details</li><li>We review</li><li>We talk</li><li>We offer</li></ul>
  <p class="note" style="margin-top:28px">Private, no pressure, no obligation.</p></div>
  <div class="formcard reveal d1"><form class="form" action="{FORM}" method="POST" enctype="multipart/form-data" data-form>{hidden('New property submission', 1)}
  {field('name', 'Name', req=True)}{field('phone', 'Phone number', 'tel', req=True)}
  {field('email', 'Email', 'email', req=True, full=True)}
  {field('property_address', 'Property address', req=True, full=True, extra='autocomplete="street-address"')}
  {field('property_type', 'Property type', 'select:' + types, req=True)}{field('asking_price', 'Asking price', opt=True, extra='inputmode="numeric" placeholder="If you have one in mind"')}
  {field('additional_information', 'Additional information', 'textarea', full=True, opt=True, extra='placeholder="Lot size, age of the home, timing"')}
  <label class="field full" for="f-photos"><span>Property photographs <i>(optional, up to 5)</i></span><input type="file" id="f-photos" name="attachment" accept="image/*" multiple data-max-files="5" data-max-mb="10"></label>
  <div class="full"><button class="btn sun" type="submit">Submit property <span class="arr" aria-hidden="true">→</span></button></div><p class="fine full status" role="status"></p></form></div>
</div></section>"""
    return page('land/index.html', 'Sell Your Property | Land Acquisitions | Great Day Developments', 'Thinking about selling an older home or land in the Vancouver area? Great Day acquires properties to build beautiful new homes. Submit your property privately.', body, 'land/index.html')


def partnerships():
    roles_opt = '|'.join(t for t, _ in PARTNERS) + '|Other'
    body = f"""
<section class="phero"><div class="wrap signrow"><div><h1>There is room<br>on the sign.</h1>
<p class="lead">Landowners, developers, licensed general contractors, architects, engineers, lenders and future capital partners.</p></div>
<figure class="sign">{art.project_sign()}</figure></div></section>
<section class="band paper" id="talk"><div class="wrap contact-grid">
  <div class="reveal"><h2 style="font-size:clamp(32px,4vw,56px)">Start a conversation.</h2><p class="muted" style="margin-top:16px">Every enquiry is exploratory.</p>
  <p class="note" style="margin-top:28px">Great Day is not offering investments or securities. Capital partnerships would only be discussed privately once a proper legal structure is in place.</p></div>
  <div class="formcard reveal d1"><form class="form" action="{FORM}" method="POST" data-form>{hidden('New partnership enquiry', 1)}
  {field('name', 'Name', req=True)}{field('company', 'Company', opt=True)}
  {field('email', 'Email', 'email', req=True)}{field('phone', 'Phone', 'tel', opt=True)}
  {field('partner_type', 'I am a', 'select:' + roles_opt, req=True, full=True)}
  {field('message', 'How would you like to work together', 'textarea', req=True, full=True)}
  <div class="full"><button class="btn" type="submit">Send enquiry <span class="arr" aria-hidden="true">→</span></button></div><p class="fine full status" role="status"></p></form></div>
</div></section>"""
    return page('partnerships/index.html', 'Development Partnerships | Great Day Developments', 'Landowners, developers, licensed general contractors, architects, engineers and financing professionals: start an exploratory conversation with Great Day about residential development in the Vancouver area.', body, 'partnerships/index.html')


def contact():
    body = f'''
<section class="phero"><div class="wrap callus"><h1>Say hello.</h1><a class="huge" href="tel:{PHONE_TEL}">{PHONE}</a><a class="huge small" href="mailto:{EMAIL}">{EMAIL}</a></div></section>
<section class="band" style="padding-top:0"><div class="wrap contact-grid">
  <div class="reveal"><p class="lead">Property, partnership or a future home. We reply personally.</p><p class="muted">Based in Burnaby, British Columbia.</p></div>
  <div class="formcard reveal d1">{contact_form(1, 'Website contact')}</div>
</div></section>'''
    return page('contact/index.html', 'Contact | Great Day Developments', f'Contact Great Day Developments, a Vancouver area residential development company. Email {EMAIL} or call {PHONE}.', body, 'contact/index.html')


def thanks():
    body = '''<section class="phero" style="min-height:80vh;display:grid;align-items:center"><div class="wrap"><h1>Got it. Talk soon.</h1>
<p class="lead">Your message is in. We read every one personally and will be in touch.</p><div class="actions"><a class="btn" href="../index.html">Back to home</a></div></div></section>'''
    return page('thanks/index.html', 'Thank you | Great Day Developments', 'Your message is in.', body, noindex=True)


OLD = ['accent-walls', 'areas', 'baseboards-trim', 'cabinet-installation', 'carpenter-burnaby', 'carpenter-coquitlam', 'carpenter-new-westminster',
       'carpenter-north-vancouver', 'carpenter-port-moody', 'carpenter-richmond', 'carpenter-surrey', 'carpenter-vancouver', 'carpentry-repairs',
       'custom-woodworking', 'decks', 'fences-gates', 'flooring-installation', 'framing', 'furniture-assembly', 'interior-doors', 'pergolas',
       'renovations', 'services', 'sheds', 'shelving-storage', 'stairs-railings']


def retire_old():
    """The carpentry service pages no longer match the business. Old links land softly on the new site."""
    for slug in OLD + ['quote']:
        target = '../contact/index.html' if slug == 'quote' else '../index.html'
        canon = BASE + ('contact/' if slug == 'quote' else '')
        doc = f'''<!DOCTYPE html><html lang="en-CA"><head><meta charset="utf-8"><title>Great Day Developments</title><meta name="robots" content="noindex"><link rel="canonical" href="{canon}"><meta http-equiv="refresh" content="0; url={target}"></head><body><p><a href="{target}">Continue to Great Day Developments</a></p></body></html>\n'''
        os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
        open(os.path.join(ROOT, slug, 'index.html'), 'w').write(doc)


def sitemap(paths):
    urls = ''.join(f'  <url><loc>{BASE}{p[:-10] if p.endswith("index.html") else p}</loc><lastmod>2026-12-07</lastmod></url>\n' for p in paths)
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')


if __name__ == '__main__':
    pages = [home(), about(), developments(), land(), partnerships(), contact()]
    thanks()
    retire_old()
    sitemap(pages)
    print('built', len(pages) + 1, 'pages and', len(OLD) + 1, 'redirects')
