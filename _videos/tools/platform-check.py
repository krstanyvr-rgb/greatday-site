#!/usr/bin/env python3
"""The pre delivery inspection for a finished vertical video.   studio/film/platform-check.py <video.mp4> [options]

It does the parts of the owner's 2026-12-05 inspection list that a machine can do, and says plainly which parts it
cannot. It never calls a check it did not run a PASS.

  --name N       name used for the output files (default: the video's file name)
  --out DIR      where to write N-preview.jpg, N-check.txt and N-check.json (default: beside the video)
  --cover PNG    the designed cover. Without one the cover check FAILS: a random frame is not a cover
  --meta JSON    the film's meta.json. Its event times are compared with the sound

What it checks
  1. Words. Reads the words on a frame every second (tesseract) and compares each with the platform zones in
     platform.json: a word under an app's own buttons or cut by the feed crop is a FAIL, a word outside the zone that is
     clear on every platform is a WARNING. It also measures how much picture detail sits where the apps draw over it,
     because pixel lettering and characters are not always readable to tesseract.
  2. The first frame. Black, mostly empty, a tiny subject or a wall of words are all reported.
  3. The cover. Must exist, and its words must survive the 3:4 profile grid crop and still be big enough to read there.
  4. Sound. Measures whether a sound actually starts at each event the film lists. That is measured, not heard.
  5. N-watch.jpg: the whole film at two frames a second on one sheet, to be watched through before sending.
  6. The preview sheet: the first frame and the wordiest frame under drawn copies of the Instagram Reels, Instagram home
     feed, TikTok and YouTube Shorts interfaces, and the cover in a profile grid. A person must look at this sheet.

What it cannot do: judge whether the film is funny, whether the story makes sense, or how the music feels.
"""
import sys, os, json, subprocess, argparse, csv, io, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(HERE, 'platform.json'))); W, H = P['canvas']
HARD, SAFE, CROPS = P['hard'], P['text_safe'], P['crops']
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FM = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
def font(px, bold=True):
    try: return ImageFont.truetype(FB if bold else FM, px)
    except Exception: return ImageFont.load_default()

def frames(video, times):
    out = []
    for t in times:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % t, '-i', video, '-frames:v', '1', '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == W * H * 3: out.append((t, Image.frombytes('RGB', (W, H), raw)))
    return out

def words(img):
    """Words tesseract is fairly sure of, as (text, x0, y0, x1, y1). Reads the frame as it is and inverted."""
    found = []
    for im in (img, Image.eval(img.convert('L'), lambda v: 255 - v)):
        with tempfile.NamedTemporaryFile(suffix='.png') as f:
            im.save(f.name); tsv = subprocess.run(['tesseract', f.name, '-', '--psm', '11', 'tsv'], capture_output=True, text=True).stdout
        for r in csv.DictReader(io.StringIO(tsv), delimiter='\t', quoting=csv.QUOTE_NONE):
            try: c = float(r['conf']); x, y, w, h = int(r['left']), int(r['top']), int(r['width']), int(r['height'])
            except Exception: continue
            s = (r.get('text') or '').strip()
            if c >= (86 if len(s) <= 3 else 70) and len(s) >= 3 and sum(ch.isalpha() for ch in s) >= 3 and 16 <= h <= 420 and w < 1000: found.append((s, x, y, x + w, y + h))   # three letter reads are often noise, so they need to be surer
    uniq = []
    for f in found:
        if not any(abs(f[1] - u[1]) < 12 and abs(f[2] - u[2]) < 12 for u in uniq): uniq.append(f)
    return uniq

def zone_of(x0, y0, x1, y1):
    """Worst thing that happens to a word box: 'fail: reason', 'warn: reason' or ''."""
    fm = CROPS['feed_measured']
    if y0 < fm['y0'] or y1 > fm['y1']: return 'fail: cut off by the Instagram home feed crop'
    if y0 < fm['header_bottom']: return 'fail: under the account name in the Instagram home feed'
    if y0 < HARD['top']: return 'fail: under the top bar'
    if y1 > H - HARD['bottom']: return 'fail: under the caption and buttons at the bottom'
    if x1 > W - HARD['right'] and y1 > H * 0.45: return 'fail: under the like, comment and share buttons'
    if x0 < HARD['left'] or x1 > W - HARD['left']: return 'fail: against the edge of the screen'
    if y0 < SAFE['y0'] or y1 > SAFE['y1'] or x0 < SAFE['x0'] or x1 > W - SAFE['x0'] or (x1 > SAFE['x1'] and y1 > H * 0.45): return 'warn: outside the zone that is clear on every platform'
    return ''

def edges(img):
    g = np.asarray(img.convert('L'), dtype=np.float32); e = np.zeros_like(g); e[:, 1:] += np.abs(np.diff(g, axis=1)); e[1:, :] += np.abs(np.diff(g, axis=0)); return g, e

def first_frame(img, nwords):
    g, e = edges(img); notes = []; y0, y1 = CROPS['grid_3x4']['y0'], CROPS['grid_3x4']['y1']; B = 24
    if g.mean() < 14: notes.append('fail: the video opens on a black frame')
    gg, ee = g[y0:y1], e[y0:y1]; rows, cols = gg.shape[0] // B, gg.shape[1] // B
    sd = gg[:rows * B, :cols * B].reshape(rows, B, cols, B).std(axis=(1, 3)); en = ee[:rows * B, :cols * B].reshape(rows, B, cols, B).mean(axis=(1, 3))
    # a block counts as filled when it has detail, or when its colour stands apart from the background of its own row
    # (flat colour art has almost no detail inside a shape, so detail alone calls a full frame empty)
    rgb = np.asarray(img, dtype=np.float32)[y0:y1][:rows * B, :cols * B].reshape(rows, B, cols, B, 3).mean(axis=(1, 3)); apart = np.linalg.norm(rgb - np.median(rgb, axis=1, keepdims=True), axis=2) > 30
    busy = (sd > 7) | (en > 4) | apart; empty = 1 - busy.mean()
    if empty > 0.72: notes.append('fail: %d%% of the opening frame is empty' % round(empty * 100))
    elif empty > 0.55: notes.append('warn: %d%% of the opening frame is empty' % round(empty * 100))
    # the biggest connected busy area stands in for the subject
    seen = np.zeros_like(busy); best = 0
    for r in range(rows):
        for c in range(cols):
            if busy[r, c] and not seen[r, c]:
                st = [(r, c)]; seen[r, c] = True; n = 0
                while st:
                    a, b = st.pop(); n += 1
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        u, v = a + da, b + db
                        if 0 <= u < rows and 0 <= v < cols and busy[u, v] and not seen[u, v]: seen[u, v] = True; st.append((u, v))
                best = max(best, n)
    subj = best / busy.size
    if subj < 0.06: notes.append('fail: the biggest thing in the opening frame fills only %d%% of it' % round(subj * 100))
    elif subj < 0.12: notes.append('warn: the biggest thing in the opening frame fills only %d%% of it' % round(subj * 100))
    if nwords > 14: notes.append('warn: %d words on the opening frame' % nwords)
    return notes, {'empty': round(float(empty), 3), 'subject': round(float(subj), 3), 'mean_light': round(float(g.mean()), 1), 'words': nwords}

def covered_detail(fr):
    """Share of all picture detail that sits where the apps draw over it, averaged over the sampled frames."""
    tot = top = bot = 0.0
    for _, im in fr:
        _, e = edges(im); tot += e.sum(); top += e[:CROPS['feed_measured']['header_bottom']].sum(); bot += e[H - HARD['bottom']:].sum()
    return (top / tot if tot else 0), (bot / tot if tot else 0)

def sound(video, meta):
    if not meta or not os.path.exists(meta): return None
    ev = json.load(open(meta)).get('events', [])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    if not len(a) or not ev: return None
    hop = 160; n = len(a) // hop; rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12); db = 20 * np.log10(rms + 1e-6); rise = np.maximum(0, db[3:] - db[:-3]); hit = 0; miss = []
    for e in ev:
        i = int(e['t'] * 100); seg = rise[max(0, i - 6):i + 20]
        if len(seg) and (seg.max() > 3 or db[max(0, i - 2):i + 15].max() > np.median(db) + 5): hit += 1
        else: miss.append('%s at %.2fs' % (e.get('k'), e['t']))
    return hit, len(ev), miss

# ---- drawn copies of the app interfaces ----
def shade(im, y0, y1, a0, a1):
    ov = Image.new('RGBA', (W, y1 - y0)); px = np.zeros((y1 - y0, W, 4), dtype=np.uint8); px[..., 3] = np.linspace(a0, a1, y1 - y0)[:, None]; ov = Image.fromarray(px, 'RGBA'); im.alpha_composite(ov, (0, y0))
def glyph(d, x, y, kind):
    w = (255, 255, 255, 255)
    if kind == 'heart': d.pieslice([x - 34, y - 30, x, y + 4], 180, 360, fill=w); d.pieslice([x, y - 30, x + 34, y + 4], 180, 360, fill=w); d.polygon([(x - 34, y - 12), (x + 34, y - 12), (x, y + 34)], fill=w)
    elif kind == 'bubble': d.ellipse([x - 32, y - 30, x + 32, y + 26], outline=w, width=7); d.polygon([(x + 8, y + 20), (x + 30, y + 36), (x + 24, y + 10)], fill=w)
    elif kind == 'send': d.polygon([(x - 32, y - 26), (x + 34, y - 30), (x + 2, y + 32), (x - 4, y + 2)], outline=w, width=7)
    elif kind == 'more': [d.ellipse([x - 30 + i * 26, y - 6, x - 18 + i * 26, y + 6], fill=w) for i in range(3)]
    elif kind == 'disc': d.rounded_rectangle([x - 34, y - 34, x + 34, y + 34], 14, outline=w, width=6, fill=(60, 60, 70, 255))
    elif kind == 'mark': d.polygon([(x - 24, y - 30), (x + 24, y - 30), (x + 24, y + 32), (x, y + 12), (x - 24, y + 32)], outline=w, width=7)
def bottom_nav(d, y):
    d.rectangle([0, y, W, H], fill=(0, 0, 0, 255))
    for i in range(5): d.ellipse([108 + i * 216 - 26, y + 34, 108 + i * 216 + 26, y + 86], outline=(255, 255, 255, 255), width=6)
def caption(d, y, name, lines):
    d.ellipse([44, y - 44, 132, y + 44], fill=(30, 60, 120, 255), outline=(255, 255, 255, 255), width=4); d.text((152, y - 26), name, font=font(40), fill=(255, 255, 255, 255))
    d.rounded_rectangle([152 + int(font(40).getlength(name)) + 24, y - 30, 152 + int(font(40).getlength(name)) + 200, y + 30], 14, outline=(255, 255, 255, 255), width=3); d.text((152 + int(font(40).getlength(name)) + 58, y - 22), 'Follow', font=font(34), fill=(255, 255, 255, 255))
    for i, l in enumerate(lines): d.text((44, y + 66 + i * 52), l, font=font(38, False), fill=(255, 255, 255, 255))
CAP = ['The cheat code nobody patched. Answer the', 'phone, show up, ask for the review ... more']
def ui_reels(frame):
    im = frame.convert('RGBA'); shade(im, 0, 260, 110, 0); shade(im, 1300, H, 0, 170); d = ImageDraw.Draw(im)
    d.text((48, 96), 'Reels', font=font(56), fill=(255, 255, 255, 255)); d.rounded_rectangle([960, 96, 1030, 152], 16, outline=(255, 255, 255, 255), width=6)
    for i, k in enumerate(['heart', 'bubble', 'send', 'more']): glyph(d, 1000, 1130 + i * 150, k); (k != 'more') and d.text((1000, 1178 + i * 150), ['1', '0', '2'][i], font=font(30), fill=(255, 255, 255, 255), anchor='mt')
    glyph(d, 1000, 1700, 'disc'); caption(d, 1560, 'blueewaterco', CAP); d.text((44, 1740), '♫  blueewaterco · Original audio', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 32), fill=(255, 255, 255, 255)); bottom_nav(d, 1800); return im.convert('RGB')
def ui_tiktok(frame):
    im = frame.convert('RGBA'); shade(im, 0, 220, 100, 0); shade(im, 1380, H, 0, 170); d = ImageDraw.Draw(im)
    d.text((W // 2, 84), 'Following   |   For You', font=font(40), fill=(255, 255, 255, 255), anchor='mt')
    d.ellipse([952, 860, 1048, 956], fill=(30, 60, 120, 255), outline=(255, 255, 255, 255), width=4)
    for i, k in enumerate(['heart', 'bubble', 'mark', 'send']): glyph(d, 1000, 1060 + i * 150, k); d.text((1000, 1108 + i * 150), '12', font=font(30), fill=(255, 255, 255, 255), anchor='mt')
    d.ellipse([952, 1640, 1048, 1736], fill=(40, 40, 46, 255), outline=(255, 255, 255, 255), width=4)
    d.text((44, 1560), 'blueewaterco', font=font(42), fill=(255, 255, 255, 255))
    for i, l in enumerate(CAP): d.text((44, 1624 + i * 52), l[:38], font=font(38, False), fill=(255, 255, 255, 255))
    bottom_nav(d, 1790); return im.convert('RGB')
def ui_shorts(frame):
    im = frame.convert('RGBA'); shade(im, 0, 300, 110, 0); shade(im, 1250, H, 0, 170); d = ImageDraw.Draw(im)
    d.ellipse([870, 150, 930, 210], outline=(255, 255, 255, 255), width=6); glyph(d, 1010, 180, 'more')
    for i, k in enumerate(['heart', 'heart', 'bubble', 'send', 'more']): glyph(d, 990, 950 + i * 150, k); d.text((990, 998 + i * 150), ['Like', 'Dislike', '0', 'Share', 'Remix'][i], font=font(28), fill=(255, 255, 255, 255), anchor='mt')
    glyph(d, 990, 1700, 'disc'); d.ellipse([44, 1486, 124, 1566], fill=(30, 60, 120, 255), outline=(255, 255, 255, 255), width=4); d.text((144, 1504), '@blueewaterco', font=font(40), fill=(255, 255, 255, 255)); d.rounded_rectangle([480, 1492, 720, 1560], 34, fill=(255, 255, 255, 255)); d.text((600, 1508), 'Subscribe', font=font(34), fill=(0, 0, 0, 255), anchor='mt')
    for i, l in enumerate(CAP): d.text((44, 1600 + i * 54), l[:36], font=font(40, False), fill=(255, 255, 255, 255))
    bottom_nav(d, 1790); return im.convert('RGB')
def ui_feed(frame):
    """The Instagram home feed as the owner's phone showed it: the video cropped top and bottom, the account over it."""
    fm = CROPS['feed_measured']; vid = frame.crop((0, fm['y0'], W, fm['y1'])); ph = Image.new('RGBA', (W, 2340), (10, 12, 18, 255)); ph.paste(vid, (0, 200)); d = ImageDraw.Draw(ph)
    for i in range(4): d.ellipse([60 + i * 270, 30, 190 + i * 270, 160], outline=(200, 80, 140, 255), width=6)
    shade2 = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); ph.alpha_composite(shade2, (0, 200))
    d.ellipse([28, 228, 116, 316], fill=(10, 10, 14, 255), outline=(255, 255, 255, 255), width=3); d.text((142, 232), 'blueewaterco', font=font(38), fill=(255, 255, 255, 255)); d.text((142, 282), '♫  blueewaterco · Original audio', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 30), fill=(255, 255, 255, 255))
    d.line([990, 262, 1046, 262], fill=(255, 255, 255, 255), width=6); d.line([990, 284, 1026, 284], fill=(255, 255, 255, 255), width=6); vy = 200 + (fm['y1'] - fm['y0'])
    d.ellipse([970, vy - 110, 1042, vy - 38], fill=(40, 40, 60, 230)); d.text((36, vy + 44), '256 · View insights', font=font(36), fill=(90, 120, 255, 255)); d.rounded_rectangle([760, vy + 24, 1046, vy + 110], 18, fill=(70, 90, 250, 255)); d.text((903, vy + 46), 'Boost post', font=font(36), fill=(255, 255, 255, 255), anchor='mt')
    for i, k in enumerate(['heart', 'bubble', 'send']): glyph(d, 70 + i * 130, vy + 200, k)
    glyph(d, 1010, vy + 200, 'mark'); return ph.convert('RGB').resize((W, 2340))
def ui_grid(cover):
    g = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(g); d.ellipse([40, 110, 250, 320], fill=(10, 10, 14), outline=(90, 90, 100), width=4); d.text((290, 130), 'blueewaterco', font=font(44), fill=(255, 255, 255))
    for i, (n, l) in enumerate([('12', 'posts'), ('4', 'followers'), ('3', 'following')]): d.text((300 + i * 250, 210), n, font=font(44), fill=(255, 255, 255)); d.text((300 + i * 250, 264), l, font=font(30, False), fill=(200, 200, 205))
    cw, ch, y0 = 357, 476, 420; gr = CROPS['grid_3x4']
    for i in range(9):
        x, y = (i % 3) * (cw + 4), y0 + (i // 3) * (ch + 4)
        if i == 0 and cover is not None: g.paste(cover.crop((0, gr['y0'], W, gr['y1'])).resize((cw, ch), Image.LANCZOS), (x, y))
        else: d.rectangle([x, y, x + cw, y + ch], fill=(24, 26, 32))
    return g

def panel(im, title, bad=()):
    im = im.copy()
    if bad:
        d = ImageDraw.Draw(im)
        for b in bad: d.rectangle([b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6], outline=(255, 40, 40), width=8)
    w = 432; h = round(im.height * w / im.width); t = Image.new('RGB', (w, 900), (18, 18, 22)); t.paste(im.resize((w, h), Image.LANCZOS).crop((0, 0, w, min(h, 840))), (0, 60)); ImageDraw.Draw(t).text((12, 14), title, font=font(26), fill=(255, 255, 255)); return t

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--name'); ap.add_argument('--out'); ap.add_argument('--cover'); ap.add_argument('--meta'); a = ap.parse_args()
    name = a.name or os.path.splitext(os.path.basename(a.video))[0]; out = a.out or os.path.dirname(os.path.abspath(a.video)); os.makedirs(out, exist_ok=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video], capture_output=True, text=True).stdout.strip() or 0)
    times = [0.0] + [t for t in np.arange(1.0, max(1.01, dur - 0.3), 1.0)]; fr = frames(a.video, times)
    if not fr: print('FAIL  could not read any frame from', a.video); sys.exit(1)
    with ThreadPoolExecutor(4) as ex: allw = list(ex.map(lambda f: words(f[1]), fr))
    fails, warns, info, seen = [], [], [], {}
    for (t, _), ws in zip(fr, allw):
        for (s, x0, y0, x1, y1) in ws:
            z = zone_of(x0, y0, x1, y1)
            if z and (s, z) not in seen: seen[(s, z)] = (t, (x0, y0, x1, y1))
    for (s, z), (t, box) in seen.items(): (fails if z.startswith('fail') else warns).append('words: "%s" at %.0fs is %s' % (s, t, z.split(': ')[1]))
    top, bot = covered_detail(fr); info.append('picture detail under the top of the feed %d%%, under the bottom buttons %d%%' % (round(top * 100), round(bot * 100)))
    if top > 0.16: fails.append('picture: %d%% of all the detail sits under the account name at the top' % round(top * 100))
    if bot > 0.30: fails.append('picture: %d%% of all the detail sits under the caption and buttons at the bottom' % round(bot * 100))
    elif bot > 0.22: warns.append('picture: %d%% of all the detail sits under the caption and buttons at the bottom' % round(bot * 100))
    ffn, ffm = first_frame(fr[0][1], len(allw[0])); [(fails if n.startswith('fail') else warns).append('first frame: ' + n.split(': ')[1]) for n in ffn]
    cover = None
    if a.cover and os.path.exists(a.cover):
        cover = Image.open(a.cover).convert('RGB').resize((W, H)); gr = CROPS['grid_3x4']; cw = words(cover)
        for (s, x0, y0, x1, y1) in cw:
            if y0 < gr['y0'] + 30 or y1 > gr['y1'] - 30: fails.append('cover: "%s" is cut off in the profile grid' % s)
            elif (y1 - y0) < 60: warns.append('cover: "%s" is too small to read in the profile grid' % s)
        cn, cm = first_frame(cover, len(cw)); [(fails if n.startswith('fail') else warns).append('cover: ' + n.split(': ')[1].replace('opening frame', 'cover')) for n in cn]
    else: fails.append('cover: no designed cover was made for this film')
    snd = sound(a.video, a.meta)
    if snd is None: info.append('sound: NOT CHECKED, no event list was given')
    else:
        info.append('sound: a sound starts at %d of %d listed events (measured, not heard)' % (snd[0], snd[1]))
        if snd[0] < snd[1] * 0.6: warns.append('sound: nothing audible starts at ' + ', '.join(snd[2][:6]))
    # the sheet a person looks at
    wi = int(np.argmax([len(w) for w in allw])); bad0 = [seen[k][1] for k in seen if seen[k][0] == fr[0][0] and k[1].startswith('fail')]; badw = [seen[k][1] for k in seen if seen[k][0] == fr[wi][0] and k[1].startswith('fail')]
    mid = fr[len(fr) // 2][1]; ps = [panel(ui_feed(fr[0][1]), 'Instagram home feed, first frame'), panel(ui_reels(fr[0][1]), 'Instagram Reels, first frame'), panel(ui_reels(fr[wi][1]), 'Reels at %.0fs (most words)' % fr[wi][0]), panel(ui_feed(mid), 'Home feed at %.0fs' % fr[len(fr) // 2][0]), panel(ui_tiktok(fr[wi][1]), 'TikTok at %.0fs' % fr[wi][0]), panel(ui_shorts(fr[wi][1]), 'YouTube Shorts at %.0fs' % fr[wi][0]), panel(ui_grid(cover), 'Profile grid' + ('' if cover is not None else ' (NO COVER)')), panel(fr[0][1], 'First frame, words that fail in red', bad0), panel(fr[wi][1], 'Wordiest frame, fails in red', badw)]
    if cover is not None: ps.append(panel(cover, 'Cover, full'))
    sheet = Image.new('RGB', (432 * 5 + 8 * 4, 900 * 2 + 8), (0, 0, 0))
    for i, p_ in enumerate(ps[:10]): sheet.paste(p_, ((i % 5) * 440, (i // 5) * 908))
    sheet.save(os.path.join(out, name + '-preview.jpg'), quality=88)
    # the whole film at two frames a second, so the person inspecting can watch it through on one sheet
    n = int(dur * 2) + 1; cols = 12; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-vf', 'fps=2,scale=180:320,tile=%dx%d' % (cols, (n + cols - 1) // cols), '-frames:v', '1', '-q:v', '4', os.path.join(out, name + '-watch.jpg')])
    verdict = 'FAIL' if fails else 'PASS WITH WARNINGS' if warns else 'PASS'
    lines = ['%s  %s  (%.1fs, %d frames read)' % (verdict, name, dur, len(fr))] + ['  FAIL  ' + f for f in fails] + ['  WARN  ' + w for w in warns] + ['  INFO  ' + i for i in info]
    lines += ['  NOT CHECKED BY MACHINE  whether it is entertaining, whether the story makes sense, how the music feels. Look at ' + name + '-preview.jpg.']
    open(os.path.join(out, name + '-check.txt'), 'w').write('\n'.join(lines) + '\n'); json.dump({'verdict': verdict, 'fails': fails, 'warns': warns, 'info': info, 'first_frame': ffm}, open(os.path.join(out, name + '-check.json'), 'w'), indent=1)
    print('\n'.join(lines)); sys.exit(2 if fails else 0)

if __name__ == '__main__': main()
