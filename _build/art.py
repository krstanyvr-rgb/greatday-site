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
