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
