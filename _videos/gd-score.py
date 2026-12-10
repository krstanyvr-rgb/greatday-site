#!/usr/bin/env python3
"""Writes the score for a Great Day film from its own events.   gd-score.py <film> <meta.json> <out.wav>

Everything is synthesised here with numpy, no samples: a warm felt piano, a soft pad, a round bass, and small sounds for
the things that happen on screen (a woodblock tick, a paper thud, a whoosh for the sun bar, a light switch, a pop).
Each film has its own key, tempo and shape: quiet and a little low before the turn, open and bright after it.
"""
import sys, json
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
NOTE = {'C': 0, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def hz(midi): return 440.0 * 2 ** ((midi - 69) / 12)

# film: key root (midi), bpm, turn (when the music opens), dark (play the minor colour before the turn), end card time
FILMS = {
    'gd-sixty':   dict(root=60, bpm=84, turn=13.4, dark=(9.2, 13.4), end=19.8),
    'gd-street':  dict(root=62, bpm=104, turn=2.5, dark=None, end=16.2),
    'gd-lot':     dict(root=65, bpm=96, turn=5.3, dark=None, end=14.6),
    'gd-repairs': dict(root=57, bpm=92, turn=7.6, dark=(0.0, 7.6), end=13.8),
    'gd-days':    dict(root=58, bpm=80, turn=3.2, dark=(0.0, 3.0), end=12.0),
}
# I V vi IV, and for the low part vi IV I V
BRIGHT = [[0, 4, 7, 11], [7, 11, 14, 17], [9, 12, 16, 19], [5, 9, 12, 16]]
LOW = [[9, 12, 16, 19], [5, 9, 12, 16], [0, 4, 7, 14], [7, 11, 14, 17]]

def env(n, a, r, sustain=None):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4))
    return e * np.exp(-t / r) if sustain is None else e * (sustain + (1 - sustain) * np.exp(-t / r))

def piano(f, dur, vel=0.5):
    n = int(SR * dur); t = np.arange(n) / SR; out = np.zeros(n)
    for k, amp in enumerate([1, 0.42, 0.22, 0.12, 0.06, 0.03], 1):
        det = 1 + 0.0007 * k * k
        out += amp * np.sin(2 * np.pi * f * k * det * t) * np.exp(-t * (1.2 + k * 0.9))
    out *= np.minimum(1, t / 0.004); hammer = np.random.default_rng(int(f)).normal(0, 1, min(n, 400)) * np.exp(-np.arange(min(n, 400)) / 60) * 0.05
    out[:len(hammer)] += hammer
    return out * vel

def pad(freqs, dur, vel=0.12):
    n = int(SR * dur); t = np.arange(n) / SR; out = np.zeros(n)
    for f in freqs:
        for d in (-0.003, 0.003):
            ph = 2 * np.pi * f * (1 + d) * t; out += (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph))
    e = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.5).clip(0)
    sos = butter(2, 1800, 'low', fs=SR, output='sos')
    return sosfilt(sos, out * e) * vel / len(freqs)

def bass(f, dur, vel=0.35):
    n = int(SR * dur); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * env(n, 0.01, 0.6, 0.35) * np.minimum(1, (dur - t) / 0.05).clip(0) * vel

def noise(n, seed): return np.random.default_rng(seed).normal(0, 1, n)
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)

def sfx(kind, seed):
    if kind == 'tick':   # woodblock
        n = int(SR * 0.12); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1450 * t) * 0.6 + np.sin(2 * np.pi * 2380 * t) * 0.3) * np.exp(-t * 55) * 0.9
    if kind == 'thud':   # a sheet of paper landing on a pile
        n = int(SR * 0.25); t = np.arange(n) / SR; return (band(noise(n, seed), 120, 1400) * np.exp(-t * 28) * 0.9 + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 30) * 0.6)
    if kind in ('sweep', 'pan', 'zoom', 'lift', 'slide', 'grid'):
        dur = {'sweep': 0.75, 'pan': 0.8, 'zoom': 1.6, 'lift': 0.7, 'slide': 0.6, 'grid': 0.9}[kind]; n = int(SR * dur); t = np.arange(n) / SR
        x = noise(n, seed); lo, hi = {'sweep': (900, 5000), 'pan': (300, 1600), 'zoom': (200, 2400), 'lift': (400, 3000), 'slide': (500, 2500), 'grid': (2000, 7000)}[kind]
        sh = np.sin(np.pi * t / dur) ** 0.7 * np.exp(-t * 1.5); out = band(x, lo, hi) * sh * (0.6 if kind != 'pan' else 0.35)
        if kind == 'sweep': out += 0.18 * np.sin(2 * np.pi * (1760 + 600 * t / dur) * t) * np.exp(-t * 6)
        return out
    if kind == 'drop':   # a piece snapping onto the plan
        n = int(SR * 0.22); t = np.arange(n) / SR; return np.sin(2 * np.pi * (220 - 120 * t) * t) * np.exp(-t * 22) * 0.7 + band(noise(n, seed), 1500, 6000) * np.exp(-t * 70) * 0.3
    if kind in ('pop', 'word'):
        n = int(SR * 0.16); t = np.arange(n) / SR; f = 660 if kind == 'pop' else 880; return np.sin(2 * np.pi * f * t * (1 + 0.4 * np.exp(-t * 40))) * np.exp(-t * 30) * (0.45 if kind == 'pop' else 0.4) + band(noise(n, seed), 2500, 9000) * np.exp(-t * 160) * 0.35
    if kind == 'click':  # the light switch
        n = int(SR * 0.08); t = np.arange(n) / SR; return band(noise(n, seed), 2000, 8000) * np.exp(-t * 120) * 0.8 + np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 90) * 0.2
    if kind in ('crane', 'clunk', 'creak'):
        dur = {'crane': 1.0, 'clunk': 0.4, 'creak': 1.4}[kind]; n = int(SR * dur); t = np.arange(n) / SR
        if kind == 'clunk': return (np.sin(2 * np.pi * 140 * t) + 0.5 * np.sin(2 * np.pi * 311 * t)) * np.exp(-t * 14) * 0.5 + band(noise(n, seed), 800, 3000) * np.exp(-t * 40) * 0.3
        if kind == 'creak': f = 180 + 60 * np.sin(t * 9); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * band(np.ones(n), 1, 2) * 0 + band(noise(n, seed), 300, 900) * (0.5 + 0.5 * np.sin(t * 22)) * np.sin(np.pi * t / dur) * 0.25
        return band(noise(n, seed), 80, 500) * np.sin(np.pi * t / dur) * 0.3
    if kind == 'rain':
        n = int(SR * 4.2); t = np.arange(n) / SR; return band(noise(n, seed), 1500, 9000) * np.minimum(1, t / 0.8) * np.minimum(1, (4.2 - t) / 1.2).clip(0) * 0.10
    if kind in ('build', 'frame', 'roof', 'finish'):
        n = int(SR * 0.5); t = np.arange(n) / SR; out = np.zeros(n)
        for j in range(3 if kind != 'finish' else 1):   # a few hammer taps
            o = int(j * 0.13 * SR); m = n - o; tt = np.arange(m) / SR; out[o:] += (np.sin(2 * np.pi * 900 * tt) * 0.5 + band(noise(m, seed + j), 1000, 5000) * 0.6) * np.exp(-tt * 60) * 0.6
        if kind == 'finish': out += 0.2 * np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 5)
        return out
    return None

def main():
    film, meta_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    if len(sys.argv) > 4:   # the 3D films keep their key, tempo and turn in _videos3d/scores.json
        for k, v in json.load(open(sys.argv[4])).items(): FILMS[k] = dict(v, dark=tuple(v['dark']) if v.get('dark') else None)
    meta = json.load(open(meta_path)); F = FILMS[film]; total = meta['total']; N = int(SR * (total + 1.5))
    mus, fx = np.zeros(N), np.zeros(N)
    beat = 60 / F['bpm']; bar = beat * 4; root = F['root']
    def add(buf, x, t):
        i = int(t * SR); j = min(N, i + len(x));
        if i < N and j > i: buf[i:j] += x[:j - i]
    def level(t):
        if t >= F['end']: return 0.0
        return 0.55 if t < F['turn'] else 1.0
    # the music, bar by bar, until the end card, then one held chord under the mark
    nb = int(np.ceil(F['end'] / bar))
    for b in range(nb):
        t0 = b * bar; dark = F['dark'] and F['dark'][0] <= t0 < F['dark'][1]; prog = LOW if dark else BRIGHT; ch = prog[b % 4]; lv = level(t0)
        if lv <= 0: break
        add(mus, pad([hz(root + n - 12) for n in ch[:3]] + [hz(root + ch[3])], min(bar + 0.4, F['end'] - t0 + 0.3), 0.16 * lv), t0)
        add(mus, bass(hz(root - 24 + ch[0]), min(bar, F['end'] - t0), 0.32 * lv), t0)
        if t0 >= F['turn'] or not dark:   # the felt piano arpeggio, eighths, only once things are bright
            pat = [0, 1, 2, 3, 2, 1, 2, 3] if lv >= 1 else [0, 2, 1, 2]
            step = bar / len(pat)
            for k, p in enumerate(pat):
                tt = t0 + k * step
                if tt >= F['end']: break
                add(mus, piano(hz(root + ch[p] + (12 if lv >= 1 and k % 4 == 3 else 0)), 1.6, (0.20 if k % 4 == 0 else 0.13) * lv), tt)
        else:
            add(mus, piano(hz(root + ch[0]), 2.4, 0.16), t0); add(mus, piano(hz(root + ch[2]), 2.0, 0.10), t0 + bar / 2)
    # the end card: the home chord, rung once, with a high sparkle
    e = F['end']; add(mus, pad([hz(root - 12), hz(root - 5), hz(root + 4), hz(root + 11)], total - e + 1.2, 0.2), e)
    for k, n in enumerate([0, 7, 12, 16, 19]): add(mus, piano(hz(root + n), 3.2, 0.2 - k * 0.02), e + 0.12 * k)
    add(mus, bass(hz(root - 24), total - e + 1.0, 0.3), e)
    # the sounds for what happens on screen
    for k, ev in enumerate(meta['events']):
        x = sfx(ev['k'], 100 + k)
        if x is not None: add(fx, x, ev['t'])
        if ev['k'] == 'sweep' or ev['k'] == 'sun': add(fx, piano(hz(root + 24 + 7), 2.0, 0.12), ev['t'] + 0.1)
    # a sidechain dip so the sounds sit on top of the music
    envfx = np.convolve(np.abs(fx), np.ones(2400) / 2400, mode='same'); duck = 1 - np.clip(envfx * 4, 0, 0.35)
    mix = mus * duck + fx * 0.9
    fade = np.ones(N); fl = int(SR * 0.6); s = int(SR * total) - fl; fade[s:s + fl] = np.linspace(1, 0, fl); fade[s + fl:] = 0
    mix *= fade; mix = mix[:int(SR * total)]
    # a touch of room: a short feedback echo
    d = int(SR * 0.09); wet = np.zeros_like(mix);
    for r in range(1, 5): wet[d * r:] += mix[:-d * r] * (0.22 ** r)
    mix = mix + wet * 0.6
    mix /= max(1e-6, np.max(np.abs(mix))) / 0.8
    st = np.stack([mix, np.roll(mix, 24) * 0.98], 1)
    wavfile.write(out_path, SR, (st * 32767).astype(np.int16))
    print('score', film, round(total, 2), 's')

if __name__ == '__main__':
    main()
