"""Hand drawn architectural line art for the Great Day site.

Every drawing is an original elevation drawn in code, navy ink on warm paper with the Great Day sun.
Design studies are labelled on the page as inspiration, never as Great Day projects.
"""
import math

NAVY = '#14254A'
SUN = '#F5B82E'
GLOW = '#FFF1C9'
CREAM = '#FBF8F2'


def _p(d, w=2, late=False, extra=''):
    cls = ' class="ln late"' if late else ' class="ln"'
    return f'<path d="{d}" pathLength="1" fill="none" stroke="{NAVY}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{cls}{extra}/>'


def _rect(x, y, w, h, sw=2, late=False):
    return _p(f'M{x} {y}h{w}v{h}h{-w}Z', sw, late)


def _sun(cx, cy, r, rays=True, ray_in=1.18, ray_out=1.45, n=12, width=5):
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SUN}"/>']
    if rays:
        lines = []
        for i in range(n):
            a = math.pi * 2 * i / n
            x1, y1 = cx + r * ray_in * math.cos(a), cy + r * ray_in * math.sin(a)
            x2, y2 = cx + r * ray_out * math.cos(a), cy + r * ray_out * math.sin(a)
            lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{SUN}" stroke-width="{width}" stroke-linecap="round"/>')
        out.append(f'<g class="rays">{"".join(lines)}</g>')
    return ''.join(out)


def _clad(x0, x1, y0, y1, step=14, skip=()):
    d = []
    x = x0
    while x <= x1:
        if not any(a <= x <= b for a, b in skip):
            d.append(f'M{x} {y0}V{y1}')
        x += step
    return _p(''.join(d), 1, True, ' opacity=".55"') if d else ''


def _window(x, y, w, h, cols=1, rows=1, glow=True):
    parts = []
    if glow:
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GLOW}" class="fillin"/>')
    parts.append(_rect(x, y, w, h))
    d = ''.join(f'M{x + w * i / cols:.1f} {y}V{y + h}' for i in range(1, cols))
    d += ''.join(f'M{x} {y + h * j / rows:.1f}H{x + w}' for j in range(1, rows))
    if d:
        parts.append(_p(d, 1.2, True))
    return ''.join(parts)


def _tree(x, base, h=110, r=44):
    top = base - h
    return (_p(f'M{x} {base}V{top + r}', 2)
            + _p(f'M{x - r} {top + r}a{r} {r} 0 1 1 {2 * r} 0a{r} {r} 0 1 1 {-2 * r} 0', 2)
            + _p(f'M{x} {top + r + 20}l-16 -16M{x} {top + r + 6}l14 -14', 1.2, True))


def hero():
    """A West Coast modern home, sun rising behind the gable."""
    g = 540
    house_fill = (f'<path d="M120 380H380V312L550 160L740 312V{g}H120Z" fill="{CREAM}"/>')
    lines = [
        _p(f'M104 372H396'), _p(f'M104 380H396'),
        _p(f'M120 380V{g}M380 312V{g}'),
        _p(f'M358 318L550 148L742 318'), _p(f'M370 312H730'),
        _p(f'M380 312V{g}M720 312V{g}'),
        _p(f'M60 {g}H860', 2.4),
    ]
    art = [
        house_fill,
        _clad(394, 712, 316, g, 14, skip=((462, 638),)),
        _clad(134, 368, 384, g, 16, skip=((142, 308), (314, 366))),
        _window(470, 332, 160, 208, cols=3, rows=2),
        f'<path d="M505 296L550 222L595 296Z" fill="{GLOW}" class="fillin"/>', _p('M505 296L550 222L595 296Z'),
        _window(150, 412, 150, 64, cols=3),
        _rect(322, 440, 42, 100), _p('M354 492v6', 2, True),
        _window(660, 360, 40, 92, rows=2),
        _tree(806, g, 140, 46),
        _p(f'M150 {g}c8 -22 26 -22 34 0M190 {g}c6 -16 20 -16 26 0', 1.6, True),
    ]
    return (f'<svg viewBox="0 0 900 560" role="img" aria-label="Line drawing of a modern home with the sun rising behind it" preserveAspectRatio="xMidYMax meet">'
            f'<g class="sunrise">{_sun(560, 236, 118, ray_in=1.2, ray_out=1.5, width=6)}</g>'
            f'<g class="draw">{"".join(lines)}{"".join(art)}</g></svg>')


def study(kind):
    """Design studies for the architecture section. 400 by 300, ground at 270."""
    g = 270
    sun = ''
    body = []
    if kind == 'laneway':
        sun = _sun(300, 92, 34, rays=False)
        body = [f'<path d="M120 {g}V150L200 80L280 150V{g}Z" fill="{CREAM}"/>',
                _p(f'M108 158L200 72L292 158'), _p(f'M120 150V{g}M280 150V{g}'),
                _clad(130, 270, 154, g, 12, skip=((150, 250),)),
                _window(150, 170, 100, 100, cols=2, rows=2), _p('M182 128l18 -24 18 24Z'),
                _p(f'M40 {g}H360', 2.2)]
    elif kind == 'family':
        sun = _sun(118, 96, 30, rays=False)
        body = [f'<path d="M70 {g}V170H210V120H340V{g}Z" fill="{CREAM}"/>',
                _p(f'M60 164H220M200 114H350'), _p(f'M70 164V{g}M210 120V{g}M340 114V{g}'),
                _window(90, 196, 96, 44, cols=3), _window(230, 140, 92, 56, cols=2), _window(230, 214, 52, 56),
                _rect(296, 214, 30, 56), _clad(220, 334, 118, 136, 10),
                _p(f'M30 {g}H370', 2.2)]
    elif kind == 'duplex':
        sun = _sun(200, 70, 30, rays=False)
        body = [f'<path d="M60 {g}V160L130 100L200 160L270 100L340 160V{g}Z" fill="{CREAM}"/>',
                _p(f'M48 168L130 94L200 158L270 94L352 168'), _p(f'M60 160V{g}M200 158V{g}M340 160V{g}'),
                _window(88, 176, 84, 56, cols=2), _window(228, 176, 84, 56, cols=2),
                _rect(108, 236, 40, 34), _rect(252, 236, 40, 34),
                _p('M118 140l12 -16 12 16ZM258 140l12 -16 12 16Z'),
                _p(f'M24 {g}H376', 2.2)]
    else:  # townhomes
        sun = _sun(330, 64, 26, rays=False)
        xs = [40, 120, 200, 280]
        hs = [150, 130, 150, 130]
        body = [f'<path d="M40 {g}V{hs[0]}H120V{hs[1]}H200V{hs[2]}H280V{hs[3]}H360V{g}Z" fill="{CREAM}"/>']
        for x, h in zip(xs, hs):
            body += [_p(f'M{x - 4} {h - 6}H{x + 84}'), _p(f'M{x} {h}V{g}'), _window(x + 14, h + 18, 52, 40, cols=2), _rect(x + 14, 226, 24, 44), _window(x + 46, 226, 22, 30)]
        body += [_p(f'M360 130V{g}'), _p(f'M14 {g}H386', 2.2)]
    return (f'<svg viewBox="0 0 400 300" role="img" aria-label="Design study drawing" class="drawn"><g>{sun}</g><g class="draw">{"".join(body)}</g></svg>')


def icon(kind):
    s = lambda d, w=2: _p(d, w)
    if kind == 'acquire':
        inner = s('M20 40L60 22L100 40V96L60 110L20 96Z') + _p('M30 46l30 -13 30 13v44l-30 11 -30 -11Z', 1.2, True, ' stroke-dasharray=".04 .03"') + s('M60 52a10 10 0 1 1 0.1 0M60 62V74', 2)
    elif kind == 'design':
        inner = s('M18 22H102V98H18Z') + s('M18 62H58V98M58 22V48M74 62H102M74 62V80') + s('M30 34h16M30 40h10', 1.2)
    elif kind == 'develop':
        inner = s('M14 100H106') + s('M22 100V50L60 22L98 50V100') + s('M36 100V40M48 100V31M60 100V22M72 100V31M84 100V40M22 72H98', 1.4)
    else:
        inner = f'<circle cx="86" cy="30" r="12" fill="{SUN}"/>' + s('M14 100H106M24 100V56L56 30L88 56V100') + s('M46 100V72H66V100')
    return f'<svg viewBox="0 0 120 120" aria-hidden="true" class="drawn"><g class="draw">{inner}</g></svg>'


def board():
    """Empty developments state: a drafting table with a fresh sheet and the sun coming up."""
    return (f'<svg viewBox="0 0 420 300" role="img" aria-label="A drafting table with a blank sheet" class="drawn">'
            f'<g>{_sun(330, 78, 34, rays=True, n=10, width=4)}</g><g class="draw">'
            f'<path d="M70 70L350 110L330 220L50 180Z" fill="#fff"/>'
            + _p('M70 70L350 110L330 220L50 180Z') + _p('M90 96L320 129M86 118L210 136', 1.2, True)
            + _p('M120 196L100 290M290 220L310 290M80 250H330', 2)
            + _p('M248 160l60 -50 10 10 -60 50 -14 4Z', 1.6, True)
            + '</g></svg>')


# ---------------------------------------------------------------- 2026-12-07 second pass: more pictures, fewer words

WOOD = '#D9963A'


def _pc(d, color, w=2, late=False, extra=''):
    cls = ' class="ln late"' if late else ' class="ln"'
    return f'<path d="{d}" pathLength="1" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{cls}{extra}/>'


def clouds():
    c = lambda x, y, s: (f'<g class="cloud" style="--dx:{int(40 + s * 30)}px;--t:{int(16 + s * 10)}s"><path transform="translate({x} {y}) scale({s})" '
                         f'd="M0 30a18 18 0 0 1 22-24a26 26 0 0 1 48 4a16 16 0 0 1 12 20Z" fill="#fff" stroke="{NAVY}" stroke-width="{1.6 / s:.2f}" stroke-linejoin="round" opacity=".9"/></g>')
    return c(90, 70, 1.1) + c(330, 30, .8) + c(700, 90, .9)


def birds():
    b = lambda x, y, s, d: f'<g class="bird" style="--d:{d}s"><path transform="translate({x} {y}) scale({s})" d="M0 6q6 -8 12 0q6 -8 12 0" fill="none" stroke="{NAVY}" stroke-width="{1.8 / s:.2f}" stroke-linecap="round"/></g>'
    return f'<g class="flock">{b(260, 120, 1, 0)}{b(292, 104, .8, .4)}{b(318, 128, .7, .8)}</g>'


def hero2():
    """The opener: same West Coast home, now with sky, drifting clouds, birds and windows lighting up."""
    base = hero()
    sky = f'<g class="sky">{clouds()}{birds()}</g>'
    return base.replace('<g class="sunrise">', sky + '<g class="sunrise">', 1)


def _old_house():
    g = 360
    return ''.join([
        f'<path d="M430 {g}V250L540 170L650 250V{g}Z" fill="#EFE7D6"/>',
        _p(f'M418 258L540 164L662 258'), _p(f'M430 250V{g}M650 250V{g}'), _p('M610 214V176H632V232', 2),
        _rect(462, 278, 46, 44), _p('M485 278V322M462 300H508', 1.2, True), _rect(572, 278, 46, 44), _p('M595 278V322M572 300H618', 1.2, True),
        _rect(524, 300, 34, 60), _p(f'M440 300l20 6M630 330l-16 8M500 240l-14 10', 1.2, True, ' opacity=".5"'),
        _p(f'M402 {g}c4 -16 18 -16 22 0M658 {g}c6 -18 22 -18 28 0', 1.6, True),
    ])


def _plan():
    grid = ''.join(f'M{x} 190V360' for x in range(400, 700, 30)) + ''.join(f'M380 {y}H700' for y in range(200, 361, 30))
    return ''.join([
        _pc(grid, '#9DB3D9', 1, True, ' opacity=".7"'),
        _p('M420 220H660V360H420Z', 2.4), _p('M540 220V300M420 300H600M600 300V360M480 300V360', 1.6, True),
        _p('M420 220L540 150L660 220', 1.4, True, ' stroke-dasharray=".02 .02"'),
        _p('M690 196l-40 40M690 196l10 -10M650 236l-6 18 18 -6', 1.6, True),
    ])


def _frame():
    g = 360
    studs = ''.join(f'M{x} 250V{g}' for x in range(420, 671, 18))
    trusses = 'M410 254L540 160L670 254Z M450 254L540 190L630 254 M540 160V254 M480 254L540 205 M600 254L540 205'
    return ''.join([
        _pc(f'M410 250H670M410 {g}H670', WOOD, 3), _pc(studs, WOOD, 2, True), _pc(trusses, WOOD, 2.2, True),
        f'<g class="crane">' + _p('M760 360V90M740 360H780M760 100H600M760 100H820V114H760M760 90L700 100M760 90L800 100', 2.4)
        + _p('M640 100V150', 1.4, True) + _pc('M620 150H660', WOOD, 4, True) + '</g>',
    ])


def _new_house():
    g = 360
    return ''.join([
        f'<path d="M380 {g}V280H520V230L590 170L700 230V{g}Z" fill="{CREAM}"/>',
        _p(f'M370 274H530'), _p(f'M380 280V{g}M520 230V{g}'), _p('M506 236L590 162L714 236'), _p(f'M700 230V{g}'),
        _window(400, 296, 96, 44, cols=3), _window(546, 250, 120, 110, cols=2, rows=2), _p('M574 214l16 -24 16 24Z'),
        _clad(530, 692, 236, g, 12, skip=((540, 672),)),
        f'<g class="family"><circle cx="460" cy="342" r="6" fill="{NAVY}"/>' + _p('M460 348v12M452 360h16', 2) + f'<circle cx="478" cy="346" r="4.5" fill="{SUN}"/>' + _p('M478 351v9', 2) + '</g>',
    ])


def build_stages():
    """One lot from old house to new home. Script crossfades the stages as the section scrolls by (never pinned)."""
    g = 360
    ground = _p(f'M40 {g}H1160', 2.4) + _tree(150, g, 120, 40) + _tree(1040, g, 140, 46)
    stages = [_old_house(), _plan(), _frame(), _new_house()]
    st = ''.join(f'<g class="stage" data-stage="{i}">{s}</g>' for i, s in enumerate(stages))
    return (f'<svg viewBox="40 70 1120 310" role="img" aria-label="One property shown in four stages: an old house, a design plan, framing with a crane, and a finished new home" class="drawn">'
            f'<g class="stage-sun">{_sun(900, 120, 46, n=12, width=4)}</g><g class="draw">{ground}{st}</g></svg>')


def street():
    """A brighter street. Windows light up one after another when it comes into view."""
    g = 250
    houses = []
    specs = [(40, 150, 'gable'), (180, 120, 'flat'), (330, 160, 'gable'), (480, 130, 'flat'), (620, 150, 'gable')]
    k = 0
    for x, h, kind in specs:
        w = 120
        top = g - h
        if kind == 'gable':
            houses.append(f'<path d="M{x} {g}V{top + 30}L{x + w / 2} {top - 10}L{x + w} {top + 30}V{g}Z" fill="{CREAM}"/>')
            houses.append(_p(f'M{x - 8} {top + 36}L{x + w / 2} {top - 16}L{x + w + 8} {top + 36}M{x} {top + 30}V{g}M{x + w} {top + 30}V{g}'))
        else:
            houses.append(f'<path d="M{x} {g}V{top}H{x + w}V{g}Z" fill="{CREAM}"/>')
            houses.append(_p(f'M{x - 8} {top - 6}H{x + w + 8}M{x} {top}V{g}M{x + w} {top}V{g}'))
        up = top + (44 if kind == 'gable' else 22)
        for wx, wy in [(x + 18, up), (x + 70, up), (x + 18, g - 54)]:
            houses.append(f'<rect class="lit" style="--i:{k}" x="{wx}" y="{wy}" width="32" height="30" fill="{SUN}"/>' + _rect(wx, wy, 32, 30, 1.6))
            k += 1
        houses.append(_rect(x + 72, g - 50, 28, 50, 1.6))
    return (f'<svg viewBox="0 0 780 270" role="img" aria-label="A street of homes with windows lighting up" class="drawn">'
            f'<g>{_sun(720, 50, 26, n=10, width=3)}</g><g class="draw">{"".join(houses)}{_p(f"M10 {g}H770", 2.2)}</g></svg>')


def land_art():
    g = 250
    return (f'<svg viewBox="0 0 520 280" role="img" aria-label="A lot with an older home, a sign and a key" class="drawn">'
            f'<g>{_sun(420, 70, 34, n=12, width=4)}</g><g class="draw">'
            + f'<path d="M150 {g}V160L230 100L310 160V{g}Z" fill="#203566"/>' + _pc(f'M140 166L230 94L320 166M150 160V{g}M310 160V{g}', CREAM)
            + _pc('M180 180h36v32h-36ZM246 180h36v32h-36ZM216 214h28v36h-28Z', CREAM, 1.6, True)
            + _pc(f'M410 {g}V196M360 150H460V196H360Z', SUN, 2.4) + f'<text x="410" y="178" text-anchor="middle" font-family="Archivo,Arial,sans-serif" font-weight="800" font-size="15" fill="{SUN}">YOUR LOT</text>'
            + f'<g class="key"><circle cx="90" cy="120" r="16" fill="none" stroke="{SUN}" stroke-width="4"/>' + _pc('M106 120H150M138 120v12M128 120v8', SUN, 4) + '</g>'
            + _pc(f'M20 {g}H500', CREAM, 2.2) + '</g></svg>')


ROLE_ICONS = {
    'Landowners': 'M14 46V26L32 12L50 26V46ZM26 46V34H38V46',
    'Experienced developers': 'M10 50H54M16 50V20H30V50M34 50V10H48V50M20 26h6M20 34h6M38 16h6M38 24h6M38 32h6',
    'Licensed general contractors': 'M12 40a20 20 0 0 1 40 0ZM8 40H56M28 20V14H36V20',
    'Architects and designers': 'M32 8L14 54M32 8L50 54M20 40H44M32 8v-2',
    'Engineers': 'M10 14H54M10 50H54M32 14V50M24 14V20M40 14V20M24 50V44M40 50V44',
    'Financing professionals': 'M8 24L32 10L56 24ZM12 50H52M16 28V46M28 28V46M36 28V46M48 28V46',
    'Potential capital partners': 'M12 52H52M18 44V36M30 44V26M42 44V16M14 30L28 20L38 26L52 12M44 12H52V20',
}


def role_icon(name):
    return f'<svg viewBox="0 0 64 64" aria-hidden="true" class="drawn"><circle cx="46" cy="16" r="9" fill="{SUN}" opacity=".9"/><g class="draw">{_p(ROLE_ICONS[name], 2.2)}</g></svg>'


# ---------------------------------------------------------------- 2026-12-07 third pass: one drawing per idea, made for this business

MTN = '#D7DEEC'
RAIN = '#7F8FB0'


def _t(x, y, txt, size=13, anchor='start', weight=600, color=NAVY, cls='lbl'):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{txt}</text>'


def hero3():
    """Rain over the North Shore clears and the sun comes up behind a new home. Building better days, literally."""
    g = 540
    mountains = (f'<path d="M0 360L90 300L150 330L250 230L300 262L340 214L372 250L404 206L452 268L560 220L660 290L760 240L900 320V420H0Z" fill="{MTN}"/>'
                 + _p('M0 360L90 300L150 330L250 230L300 262L340 214L372 250L404 206L452 268L560 220L660 290L760 240L900 320', 1.6))
    snow = f'<path d="M326 228L340 214L356 232L348 230L340 238ZM390 222L404 206L420 228L410 226L404 234Z" fill="#fff"/>'
    drops = ''.join(f'<line x1="{x}" y1="{y}" x2="{x - 10}" y2="{y + 26}" />' for x, y in
                    [((i * 53) % 900 + 10, (i * 97) % 420 - 40) for i in range(70)])
    rain = f'<g class="rain" stroke="{RAIN}" stroke-width="2" stroke-linecap="round" opacity=".55"><g class="fall">{drops}</g><g class="fall b">{drops}</g></g>'
    cloud = lambda x, y, s, side: (f'<g class="raincloud {side}"><path transform="translate({x} {y}) scale({s})" d="M0 40a24 24 0 0 1 28-32a34 34 0 0 1 64 4a22 22 0 0 1 18 28Z" '
                                   f'fill="#E4E8F1" stroke="{NAVY}" stroke-width="{1.6 / s:.2f}" stroke-linejoin="round"/></g>')
    clouds = cloud(80, 40, 2.2, 'l') + cloud(380, 10, 2.6, 'r') + cloud(640, 60, 2.0, 'r')
    house = hero().split('<g class="draw">', 1)[1].rsplit('</g></svg>', 1)[0]
    return (f'<svg viewBox="0 0 900 560" role="img" aria-label="Rain over the North Shore mountains clears and the sun rises behind a new home" preserveAspectRatio="xMidYMax meet">'
            f'<g data-par=".16"><g class="mtns">{mountains}{snow}</g></g><g data-par=".34"><g class="sunrise">{_sun(560, 236, 118, ray_in=1.2, ray_out=1.5, width=6)}</g></g>'
            f'{rain}<g data-par=".5">{clouds}</g><g data-par="-.05"><g class="draw">{house}</g></g></svg>')


def _vancouver_special():
    """The 1970s Vancouver Special: low roof, upper living floor, balcony across the front, brick below."""
    g = 360
    brick = ''.join(f'M434 {y}H646' for y in range(300, 360, 10))
    return ''.join([
        f'<path d="M434 {g}V230H646V{g}Z" fill="#EFE7D6"/>',
        _p('M420 232L540 206L660 232Z'), _p(f'M434 232V{g}M646 232V{g}'),
        _p('M434 290H646', 2.2), _pc(brick, '#B07A55', 1, True, ' opacity=".6"'),
        _p('M424 286H656M424 268H656' + ''.join(f'M{x} 268V286' for x in range(430, 656, 14)), 1.4, True),
        _rect(452, 238, 70, 26), _p('M487 238V264', 1, True), _rect(560, 238, 70, 26), _p('M595 238V264', 1, True),
        _rect(462, 306, 40, 30), _rect(520, 300, 44, 60), _rect(580, 306, 46, 30),
        _p(f'M520 {g}l-10 14H574l-10 -14', 1.4, True),
    ])


def _plan_dims():
    return ''.join([
        _pc(''.join(f'M{x} 200V360' for x in range(400, 700, 30)) + ''.join(f'M380 {y}H700' for y in range(200, 361, 30)), '#9DB3D9', 1, True, ' opacity=".7"'),
        _p('M420 220H660V360H420Z', 2.4), _p('M540 220V300M420 300H600M600 300V360M480 300V360', 1.6, True),
        _p('M420 196V184M660 196V184M420 190H660', 1.4, True), _t(540, 180, '33 ft', 14, 'middle', 700),
        _p('M690 196l-40 40M690 196l10 -10M650 236l-6 18 18 -6', 1.6, True),
    ])


def build_stages2():
    g = 360
    ground = _p(f'M40 {g}H1160', 2.4) + _tree(150, g, 120, 40) + _tree(1040, g, 140, 46)
    stages = [_vancouver_special(), _plan_dims(), _frame(), _new_house()]
    st = ''.join(f'<g class="stage" data-stage="{i}">{s}</g>' for i, s in enumerate(stages))
    return (f'<svg viewBox="40 70 1120 310" role="img" aria-label="An old Vancouver Special, a plan for a 33 foot lot, framing with a crane, and a finished new home" class="drawn">'
            f'<g class="stage-sun">{_sun(900, 120, 46, n=12, width=4)}</g><g class="draw">{ground}{st}</g></svg>')


def concept_elevation():
    """A side by side home drawn the way an architect presents it, with notes on what we care about."""
    g = 420
    body = [
        f'<path d="M150 {g}V230L300 120L450 230L600 120L750 230V{g}Z" fill="{CREAM}"/>',
        _p(f'M130 244L300 108L450 228L600 108L770 244'), _p(f'M150 230V{g}M450 228V{g}M750 230V{g}'),
        _window(190, 260, 110, 150, cols=2, rows=3), _window(600, 260, 110, 150, cols=2, rows=3),
        _rect(330, 300, 60, 120), _rect(510, 300, 60, 120),
        _p('M320 296h80M500 296h80', 3), _p('M276 196l24 -34 24 34ZM576 196l24 -34 24 34Z'),
        _clad(160, 440, 236, g, 14, skip=((186, 304), (326, 394))), _clad(460, 740, 236, g, 14, skip=((506, 574), (596, 714))),
        _p(f'M60 {g}H840', 2.4),
    ]
    notes = [((600, 116), (600, 62), 'middle', 'Roofs that shed West Coast rain'),
             ((245, 330), (245, 476), 'middle', 'Big windows for grey winter days'),
             ((540, 340), (510, 476), 'middle', 'A covered entry to come home to'),
             ((736, 380), (880, 476), 'end', 'Warm wood, honest materials')]
    lines, labels = [], []
    for (ax, ay), (lx, ly), anchor, txt in notes:
        tx = lx - 110 if anchor == 'end' else lx
        lines.append(_p(f'M{ax} {ay}L{tx} {ly + (8 if ly > ay else -2)}', 1.2, True))
        lines.append(_pc(f'M{ax - 7} {ay}H{ax + 7}', SUN, 4))
        labels.append(_t(lx, ly + (26 if ly > ay else -10), txt, 16, anchor, 600))
    return (f'<svg viewBox="0 20 900 500" role="img" aria-label="Concept elevation of a side by side home with design notes" class="drawn">'
            f'<g class="draw">{"".join(body)}{"".join(lines)}</g><g class="notes">{"".join(labels)}</g></svg>')


def block_map():
    """A Vancouver block from above: houses on lots between the street and the lane. One lot is waiting."""
    out, lot_w, x0 = [], 82, 40
    out.append(_pc('M20 40H780M20 260H780', CREAM, 1, True, ' opacity=".45"'))
    for i in range(9):
        x = x0 + i * lot_w
        out.append(f'<rect class="lotglow" data-i="{i}" x="{x + 2}" y="62" width="{lot_w - 4}" height="176" fill="#22386d"/>')
        out.append(_pc(f'M{x} 60h{lot_w}v180h{-lot_w}Z', CREAM, 1.4))
        if i == 5:
            out.append(f'<rect class="pick" x="{x + 4}" y="64" width="{lot_w - 8}" height="172" fill="{SUN}"/>')
            out.append(_t(x + lot_w / 2, 160, 'Yours?', 14, 'middle', 800, NAVY))
        else:
            hw = 50 + (i * 7) % 14
            out.append(_pc(f'M{x + (lot_w - hw) / 2} 90h{hw}v70h{-hw}Z', CREAM, 1.2, True))
            if i % 3 != 1:
                out.append(_pc(f'M{x + 22} 200h38v26h-38Z', CREAM, 1, True, ' opacity=".7"'))
    return (f'<svg viewBox="0 20 800 270" role="img" aria-label="A block of houses seen from above with one lot highlighted" class="drawn"><g class="draw">{"".join(out)}</g>'
            + _t(28, 32, 'Lane', 13, 'start', 600, CREAM) + _t(28, 282, 'Street', 13, 'start', 600, CREAM) + '</svg>')


def site_plan():
    """A Vancouver lot seen from above, the way a developer first meets it."""
    W, H = 122 * 5, 33 * 5   # feet scaled
    x0, y0 = 70, 70
    return (f'<svg viewBox="0 0 760 330" role="img" aria-label="Site plan of a 33 by 122 foot lot between the street and the lane" class="drawn"><g class="draw">'
            + _pc(f'M{x0} {y0}h{W}v{H}h{-W}Z', CREAM, 2.4)
            + _pc(f'M{x0 + 110} {y0 + 24}h200v{H - 48}h-200Z', CREAM, 1.4, True, ' stroke-dasharray=".02 .015"')
            + f'<rect class="newfoot" x="{x0 + 90}" y="{y0 + 18}" width="270" height="{H - 36}" fill="{SUN}" opacity=".9"/>'
            + _pc(f'M{x0 + W - 150} {y0 + 30}h90v{H - 60}h-90Z', SUN, 2, True)
            + _pc(f'M{x0} {y0 - 26}h{W}M{x0} {y0 - 32}v12M{x0 + W} {y0 - 32}v12', CREAM, 1.2, True)
            + _pc(f'M{x0 - 26} {y0}v{H}M{x0 - 32} {y0}h12M{x0 - 32} {y0 + H}h12', CREAM, 1.2, True)
            + _pc(f'M{x0 - 50} {y0 - 10}V{y0 + H + 10}M{x0 + W + 34} {y0 - 10}V{y0 + H + 10}', CREAM, 1, True, ' opacity=".5"')
            + _pc('M700 40v34M700 40l-8 14M700 40l8 14', CREAM, 1.6, True)
            + '</g>'
            + _t(x0 + W / 2, y0 - 34, '122 ft', 13, 'middle', 700, CREAM) + _t(x0 - 36, y0 + H / 2 + 4, '33 ft', 13, 'end', 700, CREAM)
            + _t(x0 - 56, y0 + H + 40, 'Street', 13, 'start', 600, CREAM) + _t(x0 + W + 40, y0 + H + 40, 'Lane', 13, 'end', 600, CREAM)
            + _t(x0 + 225, y0 + H / 2 + 5, 'New home', 14, 'middle', 800, NAVY) + _t(x0 + W - 105, y0 + H / 2 + 5, 'Laneway', 13, 'middle', 700, SUN)
            + _t(700, 90, 'N', 13, 'middle', 800, CREAM) + '</svg>')


def project_sign():
    """The sign that stands on every Vancouver development site. Most of ours is still blank."""
    rows = [('Developer', 'Great Day Developments', True), ('Architect', '', False), ('General contractor', '', False),
            ('Structural engineer', '', False), ('Financing', '', False)]
    out = [f'<rect x="60" y="20" width="480" height="330" fill="#fff"/>', _p('M60 20H540V350H60Z', 2.4), _p('M150 350V430M450 350V430M100 430H500', 2.4)]
    out.append(f'<rect x="60" y="20" width="480" height="70" fill="{NAVY}"/>')
    out.append(_t(84, 52, 'COMING SOON', 13, 'start', 800, SUN) + _t(84, 74, 'A new Great Day home', 19, 'start', 800, CREAM))
    out.append(f'<circle cx="500" cy="55" r="18" fill="{SUN}"/>')
    for i, (role, name, filled) in enumerate(rows):
        y = 124 + i * 46
        out.append(_t(84, y, role.upper(), 11, 'start', 700, '#58627A'))
        if filled:
            out.append(_t(84, y + 22, name, 17, 'start', 800))
        else:
            out.append(f'<g class="blank" style="--i:{i}">' + _p(f'M84 {y + 18}H380', 1.6, True, ' stroke-dasharray=".015 .015"') + _t(390, y + 22, 'Your name here?', 14, 'start', 600, '#B07A2A', 'lbl hint') + '</g>')
    return f'<svg viewBox="40 0 520 440" role="img" aria-label="A development site sign with the developer filled in and the partner lines still blank" class="drawn"><g class="draw">{"".join(out)}</g></svg>'


def cutaway():
    """A home cut open: light coming in, people living in it."""
    g = 400
    beams = f'<g class="beams"><path d="M560 150L470 300H560L640 150Z" fill="{SUN}" opacity=".25"/><path d="M560 270L470 400H560L640 270Z" fill="{SUN}" opacity=".22"/></g>'
    body = [
        f'<path d="M120 {g}V150L330 40L560 150V{g}Z" fill="#fff"/>', beams,
        _p(f'M100 162L330 30L580 162'), _p(f'M120 150V{g}M560 150V{g}M120 270H560', 2.2),
        _p('M300 270L380 {0}M300 270h20M318 300h20M336 330h20M354 360h20'.format(g), 1.6, True),
        _rect(560, 170, 14, 90), _rect(560, 290, 14, 90),
        _p('M150 400V350H250V400M150 350V330H250V350', 1.6, True),
        _p('M410 400V360H520V400M410 360H520', 1.6, True), _p('M440 360V340H490V360', 1.2, True),
        _p('M160 270V230H280V270M160 230c0 -14 10 -22 24 -22', 1.6, True),
        _p('M420 270V220M440 270V236M470 270V214', 1.2, True),
        f'<circle cx="200" cy="318" r="9" fill="{NAVY}"/>', _p('M200 327V350M188 338H212', 2.2),
        f'<circle cx="470" cy="324" r="8" fill="{SUN}"/>', _p('M470 332V360', 2.2),
        _p(f'M60 {g}H660', 2.4),
    ]
    return f'<svg viewBox="40 20 640 400" role="img" aria-label="A cutaway of a two storey home with sunlight coming through the windows" class="drawn"><g class="draw">{"".join(body)}</g></svg>'


# ---------------------------------------------------------------- 2026-12-07 fourth pass: the home builds itself

def hero4():
    """Opener: mountains slide up, the ground line runs out, walls rise, the roof drops in, windows glow, the sun comes up."""
    g = 540
    mountains = (f'<path d="M0 360L90 300L150 330L250 230L300 262L340 214L372 250L404 206L452 268L560 220L660 290L760 240L900 320V{g}H0Z" fill="{MTN}"/>'
                 + f'<path d="M0 360L90 300L150 330L250 230L300 262L340 214L372 250L404 206L452 268L560 220L660 290L760 240L900 320" fill="none" stroke="{NAVY}" stroke-width="1.6" stroke-linejoin="round"/>'
                 + f'<path d="M326 228L340 214L356 232L348 230L340 238ZM390 222L404 206L420 228L410 226L404 234Z" fill="#fff"/>')
    s = lambda d, w=2: f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    rect = lambda x, y, w, h, sw=2: s(f'M{x} {y}h{w}v{h}h{-w}Z', sw)
    clad = lambda x0, x1, y0, y1, step, skip=(): s(''.join(f'M{x} {y0}V{y1}' for x in range(x0, x1 + 1, step) if not any(a <= x <= b for a, b in skip)), 1)

    def win(x, y, w, h, cols=1, rows=1, i=0):
        d = ''.join(f'M{x + w * c / cols:.1f} {y}V{y + h}' for c in range(1, cols)) + ''.join(f'M{x} {y + h * r / rows:.1f}H{x + w}' for r in range(1, rows))
        return (f'<rect class="glow" style="--i:{i}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{SUN}"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GLOW}" class="pane"/>' + rect(x, y, w, h) + (s(d, 1.2) if d else ''))

    left = (f'<g class="part p-left"><rect x="120" y="380" width="260" height="160" fill="{CREAM}"/>'
            + s(f'M120 380V{g}') + f'<g opacity=".55">{clad(134, 368, 384, g, 16, ((142, 308), (314, 366)))}</g>'
            + win(150, 412, 150, 64, 3, 1, 0) + rect(322, 440, 42, 100) + s('M354 492v6') + '</g>')
    slab = f'<g class="part p-slab">{s("M104 372H396M104 380H396")}</g>'
    main = (f'<g class="part p-main"><rect x="380" y="312" width="340" height="228" fill="{CREAM}"/>'
            + s(f'M380 312V{g}M720 312V{g}') + f'<g opacity=".55">{clad(394, 712, 316, g, 14, ((462, 638),))}</g>'
            + win(470, 332, 160, 208, 3, 2, 1) + win(660, 360, 40, 92, 1, 2, 2) + '</g>')
    roof = (f'<g class="part p-roof"><path d="M370 312L550 160L730 312Z" fill="{CREAM}"/>' + s('M358 318L550 148L742 318') + s('M370 312H730')
            + f'<path class="glow" style="--i:3" d="M505 296L550 222L595 296Z" fill="{SUN}"/><path class="pane" d="M505 296L550 222L595 296Z" fill="{GLOW}"/>' + s('M505 296L550 222L595 296Z') + '</g>')
    tree = (f'<g class="part p-tree">' + s(f'M806 {g}V440') + s('M760 440a46 46 0 1 1 92 0a46 46 0 1 1 -92 0') + s('M806 460l-16 -16M806 446l14 -14', 1.2) + '</g>')
    ground = f'<g class="part p-ground">{s(f"M60 {g}H860", 2.4)}</g>'
    sun = f'<g class="h-sun">{_sun(560, 236, 118, ray_in=1.2, ray_out=1.5, width=6)}</g>'
    return (f'<svg viewBox="0 0 900 560" role="img" aria-label="A new home builds itself in front of the North Shore mountains as the sun comes up" preserveAspectRatio="xMidYMax meet">'
            f'<g class="h-mtn" data-par=".12">{mountains}</g><g data-par="-.18">{sun}</g><g class="sky" data-par=".05">{clouds()}{birds()}</g>'
            f'<g class="h-home" data-par="0">{ground}{left}{main}{slab}{roof}{tree}</g></svg>')


def intro_sun():
    """The logo's sun for the opening: a half disc on a horizon with tapered rays, like the Great Day mark."""
    rays = []
    for i, a in enumerate([-80, -55, -30, 0, 30, 55, 80]):
        rad = math.radians(a - 90)
        cx, cy = 200, 200
        ux, uy = math.cos(rad), math.sin(rad)
        px, py = -uy, ux
        r0, r1, w = 92, 176 if a == 0 else 150, 13
        p1 = (cx + ux * r0 + px * w, cy + uy * r0 + py * w)
        p2 = (cx + ux * r0 - px * w, cy + uy * r0 - py * w)
        p3 = (cx + ux * r1, cy + uy * r1)
        rays.append(f'<path class="ray" style="--i:{i}" d="M{p1[0]:.1f} {p1[1]:.1f}L{p3[0]:.1f} {p3[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}Z" fill="{SUN}"/>')
    return (f'<svg viewBox="0 0 400 230" aria-hidden="true"><defs><clipPath id="hz"><rect x="0" y="0" width="400" height="200"/></clipPath></defs>'
            f'<g clip-path="url(#hz)"><circle class="disc" cx="200" cy="200" r="78" fill="{SUN}"/></g>{"".join(rays)}'
            f'<path class="hzline" d="M40 204H360" stroke="{CREAM}" stroke-width="3" stroke-linecap="round"/></svg>')


def intro_mark():
    """The opening: the half sun from the Great Day logo rises over the horizon and its rays burst out."""
    import math as _m
    rays = []
    for i in range(7):
        a = _m.radians(-160 + i * 140 / 6)
        cx, cy = 200, 196
        r1, r2, half = 92, 168 if i % 2 == 0 else 140, 0.07
        p1 = (cx + r1 * _m.cos(a - half), cy + r1 * _m.sin(a - half))
        p2 = (cx + r2 * _m.cos(a), cy + r2 * _m.sin(a))
        p3 = (cx + r1 * _m.cos(a + half), cy + r1 * _m.sin(a + half))
        rays.append(f'<path class="ray" style="--i:{i}" d="M{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}L{p3[0]:.1f} {p3[1]:.1f}Z" fill="{SUN}"/>')
    return (f'<svg viewBox="0 0 400 230" aria-hidden="true"><defs><clipPath id="hz"><rect x="0" y="0" width="400" height="196"/></clipPath></defs>'
            f'<g clip-path="url(#hz)"><g class="rays">{"".join(rays)}</g><circle class="isun" cx="200" cy="196" r="78" fill="{SUN}"/></g>'
            f'<path class="horizon" d="M20 196H380" stroke="{CREAM}" stroke-width="3" stroke-linecap="round" pathLength="1"/></svg>')


def intro_scene():
    """The opening, made for Great Day: night over the harbour, the North Shore mountains in silhouette,
    the half sun from the logo rising between them, the sky warming to dawn and the water catching the light."""
    import math as _m
    rays = []
    for i in range(9):
        a = _m.radians(-168 + i * 156 / 8)
        cx, cy, r1, r2, half = 500, 640, 120, (300 if i % 2 == 0 else 230), 0.06
        p1 = (cx + r1 * _m.cos(a - half), cy + r1 * _m.sin(a - half))
        p2 = (cx + r2 * _m.cos(a), cy + r2 * _m.sin(a))
        p3 = (cx + r1 * _m.cos(a + half), cy + r1 * _m.sin(a + half))
        rays.append(f'<path class="iray" style="--i:{i}" d="M{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}L{p3[0]:.1f} {p3[1]:.1f}Z" fill="{SUN}"/>')
    far = 'M0 650L80 600L150 625L230 560L290 590L360 540L420 585L470 520L500 548L530 515L585 580L650 545L720 590L790 550L870 600L940 575L1000 610V700H0Z'
    near = 'M0 700L60 670L140 690L210 655L300 690L380 665L440 690L560 690L620 662L700 688L780 660L860 690L930 668L1000 685V700H0Z'
    shimmer = ''.join(f'<path class="glint" style="--i:{i}" d="M{500 - w} {y}H{500 + w}" stroke="{SUN}" stroke-width="{2.5 if i < 4 else 1.6}" stroke-linecap="round"/>'
                      for i, (y, w) in enumerate([(718, 150), (738, 120), (760, 170), (784, 90), (810, 130), (840, 70), (872, 110), (906, 60)]))
    return f'''<svg class="iscene" viewBox="0 0 1000 1000" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs>
<linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#081227"/><stop offset=".7" stop-color="#14254A"/><stop offset="1" stop-color="#1B3264"/></linearGradient>
<linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D3C7C"/><stop offset=".45" stop-color="#6E7FB8"/><stop offset=".68" stop-color="#F6B867"/><stop offset=".72" stop-color="#FFD89A"/></linearGradient>
<radialGradient id="glow" cx="500" cy="640" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFE3A3" stop-opacity=".95"/><stop offset=".35" stop-color="#F5B82E" stop-opacity=".45"/><stop offset="1" stop-color="#F5B82E" stop-opacity="0"/></radialGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#21396E"/><stop offset="1" stop-color="#0B1630"/></linearGradient>
<clipPath id="sky"><rect width="1000" height="700"/></clipPath>
</defs>
<rect width="1000" height="1000" fill="url(#night)"/>
<rect class="idawn" width="1000" height="700" fill="url(#dawn)"/>
<circle class="iglow" cx="500" cy="640" r="420" fill="url(#glow)"/>
<g clip-path="url(#sky)"><g class="isunwrap"><g class="irays">{"".join(rays)}</g><circle cx="500" cy="640" r="104" fill="{SUN}"/></g></g>
<path d="{far}" fill="#2A3F73"/><path class="ifar" d="{far}" fill="#22356A"/>
<path d="{near}" fill="#14254A"/>
<rect y="700" width="1000" height="300" fill="url(#sea)"/>
<g class="ishimmer">{shimmer}</g>
</svg>'''


# ---------------------------------------------------------------- 2026-12-09: Great Day Developments, clear and simple
SKY1, SKY2, MTN, MTN2, LAWN, WOODC = '#DCE9F7', '#FFF4DC', '#B8C9E4', '#A3B7D9', '#CFDDBF', '#C98A4B'


def _ground_scene(w=900, g=520):
    return (f'<rect width="{w}" height="{g}" fill="url(#gdsky)"/>'
            f'<path d="M0 {g - 150}L90 {g - 230}L160 {g - 190}L250 {g - 290}L330 {g - 220}L400 {g - 260}L470 {g - 200}L560 {g - 300}L640 {g - 230}L720 {g - 270}L800 {g - 210}L{w} {g - 250}V{g}H0Z" fill="{MTN}"/>'
            f'<path d="M250 {g - 290}L280 {g - 262}L262 {g - 258}L250 {g - 270}L238 {g - 258}L222 {g - 262}ZM560 {g - 300}L590 {g - 272}L572 {g - 268}L560 {g - 280}L548 {g - 268}L532 {g - 272}Z" fill="#fff" opacity=".85"/>'
            f'<path d="M0 {g - 90}L120 {g - 140}L260 {g - 110}L420 {g - 150}L580 {g - 112}L760 {g - 148}L{w} {g - 105}V{g}H0Z" fill="{MTN2}"/>'
            f'<rect y="{g}" width="{w}" height="80" fill="{LAWN}"/><rect y="{g}" width="{w}" height="6" fill="#B7C9A4"/>')


def _flat_tree(x, g, h=120, r=46, col='#7FA77A'):
    return (f'<rect x="{x - 5}" y="{g - h + r}" width="10" height="{h - r}" fill="#7A5A3C"/>'
            f'<ellipse cx="{x}" cy="{g - h + r}" rx="{r * .8:.0f}" ry="{r}" fill="{col}"/><ellipse cx="{x - r * .3:.0f}" cy="{g - h + r * 1.2:.0f}" rx="{r * .45:.0f}" ry="{r * .55:.0f}" fill="#6E9869"/>')


def _old_flat(g=520):
    brick = ''.join(f'<rect x="300" y="{y}" width="400" height="2" fill="#9C6E52" opacity=".5"/>' for y in range(445, g, 14))
    return ''.join([
        f'<rect x="300" y="330" width="400" height="{g - 330}" fill="#D8CAAE"/>',
        f'<rect x="300" y="430" width="400" height="{g - 430}" fill="#B98563"/>', brick,
        f'<path d="M282 334L500 292L718 334Z" fill="#7E6249"/><rect x="282" y="330" width="436" height="8" fill="#6B523C"/>',
        f'<path d="M708 338Q716 352 702 360" stroke="#6B523C" stroke-width="5" fill="none"/>',
        f'<rect x="290" y="408" width="420" height="10" fill="#8F8577"/>' + ''.join(f'<rect x="{x}" y="388" width="4" height="22" fill="#8F8577"/>' for x in range(296, 710, 18)),
        f'<rect x="322" y="350" width="110" height="34" fill="#9FB1BF"/><rect x="568" y="350" width="110" height="34" fill="#9FB1BF"/>',
        f'<rect x="376" y="350" width="3" height="34" fill="#E9E1CF"/><rect x="622" y="350" width="3" height="34" fill="#E9E1CF"/>',
        f'<rect x="336" y="452" width="66" height="44" fill="#9FB1BF"/><rect x="600" y="452" width="66" height="44" fill="#9FB1BF"/>',
        f'<rect x="470" y="442" width="60" height="{g - 442}" fill="#6B523C"/>',
        f'<rect x="300" y="330" width="400" height="{g - 330}" fill="#000" opacity=".06"/>',
        f'<path d="M318 {g}l6 -14 4 14M680 {g}l5 -12 5 12M560 {g}l4 -10 4 10" stroke="#8BA071" stroke-width="3" fill="none"/>',
    ])


def _new_flat(g=520):
    clad = ''.join(f'<rect x="{x}" y="320" width="2" height="{g - 320}" fill="#A86E37" opacity=".55"/>' for x in range(532, 640, 12))
    return ''.join([
        f'<rect x="640" y="400" width="130" height="{g - 400}" fill="#F3EDE1"/><rect x="632" y="392" width="146" height="10" fill="#14254A"/>',
        f'<rect x="300" y="300" width="340" height="{g - 300}" fill="#1E3366"/>',
        f'<rect x="520" y="300" width="120" height="{g - 300}" fill="{WOODC}"/>', clad,
        f'<path d="M278 312L470 164L662 312Z" fill="#14254A"/><path d="M300 300L470 178L640 300Z" fill="#1E3366"/>',
        f'<path d="M430 266L470 226L510 266Z" fill="#FFE6A6"/>',
        f'<rect x="326" y="330" width="170" height="120" fill="#FFE6A6"/><rect x="326" y="330" width="170" height="120" fill="none" stroke="#14254A" stroke-width="6"/>',
        f'<rect x="408" y="330" width="6" height="120" fill="#14254A"/><rect x="326" y="388" width="170" height="5" fill="#14254A"/>',
        f'<rect x="540" y="420" width="62" height="{g - 420}" fill="#14254A"/><rect x="590" y="466" width="5" height="12" fill="#F5B82E"/>',
        f'<rect x="530" y="408" width="84" height="10" fill="#14254A"/>',
        f'<rect x="660" y="430" width="90" height="56" fill="#FFE6A6"/><rect x="660" y="430" width="90" height="56" fill="none" stroke="#14254A" stroke-width="5"/>',
        f'<rect x="326" y="470" width="170" height="40" fill="#FFE6A6"/><rect x="326" y="470" width="170" height="40" fill="none" stroke="#14254A" stroke-width="5"/>',
        f'<rect x="290" y="{g - 8}" width="490" height="8" fill="#9AA6B8"/>',
        f'<rect x="250" y="{g - 26}" width="40" height="26" rx="6" fill="#6E9869"/><rect x="784" y="{g - 30}" width="46" height="30" rx="8" fill="#6E9869"/>',
    ])


def hero_morph():
    """What Great Day does, in one picture: a tired old house is swept away and a new home takes its place. Loops on its own."""
    g = 520
    sweep = '<animate attributeName="width" values="0;0;900;900;0;0" keyTimes="0;.28;.46;.9;.94;1" dur="9s" begin="indefinite" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .2 1;.6 0 .2 1;.4 0 .2 1;.4 0 .2 1;.4 0 .2 1"/>'
    linex = '<animate attributeName="x" values="-8;-8;902;902;-8;-8" keyTimes="0;.28;.46;.9;.94;1" dur="9s" begin="indefinite" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .2 1;.6 0 .2 1;.4 0 .2 1;.4 0 .2 1;.4 0 .2 1"/>'
    tag = lambda txt, x, vals, fill, ink: (f'<g opacity="{vals[0]}"><animate attributeName="opacity" values="{vals}" keyTimes="0;.26;.3;.44;.48;.9;.94;1" dur="9s" begin="indefinite" repeatCount="indefinite"/>'
                                           f'<rect x="{x}" y="40" width="150" height="54" rx="27" fill="{fill}"/><text x="{x + 75}" y="76" text-anchor="middle" font-family="Archivo,Inter,Arial,sans-serif" font-weight="800" font-size="24" fill="{ink}">{txt}</text></g>')
    return (f'<svg viewBox="0 0 900 600" role="img" aria-label="An old house is replaced by a beautiful new home" class="morph">'
            f'<defs><linearGradient id="gdsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY1}"/><stop offset="1" stop-color="{SKY2}"/></linearGradient>'
            f'<clipPath id="gdreveal"><rect x="0" y="0" width="0" height="600">{sweep}</rect></clipPath></defs>'
            + _ground_scene() + f'<circle cx="720" cy="150" r="58" fill="{SUN}"/>'
            + _flat_tree(150, g, 150, 52) + _old_flat(g)
            + f'<g clip-path="url(#gdreveal)">' + _ground_scene() + f'<circle cx="720" cy="150" r="58" fill="{SUN}"/>' + _flat_tree(150, g, 150, 52) + _flat_tree(830, g, 120, 40) + _new_flat(g) + '</g>'
            + f'<rect x="-6" y="0" width="6" height="600" fill="{SUN}">{linex}</rect>'
            + tag('Before', 40, '1;1;0;0;0;0;1;1', '#14254A', '#FBF8F2') + tag('After', 40, '0;0;0;0;1;1;0;0', SUN, '#14254A')
            + '</svg>')


def community():
    """From one home to whole communities. Four stages the page fades through as it scrolls."""
    g = 330
    def home(x, s=1.0, body='#1E3366', wood=True):
        w, h = 90 * s, 70 * s
        out = f'<rect x="{x}" y="{g - h}" width="{w}" height="{h}" fill="{body}"/><path d="M{x - 6 * s} {g - h + 2}L{x + w / 2} {g - h - 46 * s}L{x + w + 6 * s} {g - h + 2}Z" fill="#14254A"/>'
        if wood: out += f'<rect x="{x + w * .62}" y="{g - h}" width="{w * .38}" height="{h}" fill="{WOODC}"/>'
        out += f'<rect x="{x + 10 * s}" y="{g - h + 14 * s}" width="{30 * s}" height="{24 * s}" fill="#FFE6A6"/><rect x="{x + w * .66}" y="{g - 30 * s}" width="{18 * s}" height="{30 * s}" fill="#14254A"/>'
        return out
    def row(x0, n, s=1.0):
        return ''.join(home(x0 + i * 92 * s, s, '#1E3366' if i % 2 == 0 else '#2A4A86', i % 2 == 0) for i in range(n))
    ground = f'<rect width="1000" height="{g}" fill="url(#cmsky)"/><circle cx="840" cy="80" r="40" fill="{SUN}"/><rect y="{g}" width="1000" height="70" fill="{LAWN}"/>'
    s1 = _flat_tree(380, g, 110, 40) + home(450, 1.6)
    s2 = _flat_tree(300, g, 110, 40) + home(380, 1.5) + home(520, 1.5, '#2A4A86', False) + _flat_tree(700, g, 100, 36)
    s3 = _flat_tree(150, g, 110, 40) + row(220, 6, 1.2) + _flat_tree(900, g, 100, 36)
    s4 = (row(40, 4, .8) + row(560, 5, .8) + _flat_tree(380, g, 120, 42) + _flat_tree(470, g, 100, 36)
          + f'<rect x="330" y="{g - 150}" width="200" height="150" fill="#F3EDE1"/>' + ''.join(f'<rect x="{350 + c * 44}" y="{g - 130 + r * 36}" width="28" height="22" fill="#FFE6A6"/>' for c in range(4) for r in range(3))
          + f'<rect x="320" y="{g - 158}" width="220" height="10" fill="#14254A"/><path d="M0 {g + 34}H1000" stroke="#B7C9A4" stroke-width="16"/>')
    st = ''.join(f'<g class="stage" data-stage="{i}">{s}</g>' for i, s in enumerate([s1, s2, s3, s4]))
    return (f'<svg viewBox="0 0 1000 400" role="img" aria-label="One new home, then duplexes, then townhomes, then a whole community">'
            f'<defs><linearGradient id="cmsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY1}"/><stop offset="1" stop-color="{SKY2}"/></linearGradient></defs>{ground}{st}</svg>')


def what_icon(kind):
    """Three small scenes for what Great Day does: buy, build, sell."""
    base = f'<rect width="300" height="200" rx="0" fill="#F3EDE1"/><rect y="164" width="300" height="36" fill="{LAWN}"/>'
    if kind == 'buy':
        art_ = (f'<rect x="70" y="92" width="120" height="72" fill="#D8CAAE"/><path d="M60 96L130 62L200 96Z" fill="#7E6249"/><rect x="118" y="124" width="24" height="40" fill="#6B523C"/>'
                f'<rect x="84" y="104" width="24" height="18" fill="#9FB1BF"/><rect x="152" y="104" width="24" height="18" fill="#9FB1BF"/>'
                f'<rect x="214" y="96" width="6" height="68" fill="#14254A"/><rect x="200" y="78" width="84" height="40" rx="4" fill="{SUN}"/>'
                f'<text x="242" y="104" text-anchor="middle" font-family="Archivo,Inter,Arial,sans-serif" font-weight="800" font-size="15" fill="#14254A">SOLD</text>')
    elif kind == 'build':
        art_ = (f'<rect x="230" y="30" width="8" height="134" fill="{SUN}"/><rect x="90" y="30" width="190" height="8" fill="{SUN}"/><rect x="236" y="38" width="30" height="16" fill="{SUN}"/>'
                f'<rect x="120" y="38" width="2" height="40" fill="#14254A"/><rect x="96" y="78" width="50" height="8" fill="{WOODC}"/>'
                + ''.join(f'<rect x="{x}" y="104" width="5" height="60" fill="{WOODC}"/>' for x in range(60, 200, 18))
                + f'<rect x="56" y="100" width="148" height="6" fill="{WOODC}"/><path d="M52 104L130 70L208 104" stroke="{WOODC}" stroke-width="6" fill="none"/>')
    else:
        art_ = (f'<rect x="60" y="88" width="130" height="76" fill="#1E3366"/><path d="M50 92L125 52L200 92Z" fill="#14254A"/><rect x="140" y="88" width="50" height="76" fill="{WOODC}"/>'
                f'<rect x="72" y="104" width="50" height="34" fill="#FFE6A6"/><rect x="152" y="124" width="22" height="40" fill="#14254A"/>'
                f'<circle cx="232" cy="118" r="12" fill="#14254A"/><rect x="222" y="132" width="20" height="32" rx="8" fill="#14254A"/>'
                f'<circle cx="262" cy="128" r="9" fill="{SUN}"/><rect x="254" y="139" width="16" height="25" rx="7" fill="{SUN}"/>')
    return f'<svg viewBox="0 0 300 200" aria-hidden="true" class="what">{base}{art_}</svg>'
