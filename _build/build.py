"""Builds the Great Day Construction website (residential development direction, 2026-12-07).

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
V = '2'
NAV = [('index.html', 'Home'), ('about/index.html', 'About'), ('developments/index.html', 'Developments'),
       ('land/index.html', 'Land Acquisitions'), ('partnerships/index.html', 'Partnerships'), ('contact/index.html', 'Contact')]
e = html.escape


def page(path, title, desc, body, current='', noindex=False, schema=None):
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
<meta property="og:type" content="website"><meta property="og:site_name" content="Great Day Construction"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}img/og-development.jpg"><meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; script-src 'self' 'unsafe-inline'; form-action 'self' https://formsubmit.co; base-uri 'self'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="icon" href="{up}img/icon.png"><link rel="apple-touch-icon" href="{up}img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,500..800&family=Instrument+Serif:ital@0;1&family=Inter:wght@400..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/gd.css?v={V}">
<script>document.documentElement.classList.add('js')</script>
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top" id="top"><div class="wrap">
<a class="brand" href="{up}index.html" aria-label="Great Day Construction home"><img src="{up}img/logo-navy.webp" alt="Great Day Construction" width="720" height="355"></a>
<button class="menu" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
<nav class="nav" id="nav" aria-label="Main">{nav}<a class="btn sun" href="{up}land/index.html">Submit a property</a></nav>
</div></header>
<main id="main">'''
    foot = f'''</main>
<footer class="foot"><div class="wrap">
<div class="foot-top">
<div><p class="big">Building <em>better days.</em></p><img src="{up}img/logo.webp" alt="Great Day Construction" width="720" height="355" loading="lazy"></div>
<div><h4>Great Day</h4><ul>{''.join(f'<li><a href="{up}{h}">{l}</a></li>' for h, l in NAV)}</ul></div>
<div><h4>Talk to us</h4><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="tel:{PHONE_TEL}">{PHONE}</a></li><li>Burnaby, British Columbia</li><li><a href="https://www.instagram.com/greatdayconstruction/" rel="noopener">Instagram</a></li></ul></div>
</div>
<div class="foot-base"><span>© 2026 Great Day Construction. Vancouver area, British Columbia.</span><p>Great Day works with licensed general contractors, architects and engineers. Nothing on this site is an offer of investment or securities.</p></div>
</div></footer>
<script src="{up}assets/gd.js?v={V}" defer></script>
</body>
</html>
'''
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(head + body + foot)
    return path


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


ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Great Day Construction", "slogan": "Building better days.",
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


def build_section(kicker='Our development approach', title='From an old house<br>to a <em>great day.</em>'):
    labels = ''.join(f'<li data-step="{i}"><b>{t}</b><span>{d}</span></li>' for i, (t, d) in enumerate(STEPS))
    return f"""<section class="band paper" id="approach"><div class="wrap">
  <div class="reveal"><p class="kicker">{kicker}</p><h2>{title}</h2></div>
  <div class="buildstrip" data-scrub><div class="buildart">{art.build_stages()}</div>
  <div class="stagebar"><i class="fill"></i><ol>{labels}</ol></div></div>
</div></section>"""


def gallery():
    figs = ''.join(f'<figure class="study"><div class="frame">{art.study(k)}</div><figcaption><b>{t}</b><span class="tag">Inspiration only</span></figcaption></figure>' for k, t in STUDIES)
    return f'<div class="gallery" id="gallery" tabindex="0" aria-label="Design studies">{figs}</div>'


def roles(link=True):
    tiles = ''.join(f'<li class="role reveal">{art.role_icon(t)}<b>{t}</b><span>{d}</span></li>' for t, d in PARTNERS)
    up = '../' if link == 'inner' else ''
    cta = f'<li class="role cta reveal"><a href="{up}partnerships/index.html#talk"><b>Start a conversation</b><span class="arr" aria-hidden="true">→</span></a></li>' if link else ''
    return f'<ul class="roles eight">{tiles}{cta}</ul>'


def home():
    body = f"""
<section class="hero" id="hero">
  <div class="wrap">
    <div class="hero-copy">
      <h1>Building <em>better days.</em></h1>
      <p class="lead">Thoughtful homes. Beautiful spaces. A brighter future for the places we call home.</p>
      <div class="actions"><a class="btn" href="#approach">See how we build <span class="arr" aria-hidden="true">→</span></a><a class="btn ghost" href="land/index.html">Bring us a property</a></div>
    </div>
    <div class="hero-art">{art.hero2()}</div>
  </div>
  <div class="ground" aria-hidden="true"></div>
</section>

<section class="band" id="vision"><div class="wrap vision">
  <div class="reveal"><p class="kicker">Our vision</p><p class="statement">Homes that make every day <em>a little brighter.</em></p>
  <p class="muted" style="margin-top:22px">A Vancouver area residential developer. Our first development is in planning.</p></div>
  <figure class="street reveal d1">{art.street()}</figure>
</div></section>

{build_section()}

<section class="band" id="architecture"><div class="wrap">
  <div class="headrow reveal"><div><p class="kicker">Residential architecture</p><h2>Homes we want <em>to build.</em></h2></div>
  <div class="gal-nav"><button type="button" data-gal="-1" aria-label="Previous design study">←</button><button type="button" data-gal="1" aria-label="Next design study">→</button></div></div>
</div>{gallery()}</section>

<section class="band ink" id="land"><div class="wrap split center">
  <div class="reveal"><p class="kicker">Land acquisition</p><h2>Own a property<br>with <em>potential?</em></h2>
  <p class="lead muted" style="margin-top:20px">Older homes, larger lots, family properties.</p>
  <div class="actions"><a class="btn sun" href="land/index.html">Submit your property <span class="arr" aria-hidden="true">→</span></a></div></div>
  <figure class="reveal d1 landart">{art.land_art()}</figure>
</div></section>

<section class="band" id="partnerships"><div class="wrap">
  <div class="headrow reveal"><div><p class="kicker">Development partnerships</p><h2>Great homes are built <em>together.</em></h2></div>
  <a class="btn" href="partnerships/index.html">Partner with us <span class="arr" aria-hidden="true">→</span></a></div>
  {roles()}
</div></section>

<section class="band paper" id="contact"><div class="wrap contact-grid">
  <div class="reveal"><p class="kicker">Contact</p><h2>Let’s build<br>something <em>great.</em></h2>
  <ul class="reach"><li><small>Email</small><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><small>Phone</small><a href="tel:{PHONE_TEL}">{PHONE}</a></li></ul></div>
  <div class="formcard reveal d1">{contact_form(0, 'Website contact')}</div>
</div></section>"""
    return page('index.html', 'Great Day Construction | Residential Development in Vancouver', 'Great Day is a Vancouver area residential development company. We acquire properties, design beautiful homes with architects and build with licensed general contractors. Building better days.', body, 'index.html', schema=ORG)


def contact_form(depth, subject):
    return (f'<form class="form" action="{FORM}" method="POST" data-form>{hidden(subject, depth)}'
            + field('name', 'Name', req=True) + field('email', 'Email', 'email', req=True)
            + field('phone', 'Phone', 'tel', opt=True) + field('topic', 'What is this about', 'select:A property I own|A partnership|Buying a future home|Something else')
            + field('message', 'Message', 'textarea', req=True, full=True)
            + '<div class="full"><button class="btn" type="submit">Send message <span class="arr" aria-hidden="true">→</span></button></div><p class="fine full status" role="status"></p></form>')


def about():
    commits = [('Thoughtful architecture', 'design'), ('Responsible development', 'acquire'), ('Quality construction', 'develop'), ('Honest progress', 'deliver')]
    tiles = ''.join(f'<li class="role reveal">{art.icon(k)}<b>{t}</b></li>' for t, k in commits)
    body = f"""
<section class="phero"><div class="wrap split center"><div><p class="kicker">About Great Day</p><h1>A brighter way<br>to build <em>homes.</em></h1>
<p class="lead">We acquire properties, design with architects, build with licensed general contractors, sell and reinvest.</p></div>
<figure class="street">{art.street()}</figure></div></section>
<section class="band"><div class="wrap"><div class="reveal"><p class="kicker">What guides us</p><h2>Four <em>commitments.</em></h2></div><ul class="roles four">{tiles}</ul>
<p class="note reveal" style="margin-top:48px">Great Day is new. We have not completed a development yet, and we will show every step honestly as we go.</p></div></section>
{build_section('How we work', 'Our development <em>process.</em>')}"""
    return page('about/index.html', 'About Great Day Construction | Vancouver Residential Development', 'Great Day acquires properties, designs beautiful homes with architects, builds with licensed general contractors and reinvests in future developments across the Vancouver area.', body, 'about/index.html', schema=ORG)


def developments():
    fields = [('Location', 'City and neighbourhood'), ('Development status', 'Upcoming, active or completed'), ('Estimated completion', 'Season and year'), ('Availability', 'Homes available or sold')]
    sections = [('Architectural renderings', 'How the finished home will look'), ('Floor plans', 'Every level, room by room'), ('Construction progress', 'Dated updates from site'), ('Photography', 'Real photos as it is built')]
    body = f'''
<section class="phero"><div class="wrap"><p class="kicker">Developments</p><h1>Every home,<br>from first line to <em>last key.</em></h1>
<p class="lead">Renderings, floor plans, progress and real photos, all in one place.</p>
<div class="filters" role="group" aria-label="Show developments"><button type="button" aria-pressed="true" data-filter="all">All</button><button type="button" aria-pressed="false" data-filter="upcoming">Upcoming</button><button type="button" aria-pressed="false" data-filter="active">Active</button><button type="button" aria-pressed="false" data-filter="completed">Completed</button></div></div></section>
<section class="band" style="padding-top:0"><div class="wrap">
  <div id="devlist" class="devlist" aria-live="polite"></div>
  <div class="empty" id="devempty">
    <div><h3 style="font-size:clamp(28px,3vw,40px)">Our first development<br>is in <em>planning.</em></h3>
    <p class="muted" style="margin-top:16px">It will appear here the moment it is confirmed.</p>
    <div class="actions"><a class="btn sun" href="../land/index.html">Have a property? Talk to us</a></div></div>
    {art.board()}
  </div>
  <div id="devdetail" class="detail" hidden></div>
  <div class="reveal" style="margin-top:clamp(64px,8vw,120px)"><p class="kicker">How each development will be presented</p>
  <div class="spec" aria-label="Layout preview with no project shown">
    <div class="spec-top"><div class="spec-img">Architectural rendering<br>Layout preview. No project shown.</div>
    <dl class="spec-facts">{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in fields)}</dl></div>
    <div class="spec-sections">{''.join(f'<div>{a}<small>{b}</small></div>' for a, b in sections)}</div>
  </div></div>
</div></section>
<script src="../assets/developments.js?v={V}" defer></script>'''
    return page('developments/index.html', 'Developments | Great Day Construction', 'Upcoming, active and completed Great Day residential developments across the Vancouver area, with renderings, floor plans, construction progress and photography.', body, 'developments/index.html')


def land():
    types = 'Single family home|Older home on a larger lot|Vacant land|Duplex or multiplex|Estate or family property|Other'
    steps = [('Tell us', 'acquire'), ('We review', 'design'), ('We talk', 'develop'), ('We offer', 'deliver')]
    tiles = ''.join(f'<li class="role">{art.icon(k)}<b>{t}</b></li>' for t, k in steps)
    body = f"""
<section class="phero"><div class="wrap split center"><div><p class="kicker">Land acquisitions</p><h1>Your property could start something <em>great.</em></h1>
<p class="lead">Thinking about selling an older home or land? Tell us about it.</p></div>
<figure class="landart onpaper">{art.land_art()}</figure></div></section>
<section class="band" style="padding-top:0"><div class="wrap contact-grid">
  <div class="reveal"><h2 style="font-size:clamp(32px,4vw,56px)">How it <em>works.</em></h2><ul class="roles two">{tiles}</ul>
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
    return page('land/index.html', 'Sell Your Property | Land Acquisitions | Great Day Construction', 'Thinking about selling an older home or land in the Vancouver area? Great Day acquires properties to build beautiful new homes. Submit your property privately.', body, 'land/index.html')


def partnerships():
    roles_opt = '|'.join(t for t, _ in PARTNERS) + '|Other'
    body = f"""
<section class="phero"><div class="wrap"><p class="kicker">Partnerships</p><h1>Great homes are<br>built <em>together.</em></h1>
<p class="lead">We are building relationships with the people who make great homes possible.</p></div></section>
<section class="band" style="padding-top:0"><div class="wrap">{roles(False)}</div></section>
<section class="band paper" id="talk"><div class="wrap contact-grid">
  <div class="reveal"><h2 style="font-size:clamp(32px,4vw,56px)">Start a <em>conversation.</em></h2><p class="muted" style="margin-top:16px">Every enquiry is exploratory.</p>
  <p class="note" style="margin-top:28px">Great Day is not offering investments or securities. Capital partnerships would only be discussed privately once a proper legal structure is in place.</p></div>
  <div class="formcard reveal d1"><form class="form" action="{FORM}" method="POST" data-form>{hidden('New partnership enquiry', 1)}
  {field('name', 'Name', req=True)}{field('company', 'Company', opt=True)}
  {field('email', 'Email', 'email', req=True)}{field('phone', 'Phone', 'tel', opt=True)}
  {field('partner_type', 'I am a', 'select:' + roles_opt, req=True, full=True)}
  {field('message', 'How would you like to work together', 'textarea', req=True, full=True)}
  <div class="full"><button class="btn" type="submit">Send enquiry <span class="arr" aria-hidden="true">→</span></button></div><p class="fine full status" role="status"></p></form></div>
</div></section>"""
    return page('partnerships/index.html', 'Development Partnerships | Great Day Construction', 'Landowners, developers, licensed general contractors, architects, engineers and financing professionals: start an exploratory conversation with Great Day about residential development in the Vancouver area.', body, 'partnerships/index.html')


def contact():
    body = f'''
<section class="phero"><div class="wrap split center"><div><p class="kicker">Contact</p><h1>Let’s build<br>something <em>great.</em></h1></div><figure class="study"><div class="frame">{art.study('family')}</div></figure></div></section>
<section class="band" style="padding-top:0"><div class="wrap contact-grid">
  <div class="reveal"><p class="lead">Property, partnership or a future home. We reply personally.</p>
  <ul class="reach"><li><small>Email</small><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><small>Phone</small><a href="tel:{PHONE_TEL}">{PHONE}</a></li><li><small>Based in</small><span>Burnaby, British Columbia</span></li></ul>
  <div class="actions"><a class="btn sun" href="../land/index.html">Submit a property</a><a class="btn ghost" href="../partnerships/index.html">Partnerships</a></div></div>
  <div class="formcard reveal d1">{contact_form(1, 'Website contact')}</div>
</div></section>'''
    return page('contact/index.html', 'Contact | Great Day Construction', f'Contact Great Day Construction, a Vancouver area residential development company. Email {EMAIL} or call {PHONE}.', body, 'contact/index.html')


def thanks():
    body = '''<section class="phero" style="min-height:80vh;display:grid;align-items:center"><div class="wrap"><p class="kicker">Thank you</p><h1>Got it. <em>Talk soon.</em></h1>
<p class="lead">Your message is in. We read every one personally and will be in touch.</p><div class="actions"><a class="btn" href="../index.html">Back to home</a></div></div></section>'''
    return page('thanks/index.html', 'Thank you | Great Day Construction', 'Your message is in.', body, noindex=True)


OLD = ['accent-walls', 'areas', 'baseboards-trim', 'cabinet-installation', 'carpenter-burnaby', 'carpenter-coquitlam', 'carpenter-new-westminster',
       'carpenter-north-vancouver', 'carpenter-port-moody', 'carpenter-richmond', 'carpenter-surrey', 'carpenter-vancouver', 'carpentry-repairs',
       'custom-woodworking', 'decks', 'fences-gates', 'flooring-installation', 'framing', 'furniture-assembly', 'interior-doors', 'pergolas',
       'renovations', 'services', 'sheds', 'shelving-storage', 'stairs-railings']


def retire_old():
    """The carpentry service pages no longer match the business. Old links land softly on the new site."""
    for slug in OLD + ['quote']:
        target = '../contact/index.html' if slug == 'quote' else '../index.html'
        canon = BASE + ('contact/' if slug == 'quote' else '')
        doc = f'''<!DOCTYPE html><html lang="en-CA"><head><meta charset="utf-8"><title>Great Day Construction</title><meta name="robots" content="noindex"><link rel="canonical" href="{canon}"><meta http-equiv="refresh" content="0; url={target}"></head><body><p><a href="{target}">Continue to Great Day Construction</a></p></body></html>\n'''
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
