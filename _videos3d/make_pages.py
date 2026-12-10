#!/usr/bin/env python3
"""Writes the five Great Day film pages from one table. Each page shoots inside the 3D street (film.js, scene.js)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def K(t, p, pos, at, fov=40, ease=None):
    # Positions were framed for a wide screen; a tall phone frame needs a taller lens to hold the same width.
    d = {'t': t, 'p': p, 'pos': pos, 'at': at, 'fov': round(min(74, fov * 1.42), 1)}
    if ease: d['ease'] = ease
    return d
def Wd(t0, t1, lines, y=470, size=120, under=None, small=False):
    d = {'t0': t0, 't1': t1, 'lines': lines, 'y': y, 'size': size}
    if under is not None: d['under'] = under
    if small: d['small'] = True
    return d
def E(t, k): return {'t': round(t, 3), 'k': k}
FILMS = {
  'gd3-sixty': dict(title='Sixty Years', total=19.5, end=16.0,
    keys=[K(0, 0, [7, 2.2, 14], [0, 3.4, -5], 44), K(2.8, 0.03, [5, 2.6, 12], [0, 3.6, -5], 44), K(3.2, 0.17, [6, 3.2, 13], [0, 3.2, -5], 44),
          K(5.2, 0.31, [10, 6.5, 17], [0, 2, -6], 44), K(7.3, 0.47, [-11, 5.5, 9], [0, 3.2, -6], 44), K(9.6, 0.62, [-7, 8.5, 15], [0, 4.6, -6], 44),
          K(11.6, 0.72, [-2, 4, 16], [0, 4.2, -6], 44), K(12.8, 0.79, [5.5, 2.3, 14.5], [-0.4, 3.6, -5], 42), K(16, 0.81, [4.6, 2.0, 11.5], [0.4, 3.9, -5], 42)],
    words=[Wd(0.3, 2.7, ['Sixty years', 'in one house.'], size=116), Wd(3.4, 5.1, ['Time for', 'something new.'], size=94, under=1),
           Wd(7.4, 10.8, ['Built from', 'the ground up.'], size=100), Wd(12.9, 16.0, ['Ready for the', 'next sixty.'], size=110, under=1)],
    events=[E(0.3, 'word'), E(3.2, 'thud'), E(3.4, 'word'), E(5.2, 'build'), E(6.4, 'frame'), E(7.4, 'word'), E(8.0, 'frame'), E(9.0, 'roof'), E(10.4, 'finish'), E(12.3, 'drop'), E(12.9, 'word'), E(16, 'end'), E(16.2, 'mark')],
    cover=dict(t=12.9, lines=['Sixty years.', 'Then new.'], y=520, size=150, under=1), dark=(2.9, 5.2), root=60, bpm=84),
  'gd3-build': dict(title='The Build', total=17.5, end=14.2,
    keys=[K(0, 0.335, [5, 1.3, 4.5], [0, 0.4, -4], 48), K(2.4, 0.43, [6.5, 1.8, 2.5], [-1, 1.8, -6], 48), K(4.8, 0.53, [-6.5, 4.6, 4], [0, 4.2, -6], 46),
          K(7.4, 0.635, [-10, 4.2, 6], [0, 7.2, -6], 50), K(9.6, 0.69, [-13, 8.5, 10], [0, 5, -6], 44), K(12, 0.77, [6.5, 2.3, 13.5], [0.6, 3.8, -5], 42), K(14.2, 0.8, [5, 2.1, 12], [0.4, 3.9, -5], 42)],
    words=[Wd(0.4, 2.0, ['Slab.'], size=190), Wd(2.5, 4.4, ['Walls.'], size=190), Wd(4.9, 6.9, ['Second', 'floor.'], size=170),
           Wd(7.5, 9.4, ['Roof.'], size=190), Wd(12.0, 14.2, ['Home.'], size=200, under=0)],
    events=[E(0.2, 'build'), E(0.4, 'word'), E(2.2, 'frame'), E(2.5, 'word'), E(3.4, 'frame'), E(4.7, 'frame'), E(4.9, 'word'), E(7.2, 'roof'), E(7.5, 'word'), E(9.3, 'roof'), E(11.0, 'finish'), E(11.4, 'drop'), E(12.0, 'word'), E(14.2, 'end'), E(14.4, 'mark')],
    cover=dict(t=7.6, lines=['Watch it', 'go up.'], y=520, size=160, under=1), dark=None, root=62, bpm=104),
  'gd3-street': dict(title='The Street', total=17.5, end=14.0,
    keys=[K(0, 0.8, [10, 4, 22], [0, 3, -5], 44), K(2.6, 0.84, [-4, 6, 24], [-14, 3, -5], 44), K(6, 0.92, [-30, 12, 19], [-28, 2, -5], 46),
          K(10, 1.0, [30, 40, 70], [0, 0, -20], 44), K(14, 1.0, [42, 54, 80], [0, 0, -20], 44)],
    words=[Wd(0.4, 2.4, ['One house.'], size=128), Wd(2.8, 5.6, ['Then the', 'next.'], size=128), Wd(6.3, 9.6, ['Then the', 'whole street.'], size=116, under=1),
           Wd(10.2, 14.0, ['Then whole', 'communities.'], size=116, under=1)],
    events=[E(0.4, 'word'), E(2.8, 'word')] + [E(3.0 + i * 0.55, 'pop') for i in range(13)] + [E(6.3, 'word'), E(10.2, 'word'), E(14, 'end'), E(14.2, 'mark')],
    cover=dict(t=12.5, lines=['One street', 'at a time.'], y=520, size=150, under=1), dark=None, root=65, bpm=96),
  'gd3-oldhouse': dict(title='Got an older house', total=18.0, end=14.2, line2='604 832 9720',
    keys=[K(0, 0, [16, 3.5, 20], [0, 3.2, -5], 42), K(4.6, 0.01, [8, 2.6, 14], [0, 3.4, -5], 42), K(5.0, 0.17, [8, 2.8, 14.5], [0, 3.3, -5], 42, 'lin'),
          K(8.6, 0.75, [6.5, 2.4, 13.5], [0.6, 3.8, -5], 42), K(14.2, 0.8, [5, 2.1, 12], [0.4, 3.9, -5], 42)],
    words=[Wd(0.3, 4.6, ['Got an older', 'house on a', 'good lot?'], size=112), Wd(5.0, 6.8, ['We buy it.'], size=140), Wd(7.0, 9.4, ['We build new.'], size=120),
           Wd(10.0, 14.2, ['Talk to us', 'first.'], size=140, under=1)],
    events=[E(0.3, 'word'), E(5.0, 'thud'), E(5.0, 'word'), E(6.0, 'build'), E(6.8, 'frame'), E(7.0, 'word'), E(7.6, 'roof'), E(8.3, 'finish'), E(8.5, 'drop'), E(10.0, 'word'), E(14.2, 'end'), E(14.4, 'mark')],
    cover=dict(t=2.0, lines=['Got an older', 'house?'], y=520, size=150, under=1), dark=(0.0, 5.0), root=57, bpm=92),
  'gd3-days': dict(title='Better Days', total=16.5, end=13.0,
    keys=[K(0, 0.78, [3.6, 1.8, 10], [0.3, 3.8, -5], 40), K(3, 0.8, [8, 3, 16], [0, 3.2, -5], 42), K(9, 1.0, [34, 46, 70], [0, 0, -18], 44), K(13, 1.0, [44, 58, 80], [0, 0, -18], 44)],
    words=[Wd(0.4, 3.6, ['One home', 'first.'], size=150, under=1), Wd(7.4, 13.0, ['Then whole', 'communities.'], size=116, under=1)],
    events=[E(0.4, 'word')] + [E(3.6 + i * 0.5, 'pop') for i in range(10)] + [E(7.4, 'word'), E(13, 'end'), E(13.2, 'mark')],
    cover=dict(t=11.5, lines=['Building', 'better days.'], y=520, size=150, under=1), dark=None, root=58, bpm=80),
}
PAGE = '''<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<style>html,body{{margin:0;background:#14254A;overflow:hidden}}canvas{{position:absolute;left:0;top:0;width:1080px;height:1920px}}</style></head>
<body><canvas id="gl" width="1080" height="1920"></canvas><canvas id="ov" width="1080" height="1920"></canvas>
<script type="module">
// {title}. Shot inside the Great Day 3D street. Written by make_pages.py; change the table there, not this file.
import {{ film }} from './film.js';
film({spec});
</script></body></html>
'''
for name, f in FILMS.items():
    spec = {k: f[k] for k in ('total', 'end', 'keys', 'words', 'events', 'cover')}
    if f.get('line2'): spec['endLine2'] = f['line2']
    open(os.path.join(HERE, name + '.html'), 'w').write(PAGE.format(title=f['title'], spec=json.dumps(spec)))
json.dump({n: {'root': f['root'], 'bpm': f['bpm'], 'turn': f['keys'][0]['t'], 'dark': f['dark'], 'end': f['end']} for n, f in FILMS.items()}, open(os.path.join(HERE, 'scores.json'), 'w'), indent=1)
print('pages', ', '.join(FILMS))
