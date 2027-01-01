# WonderTales Kids - Story (long, 16:9) "Rory and the Tiny Mouse" - words and chords written fresh.
# A gentle retelling, in new words, of Aesop's public-domain fable "The Lion and the Mouse".
# Moral: be kind to everyone, big or small; little friends can be big helpers.
# Rory the lion cub naps, Mimi the mouse scurries over his nose, he sneezes, laughs and forgives her; she promises to help him
# one day ("But you're so tiny!"). Later his kite gets tangled in a prickly bush, his paws are too big, kids are asked who can help,
# Mimi squeezes in and untangles the string. Silly ending: a thank-you strawberry bigger than Mimi vanishes in a blink.
# New original characters: Rory the Lion Cub, Mimi the Mouse. New setting: sunny jungle glade (palms, ferns, vines, tropical flowers).
# Voices: narrator en_US-hfc_female, Rory en_US-ryan pitched up (cub), Mimi en_US-amy pitched up.
import sys, os, math, random, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import (Scene, build, render, still, chime, SR, FPS, clamp, ease, lerp, appear, hexc, mixc, OUT,
                circle, ellipse, rrect, text, pop_word, sparkle, heart, butterfly)
import cairocffi as cairo
from wt_rich import *

W, H = 1920, 1080
GY = 860
TREEX = 430                      # Rory's shady tree
BUSHX, BUSHY = 1390, 860         # prickly bush (centre x, base y)
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2027-01-01')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/6ef312dd-4d70-58da-82c2-c55a1c332152/scratchpad/st/rory'

# ---------------------------------------------------------------- voices
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
VOX = {'en': ('en', 1.02, 1.0),            # narrator
       'en_r': ('en_m', 0.98, 1.16),        # Rory the lion cub
       'en_mi': ('en_b', 0.95, 1.24)}       # Mimi the mouse
def my_tts(txt, lang='en', speed=None):
    pause = 0.0
    if '<<' in txt:
        txt, p = txt.split('<<'); pause = float(p.strip('>'))
    base, ls_, k = VOX[lang]
    a = _tts(txt, base, ls_)
    if k != 1.0: a = np.interp(np.arange(0, len(a), k), np.arange(len(a)), a).astype(np.float32)
    if pause: a = np.concatenate([a, np.zeros(int(pause * SR), dtype=np.float32)])
    return a
TTS_CACHE = os.path.join(os.path.dirname(ST), 'tts_cache_rory.pkl')
_cache = pickle.load(open(TTS_CACHE, 'rb')) if os.path.exists(TTS_CACHE) else {}
def cached_tts(txt, lang='en', speed=None):
    k = (txt, lang)
    if k not in _cache:
        _cache[k] = my_tts(txt, lang)
        os.makedirs(os.path.dirname(TTS_CACHE), exist_ok=True); pickle.dump(_cache, open(TTS_CACHE, 'wb'))
    return _cache[k]
wt.tts = cached_tts

VO = {'N': 'en', 'R': 'en_r', 'M': 'en_mi'}
def L(s, who='N', pause=0.0):
    cap = s if who == 'N' else '"' + s + '"'
    return (s + (f'<<{pause}>>' if pause else ''), VO[who], cap)
def ls(sc, i): return sc.caps[i][0]
def le(sc, i): return sc.caps[i][1]
def mouth(sc, t, who, rest=0.12):
    for i, (st, env) in enumerate(sc.env):
        if sc.who[i] == who:
            k = int((t - st) * FPS)
            if 0 <= k < len(env): return rest + 0.85 * env[k]
    return rest
def blink(T, ph=0.0): return (T + ph) % 3.8 < 0.13
def hop(T, amp=26, sp=7): return abs(math.sin(T * sp)) * amp

def cam(ctx, z, cx, cy):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = clamp(cx, hw, W - hw); cy = clamp(cy, hh, H - hh)
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)

def hx_(c): return '%02x%02x%02x' % tuple(int(v * 255) for v in c[:3])

# ---------------------------------------------------------------- scenery (all drawn here)
def palm(ctx, x, y, s, haze=0.0, lean=0.15):
    hz = lambda h: hx_(mixc(h, 'd8f0ee', haze))
    tx, ty = x + lean * s, y - s
    ctx.new_path(); ctx.move_to(x - s * 0.05, y)
    ctx.curve_to(x - s * 0.02, y - s * 0.5, tx - s * 0.06, ty + s * 0.3, tx - s * 0.025, ty)
    ctx.line_to(tx + s * 0.025, ty); ctx.curve_to(tx, ty + s * 0.3, x + s * 0.04, y - s * 0.5, x + s * 0.05, y); ctx.close_path()
    grad_fill(ctx, hz('a9774e'), x, y - s * 0.5, s * 0.3, lw=max(2, s * 0.01))
    ctx.set_source_rgba(*mixc('6b4a30', 'd8f0ee', haze, 0.6)); ctx.set_line_width(max(1.5, s * 0.008))
    for k in range(1, 9):
        u = k / 9; px = lerp(x, tx, u ** 1.5); py = lerp(y, ty, u)
        ctx.new_path(); ctx.move_to(px - s * 0.04, py); ctx.line_to(px + s * 0.04, py - s * 0.01); ctx.stroke()
    for i, a in enumerate((-2.7, -2.2, -1.6, -1.0, -0.45, 0.1, -3.2)):
        L_ = s * (0.5 if i != 2 else 0.42)
        ex, ey = tx + math.cos(a) * L_, ty + math.sin(a) * L_ * 0.55 + L_ * 0.35
        mx, my = tx + math.cos(a) * L_ * 0.5, ty + math.sin(a) * L_ * 0.5 - s * 0.05
        nx, ny = -(ey - ty), (ex - tx); nn = math.hypot(nx, ny) + 1e-6; nx, ny = nx / nn * s * 0.07, ny / nn * s * 0.07
        ctx.new_path(); ctx.move_to(tx, ty)
        ctx.curve_to(mx + nx, my + ny, ex + nx * 0.3, ey + ny * 0.3, ex, ey)
        ctx.curve_to(ex - nx * 0.3, ey - ny * 0.3, mx - nx, my - ny, tx, ty); ctx.close_path()
        grad_fill(ctx, hz(['3f9a4f', '4caf5a', '378a47'][i % 3]), mx, my, L_ * 0.5, lw=max(2, s * 0.008), rim='f4ffb8')
        ctx.set_source_rgba(*mixc('20502a', 'd8f0ee', haze, 0.5)); ctx.set_line_width(max(1.5, s * 0.006))
        ctx.new_path(); ctx.move_to(tx, ty); ctx.curve_to(mx, my, ex, ey, ex, ey); ctx.stroke()
    for dx in (-0.03, 0.03, 0.0):
        ctx.new_path(); ctx.arc(tx + dx * s, ty + s * 0.045 + abs(dx) * s * 0.5, s * 0.028, 0, 2 * math.pi)
        grad_fill(ctx, hz('7a5230'), tx + dx * s, ty + s * 0.05, s * 0.03, lw=max(1.5, s * 0.006))

def jungle_tree(ctx, x, y, s, haze=0.0, seed=1):
    hz = lambda h: hx_(mixc(h, 'd8f0ee', haze))
    rnd = random.Random(seed)
    ctx.new_path(); ctx.move_to(x - s * 0.09, y)
    ctx.curve_to(x - s * 0.05, y - s * 0.4, x - s * 0.07, y - s * 0.6, x - s * 0.04, y - s * 0.78)
    ctx.line_to(x + s * 0.05, y - s * 0.78); ctx.curve_to(x + s * 0.07, y - s * 0.55, x + s * 0.05, y - s * 0.35, x + s * 0.1, y); ctx.close_path()
    grad_fill(ctx, hz('8d6446'), x, y - s * 0.4, s * 0.3, lw=max(2, s * 0.01))
    for k in range(9):
        dx, dy, r = rnd.uniform(-0.38, 0.38), rnd.uniform(-1.05, -0.75), rnd.uniform(0.16, 0.24)
        ctx.new_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
        grad_fill(ctx, hz(['2f8a4a', '3a9d55', '277a40'][k % 3]), x + dx * s, y + dy * s, r * s, lw=max(2, s * 0.01), rim='eaffb0')
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        vx = x + rnd.uniform(-0.3, 0.3) * s; vy = y - s * 0.75; L_ = s * rnd.uniform(0.25, 0.45)
        ctx.set_source_rgba(*mixc('3f7d3a', 'd8f0ee', haze)); ctx.set_line_width(max(2, s * 0.012))
        ctx.new_path(); ctx.move_to(vx, vy); ctx.curve_to(vx + s * 0.03, vy + L_ * 0.4, vx - s * 0.03, vy + L_ * 0.7, vx, vy + L_); ctx.stroke()

def big_tree(ctx, x, y):
    """Rory's big shady tree (trunk + roots; canopy mostly above the frame)."""
    ctx.new_path(); ctx.move_to(x - 190, y + 10)
    ctx.curve_to(x - 120, y - 20, x - 95, y - 60, x - 90, y - 160)
    ctx.curve_to(x - 80, y - 400, x - 110, y - 600, x - 70, y - 760)
    ctx.line_to(x + 90, y - 760)
    ctx.curve_to(x + 110, y - 600, x + 90, y - 400, x + 95, y - 160)
    ctx.curve_to(x + 100, y - 60, x + 130, y - 20, x + 210, y + 10); ctx.close_path()
    g = cairo.LinearGradient(x - 120, 0, x + 120, 0)
    g.add_color_stop_rgb(0, *hexc('b0805a')[:3]); g.add_color_stop_rgb(0.45, *hexc('9a6b48')[:3]); g.add_color_stop_rgb(1, *hexc('6e4630')[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source_rgba(0.35, 0.22, 0.15, 0.35); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (a, b) in enumerate(((-40, -600), (30, -480), (-20, -330), (45, -250), (-55, -180))):
        ctx.new_path(); ctx.move_to(x + a, y + b); ctx.curve_to(x + a + 8, y + b + 40, x + a - 8, y + b + 80, x + a + 4, y + b + 120); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(x + 10, y - 420); ctx.scale(22, 34); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(0.3, 0.18, 0.12, 0.7); ctx.fill()
    rnd = random.Random(5)
    for k in range(16):
        cx_, cy_, r = x + rnd.uniform(-430, 430), rnd.uniform(-120, 90), rnd.uniform(110, 170)
        ctx.new_path(); ctx.arc(cx_, cy_, r, 0, 2 * math.pi)
        grad_fill(ctx, ['2f8a4a', '3a9d55', '277a40', '45a85e'][k % 4], cx_, cy_, r, lw=5, rim='eaffb0')

def tropical_flower(ctx, x, y, s, col='ff6f91', centre='ffd23f'):
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        g_ellipse(ctx, x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.5, s * 0.5, s * 0.34, col, rot=a, lw=max(1.5, s * 0.06), rim='fff0f5')
    ctx.new_path(); ctx.arc(x, y, s * 0.2, 0, 2 * math.pi); grad_fill(ctx, centre, x, y, s * 0.2, lw=max(1.5, s * 0.05))

def fern(ctx, x, y, s, col='4caf5a', flip=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(flip, 1)
    for a in (-2.4, -1.9, -1.35, -0.8):
        L_ = s * (0.9 if a in (-1.9, -1.35) else 0.75)
        ex, ey = math.cos(a) * L_, math.sin(a) * L_ * 0.8
        ctx.set_source_rgba(*OUT); ctx.set_line_width(max(2, s * 0.02)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(ex * 0.3, ey * 0.9, ex * 0.8, ey * 1.05, ex, ey * 0.7); ctx.stroke()
        for k in range(1, 8):
            u = k / 8
            px = (1 - u) ** 3 * 0 + 3 * (1 - u) ** 2 * u * ex * 0.3 + 3 * (1 - u) * u ** 2 * ex * 0.8 + u ** 3 * ex
            py = 3 * (1 - u) ** 2 * u * ey * 0.9 + 3 * (1 - u) * u ** 2 * ey * 1.05 + u ** 3 * ey * 0.7
            ll = s * 0.16 * (1 - u * 0.6)
            for sg in (-1, 1):
                g_ellipse(ctx, px + sg * ll * 0.4, py - ll * 0.3, ll * 0.55, ll * 0.22, col, rot=sg * 0.9 + a + math.pi / 2, lw=max(1.2, s * 0.01))
    ctx.restore()

def mossy_rock(ctx, x, y, w):
    ctx.new_path(); ctx.move_to(x - w / 2, y)
    ctx.curve_to(x - w * 0.5, y - w * 0.45, x + w * 0.45, y - w * 0.5, x + w / 2, y); ctx.close_path()
    grad_fill(ctx, '9aa0b5', x, y - w * 0.2, w * 0.5, lw=4)
    ctx.new_path(); ctx.move_to(x - w * 0.42, y - w * 0.2)
    ctx.curve_to(x - w * 0.3, y - w * 0.4, x + w * 0.3, y - w * 0.42, x + w * 0.4, y - w * 0.22)
    ctx.curve_to(x + w * 0.2, y - w * 0.28, x - w * 0.2, y - w * 0.27, x - w * 0.42, y - w * 0.2); ctx.close_path()
    grad_fill(ctx, '6cbf5a', x, y - w * 0.3, w * 0.4, lw=3)

ROCKX = 1790
def _make_bg():
    K = 1.5
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * K), int(H * K)); ctx = cairo.Context(surf); ctx.scale(K, K)
    rich_sky(ctx, W, H, top='4fb0e6', mid='a6e0f0', low='fff0c8', sunx=0.8, suny=0.12)
    hill_layer(ctx, W, H, 560, 70, '86c9a8', '6fb596', 41, haze=0.45)
    rnd = random.Random(101)
    for k in range(9):
        x = 80 + k * 230 + rnd.uniform(-40, 40)
        if k % 3 == 1: palm(ctx, x, 640, rnd.uniform(260, 320), haze=0.45, lean=rnd.choice((-0.15, 0.15)))
        else: jungle_tree(ctx, x, 650, rnd.uniform(300, 360), haze=0.45, seed=k + 3)
    hill_layer(ctx, W, H, 690, 35, '74c05e', '5aa84a', 17, haze=0.15, outline=True)
    for (x, s, ln) in ((880, 380, 0.18), (1760, 430, -0.2), (1080, 300, 0.12)): palm(ctx, x, 740, s, lean=ln)
    grass_field(ctx, W, 745, H, seed=41, col='84cc5e', dark='4f9a3a', n=2200)
    big_tree(ctx, TREEX, 790)
    for (x, s, fl) in ((60, 190, 1), (760, 150, -1), (1880, 200, -1), (1020, 130, 1)): fern(ctx, x, 800, s, flip=fl)
    mossy_rock(ctx, ROCKX, 862, 230)
    for i, (x, y, s, c) in enumerate(((150, 930, 26, 'ff6f91'), (820, 985, 24, 'ff9f1c'), (1130, 940, 22, 'c77dff'), (1800, 960, 26, 'ff6f91'),
                                      (980, 1030, 20, 'ffd23f'), (300, 1040, 22, 'ff9f1c'), (1700, 1040, 20, 'c77dff'), (640, 920, 18, 'ffd23f'))):
        tropical_flower(ctx, x, y, s, col=c, centre='fff3b0' if c != 'ffd23f' else 'ff9f1c')
    return surf
BG = None
def backdrop(ctx, T):
    global BG
    if BG is None: BG = _make_bg()
    ctx.save(); ctx.scale(1 / 1.5, 1 / 1.5); ctx.set_source_surface(BG, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
    soft_cloud(ctx, (300 + T * 9) % (W + 500) - 250, 150, 110, 0.9)
    soft_cloud(ctx, (1300 + T * 6) % (W + 500) - 250, 95, 80, 0.85)
    butterfly(ctx, 1000 + math.sin(T * 0.7) * 260, 520 + math.sin(T * 1.3) * 60, 22, T, 'ffd23f', 'ff9f1c')
    butterfly(ctx, 250 + math.sin(T * 0.5 + 2) * 150, 600 + math.sin(T * 1.1 + 1) * 50, 18, T + 0.4, '8ecae6', 'c77dff')

def vines(ctx, T):
    """hanging vines framing the top of the shot."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x, L_, ph) in ((120, 260, 0), (230, 170, 1.3), (1700, 220, 2.1), (1840, 320, 0.6)):
        sw = math.sin(T * 1.2 + ph) * 10
        for lw_, c in ((14, OUT), (9, hexc('4f9a3a'))):
            ctx.set_source_rgba(*c); ctx.set_line_width(lw_)
            ctx.new_path(); ctx.move_to(x, -10); ctx.curve_to(x + 15, L_ * 0.3, x - 15 + sw * 0.5, L_ * 0.7, x + sw, L_); ctx.stroke()
        for k in range(1, 6):
            u = k / 6; vx = x + sw * u; vy = L_ * u
            g_ellipse(ctx, vx + (14 if k % 2 else -14), vy, 18, 9, '52b043', rot=(0.6 if k % 2 else -0.6), lw=2.5)

def title_card(ctx, t, l1, l2, y=150, col='ffd23f', start=0.15):
    k = appear(t, start, 0.6)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, l1, 0, -55, 92, hexc('ffffff')); text(ctx, l2, 0, 55, 116, hexc(col)); ctx.restore()

# ---------------------------------------------------------------- props
def prickly_bush(ctx, T, part='all', shake=0.0):
    x, y = BUSHX, BUSHY
    rnd = random.Random(7)
    blobs = [(-150, -90, 105), (150, -95, 100), (0, -170, 120), (-75, -230, 90), (85, -225, 92), (-10, -70, 125), (-200, -40, 70), (205, -45, 72)]
    if part in ('all', 'back'):
        soft_shadow(ctx, x, y + 4, 280, 30, 0.3)
        for i, (dx, dy, r) in enumerate(blobs):
            sx = math.sin(T * 30 + i) * 5 * shake
            ctx.new_path(); ctx.arc(x + dx + sx, y + dy, r, 0, 2 * math.pi)
            grad_fill(ctx, ['2e6f45', '347a4c', '2a6640'][i % 3], x + dx, y + dy, r, lw=4, rim='c8f0a0')
        ctx.set_source_rgba(*hexc('6b4a30')); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for (a, b, c, d) in ((-180, -60, -40, -230), (170, -70, 40, -240), (-90, -150, 100, -120), (-220, -110, 30, -60)):
            ctx.new_path(); ctx.move_to(x + a, y + b); ctx.curve_to(x + (a + c) / 2, y + b - 60, x + (a + c) / 2 + 30, y + d + 40, x + c, y + d); ctx.stroke()
        for k in range(46):                       # thorns around the outline
            dx, dy, r = blobs[k % len(blobs)]
            a = rnd.uniform(math.pi * 0.95, math.pi * 2.05)
            px, py = x + dx + math.cos(a) * r, y + dy + math.sin(a) * r
            if py > y - 10: continue
            ctx.new_path(); ctx.move_to(px + math.cos(a + 1.57) * 7, py + math.sin(a + 1.57) * 7)
            ctx.line_to(px + math.cos(a) * 18, py + math.sin(a) * 18); ctx.line_to(px - math.cos(a + 1.57) * 7, py - math.sin(a + 1.57) * 7); ctx.close_path()
            ctx.set_source_rgba(*hexc('e9d8b0')); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(2); ctx.stroke()
    if part in ('all', 'front'):
        for i, (dx, dy, r) in enumerate(((-120, -40, 80), (110, -38, 78))):
            ctx.new_path(); ctx.arc(x + dx, y + dy, r, 0, 2 * math.pi)
            grad_fill(ctx, '347a4c', x + dx, y + dy, r, lw=4, rim='c8f0a0')
            for k in range(6):
                a = math.pi * (1.1 + k * 0.16)
                px, py = x + dx + math.cos(a) * r, y + dy + math.sin(a) * r
                ctx.new_path(); ctx.move_to(px + math.cos(a + 1.57) * 6, py + math.sin(a + 1.57) * 6)
                ctx.line_to(px + math.cos(a) * 16, py + math.sin(a) * 16); ctx.line_to(px - math.cos(a + 1.57) * 6, py - math.sin(a + 1.57) * 6); ctx.close_path()
                ctx.set_source_rgba(*hexc('e9d8b0')); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(2); ctx.stroke()

def kite(ctx, x, y, s, rot=0.0, T=0.0, tail=1.0):
    """bright red kite, (x, y) = centre; returns bridle point (where the string ties on) in screen coords."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    pts = [(0, -s * 0.6), (s * 0.42, -s * 0.1), (0, s * 0.6), (-s * 0.42, -s * 0.1)]
    cols = ['e63946', 'ffd23f', 'e63946', 'ffd23f']
    for i in range(4):
        ctx.new_path(); ctx.move_to(0, -s * 0.1); ctx.line_to(*pts[i]); ctx.line_to(*pts[(i + 1) % 4]); ctx.close_path()
        ctx.set_source_rgba(*mixc(cols[i], 'ffffff', 0.15 if i < 2 else 0.0)); ctx.fill()
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.set_source_rgba(*OUT); ctx.set_line_width(max(3, s * 0.03)); ctx.stroke()
    ctx.set_line_width(max(2, s * 0.018))
    ctx.new_path(); ctx.move_to(*pts[0]); ctx.line_to(*pts[2]); ctx.move_to(*pts[1]); ctx.line_to(*pts[3]); ctx.stroke()
    if tail > 0:                                   # wavy tail with little bows
        n = 5; prev = (0, s * 0.6)
        ctx.set_source_rgba(*OUT); ctx.set_line_width(max(2, s * 0.02))
        tp = []
        for k in range(1, n + 1):
            px = math.sin(T * 5 + k * 0.9) * s * 0.12 * k / n; py = s * 0.6 + k * s * 0.22 * tail
            tp.append((px, py))
        ctx.new_path(); ctx.move_to(*prev)
        for p in tp: ctx.line_to(*p)
        ctx.stroke()
        for k, (px, py) in enumerate(tp):
            c = ['3a86ff', '52b043', 'ff9f1c', 'c77dff', '3a86ff'][k]
            for sg in (-1, 1):
                ctx.new_path(); ctx.move_to(px, py); ctx.line_to(px + sg * s * 0.1, py - s * 0.05); ctx.line_to(px + sg * s * 0.1, py + s * 0.05); ctx.close_path()
                ctx.set_source_rgba(*hexc(c)); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(2); ctx.stroke()
    ctx.restore()
    return (x - math.sin(rot) * s * 0.05, y + math.cos(rot) * s * 0.05)

def string_line(ctx, x0, y0, x1, y1, sag=40):
    ctx.set_source_rgba(1, 1, 1, 0.95); ctx.set_line_width(3)
    ctx.new_path(); ctx.move_to(x0, y0)
    ctx.curve_to(lerp(x0, x1, 0.35), lerp(y0, y1, 0.35) + sag, lerp(x0, x1, 0.7), lerp(y0, y1, 0.7) + sag * 0.6, x1, y1); ctx.stroke()

def tangle(ctx, T, amount=1.0):
    """white string looped around the bush branches."""
    if amount <= 0.02: return
    ctx.set_source_rgba(1, 1, 1, 0.95 * amount); ctx.set_line_width(3.5)
    x, y = BUSHX, BUSHY - 170
    ctx.new_path(); ctx.move_to(x - 160, y + 30)
    for k in range(7):
        a = k * 1.9
        ctx.curve_to(x - 140 + k * 40, y - 70 * amount + math.sin(a) * 30, x - 110 + k * 40, y + 70 * amount, x - 100 + k * 45, y + math.cos(a) * 30 * amount)
    ctx.stroke()

def strawberry_r(ctx, x, y, r, k=1.0):
    """big shaded strawberry; k = how much is left (eaten from the bottom up); leaves stay."""
    if k > 0.03:
        ctx.save()
        ctx.new_path(); ctx.rectangle(x - r * 1.5, y - r * 1.2, r * 3, r * 0.5 + r * 1.9 * k); ctx.clip()
        ctx.new_path(); ctx.move_to(x - r, y - r * 0.5)
        ctx.curve_to(x - r, y + r * 0.4, x - r * 0.2, y + r * 1.1, x, y + r * 1.2)
        ctx.curve_to(x + r * 0.2, y + r * 1.1, x + r, y + r * 0.4, x + r, y - r * 0.5)
        ctx.curve_to(x + r * 0.5, y - r * 0.9, x - r * 0.5, y - r * 0.9, x - r, y - r * 0.5); ctx.close_path()
        grad_fill(ctx, 'e63946', x, y, r, lw=max(3, r * 0.05), rim='ffd0d0')
        for dx, dy in [(-0.5, -0.1), (0, 0), (0.5, -0.1), (-0.25, 0.45), (0.25, 0.45), (0, 0.85), (-0.6, 0.3), (0.6, 0.3)]:
            ellipse(ctx, x + dx * r, y + dy * r, r * 0.05, r * 0.08, hexc('ffe8a3'), False)
        if k < 0.98:                              # bitten edge
            ey = y - r * 0.7 + r * 1.9 * k
            for i in range(6):
                circle(ctx, x - r + i * r * 0.4, ey + r * 0.02, r * 0.16, hexc('ffffff', 0.0), False)
        ctx.restore()
        if k < 0.98:
            ey = y - r * 0.7 + r * 1.9 * k
            ctx.set_source_rgba(*hexc('ffb3b3')); ctx.set_line_width(max(3, r * 0.05))
            wl = r * (1.0 if k > 0.55 else 0.9 * max(0.2, k / 0.55))
            ctx.new_path(); ctx.move_to(x - wl, ey)
            for i in range(5): ctx.curve_to(x - wl + (i + 0.3) * wl * 0.4, ey + r * 0.12, x - wl + (i + 0.7) * wl * 0.4, ey + r * 0.12, x - wl + (i + 1) * wl * 0.4, ey)
            ctx.stroke()
    for i in range(5):
        a = math.pi + i * math.pi / 4
        g_ellipse(ctx, x + math.cos(a) * r * 0.42, y - r * 0.72 + math.sin(a) * r * 0.12, r * 0.32, r * 0.11, '52b043', rot=a, lw=max(2, r * 0.03))
    ctx.set_source_rgba(*OUT); ctx.set_line_width(max(4, r * 0.06)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x, y - r * 0.75); ctx.line_to(x + r * 0.05, y - r * 0.98); ctx.stroke()

def zzz(ctx, x, y, T, a=1.0):
    for i in range(3):
        ph = (T * 0.45 + i / 3) % 1
        al = a * (1 - ph) * min(1, ph * 5)
        if al > 0.01: text(ctx, 'z', x + ph * 90 + math.sin(ph * 6) * 12, y - ph * 170, 40 + ph * 40, hexc('ffffff', al), outline=hexc('3b2a4a', al))

def wind_lines(ctx, x, y, t, a=1.0, n=4, L_=260):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ph = (t * 1.6 + i / n) % 1
        xx = x + ph * 500; yy = y + i * 45
        ctx.set_source_rgba(1, 1, 1, a * 0.8 * math.sin(ph * math.pi)); ctx.set_line_width(7)
        ctx.new_path(); ctx.move_to(xx, yy); ctx.curve_to(xx + L_ * 0.4, yy - 20, xx + L_ * 0.7, yy + 20, xx + L_, yy - 10)
        ctx.arc(xx + L_, yy - 30, 20, math.pi / 2, math.pi * 2); ctx.stroke()

# ---------------------------------------------------------------- characters (original)
def rory(ctx, x, y, s, t, face=1, look=(0.3, -0.1), mouth=0.12, blink=False, sleep=False, arms=(0.3, 0.3), surprise=False,
         sad=False, reach=0.0, laugh=False):
    """Rory the Lion Cub (original). x,y = feet; s = height. arms = (back, front) raise 0..1; reach = front paw stretches out."""
    soft_shadow(ctx, x, y + s * 0.01, s * 0.38, s * 0.07)
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    if sleep: breath = 1 + 0.02 * math.sin(t * 2.2); ctx.scale(1, breath)
    gold, cream, mane, mane2, dk = 'f2b33d', 'fff0cc', 'd9822b', 'b8651f', '7a3b2e'
    sw = math.sin(t * 2.0) * s * 0.03
    ctx.new_path(); ctx.move_to(-s * 0.15, -s * 0.12)                           # tail with a tuft
    ctx.curve_to(-s * 0.45, -s * 0.05, -s * 0.6 + sw, -s * 0.2, -s * 0.55 + sw, -s * 0.45)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.055); ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc(gold)); ctx.set_line_width(s * 0.035); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(-s * 0.55 + sw, -s * 0.5); ctx.rotate(0.4); ctx.scale(s * 0.055, s * 0.08); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    grad_fill(ctx, mane, -s * 0.55 + sw, -s * 0.5, s * 0.08, lw=s * 0.012)
    for sgn in (-1, 1):                                                          # feet
        g_ellipse(ctx, sgn * s * 0.13, -s * 0.045, s * 0.13, s * 0.06, gold)
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.008)
        for k in (-1, 1):
            ctx.new_path(); ctx.move_to(sgn * s * 0.13 + (0.1 * sgn + k * 0.03) * s, -s * 0.07); ctx.line_to(sgn * s * 0.13 + (0.1 * sgn + k * 0.03) * s, -s * 0.03); ctx.stroke()
    g_ellipse(ctx, 0, -s * 0.3, s * 0.24, s * 0.27, gold, rim='ffe29a')                # body
    g_ellipse(ctx, s * 0.01, -s * 0.26, s * 0.14, s * 0.17, cream, outline=False)
    for i, sgn in enumerate((-1, 1)):                                           # arms
        up = arms[i]
        ang = sgn * (0.3 + up * 2.3)
        ln_ = 0.11 + (reach * 0.1 if sgn == 1 else 0)
        if sgn == 1 and reach > 0: ang = lerp(ang, -1.6, reach)
        ctx.save(); ctx.translate(sgn * s * 0.19, -s * 0.42); ctx.rotate(ang)
        g_ellipse(ctx, 0, s * ln_ * 0.85, s * 0.06, s * ln_, gold)
        g_ellipse(ctx, 0, s * ln_ * 1.75, s * 0.055, s * 0.045, cream); ctx.restore()
    hx, hy = 0, -s * 0.69
    ctx.save(); ctx.translate(hx, hy)
    if sleep: ctx.rotate(0.2)
    for k in range(14):                                                         # fluffy mane
        a = k * 2 * math.pi / 14 + 0.1
        ctx.new_path(); ctx.arc(math.cos(a) * s * 0.225, math.sin(a) * s * 0.21, s * 0.085, 0, 2 * math.pi)
        grad_fill(ctx, mane if k % 2 else mane2, math.cos(a) * s * 0.225, math.sin(a) * s * 0.21, s * 0.085, lw=s * 0.011, rim='ffd08a')
    for sgn in (-1, 1):                                                         # ears
        ctx.new_path(); ctx.arc(sgn * s * 0.15, -s * 0.15, s * 0.062, 0, 2 * math.pi); grad_fill(ctx, gold, sgn * s * 0.15, -s * 0.15, s * 0.062, lw=s * 0.011)
        ctx.new_path(); ctx.arc(sgn * s * 0.15, -s * 0.145, s * 0.034, 0, 2 * math.pi); grad_fill(ctx, 'f7a8a0', sgn * s * 0.15, -s * 0.145, s * 0.034, outline=False)
    g_ellipse(ctx, 0, 0, s * 0.2, s * 0.185, gold, rim='ffe29a')
    for k in (-1, 0, 1):                                                        # little fringe tuft
        ctx.new_path(); ctx.arc(k * s * 0.04, -s * 0.18 - (0.015 if k == 0 else 0) * s, s * 0.035, 0, 2 * math.pi)
        grad_fill(ctx, mane, k * s * 0.04, -s * 0.18, s * 0.035, lw=s * 0.009)
    for sgn in (-1, 1): g_ellipse(ctx, sgn * s * 0.05, s * 0.075, s * 0.07, s * 0.055, cream, outline=False)
    blush(ctx, -s * 0.13, s * 0.05, s * 0.05); blush(ctx, s * 0.13, s * 0.05, s * 0.05)
    for sgn in (-1, 1):
        if laugh:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.016); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path()
            ctx.arc(sgn * s * 0.08, -s * 0.02, s * 0.035, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        else:
            big_eye(ctx, sgn * s * 0.08, -s * 0.035, s * 0.85, iris='b8742a', look=look, blink=blink or sleep, wide=1.25 if surprise else 1.0)
        if sad:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.014); ctx.new_path()
            ctx.move_to(sgn * s * 0.04, -s * 0.11); ctx.line_to(sgn * s * 0.12, -s * 0.125 + s * 0.025); ctx.stroke()
        elif surprise:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.014); ctx.new_path()
            ctx.arc(sgn * s * 0.08, -s * 0.115, s * 0.04, math.pi * 1.2, math.pi * 1.8); ctx.stroke()
    ctx.new_path(); ctx.move_to(-s * 0.035, s * 0.04); ctx.line_to(s * 0.035, s * 0.04)         # nose
    ctx.curve_to(s * 0.03, s * 0.07, s * 0.01, s * 0.075, 0, s * 0.078); ctx.curve_to(-s * 0.01, s * 0.075, -s * 0.03, s * 0.07, -s * 0.035, s * 0.04); ctx.close_path()
    grad_fill(ctx, dk, 0, s * 0.055, s * 0.035, lw=s * 0.008)
    for sgn in (-1, 1):
        for k in range(3): circle(ctx, sgn * (s * 0.045 + k * s * 0.02), s * 0.085 + (k % 2) * s * 0.012, s * 0.006, hexc('8a5a3c'), False)
    if sad:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.013); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.arc(0, s * 0.15, s * 0.04, math.pi * 1.2, math.pi * 1.8); ctx.stroke()
    elif mouth > 0.2 or laugh: open_mouth(ctx, 0, s * 0.1, s * 0.75, max(mouth, 0.7 if laugh else 0))
    else:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.012); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(0, s * 0.078); ctx.line_to(0, s * 0.095); ctx.stroke()
        for sgn in (-1, 1):
            ctx.new_path(); ctx.arc(sgn * s * 0.025, s * 0.095, s * 0.025, 0.3 if sgn > 0 else math.pi * 0.5, math.pi * 0.5 if sgn > 0 else math.pi - 0.3); ctx.stroke()
    ctx.restore()
    ctx.restore()

def mimi(ctx, x, y, s, t, face=1, look=(0.3, -0.1), mouth=0.12, blink=False, arms=0.2, run=0.0, surprise=False, belly=1.0, laugh=False, hug=False, tail=True):
    """Mimi the Mouse (original): grey, big round pink ears, pink bow. x,y = feet; s = height."""
    bob = abs(math.sin(t * 16)) * s * 0.05 * run
    soft_shadow(ctx, x, y + s * 0.01, s * 0.3, s * 0.06)
    ctx.save(); ctx.translate(x, y - bob); ctx.scale(face, 1)
    fur, lt, pink = 'b3adc4', 'f3f0f8', 'f7a6bc'
    sw = math.sin(t * 3) * s * 0.05
    if tail: ctx.new_path(); ctx.move_to(-s * 0.15, -s * 0.12)                           # curly tail
    if tail:
        ctx.curve_to(-s * 0.5, -s * 0.05, -s * 0.7 + sw, -s * 0.2, -s * 0.62 + sw, -s * 0.42)
        ctx.curve_to(-s * 0.58 + sw, -s * 0.52, -s * 0.46 + sw, -s * 0.5, -s * 0.48 + sw, -s * 0.42)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.05); ctx.stroke_preserve()
        ctx.set_source_rgba(*hexc(pink)); ctx.set_line_width(s * 0.028); ctx.stroke()
    for i, sgn in enumerate((-1, 1)):
        ph = math.sin(t * 16 + i * math.pi) * s * 0.05 * run
        g_ellipse(ctx, sgn * s * 0.1 + ph, -s * 0.035, s * 0.1, s * 0.045, pink)
    g_ellipse(ctx, 0, -s * 0.28, s * 0.2 * belly, s * 0.25, fur, rim='ffffff')
    g_ellipse(ctx, s * 0.01, -s * 0.25, s * 0.12 * belly, s * 0.16, lt, outline=False)
    for sgn in (-1, 1):
        if hug: ang = sgn * 1.4
        else: ang = sgn * (0.35 + arms * 2.2)
        ctx.save(); ctx.translate(sgn * s * 0.16, -s * 0.38); ctx.rotate(ang)
        g_ellipse(ctx, 0, s * 0.07, s * 0.045, s * 0.09, fur); g_ellipse(ctx, 0, s * 0.15, s * 0.04, s * 0.033, pink); ctx.restore()
    hx, hy = 0, -s * 0.66
    for sgn in (-1, 1):                                                         # big round ears
        ctx.new_path(); ctx.arc(hx + sgn * s * 0.19, hy - s * 0.15, s * 0.15, 0, 2 * math.pi); grad_fill(ctx, fur, hx + sgn * s * 0.19, hy - s * 0.15, s * 0.15, lw=s * 0.014, rim='ffffff')
        ctx.new_path(); ctx.arc(hx + sgn * s * 0.19, hy - s * 0.14, s * 0.095, 0, 2 * math.pi); grad_fill(ctx, pink, hx + sgn * s * 0.19, hy - s * 0.14, s * 0.095, outline=False)
    g_ellipse(ctx, hx, hy, s * 0.2, s * 0.18, fur, rim='ffffff')
    g_ellipse(ctx, hx, hy + s * 0.07, s * 0.1, s * 0.065, lt, outline=False)
    bx_, by_ = hx + s * 0.2, hy - s * 0.27                                       # pink bow on the ear
    for sg in (-1, 1):
        ctx.new_path(); ctx.move_to(bx_, by_); ctx.line_to(bx_ + sg * s * 0.08, by_ - s * 0.05); ctx.line_to(bx_ + sg * s * 0.08, by_ + s * 0.05); ctx.close_path()
        grad_fill(ctx, 'ff5d8f', bx_ + sg * s * 0.04, by_, s * 0.05, lw=s * 0.01)
    ctx.new_path(); ctx.arc(bx_, by_, s * 0.022, 0, 2 * math.pi); grad_fill(ctx, 'ff5d8f', bx_, by_, s * 0.02, lw=s * 0.008)
    blush(ctx, hx - s * 0.12, hy + s * 0.05, s * 0.045); blush(ctx, hx + s * 0.12, hy + s * 0.05, s * 0.045)
    for sgn in (-1, 1):
        if laugh:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.02); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path()
            ctx.arc(hx + sgn * s * 0.075, hy - s * 0.01, s * 0.035, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        else:
            big_eye(ctx, hx + sgn * s * 0.075, hy - s * 0.02, s * 0.9, iris='3b2a1a', look=look, blink=blink, wide=1.25 if surprise else 1.0)
    ctx.new_path(); ctx.arc(hx, hy + s * 0.05, s * 0.028, 0, 2 * math.pi); grad_fill(ctx, 'ff7aa2', hx, hy + s * 0.05, s * 0.028, lw=s * 0.008)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.008); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sgn in (-1, 1):
        for k in (-1, 1):
            ctx.new_path(); ctx.move_to(hx + sgn * s * 0.05, hy + s * 0.06); ctx.line_to(hx + sgn * s * 0.19, hy + s * 0.06 + k * s * 0.03); ctx.stroke()
    if mouth > 0.2 or laugh: open_mouth(ctx, hx, hy + s * 0.1, s * 0.75, max(mouth, 0.7 if laugh else 0))
    else:
        ctx.set_line_width(s * 0.014); ctx.new_path(); ctx.arc(hx, hy + s * 0.08, s * 0.035, 0.4, math.pi - 0.4); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- scenes
RS, MS = 430, 170           # Rory / Mimi heights
def s_title(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.12, 1.0, ease(t / sc.dur)), W / 2, lerp(600, 540, ease(t / sc.dur)))
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    kx, ky = 1150 + math.sin(T * 0.9) * 50, 420 + math.sin(T * 1.4) * 25
    bp = kite(ctx, kx, ky, 120, rot=math.sin(T * 1.2) * 0.15, T=T)
    rx = 760
    string_line(ctx, rx + 95, GY - RS * 0.62, bp[0], bp[1] + 60, sag=60)
    rory(ctx, rx, GY - hop(T, 20, 5), RS, T, look=(0.5, -0.5), mouth=0.6, arms=(0.9 + 0.1 * math.sin(T * 7), 0.75), blink=blink(T))
    mimi(ctx, ROCKX, GY - 80 - hop(T, 18, 6), MS, T, face=-1, look=(-0.4, -0.3), mouth=0.6, arms=0.8 + 0.2 * math.sin(T * 8), blink=blink(T, 1.7))
    ctx.restore()
    vines(ctx, T)
    title_card(ctx, t, "Rory and the", "TINY MOUSE!")

def nap_pose(ctx, T, t, sc=None, m=0.12, awake=False, **kw):
    rory(ctx, TREEX + 190, GY, RS, T, face=1, sleep=not awake, mouth=m, arms=(0.15, 0.15), **kw)

def s_nap(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.0, 1.22, ease(t / sc.dur)), 700, 560)
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    nap_pose(ctx, T, t)
    zzz(ctx, TREEX + 280, GY - RS * 0.85, T)
    ctx.restore()
    vines(ctx, T)

def s_mimi(ctx, W_, H_, t, sc, T):
    l1, l2, l3 = ls(sc, 1), ls(sc, 2), ls(sc, 3)
    snz = l3 + (le(sc, 3) - l3) * 0.78                 # sneeze moment
    z = 1.12 if t < l2 else lerp(1.12, 1.3, ease((t - l2) / 1.0))
    ctx.save(); cam(ctx, z, lerp(900, 720, ease(t / l2)) if t < l2 else 720, 580)
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    nose = (TREEX + 190 + 10, GY - RS * 0.69 + RS * 0.06)
    ticklish = l2 < t < snz
    jerk = 0
    if snz < t < snz + 0.4: jerk = math.sin((t - snz) / 0.4 * math.pi) * 14
    ctx.save(); ctx.translate(-jerk, 0)
    nap_pose(ctx, T, t, awake=t > snz, m=0.9 if snz - 0.15 < t < snz + 0.35 else (0.12 if t < snz else 0.35),
             surprise=t > snz, blink=ticklish and (T % 0.5 < 0.25))
    ctx.restore()
    if t < snz: zzz(ctx, TREEX + 280, GY - RS * 0.85, T, a=1.0 if t < l2 else 0.0)
    # Mimi's path: scurry in from the right, hop up and across Rory's nose, land on his knee... then the sneeze puffs her onto the grass
    top = (TREEX + 215, GY - RS * 0.69 - RS * 0.29)      # top of Rory's (tilted) mane
    if t < l2 + 0.3:
        u = ease(clamp(t / (l2 + 0.3)))
        mx = lerp(1980, nose[0] + 170, u); my = GY
        mimi(ctx, mx, my, MS, T, face=-1, look=(-0.5, 0.2), mouth=0.35, run=1.0 if u < 1 else 0.0, blink=blink(T, 0.8))
    elif t < snz:
        u = clamp((t - l2 - 0.3) / 1.0)
        mx = lerp(nose[0] + 170, top[0], ease(u)); my = lerp(GY, top[1], ease(u)) - math.sin(u * math.pi) * 120
        on_top = u >= 1
        mimi(ctx, mx, my, MS * 0.85, T, face=-1, look=(-0.3, 0.8) if on_top else (-0.5, -0.4), mouth=0.5, run=0.0 if on_top else 1.0,
             blink=False, tail=not on_top, laugh=on_top and T % 1.2 < 0.6)
        if on_top:                                         # her tail dangles down and tickles his nose
            wig = math.sin(T * 9) * 14
            ex, ey = nose[0] + 8 + wig, nose[1] - 2
            sx_, sy_ = mx + MS * 0.1, my - MS * 0.08
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for lw_, c in ((MS * 0.05, OUT), (MS * 0.028, hexc('f7a6bc'))):
                ctx.set_source_rgba(*c); ctx.set_line_width(lw_)
                ctx.new_path(); ctx.move_to(sx_, sy_); ctx.curve_to(sx_ + 60, sy_ + 30, ex + 50 - wig, ey - 90, ex, ey); ctx.stroke()
    else:
        u = clamp((t - snz) / 0.9)
        mx = lerp(top[0], nose[0] + 480, ease(u)); my = lerp(top[1], GY, u) - math.sin(u * math.pi) * 160
        ctx.save(); ctx.translate(mx, my - MS * 0.4); ctx.rotate(u * math.pi * 2 if u < 1 else 0); ctx.translate(-mx, -(my - MS * 0.4))
        mimi(ctx, mx, my, MS, T, face=-1, look=(-0.5, -0.2), mouth=0.7, surprise=True, arms=0.9)
        ctx.restore()
    if snz < t < snz + 0.8:
        k = (t - snz) / 0.8
        for i in range(5):
            a = -0.5 + i * 0.25
            ctx.set_source_rgba(1, 1, 1, 0.9 * (1 - k)); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            r0 = 60 + k * 260
            ctx.new_path(); ctx.move_to(nose[0] + math.cos(a) * r0, nose[1] + math.sin(a) * r0); ctx.line_to(nose[0] + math.cos(a) * (r0 + 80), nose[1] + math.sin(a) * (r0 + 80)); ctx.stroke()
    ctx.restore()
    vines(ctx, T)
    pop_word(ctx, "scurry! scurry!", 1250, 330, t, l1 + 0.05, size=84, color='ffffff', life=1.8, rot=0.05)
    pop_word(ctx, "tickle tickle!", 760, 200, t, l3 - 0.2, size=90, color='ffb3c6', life=1.8, rot=-0.05)
    pop_word(ctx, "ACHOO!", 980, 250, t, snz, size=170, color='ffd23f', life=1.5, rot=0.06)

def s_sorry(ctx, W_, H_, t, sc, T):
    l4 = ls(sc, 4)
    ctx.save(); cam(ctx, lerp(1.25, 1.15, ease(t / 3)), 900, 580)
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    laughing = ls(sc, 1) - 0.1 < t < ls(sc, 1) + 0.9
    nap_pose(ctx, T, t, awake=True, m=mouth(sc, t, 'R'), look=(0.6, 0.1), blink=blink(T), laugh=laughing)
    u = ease(clamp((t - l4 - 0.6) / 1.6))
    mx = lerp(1020, 1900, u)
    mimi(ctx, mx, GY, MS, T, face=-1 if u <= 0 else 1, look=(-0.5, -0.4), mouth=mouth(sc, t, 'M'), run=1.0 if 0 < u < 1 else 0.0,
         arms=0.8 if ls(sc, 2) < t < le(sc, 2) else 0.25, blink=blink(T, 1.1), surprise=ls(sc, 3) < t < le(sc, 3) + 0.4)
    ctx.restore()
    vines(ctx, T)
    pop_word(ctx, "sorry!", 1100, 330, t, ls(sc, 0) + 0.3, size=80, color='ffffff', life=1.5, rot=0.05)
    pop_word(ctx, "HA HA!", 650, 270, t, ls(sc, 1) + 0.05, size=110, color='ffd23f', life=1.4, rot=-0.06)
    pop_word(ctx, "tiny?", 1050, 300, t, ls(sc, 3) + 0.9, size=90, color='ffb3c6', life=1.6, rot=0.06)

KITE_HI = lambda T: (1180 + math.sin(T * 0.9) * 60, 260 + math.sin(T * 1.4) * 30)
def s_kite(ctx, W_, H_, t, sc, T):
    l2, l3 = ls(sc, 2), ls(sc, 3)
    rx = 620
    ctx.save(); cam(ctx, 1.0, W / 2, H / 2)
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    up = ease(clamp((t - 0.3) / 2.5))
    hi = KITE_HI(T)
    start = (rx + 160, GY - 260)
    if t < l2 + 0.6:
        kx, ky = lerp(start[0], hi[0], up), lerp(start[1], hi[1], up); rot = math.sin(T * 1.3) * 0.15
    else:
        d = ease(clamp((t - l2 - 0.6) / max(0.8, (l3 + 0.8) - (l2 + 0.6))))
        kx = lerp(hi[0], BUSHX + 30, d) + math.sin(d * math.pi * 2) * 120; ky = lerp(hi[1], BUSHY - 290, d); rot = math.sin(d * 9) * 0.5 * (1 - d) + 0.35 * d
    paw = (rx + 105, GY - RS * 0.6)
    landed = t > l3 + 0.8
    bp = kite(ctx, kx, ky, 120, rot=rot, T=T, tail=0.6 if landed else 1.0)
    if landed:
        tangle(ctx, T, ease(clamp((t - l3 - 0.8) / 0.4)))
        string_line(ctx, paw[0], paw[1], BUSHX - 160, BUSHY - 140, sag=80)
    else:
        string_line(ctx, paw[0], paw[1], bp[0], bp[1] + 60, sag=60 * (1 - up) + 30)
    worried = t > l2 + 0.6
    rory(ctx, rx, GY - (hop(T, 18, 6) if ls(sc, 1) < t < l2 else 0), RS, T, look=(0.6, -0.6) if not landed else (0.7, 0.1),
         mouth=mouth(sc, t, 'R'), arms=(0.7, 0.8), blink=blink(T), surprise=worried)
    ctx.restore()
    if l2 - 0.1 < t < l3 + 1.0: wind_lines(ctx, 200, 280, t, a=clamp((t - l2 + 0.1) * 2))
    vines(ctx, T)
    pop_word(ctx, "UP! UP!", 1100, 480, t, ls(sc, 1) + 0.3, size=100, color='ffd23f', life=1.8)
    pop_word(ctx, "WHOOSH!", 700, 220, t, l2 + 0.5, size=130, color='ffffff', life=1.6, rot=-0.06)
    pop_word(ctx, "oh no!", 1500, 360, t, l3 + 1.0, size=100, color='ffb3c6', life=1.6, rot=0.06)

def kite_stuck(ctx, T, amount=1.0):
    kite(ctx, BUSHX + 30, BUSHY - 290, 120, rot=0.35, T=T * 0.2, tail=0.6)
    tangle(ctx, T, amount)

def s_stuck(ctx, W_, H_, t, sc, T):
    l1, l2 = ls(sc, 1), ls(sc, 2)
    ctx.save(); cam(ctx, lerp(1.1, 1.2, ease(t / sc.dur)), 1200, 560)
    backdrop(ctx, T)
    walk = ease(clamp(t / 1.5))
    rx = lerp(700, 1040, walk)
    shake = 1.0 if 0.6 < t - 1.5 < 2.5 else 0.0
    prickly_bush(ctx, T, shake=shake * 0.6)
    kite_stuck(ctx, T)
    tries = 1.5 < t < l2
    rory(ctx, rx, GY - (hop(T, 8, 9) if 0 < walk < 1 else 0), RS, T, look=(0.7, -0.3), mouth=mouth(sc, t, 'R'),
         arms=(0.2, 0.3), reach=(0.6 + 0.3 * math.sin(T * 5)) if tries else 0.0, sad=t > l2, blink=blink(T))
    ctx.restore()
    vines(ctx, T)
    pop_word(ctx, "reach...", 1300, 330, t, ls(sc, 0) + 0.8, size=90, color='ffffff', life=1.6)
    pop_word(ctx, "too big!", 900, 260, t, l1 + 1.5, size=100, color='ffb3c6', life=1.8, rot=-0.05)

def s_question(ctx, W_, H_, t, sc, T):
    ans = ls(sc, 1)
    ctx.save(); cam(ctx, lerp(1.2, 1.3, ease(t / sc.dur)), 1250, 580)
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    kite_stuck(ctx, T)
    rory(ctx, 1040, GY, RS, T, look=(-0.4, -0.7) if t < ans else (0.7, 0.0), sad=t < ans, surprise=t > ans, blink=blink(T))
    if t > ans - 0.2:                                  # Mimi peeks out from behind the rock
        u = ease(clamp((t - ans + 0.2) / 0.8))
        mimi(ctx, lerp(1990, ROCKX, u), GY - 80, MS, T, face=-1, look=(-0.6, -0.2), mouth=0.5, arms=0.8, blink=blink(T, 1.4))
    ctx.restore()
    if ls(sc, 0) + 0.5 < t < ans:
        for i in range(3):
            ph = (T * 0.7 + i * 0.33) % 1
            text(ctx, "?", 170 + i * 170, 420 - ph * 160, 120 + i * 10, hexc('ffd23f', 1 - ph), outline=hexc('3b2a4a', 1 - ph))
    if t > ans:
        for i in range(8):
            a = i * math.pi / 4 + T; sparkle(ctx, 1500 + math.cos(a) * 160, 430 + math.sin(a) * 100, 26)
    pop_word(ctx, "SOMEONE SMALL!", W / 2, 180, t, ans + 0.3, size=120, color='ffd23f', life=2.4, rot=-0.03)

def s_help(ctx, W_, H_, t, sc, T):
    l1, l2, l3, l4 = ls(sc, 1), ls(sc, 2), ls(sc, 3), ls(sc, 4)
    free = l4 - 0.2
    z = lerp(1.15, 1.35, ease((t - l1) / 1.5)) if t < free else lerp(1.35, 1.0, ease((t - free) / 1.4))
    cy = 560 if t < free else lerp(560, 540, ease((t - free) / 1.4))
    ctx.save(); cam(ctx, z, 1330, cy)
    backdrop(ctx, T)
    # Mimi runs from the rock to the bush and squeezes in
    if t < l1 + 0.2:
        u = ease(clamp((t - le(sc, 0) + 0.3) / 1.0)); mx = lerp(ROCKX, BUSHX + 240, u); my = GY - 80 * (1 - u) - math.sin(u * math.pi) * 60
        inside = False
    else:
        u = clamp((t - l1 - 0.2) / 1.2); mx = lerp(BUSHX + 240, BUSHX + 70, ease(u)); my = GY - 30 * ease(u); inside = u > 0.5
    shake = 1.0 if l1 < t < free else 0.0
    prickly_bush(ctx, T, part='back', shake=shake * 0.5)
    tang = 1.0 - ease(clamp((t - l2) / max(0.5, free - l2)))
    if t < free:
        kite_stuck(ctx, T, tang)
    else:
        k = ease(clamp((t - free) / 1.6))
        kx = lerp(BUSHX + 30, 1180, k) + math.sin(T * 0.9) * 40 * k; ky = lerp(BUSHY - 290, 280, k) + math.sin(T * 1.4) * 20 * k
        kite(ctx, kx, ky, 120, rot=lerp(0.35, math.sin(T * 1.3) * 0.15, k), T=T)
    if inside and t < free + 0.6:
        mimi(ctx, mx + math.sin(T * 12) * 6, my - math.sin(T * 9) * 6, MS * 0.9, T, face=-1, look=(-0.3, -0.7), mouth=0.4, arms=0.8 + 0.2 * math.sin(T * 14), blink=False)
        prickly_bush(ctx, T, part='front')
    elif t >= free + 0.6:
        prickly_bush(ctx, T, part='front')
        u2 = ease(clamp((t - free - 0.6) / 0.8)); mx2 = lerp(BUSHX + 70, BUSHX + 250, u2)
        mimi(ctx, mx2, GY - math.sin(u2 * math.pi) * 120, MS, T, face=1, look=(-0.5, -0.8), mouth=0.6, arms=0.9, blink=blink(T, 1.4))
    else:
        prickly_bush(ctx, T, part='front')
        mimi(ctx, mx, my, MS, T, face=-1, look=(-0.5, -0.3), mouth=mouth(sc, t, 'M', 0.3), run=1.0 if t > le(sc, 0) - 0.3 else 0.0, arms=0.6, blink=blink(T, 1.4))
    rory(ctx, 900, GY - (hop(T, 24, 7) if t > free + 0.3 else 0), RS, T, look=(0.7, -0.4) if t < free else (0.5, -0.8), mouth=0.6 if t > free else 0.12,
         arms=(0.9, 0.9) if t > free + 0.3 else (0.2, 0.3), surprise=l1 < t < free, blink=blink(T))
    ctx.restore()
    vines(ctx, T)
    pop_word(ctx, "squeeze...", 1450, 320, t, l1 + 0.5, size=90, color='ffffff', life=1.8)
    pop_word(ctx, "wiggle wiggle!", 1200, 260, t, l2 + 0.05, size=90, color='ffb3c6', life=1.6, rot=0.06)
    pop_word(ctx, "tug! tug!", 1550, 380, t, l2 + 1.2, size=90, color='ffd23f', life=1.4, rot=-0.06)
    pop_word(ctx, "FREE!", W / 2, 220, t, free + 0.3, size=160, color='ffd23f', life=2.0)
    if t > free:
        for i in range(8):
            a = i * math.pi / 4 + T; ph = clamp((t - free) / 1.5)
            sparkle(ctx, W / 2 + math.cos(a) * (120 + 200 * ph), 450 + math.sin(a) * (80 + 140 * ph), 28 * (1 - ph * 0.6))

def s_thanks(ctx, W_, H_, t, sc, T):
    rx = 820
    ctx.save(); cam(ctx, lerp(1.0, 1.1, ease(t / sc.dur)), 1100, 540)
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    kx, ky = KITE_HI(T)
    bp = kite(ctx, kx, ky, 120, rot=math.sin(T * 1.3) * 0.15, T=T)
    string_line(ctx, rx + 105, GY - RS * 0.6, bp[0], bp[1] + 60, sag=40)
    rory(ctx, rx, GY - (hop(T, 22, 6) if t < le(sc, 0) else 0), RS, T, look=(0.7, -0.3), mouth=mouth(sc, t, 'R'), arms=(0.8, 0.8), blink=blink(T))
    mimi(ctx, ROCKX, GY - 80 - (hop(T, 14, 7) if ls(sc, 1) < t < le(sc, 1) else 0), MS, T, face=-1, look=(-0.6, -0.3), mouth=mouth(sc, t, 'M'),
         arms=0.9 if ls(sc, 1) < t < le(sc, 1) else 0.3, blink=blink(T, 1.4))
    ctx.restore()
    vines(ctx, T)
    pop_word(ctx, "HOORAY!", 700, 230, t, ls(sc, 0) + 0.1, size=130, color='ffd23f', life=1.6)
    if t > ls(sc, 2):
        for i in range(4):
            ph = ((t * 0.5) + i * 0.25) % 1
            heart(ctx, 1150 + i * 110 + math.sin(t * 3 + i) * 15, 560 - ph * 200, 26, ['ff5d8f', 'ff8fab', 'ffb703', 'ff5d8f'][i], a=1 - ph)

def s_berry(ctx, W_, H_, t, sc, T):
    l1, l2, l3, l4, l5 = ls(sc, 1), ls(sc, 2), ls(sc, 3), ls(sc, 4), ls(sc, 5)
    mx = 1250
    ctx.save(); cam(ctx, lerp(1.2, 1.3, ease(t / sc.dur)), 1050, 600)
    backdrop(ctx, T)
    # Rory carries the strawberry over and sets it down in front of Mimi
    give = ease(clamp(t / 1.6))
    sx = lerp(900, mx - 110, give); sy = lerp(GY - 260, GY - 96, ease(clamp((t - 1.2) / 0.6)))
    eat = ease(clamp((t - l2) / max(0.6, le(sc, 2) - l2 + 0.3)))
    left = 1.0 - eat
    shocked = t > l3 + 0.3
    rory(ctx, 820, GY, RS, T, look=(0.6, 0.3) if not shocked else (0.7, 0.2), mouth=mouth(sc, t, 'R') if not (l3 < t < l4 - 0.1) else 0.8,
         arms=(0.3, 0.75 if t < 1.5 else 0.3), surprise=shocked and t < l5 + 0.3, laugh=t > le(sc, 5) + 0.2, blink=blink(T))
    if t > l4 - 0.3 or left > 0.02:
        pass
    if left > 0.02: strawberry_r(ctx, sx, sy, 90, left)
    elif t < l4 + 1.0:                                  # leaves drop to the grass
        strawberry_r(ctx, sx, lerp(sy, GY - 20, ease(clamp((t - le(sc, 2) - 0.3) / 0.4))), 60, 0.0)
    munching = l2 - 0.1 < t < le(sc, 2) + 0.3
    tummy = 1.0 + 0.35 * ease(clamp((t - l2) / 2.0))
    mimi(ctx, mx, GY, MS, T, face=-1, look=(-0.6, -0.4) if t < l2 else (-0.5, -0.1), mouth=(0.25 + 0.6 * abs(math.sin(T * 12))) if munching else mouth(sc, t, 'M'),
         arms=0.9 if ls(sc, 1) < t < le(sc, 1) else 0.2, surprise=ls(sc, 1) < t < le(sc, 1), belly=tummy, blink=blink(T, 1.4),
         hug=munching, laugh=t > le(sc, 5) + 0.2)
    if t > l5 + 0.4:                                    # happy tummy pat
        k = abs(math.sin(T * 6))
        g_ellipse(ctx, mx + 10, GY - MS * 0.28 - k * 6, 14, 10, 'f7a6bc', lw=2.5)
    ctx.restore()
    vines(ctx, T)
    pop_word(ctx, "WOW!", 1350, 300, t, l1 + 0.05, size=110, color='ffd23f', life=1.4)
    d = le(sc, 2) - l2
    pop_word(ctx, "nibble", 1400, 340, t, l2 + 0.05, size=80, color='ffffff', life=1.0, rot=0.08)
    pop_word(ctx, "nibble", 1150, 300, t, l2 + d * 0.35, size=80, color='ffffff', life=1.0, rot=-0.08)
    pop_word(ctx, "MUNCH!", 1380, 260, t, l2 + d * 0.7, size=120, color='ff5d8f', life=1.2, rot=0.06)
    pop_word(ctx, "GONE!", 1000, 230, t, l3 + 0.6, size=140, color='ffd23f', life=1.6)
    pop_word(ctx, "HA HA HA!", 1050, 250, t, le(sc, 5) + 0.3, size=110, color='ffd23f', life=1.8)

def s_moral(ctx, W_, H_, t, sc, T):
    rx = 820
    ctx.save(); cam(ctx, lerp(1.12, 1.0, ease(t / 3)), 1000, 560)
    backdrop(ctx, T)
    prickly_bush(ctx, T)
    kx, ky = KITE_HI(T); kx -= 60; ky += 170
    bp = kite(ctx, kx, ky, 120, rot=math.sin(T * 1.3) * 0.15, T=T)
    string_line(ctx, rx + 105, GY - RS * 0.6, bp[0], bp[1] + 60, sag=40)
    wave = t > ls(sc, 2) - 0.3
    rory(ctx, rx, GY - hop(T, 16, 5), RS, T, look=(0.5, -0.3), mouth=0.55, arms=((0.7 + 0.3 * math.sin(T * 8)) if wave else 0.5, 0.8), blink=blink(T))
    mimi(ctx, ROCKX, GY - 80 - hop(T, 14, 5.3), MS, T, face=-1, look=(-0.5, -0.3), mouth=mouth(sc, t, 'M', 0.4), arms=(0.7 + 0.3 * math.sin(T * 8 + 1)) if wave else 0.5,
         blink=blink(T, 1.4))
    for i in range(4):
        ph = ((t * 0.5) + i * 0.25) % 1
        heart(ctx, 1100 + i * 110 + math.sin(t * 3 + i) * 15, 600 - ph * 200, 26, ['ff5d8f', 'ff8fab', 'ffb703', 'ff5d8f'][i], a=1 - ph)
    ctx.restore()
    vines(ctx, T)
    k = appear(t, ls(sc, 0) + 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 150); ctx.scale(k, k)
    text(ctx, "Be kind to all,", 0, -50, 96, hexc('ffffff')); text(ctx, "big or small!", 0, 55, 110, hexc('ffd23f')); ctx.restore()

# ---------------------------------------------------------------- words (original)
def S(draw, lines, pad=0.7, **kw):
    sc = Scene(draw, [l for l, w in lines], pad=pad, **kw); sc.who = [w for l, w in lines]; return sc
def ln(s, who='N', pause=0.0): return (L(s, who, pause), who)

scenes = [
    S(s_title, [ln("Rory and the Tiny Mouse!")], pad=1.6),
    S(s_nap, [ln("Deep in the sunny jungle, Rory the lion cub was taking a nap."),
              ln("He was snoozing under his favourite shady tree.")], pad=0.8),
    S(s_mimi, [ln("Along came Mimi the mouse, looking for berries."), ln("Scurry, scurry, scurry!"),
               ln("Oops! Mimi scampered right over Rory's head, and her tail tickled his nose!"), ln("Rory's nose twitched... and he sneezed a great big sneeze!", 'N', 0.5)], pad=1.2),
    S(s_sorry, [ln("Oh! I'm so sorry, Rory! I didn't mean to wake you.", 'M'), ln("Ha ha! That tickled! It's okay, little one.", 'R'),
                ln("Thank you! One day, I will help you too!", 'M'), ln("You? But you're so tiny!", 'R'),
                ln("Rory chuckled, and Mimi scurried home.")], pad=1.4),
    S(s_kite, [ln("That afternoon, Rory flew his bright red kite."), ln("Up, up, up! Look at it go!", 'R'),
               ln("But then, a big gust of wind blew the kite down..."), ln("right into a twisty, prickly bush!")], pad=1.6),
    S(s_stuck, [ln("Rory tried to reach his kite."), ln("Oh no! My paws are too big to fit between the prickly branches.", 'R'),
                ln("The kite was stuck. Poor Rory!")], pad=0.8),
    S(s_question, [ln("Who do you think can help Rory?", 'N', 2.6), ln("Yes! Someone small!")], pad=1.0),
    S(s_help, [ln("Rory! I can help! I'm small enough to fit!", 'M'), ln("Mimi squeezed between the prickly branches..."),
               ln("Wiggle, wiggle... tug, tug..."), ln("and with her tiny paws, she untangled the string!"), ln("The kite was free!", 'N', 0.6)], pad=2.2),
    S(s_thanks, [ln("Hooray! My kite is free! Thank you, Mimi!", 'R'), ln("I told you I could help!", 'M'),
                 ln("You were right. Little friends can be big helpers!", 'R')], pad=1.0),
    S(s_berry, [ln("This is for you. A thank-you strawberry!", 'R'), ln("Wow! It's bigger than me!", 'M'),
                ln("Nibble, nibble, nibble... munch, munch, munch!"), ln("In a blink, the whole strawberry was gone!"),
                ln("Where did it go?", 'R'), ln("Little mouse, big tummy!", 'M')], pad=2.4),
    S(s_moral, [ln("Be kind to everyone, big or small."), ln("Because even the littlest friends can be big helpers!"),
                ln("Bye bye, friends!", 'M')], pad=2.4),
]

# ---------------------------------------------------------------- sound effects (synthesized here)
def whoosh(dur=0.7, v=0.22, seed=1):
    r = np.random.RandomState(seed); n = int(dur * SR); tt = np.arange(n) / SR
    noise = np.convolve(r.uniform(-1, 1, n).astype(np.float32), np.ones(25, dtype=np.float32) / 25, 'same')
    return (noise / (np.abs(noise).max() + 1e-6) * np.sin(np.pi * tt / dur) ** 2 * v).astype(np.float32)
def sneeze(v=0.35, seed=4):
    """soft breathy 'choo' burst: bright noise with a fast attack and short tail (made here)."""
    r = np.random.RandomState(seed); n = int(0.45 * SR); tt = np.arange(n) / SR
    noise = r.uniform(-1, 1, n).astype(np.float32)
    noise = noise - np.convolve(noise, np.ones(6) / 6, 'same')               # brighten (crude high-pass)
    env = np.minimum(1, tt * 80) * np.exp(-tt * 9)
    return (noise / (np.abs(noise).max() + 1e-6) * env * v).astype(np.float32)
def boing(v=0.2):
    tt = np.arange(int(0.35 * SR)) / SR
    f = 220 + 380 * tt / 0.35 + 40 * np.sin(2 * np.pi * 18 * tt)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7) * v).astype(np.float32)
def patter(dur, v=0.06, rate=11, seed=2):
    """tiny running feet."""
    r = np.random.RandomState(seed); n = int(dur * SR); out = np.zeros(n, dtype=np.float32); t = 0.0
    while t < dur:
        L_ = int(0.03 * SR); i = int(t * SR)
        tap = r.uniform(-1, 1, L_) * np.exp(-np.arange(L_) / SR * 160)
        out[i:i + L_] += (tap[:max(0, min(L_, n - i))] * v).astype(np.float32); t += 1 / rate
    return out
def rustle(dur, v=0.1, seed=6):
    r = np.random.RandomState(seed); n = int(dur * SR); tt = np.arange(n) / SR
    noise = np.convolve(r.uniform(-1, 1, n), np.ones(10) / 10, 'same')
    env = (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.5 * tt))) * np.minimum(1, tt * 5) * np.minimum(1, (dur - tt) * 5)
    return (noise / (np.abs(noise).max() + 1e-6) * env * v).astype(np.float32)

def post_sfx(scenes, track):
    def add(sig, T0, v=1.0):
        i = int(T0 * SR); j = min(len(track), i + len(sig))
        if j > i: track[i:j] += sig[:j - i] * v
    add(chime(0.9, 1320), scenes[0].t0 + 0.3)
    m = scenes[2]; snz = ls(m, 3) + (le(m, 3) - ls(m, 3)) * 0.78
    add(patter(ls(m, 2) + 0.3 - ls(m, 1)), m.t0 + ls(m, 1))
    add(sneeze(), m.t0 + snz); add(whoosh(0.8, 0.2, 3), m.t0 + snz + 0.05); add(boing(), m.t0 + snz + 0.85)
    so = scenes[3]; add(patter(1.6, 0.05), so.t0 + ls(so, 4) + 0.6)
    k = scenes[4]; add(whoosh(1.0, 0.15, 5), k.t0 + 0.4); add(whoosh(1.8, 0.3, 7), k.t0 + ls(k, 2) + 0.5); add(rustle(0.8, 0.12), k.t0 + ls(k, 3) + 0.8)
    st = scenes[5]; add(rustle(1.8, 0.1, 8), st.t0 + 2.1)
    q = scenes[6]; add(chime(0.9, 1568), q.t0 + ls(q, 1) + 0.1)
    h = scenes[7]; free = ls(h, 4) - 0.2
    add(patter(1.0), h.t0 + le(h, 0) - 0.3); add(rustle(free - ls(h, 1), 0.12, 9), h.t0 + ls(h, 1))
    add(chime(0.9, 1760), h.t0 + free + 0.3); add(chime(0.9, 2093), h.t0 + free + 0.55); add(whoosh(1.4, 0.2, 11), h.t0 + free)
    b = scenes[9]; add(chime(0.8, 1568, ), b.t0 + ls(b, 3) + 0.6)
    return track

if __name__ == '__main__':
    scenes, track, total = build(scenes, gap=0.3)
    track = post_sfx(scenes, track)
    print("total", round(total, 1))
    for i, sc in enumerate(scenes):
        print(i, round(sc.t0, 1), round(sc.dur, 1), [(round(a, 2), round(b, 2)) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.dirname(ST), exist_ok=True)
        print(still(scenes, W, H, [float(x) for x in sys.argv[2:]], ST))
    elif len(sys.argv) > 1 and sys.argv[1] == 'audio':
        import wave
        from wt import music
        mus = music(total, bpm=98, seed=32, key=60, mood='bounce')
        mix = track[:len(mus)] * 0.95 + mus[:len(track)]
        with wave.open(ST + '_audio.wav', 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Rory_and_the_Tiny_Mouse_Kindness_Story_EN.mp4'),
               bpm=98, seed=32, key=60, mood='bounce')
