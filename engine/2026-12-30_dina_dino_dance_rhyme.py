# WonderTales Kids - Rhyme (long, 16:9) "Dina's Dino Dance!" - words, moves and sound effects written fresh.
# A movement rhyme kids do along with: stomp, clap, tail wiggle, friendly roar, spin, freeze game (the music really stops),
# silly ending: Dina's arms are too short to touch her toes, so Zip the Dragonfly touches them for her.
# New original characters: Dina the Dinosaur, Zip the Dragonfly. Prehistoric fern valley with a waterfall.
# Voices: narrator en_US-hfc_female, Dina en_US-amy, Zip = ryan pitched up. Music: engine music(), mood march.
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import (Scene, build, render, still, chime, SR, FPS, clamp, ease, lerp, appear, hexc, mixc, OUT,
                circle, ellipse, rrect, text, pop_word, sparkle, heart, water_drop)
import cairocffi as cairo
from wt_rich import *

W, H = 1920, 1080
GY = 850
BPM = 104
BEAT = 60 / BPM
BAR = BEAT * 4
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-30')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/a5f9cf35-2728-5d1f-af36-22b6c7e8eb0a/scratchpad/st/dina'

# ---------------------------------------------------------------- voices
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
def my_tts(txt, lang='en', speed=None):
    pause = 0.0
    if '<<' in txt:
        txt, p = txt.split('<<'); pause = float(p.strip('>'))
    if lang == 'en_z':                                     # Zip the Dragonfly: ryan, pitched up
        a = _tts(txt, 'en_m', 0.95); k = 1.25
        a = np.interp(np.arange(0, len(a), k), np.arange(len(a)), a).astype(np.float32)
    else:
        a = _tts(txt, lang, 1.0 if lang == 'en' else 0.97)
    if pause: a = np.concatenate([a, np.zeros(int(pause * SR), dtype=np.float32)])
    return a
import pickle
TTS_CACHE = os.path.join(os.path.dirname(ST), 'tts_cache.pkl')
_cache = pickle.load(open(TTS_CACHE, 'rb')) if os.path.exists(TTS_CACHE) else {}
def cached_tts(txt, lang='en', speed=None):        # same takes for stills and the final render
    k = (txt, lang)
    if k not in _cache:
        _cache[k] = my_tts(txt, lang)
        os.makedirs(os.path.dirname(TTS_CACHE), exist_ok=True); pickle.dump(_cache, open(TTS_CACHE, 'wb'))
    return _cache[k]
wt.tts = cached_tts

VO = {'N': 'en', 'D': 'en_b', 'Z': 'en_z'}
def L(s, who='N', pause=0.0, cap=None):
    c = cap or s
    if who != 'N': c = '"' + c + '"'
    return (s + (f'<<{pause}>>' if pause else ''), VO[who], c)

def ls(sc, i): return sc.caps[i][0]
def le(sc, i): return sc.caps[i][1]
def mouth(sc, t, who):
    for i, (st, env) in enumerate(sc.env):
        if sc.who[i] == who:
            k = int((t - st) * FPS)
            if 0 <= k < len(env): return 0.12 + 0.85 * env[k]
    return 0.12
def blink(T, ph=0.0): return (T + ph) % 3.9 < 0.13
def bph(T): return (T / BEAT) % 1.0                     # beat phase (music starts on the beat at T=0)
def bnum(T): return int(T / BEAT)

def cam(ctx, z, cx, cy):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = clamp(cx, hw, W - hw); cy = clamp(cy, hh, H - hh)
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)

FREEZES = []                                            # global (start, end) windows where the music stops
def frozen(T): return any(a <= T < b for a, b in FREEZES)

# ---------------------------------------------------------------- scenery
rng = random.Random(30)
PUDDLES = [(770, GY + 18, 170), (1380, GY - 20, 110)]

def cycad(ctx, x, y, s, haze=0.0):
    """chunky prehistoric palm: scaly trunk + big feathery fronds."""
    hz = lambda h: '%02x%02x%02x' % tuple(int(c * 255) for c in mixc(h, 'd8ecff', haze)[:3])
    ctx.new_path(); ctx.move_to(x - s * 0.07, y); ctx.curve_to(x - s * 0.06, y - s * 0.4, x - s * 0.02, y - s * 0.7, x, y - s * 0.85)
    ctx.curve_to(x + s * 0.03, y - s * 0.7, x + s * 0.07, y - s * 0.4, x + s * 0.08, y); ctx.close_path()
    grad_fill(ctx, hz('a0703f'), x, y - s * 0.4, s * 0.3, lw=max(2, s * 0.01))
    ctx.set_source_rgba(*mixc('5e3b22', 'd8ecff', haze, 0.5)); ctx.set_line_width(max(1.5, s * 0.008))
    for k in range(1, 9):
        yy = y - k * s * 0.09; ww = s * (0.07 - k * 0.006)
        ctx.new_path(); ctx.move_to(x - ww, yy); ctx.curve_to(x - ww * 0.4, yy + s * 0.03, x + ww * 0.4, yy + s * 0.03, x + ww, yy); ctx.stroke()
    top = (x, y - s * 0.85)
    for i, a in enumerate((-2.8, -2.3, -1.85, -1.3, -0.85, -0.35)):
        L_ = s * (0.55 if i in (0, 5) else 0.65)
        ex, ey = top[0] + math.cos(a) * L_, top[1] + math.sin(a) * L_ * 0.55 + L_ * 0.25
        mx, my = top[0] + math.cos(a) * L_ * 0.5, top[1] + math.sin(a) * L_ * 0.5 - s * 0.05
        ctx.new_path(); ctx.move_to(*top)
        nx, ny = -(ey - top[1]), (ex - top[0]); nl = math.hypot(nx, ny) + 1e-6; nx, ny = nx / nl * s * 0.07, ny / nl * s * 0.07
        ctx.curve_to(mx + nx, my + ny, ex + nx * 0.3, ey + ny * 0.3, ex, ey)
        ctx.curve_to(ex - nx * 0.3, ey - ny * 0.3, mx - nx, my - ny, *top); ctx.close_path()
        grad_fill(ctx, hz(['3f9a4a', '4aab55', '3a8f45'][i % 3]), mx, my, L_ * 0.5, lw=max(2, s * 0.009), rim='fff1b8')
        ctx.set_source_rgba(*mixc('245c2a', 'd8ecff', haze, 0.6)); ctx.set_line_width(max(1.5, s * 0.006))
        for k in range(1, 7):
            u = k / 7.5; px, py = lerp(top[0], ex, u), lerp(top[1], ey, u) - math.sin(u * math.pi) * s * 0.05
            ctx.new_path(); ctx.move_to(px, py); ctx.line_to(px + nx * 0.7, py + ny * 0.7 + s * 0.02); ctx.stroke()

def fern(ctx, x, y, s, col='4f9e3f'):
    for a in (-2.4, -2.0, -1.57, -1.15, -0.75):
        L_ = s * (0.8 if abs(a + 1.57) < 0.3 else 0.65)
        ex, ey = x + math.cos(a) * L_, y + math.sin(a) * L_
        ctx.set_source_rgba(*mixc(col, '1e3d1c', 0.3)); ctx.set_line_width(max(2, s * 0.025)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        cx_, cy_ = x + math.cos(a) * L_ * 0.5 + (ex - x) * 0.1, y + math.sin(a) * L_ * 0.5 - s * 0.12
        ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(cx_, cy_, cx_, cy_, ex, ey); ctx.stroke()
        for k in range(1, 9):
            u = k / 9; bx = (1 - u) ** 2 * x + 2 * (1 - u) * u * cx_ + u * u * ex; by = (1 - u) ** 2 * y + 2 * (1 - u) * u * cy_ + u * u * ey
            ll = s * 0.13 * (1 - u * 0.7)
            for sg in (-1, 1):
                g_ellipse(ctx, bx + sg * ll * 0.5 * math.sin(a), by - sg * ll * 0.5 * math.cos(a) * 0.3 - ll * 0.2, ll * 0.55, ll * 0.2,
                          col, rot=a + sg * 1.1, lw=1.5)

def rock(ctx, x, y, s, col='9c8fa8'):
    ctx.new_path(); ctx.move_to(x - s, y); ctx.curve_to(x - s * 0.95, y - s * 0.6, x - s * 0.3, y - s * 0.85, x + s * 0.2, y - s * 0.75)
    ctx.curve_to(x + s * 0.7, y - s * 0.65, x + s, y - s * 0.3, x + s, y); ctx.close_path()
    grad_fill(ctx, col, x - s * 0.2, y - s * 0.4, s, lw=3, rim='fff1d0')

def puddle(ctx, x, y, w, ripple=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(w, w * 0.22)
    g = cairo.RadialGradient(-0.3, -0.3, 0.05, 0, 0, 1.1)
    g.add_color_stop_rgb(0, *hexc('d6f3ff')[:3]); g.add_color_stop_rgb(0.6, *hexc('7cc6ee')[:3]); g.add_color_stop_rgb(1, *hexc('4b9fd1')[:3])
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill_preserve(); ctx.restore()
    ctx.set_source_rgba(*hexc('3b2a4a', 0.55)); ctx.set_line_width(3); ctx.stroke()
    if ripple > 0:
        for k in range(2):
            r = clamp(ripple - k * 0.25)
            if 0 < r < 1:
                ctx.save(); ctx.translate(x, y); ctx.scale(w * (0.3 + 0.6 * r), w * 0.22 * (0.3 + 0.6 * r))
                ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - r)); ctx.set_line_width(4); ctx.stroke()

def cliff_waterfall(ctx, T):
    """rocky cliff at left with an animated waterfall into a pool."""
    ctx.new_path(); ctx.move_to(0, 330); ctx.curve_to(120, 300, 260, 320, 360, 380); ctx.curve_to(420, 470, 400, 600, 470, 720)
    ctx.line_to(0, 720); ctx.close_path(); grad_fill(ctx, 'a796b8', 200, 480, 320, lw=3, rim='ffe7c4')
    for (x, y, r) in ((90, 420, 50), (230, 520, 60), (330, 640, 45), (110, 610, 55)):
        ctx.new_path(); ctx.arc(x, y, r, math.pi * 1.1, math.pi * 1.9); ctx.set_source_rgba(0.4, 0.3, 0.5, 0.35); ctx.set_line_width(4); ctx.stroke()
    # moss on top
    ctx.new_path(); ctx.move_to(0, 335); ctx.curve_to(120, 305, 260, 325, 362, 385); ctx.line_to(350, 405); ctx.curve_to(250, 350, 120, 335, 0, 360)
    ctx.close_path(); grad_fill(ctx, '62b04f', 180, 350, 180, lw=3)
    x0, x1, y0, y1 = 250, 330, 345, 705
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *hexc('9ad8f5')[:3]); g.add_color_stop_rgb(0.5, *hexc('e9f9ff')[:3]); g.add_color_stop_rgb(1, *hexc('8ccdee')[:3])
    ctx.new_path(); ctx.move_to(x0, y0); ctx.curve_to(x0 - 5, 500, x0 - 25, 620, x0 - 30, y1); ctx.line_to(x1 + 30, y1); ctx.curve_to(x1 + 25, 620, x1 + 5, 500, x1, y0)
    ctx.close_path(); ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(3); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        xx = x0 + 8 + i * 13
        for k in range(3):
            yy = y0 + ((T * 260 + i * 70 + k * 130) % (y1 - y0 - 40))
            ctx.new_path(); ctx.move_to(xx - (yy - y0) * 0.05 + i * (yy - y0) * 0.012, yy); ctx.line_to(xx - (yy - y0) * 0.05 + i * (yy - y0) * 0.012, yy + 34); ctx.stroke()
    ctx.save(); ctx.translate(290, 712); ctx.scale(170, 30); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*hexc('7cc6ee')); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(3); ctx.stroke()
    for i in range(7):                                     # foam
        a = i * 0.9 + T * 3
        circle(ctx, 290 + math.cos(i * 1.3) * 70, 702 + math.sin(a) * 4, 16 + 5 * math.sin(a * 1.3), hexc('ffffff', 0.9), False)

def _make_bg():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    rich_sky(ctx, W, H, top='62b8ee', mid='b4e3ff', low='ffe2b0', sunx=0.8, suny=0.14)
    hill_layer(ctx, W, H, 470, 130, 'b5a3dc', '9d8cc8', 30, haze=0.35)
    hill_layer(ctx, W, H, 560, 70, '8fca7a', '6fb05e', 7, haze=0.3)
    for x, s in ((620, 330), (900, 260), (1480, 300), (1700, 380)): cycad(ctx, x, 600, s, haze=0.45)
    hill_layer(ctx, W, H, 680, 45, '86cf62', '62b24a', 12, haze=0.0, outline=True)
    grass_field(ctx, W, 735, H, seed=30, col='86cf62', dark='4f9a3a', n=700)
    ctx.set_source_rgba(*hexc('3b2a4a', 0.0))
    for x, s in ((1840, 560), (1540, 420)): cycad(ctx, x, 760, s)
    rock(ctx, 1080, 770, 70); rock(ctx, 470, 790, 55, 'b0a3bb')
    for x, s in ((560, 200), (1660, 230), (980, 170)): fern(ctx, x, 775, s)
    for x, y, c in ((150, 900, 'ff8fab'), (420, 960, 'ffd23f'), (1500, 930, 'ffffff'), (1780, 990, 'ff8fab'), (1000, 1010, 'ffd23f'), (880, 900, 'ffffff')):
        daisy(ctx, x, y, 16, petal=c, centre='ff9f1c' if c != 'ffd23f' else 'ffffff')
    return surf
BG = None

def backdrop(ctx, T, ripples=()):
    global BG
    if BG is None: BG = _make_bg()
    ctx.set_source_surface(BG, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint()
    soft_cloud(ctx, (420 + T * 9) % (W + 500) - 250, 150, 110)
    soft_cloud(ctx, (1250 + T * 6) % (W + 500) - 250, 95, 75, 0.85)
    cliff_waterfall(ctx, T)
    for i, (x, y, w) in enumerate(PUDDLES):
        puddle(ctx, x, y, w, ripples[i] if i < len(ripples) else 0.0)

def frame_leaves(ctx):
    fg_leaves(ctx, -30, H + 40, 330, 1, '2f7a35'); fg_leaves(ctx, W + 30, H + 40, 300, -1, '2f7a35')

def notes(ctx, T, x0=0, n=5, a=0.9):
    for i in range(n):
        ph = (T * 0.35 + i / n) % 1
        x = x0 + [150, 430, 1500, 1770, 300][i % 5] + math.sin(T * 1.5 + i) * 30; y = 520 - ph * 360
        al = a * math.sin(ph * math.pi)
        col = ['ff6f96', 'ffd23f', '7ad3ff', 'b388ff', '7be07b'][i % 5]
        ctx.save(); ctx.translate(x, y); ctx.rotate(math.sin(T * 2 + i) * 0.2)
        ellipse(ctx, 0, 0, 20, 15, hexc(col, al), lw=3, rot=-0.4)
        ctx.set_source_rgba(*hexc('3b2a4a', al)); ctx.set_line_width(5); ctx.new_path(); ctx.move_to(17, -5); ctx.line_to(17, -62); ctx.line_to(42, -48); ctx.stroke()
        ctx.restore()

# ---------------------------------------------------------------- characters (original)
DINA, BELLY, PLATE, SPOT = '6cc9a8', 'ffe7a6', 'ff9f5a', '4aa88a'

def dina(ctx, x, y, s, T, face=1, look=(0.4, -0.2), mouth=0.15, blink=False, lift=(0.0, 0.0), arms=0.0, clap=0.0,
         tail=0.0, squash=1.0, spin=0.0, surprise=False, dizzy=False, reach=0.0, sit=0.0, lean=0.0):
    """Dina the Dinosaur (original). x,y = feet centre, s = height. lift = (back, front) foot lift 0..1.
    arms 0 rest..1 up; clap 0 apart..1 together in front; tail = wag angle; spin = turn angle (rad);
    reach 0..1 bends down reaching for toes; sit 0..1 sits on the ground."""
    soft_shadow(ctx, x, y + s * 0.01, s * 0.42 * (1 - 0.2 * max(lift)), s * 0.07)
    ctx.save(); ctx.translate(x, y)
    fx = math.cos(spin) * face
    if abs(fx) < 0.06: fx = 0.06 if fx >= 0 else -0.06
    ctx.scale(fx, squash * (1 - 0.12 * sit))
    ctx.rotate(lean)
    leg_h = s * 0.3 * (1 - 0.6 * sit)
    # tail (behind everything)
    ctx.save(); ctx.translate(-s * 0.16, -s * 0.33 - (0 if sit < 0.5 else -s * 0.06)); ctx.rotate(tail)
    ctx.new_path(); ctx.move_to(0, -s * 0.12)
    ctx.curve_to(-s * 0.3, -s * 0.1, -s * 0.5, -s * 0.02, -s * 0.66, s * 0.12)
    ctx.curve_to(-s * 0.5, s * 0.1, -s * 0.28, s * 0.12, 0, s * 0.12); ctx.close_path()
    grad_fill(ctx, DINA, -s * 0.25, 0, s * 0.3, rim='fff1b8', lw=s * 0.014)
    for k in range(3):                                     # tail plates
        px = -s * (0.18 + k * 0.15); py = -s * (0.11 - k * 0.04)
        ctx.new_path(); ctx.move_to(px - s * 0.05, py + s * 0.01); ctx.curve_to(px - s * 0.03, py - s * 0.08, px + s * 0.02, py - s * 0.08, px + s * 0.04, py + s * 0.01)
        ctx.close_path(); grad_fill(ctx, PLATE, px, py - s * 0.03, s * 0.05, lw=s * 0.01)
    ctx.restore()
    # legs
    def leg(lx, lf, far):
        col = mixc(DINA, '2a4a40', 0.18) if far else hexc(DINA)
        colh = '%02x%02x%02x' % tuple(int(c * 255) for c in col[:3])
        up = lf * s * 0.16
        ctx.save(); ctx.translate(lx, -up)
        ctx.new_path(); rrect(ctx, -s * 0.085, -leg_h - s * 0.05, s * 0.17, leg_h + s * 0.05, s * 0.07)
        grad_fill(ctx, colh, 0, -leg_h * 0.5, s * 0.12, lw=s * 0.013)
        g_ellipse(ctx, -s * 0.01, -leg_h - s * 0.02, s * 0.13, s * 0.12, colh, lw=s * 0.013, rim='fff1b8')
        g_ellipse(ctx, s * 0.035, -s * 0.03, s * 0.12, s * 0.05, colh, lw=s * 0.013)
        for k in (-1, 0, 1): circle(ctx, s * 0.11 + k * s * 0.0, -s * 0.03 + k * s * 0.025, s * 0.016, hexc('fff4e0'), lw=s * 0.006)
        ctx.restore()
    leg(-s * 0.1, lift[0], True)
    # back plates
    for k, (px, py, r) in enumerate(((-0.2, -0.56, 0.07), (-0.1, -0.67, 0.08), (0.02, -0.73, 0.075), (-0.26, -0.44, 0.06))):
        ctx.save(); ctx.translate(px * s, py * s); ctx.rotate(-0.9 + k * 0.45 if k < 3 else -1.5)
        ctx.new_path(); ctx.move_to(-r * s, 0); ctx.curve_to(-r * s * 0.7, -r * s * 1.5, r * s * 0.7, -r * s * 1.5, r * s, 0); ctx.close_path()
        grad_fill(ctx, PLATE, 0, -r * s * 0.6, r * s, lw=s * 0.012, rim='fff1b8'); ctx.restore()
    # body
    by = -s * 0.43 + s * 0.06 * sit
    g_ellipse(ctx, 0, by, s * 0.26, s * 0.27, DINA, rim='fff1b8', lw=s * 0.014)
    g_ellipse(ctx, s * 0.07, by + s * 0.05, s * 0.15, s * 0.19, BELLY, outline=False)
    ctx.set_source_rgba(0.85, 0.65, 0.35, 0.55); ctx.set_line_width(s * 0.008)
    for k in range(4):
        yy = by - s * 0.06 + k * s * 0.07
        ctx.new_path(); ctx.move_to(s * 0.0, yy); ctx.curve_to(s * 0.05, yy + s * 0.02, s * 0.12, yy + s * 0.02, s * 0.18, yy - s * 0.005); ctx.stroke()
    for (sx_, sy_, r) in ((-0.14, -0.06, 0.035), (-0.08, -0.16, 0.025), (-0.18, 0.06, 0.028)):
        circle(ctx, sx_ * s, by + sy_ * s, r * s, hexc(SPOT, 0.8), False)
    leg(s * 0.1, lift[1], False)
    # head
    hx, hy = s * 0.1, -s * 0.82 + s * 0.08 * sit + s * 0.2 * reach
    if reach > 0: hx += s * 0.12 * reach
    g_ellipse(ctx, hx + s * 0.04, hy + s * 0.04, s * 0.27, s * 0.2, DINA, rim='fff1b8', lw=s * 0.014)
    g_ellipse(ctx, hx + s * 0.1, hy + s * 0.11, s * 0.17, s * 0.08, BELLY, outline=False)
    for (sx_, sy_, r) in ((-0.12, -0.1, 0.03), (-0.04, -0.15, 0.022), (-0.17, -0.02, 0.02)):
        circle(ctx, hx + sx_ * s, hy + sy_ * s, r * s, hexc(SPOT, 0.8), False)
    circle(ctx, hx + s * 0.25, hy + s * 0.0, s * 0.012, hexc('2b3a35'), False); circle(ctx, hx + s * 0.27, hy + s * 0.025, s * 0.012, hexc('2b3a35'), False)
    blush(ctx, hx + s * 0.17, hy + s * 0.07, s * 0.05); blush(ctx, hx - s * 0.06, hy + s * 0.07, s * 0.045)
    for sgn, ex in ((-1, hx - s * 0.02), (1, hx + s * 0.11)):
        if dizzy:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.01); ctx.new_path()
            for k in range(30):
                a = k * 0.5 + T * 8; r = s * 0.002 * k
                (ctx.move_to if k == 0 else ctx.line_to)(ex + math.cos(a) * r, hy - s * 0.04 + math.sin(a) * r)
            ctx.stroke()
        else:
            big_eye(ctx, ex, hy - s * 0.04, s * 0.9, iris='3d7a5a', look=look, blink=blink, wide=1.25 if surprise else 1.0)
    if mouth > 0.2: open_mouth(ctx, hx + s * 0.13, hy + s * 0.08, s * 0.9, mouth)
    else:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.013); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.arc(hx + s * 0.13, hy + s * 0.05, s * 0.06, 0.35, math.pi - 0.35); ctx.stroke()
    # tiny arms (far one first)
    for far in (True, False):
        sxo = s * (0.13 if not far else 0.06); syo = by - s * 0.08
        if clap > 0:
            sw = math.sin(clap * math.pi / 2)
            ang = lerp(0.5, -0.55, arms) - (0.25 if far else -0.25) * (1 - sw) * 1.5
        elif reach > 0:
            ang = lerp(0.5, 1.4, reach)
        else:
            ang = lerp(0.5, -1.2, arms) + (0.15 if far else 0)
        col = mixc(DINA, '2a4a40', 0.18) if far else hexc(DINA)
        colh = '%02x%02x%02x' % tuple(int(c * 255) for c in col[:3])
        ctx.save(); ctx.translate(sxo, syo); ctx.rotate(ang)
        g_ellipse(ctx, s * 0.055, 0, s * 0.065, s * 0.032, colh, lw=s * 0.01)
        for k in (-1, 1): circle(ctx, s * 0.115, k * s * 0.014, s * 0.011, hexc('fff4e0'), lw=s * 0.004)
        ctx.restore()
    ctx.restore()

def zip_fly(ctx, x, y, s, T, face=1, mouth=0.15, blink=False, flap=True, rot=0.0):
    """Zip the Dragonfly (original). x,y = thorax centre, s = body length."""
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1); ctx.rotate(rot)
    fl = 0.25 + 0.75 * abs(math.sin(T * 38)) if flap else 0.9
    for k, (wx, ang, L_) in enumerate(((-0.02, -0.5, 0.55), (0.06, -0.25, 0.5), (-0.02, 0.5, 0.5), (0.06, 0.25, 0.45))):
        up = k < 2
        ctx.save(); ctx.translate(wx * s, -s * 0.06); ctx.rotate(ang + (-1.2 if up else 1.2) * 0.0)
        ctx.scale(1, fl if up else 1.0)
        ctx.save(); ctx.translate(-s * 0.05, (-1 if up else 1) * L_ * s * 0.5); ctx.scale(s * 0.13, L_ * s * 0.5)
        ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(0.82, 0.95, 1.0, 0.6); ctx.fill_preserve(); ctx.set_source_rgba(*hexc('3b2a4a', 0.7)); ctx.set_line_width(2.5); ctx.stroke()
        ctx.restore()
    for k in range(6):                                     # abdomen segments
        cx_ = -s * (0.2 + k * 0.11)
        g_ellipse(ctx, cx_, s * 0.01 * k, s * 0.075 - k * s * 0.006, s * 0.05 - k * s * 0.004, ['7a5cff', '3fb6ff'][k % 2], lw=2)
    g_ellipse(ctx, 0, 0, s * 0.15, s * 0.1, '5b7cff', rim='d6f3ff', lw=2.5)
    hx = s * 0.17
    g_ellipse(ctx, hx, -s * 0.02, s * 0.11, s * 0.1, '57d39b', lw=2.5)
    big_eye(ctx, hx - s * 0.03, -s * 0.06, s * 0.95, iris='2c6e4a', look=(0.5, 0), blink=blink)
    big_eye(ctx, hx + s * 0.06, -s * 0.06, s * 0.95, iris='2c6e4a', look=(0.5, 0), blink=blink)
    if mouth > 0.2: open_mouth(ctx, hx + s * 0.03, s * 0.035, s * 0.6, mouth)
    else:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(hx + s * 0.03, s * 0.02, s * 0.03, 0.4, math.pi - 0.4); ctx.stroke()
    ctx.restore()

def zip_path(T, cx, cy, rx=120, ry=50, sp=1.3):
    cx = max(cx, 1380); cy = min(cy, 400)
    return cx + math.cos(T * sp) * rx, cy + math.sin(T * sp * 2) * ry

def title_card(ctx, t, l1, l2, y=150, col='ff9f5a', start=0.15):
    k = appear(t, start, 0.6)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, l1, 0, -60, 96, hexc('ffffff')); text(ctx, l2, 0, 55, 124, hexc(col)); ctx.restore()

def move_label(ctx, t, s, col='ffd23f', start=0.0):
    k = appear(t, start, 0.5)
    ctx.save(); ctx.translate(W / 2, 110); ctx.scale(k, k); ctx.rotate(-0.03)
    text(ctx, s, 0, 0, 104, hexc(col)); ctx.restore()

# ---------------------------------------------------------------- scenes
def s_title(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.15, 1.0, ease(t / sc.dur)), W / 2, lerp(620, 540, ease(t / sc.dur)))
    backdrop(ctx, T)
    p = bph(T); foot = bnum(T) % 2
    lift = (math.sin(p * math.pi) if foot == 0 else 0, math.sin(p * math.pi) if foot == 1 else 0)
    dina(ctx, 960, GY, 520, T, look=(0.3, -0.1), mouth=0.6, lift=lift, arms=0.8, tail=math.sin(T * 6) * 0.25, blink=blink(T))
    zx, zy = zip_path(T, 1350, 420)
    zip_fly(ctx, zx, zy, 255, T, face=-1 if math.sin(T * 1.3) > 0 else 1, mouth=0.5)
    notes(ctx, T)
    ctx.restore(); frame_leaves(ctx)
    title_card(ctx, t, "Dina's", "DINO DANCE!")

def s_hello(ctx, W_, H_, t, sc, T):
    l2 = ls(sc, 2)
    ctx.save(); cam(ctx, lerp(1.25, 1.1, ease(t / sc.dur)), 900, 560)
    backdrop(ctx, T)
    wave_ = 0.6 + 0.4 * math.sin(T * 9)
    dina(ctx, 860, GY, 500, T, look=(0.2, -0.1), mouth=mouth(sc, t, 'D'), arms=wave_ if t < ls(sc, 1) + 1.0 else 0.4,
         tail=math.sin(T * 4) * 0.2, blink=blink(T))
    kz = ease(clamp((t - l2 + 1.2) / 1.2))
    zx, zy = lerp(2050, 1230, kz), lerp(250, 420, kz) + math.sin(T * 3) * 18
    zip_fly(ctx, zx, zy, 255, T, face=-1, mouth=mouth(sc, t, 'Z'), blink=blink(T, 1.7))
    ctx.restore(); frame_leaves(ctx)
    pop_word(ctx, "HI!", 600, 250, t, ls(sc, 0) + 0.05, size=130, color='ffd23f', life=1.4, rot=-0.1)
    pop_word(ctx, "zzzip!", 1450, 260, t, l2 + 0.05, size=90, color='7ad3ff', life=1.4, rot=0.08)
    pop_word(ctx, "STAND UP!", W / 2, 200, t, ls(sc, 3) + 0.6, size=120, color='ff9f5a', life=2.0)

def stomp_lift(T):
    p = bph(T); foot = bnum(T) % 2; up = math.sin(p * math.pi) ** 0.8
    return (up, 0.0) if foot == 0 else (0.0, up)

def s_stomp(ctx, W_, H_, t, sc, T):
    p = bph(T)
    shake = (1 - clamp(p / 0.15)) * 6 if p < 0.15 else 0
    ctx.save(); ctx.translate(math.sin(T * 90) * shake, abs(math.cos(T * 70)) * shake)
    cam(ctx, 1.08 + 0.04 * math.sin(T * 0.6), 900, 580)
    rip = ((T / BEAT) % 2) / 2
    backdrop(ctx, T, ripples=(clamp(p * 1.4), 0, 0))
    lift = stomp_lift(T)
    dina(ctx, 760, GY - 10, 500, T, look=(0.3, 0.3), mouth=max(0.45, mouth(sc, t, 'D')), lift=lift, arms=0.3,
         tail=math.sin(T * math.pi / BEAT) * 0.2, squash=1 - 0.05 * (1 - clamp(p / 0.2)), blink=blink(T))
    if p < 0.35:                                           # splash drops from the puddle on each landing
        for i in range(7):
            a = -math.pi * (0.12 + i * 0.125); r = p * 520
            water_drop(ctx, 770 + math.cos(a) * r * 0.8, GY + 40 + math.sin(a) * r * 0.9 + (p * 3) ** 2 * 60, 18, a=1 - p / 0.35)
    zx, zy = zip_path(T, 1350, 430, 90, 40, 1.8)
    zip_fly(ctx, zx, zy - abs(math.sin(T * math.pi / BEAT)) * 30, 238, T, face=-1, mouth=mouth(sc, t, 'Z'), blink=blink(T, 1.7))
    ctx.restore(); frame_leaves(ctx)
    move_label(ctx, t, "STOMP!", 'ff9f5a', 0.1)
    for i in range(4):
        pop_word(ctx, "STOMP!", [520, 1400, 600, 1350][i], 330, t, ls(sc, 3) + 0.05 + i * BEAT, size=96, color='ff9f5a', life=BEAT * 1.6, rot=(-1) ** i * 0.08) if len(sc.caps) > 3 else None
    pop_word(ctx, "SPLASH!", 420, 700, t, ls(sc, 2) + BEAT, size=100, color='7ad3ff', life=1.3, rot=0.06)

def s_clap(ctx, W_, H_, t, sc, T):
    p = bph(T); cl = 1 - abs(math.sin(p * math.pi))       # hands together on the beat
    tiny = ls(sc, 2) - 0.2 < t < le(sc, 2) + 0.3
    ctx.save(); cam(ctx, 1.3 if tiny else 1.08, 820 if tiny else 900, 520 if tiny else 570)
    backdrop(ctx, T)
    dina(ctx, 820, GY, 500, T, look=(0.4, 0.4) if tiny else (0.3, -0.2), mouth=mouth(sc, t, 'D') if mouth(sc, t, 'D') > 0.13 else 0.5,
         clap=cl, arms=0.5, tail=math.sin(T * 5) * 0.15, blink=blink(T), surprise=tiny)
    zx, zy = zip_path(T, 1350, 430, 110, 40, 1.6)
    zip_fly(ctx, zx, zy, 238, T, face=-1, blink=blink(T, 1.7))
    if cl > 0.85:
        for i in range(5):
            a = i * 2 * math.pi / 5 + T
            sparkle(ctx, 820 + 110 + math.cos(a) * 70, GY - 290 + math.sin(a) * 50, 16)
    ctx.restore(); frame_leaves(ctx)
    move_label(ctx, t, "CLAP!", 'ffd23f', 0.1)
    if tiny:
        pop_word(ctx, "tap tap tap!", 1250, 300, t, ls(sc, 2) + 1.0, size=86, color='ffffff', life=1.6)
    for i in range(4):
        pop_word(ctx, "CLAP!", [480, 1420, 560, 1380][i], 330, t, ls(sc, 3) + 0.05 + i * BEAT, size=96, color='ffd23f', life=BEAT * 1.6, rot=(-1) ** i * 0.08)

def s_tail(ctx, W_, H_, t, sc, T):
    l4 = ls(sc, 4)
    wag = math.sin(T * math.pi / BEAT) * 0.55
    ctx.save(); cam(ctx, 1.08, 900, 570)
    backdrop(ctx, T)
    dina(ctx, 880, GY, 500, T, face=-1 if t < 1.0 else 1, look=(0.5, -0.2), mouth=mouth(sc, t, 'D') if mouth(sc, t, 'D') > 0.13 else 0.45,
         tail=wag, lean=math.sin(T * math.pi / BEAT) * 0.06, arms=0.35, blink=blink(T))
    zx, zy = zip_path(T, 1400, 400, 100, 35, 1.4)
    zw = t > l4 - 0.2
    zip_fly(ctx, zx, zy, 255, T, face=-1, mouth=mouth(sc, t, 'Z'), blink=blink(T, 1.7), rot=math.sin(T * 10) * 0.25 if zw else 0)
    ctx.restore(); frame_leaves(ctx)
    move_label(ctx, t, "WIGGLE!", '7be07b', 0.1)
    pop_word(ctx, "swish!", 520, 520, t, ls(sc, 1) + 0.05, size=90, color='ffffff', life=1.2, rot=-0.1)
    pop_word(ctx, "swish!", 560, 420, t, ls(sc, 3) + 0.05, size=90, color='ffffff', life=1.2, rot=0.1)
    pop_word(ctx, "No tail?", 1450, 250, t, ls(sc, 4) + 0.3, size=86, color='7ad3ff', life=1.6)
    pop_word(ctx, "wiggle wings!", 1400, 250, t, ls(sc, 5) + 0.4, size=86, color='7ad3ff', life=1.8)

def s_roar(ctx, W_, H_, t, sc, T):
    r1, r2 = ls(sc, 2), ls(sc, 4)
    big = r2 - 0.1 < t
    zin = ease(clamp((t - r1 + 0.6) / 0.8))
    ctx.save(); cam(ctx, 1.1 + 0.15 * zin, 1000, 560)
    backdrop(ctx, T)
    roaring = (r1 - 0.05 < t < le(sc, 2) + 0.2) or (r2 - 0.05 < t < le(sc, 4) + 0.3)
    dina(ctx, 820, GY, 500, T, look=(0.6, -0.2), mouth=0.95 if roaring else mouth(sc, t, 'D'), arms=0.9 if roaring else 0.3,
         tail=math.sin(T * 4) * 0.15, blink=blink(T) and not roaring, lean=-0.05 if roaring else 0)
    if roaring:                                            # breeze lines
        for i in range(4):
            ph = (T * 2.2 + i * 0.25) % 1
            ctx.set_source_rgba(1, 1, 1, 0.9 * (1 - ph)); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            x0 = 1060 + ph * 420; y0 = 380 + (i - 1.5) * 55
            ctx.new_path(); ctx.move_to(x0, y0); ctx.curve_to(x0 + 60, y0 - 20, x0 + 120, y0 + 20, x0 + 180, y0); ctx.stroke()
    # Zip: blown back and twirling on the big roar (gently), then flies back
    if big:
        u = clamp((t - r2) / 1.2); back = math.sin(min(u, 1) * math.pi / 2)
        ret = ease(clamp((t - le(sc, 4) - 0.6) / 1.4))
        zx = lerp(1400, 1640, back * (1 - ret)); zy = 420 - 60 * back * (1 - ret)
        zip_fly(ctx, zx, zy, 245, T, face=-1, mouth=max(0.5, mouth(sc, t, 'Z')), rot=(t - r2) * 9 * (1 - ret) if u < 1 else 0, blink=False)
    else:
        zx, zy = zip_path(T, 1350, 420, 60, 25, 1.4)
        zip_fly(ctx, zx, zy, 245, T, face=-1, blink=blink(T, 1.7))
    ctx.restore(); frame_leaves(ctx)
    move_label(ctx, t, "ROAR!", 'ff6f96', 0.1)
    pop_word(ctx, "roar!", 1180, 330, t, r1 + 0.05, size=90, color='ffffff', life=1.4, rot=-0.06)
    pop_word(ctx, "ROAR!!", 1250, 640, t, r2 + 0.05, size=160, color='ff6f96', life=1.6, rot=0.05)
    pop_word(ctx, "WOW!", 1250, 240, t, ls(sc, 5) + 0.05, size=110, color='7ad3ff', life=1.6, rot=0.1)

def s_spin(ctx, W_, H_, t, sc, T):
    l1, l2 = ls(sc, 1), ls(sc, 2)
    sit_t = l1 + (le(sc, 1) - l1) * 0.65
    spinning = t < sit_t
    ang = (t * 2 * math.pi / (BEAT * 2)) if spinning else 0
    sit = ease(clamp((t - sit_t) / 0.45))
    ctx.save(); cam(ctx, 1.1, 900, 570)
    backdrop(ctx, T)
    dina(ctx, 860, GY, 500, T, look=(0.3, -0.3), mouth=mouth(sc, t, 'D') if mouth(sc, t, 'D') > 0.13 else 0.55, spin=ang, arms=0.7 if spinning else 0.5,
         tail=0.3 * math.sin(T * 3), sit=sit, dizzy=sit > 0.5, blink=False)
    if sit > 0.5:
        for i in range(4):
            a = T * 3 + i * math.pi / 2
            star(ctx, 860 + 60 + math.cos(a) * 140, GY - 480 + math.sin(a) * 35, 22, ['ffd23f', 'ff8fab', '7ad3ff', 'ffffff'][i], rot=T * 2)
    if spinning:
        for i in range(3):
            a = T * 6 + i * 2.1
            ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.arc(860, GY - 260, 330, a, a + 0.6); ctx.stroke()
    zx, zy = zip_path(T, 1400, 420, 80, 30, 1.2)
    zip_fly(ctx, zx, zy, 238, T, face=-1, mouth=0.5 if sit > 0.5 else 0.15, blink=blink(T, 1.7))
    ctx.restore(); frame_leaves(ctx)
    move_label(ctx, t, "SPIN!", 'b388ff', 0.1)
    pop_word(ctx, "around!", 1400, 300, t, ls(sc, 0) + 0.6, size=90, color='ffffff', life=1.3, rot=0.06)
    pop_word(ctx, "BUMP!", 1150, 520, t, sit_t + 0.35, size=120, color='ffd23f', life=1.3, rot=-0.08)
    pop_word(ctx, "HA HA!", 1350, 280, t, l2 + 1.0, size=110, color='ff9f5a', life=1.6, rot=0.06)

def star(ctx, x, y, r, color='ffd23f', rot=0):
    wt.star(ctx, x, y, r, color, rot)

def s_freeze(ctx, W_, H_, t, sc, T):
    fz = frozen(T)
    ft = next((a for a, b in FREEZES if a <= T < b), None)
    second = len(FREEZES) > 1 and FREEZES[1][0] <= T < FREEZES[1][1] + 99 and T >= FREEZES[1][0]
    Tf = ft if fz else T                                   # pose holds still while frozen
    ctx.save(); cam(ctx, 1.12 if not fz else 1.22, 900, 560)
    backdrop(ctx, T)
    p = bph(Tf)
    lift = stomp_lift(Tf) if t > ls(sc, 2) - 0.1 else (0, 0)
    dancing = t > ls(sc, 2) - 0.1
    tickle = second and t > ls(sc, 6) - 0.4
    if fz and not second:                                  # silly freeze pose: one leg up, arms up
        dina(ctx, 860, GY, 500, T, look=(0.6, -0.5), mouth=0.15, lift=(0.0, 0.9), arms=1.0, tail=0.45, blink=False, lean=-0.05)
    elif second:
        wob = math.sin(T * 14) * 0.03 if tickle else 0
        dina(ctx, 860, GY, 500, T, look=(0.25, -0.9), mouth=0.9 if tickle else 0.15, lift=(0.8, 0.0), arms=0.1, clap=0.0, tail=-0.3,
             blink=tickle and (T % 0.5 < 0.25), lean=wob)
    else:
        dina(ctx, 860, GY, 500, T, look=(0.3, -0.2), mouth=mouth(sc, t, 'D') if mouth(sc, t, 'D') > 0.13 else 0.5, lift=lift if dancing else (0, 0),
             arms=0.5 + 0.4 * math.sin(T * math.pi / BEAT) if dancing else 0.3, tail=math.sin(T * math.pi / BEAT) * 0.4, blink=blink(T))
    if second:                                             # Zip lands on Dina's nose
        u = ease(clamp((T - FREEZES[1][0]) / 1.2))
        nx_, ny_ = 860 + 0.39 * 500 * 1, GY - 0.82 * 500 - 75
        zx0, zy0 = zip_path(FREEZES[1][0], 1350, 400, 100, 40, 1.5)
        zip_fly(ctx, lerp(zx0, nx_, u), lerp(zy0, ny_, u), 204, T, face=-1, mouth=0.4 if tickle else 0.15, blink=False)
    elif fz:
        zx, zy = zip_path(ft, 1350, 400, 100, 40, 1.5)
        zip_fly(ctx, zx, zy, 238, T, face=-1, flap=False, mouth=0.15, blink=False)
    else:
        zx, zy = zip_path(T, 1350, 400, 100, 40, 1.5)
        zip_fly(ctx, zx, zy, 238, T, face=-1, mouth=mouth(sc, t, 'Z'), blink=blink(T, 1.7))
    if not fz and dancing and not second: notes(ctx, T, a=0.8)
    ctx.restore(); frame_leaves(ctx)
    if fz:
        k = appear(T - ft, 0.0, 0.35)
        ctx.save(); ctx.translate(W / 2, 140); ctx.scale(k, k)
        text(ctx, "FREEZE!", 0, 0, 150, hexc('bde0fe')); ctx.restore()
        for i in range(6):                                 # frosty sparkles around the frame
            sparkle(ctx, 150 + i * 330, 280 + 60 * math.sin(i * 2.1), 22, 0.5 + 0.5 * math.sin(T * 3 + i))
    else:
        move_label(ctx, t, "FREEZE GAME!", '7ad3ff', 0.1) if t < ls(sc, 2) else None
        pop_word(ctx, "DANCE!", 1400, 300, t, ls(sc, 2) + 0.05, size=110, color='ffd23f', life=2.0, rot=0.06)
        pop_word(ctx, "DANCE!", 1400, 300, t, ls(sc, 4) + 0.6, size=110, color='ffd23f', life=1.8, rot=-0.06)
    if tickle: pop_word(ctx, "HA HA!", 520, 360, t, ls(sc, 6) + 0.05, size=110, color='ff9f5a', life=1.8, rot=0.06)

def s_toes(ctx, W_, H_, t, sc, T):
    l1, l2, l3, l4 = ls(sc, 1), ls(sc, 2), ls(sc, 3), ls(sc, 4)
    rk = ease(clamp((t - l1) / 1.0)) * (1 - ease(clamp((t - l3 - 0.5) / 0.6)))
    strain = l1 + 0.8 < t < l3
    zin = ease(clamp((t - l1) / 1.0))
    ctx.save(); cam(ctx, 1.1 + 0.2 * zin, lerp(900, 880, zin), lerp(560, 640, zin))
    backdrop(ctx, T)
    dina(ctx, 860, GY, 500, T, look=(0.5, 0.8) if rk > 0.3 else (0.3, -0.2), mouth=mouth(sc, t, 'D') if mouth(sc, t, 'D') > 0.13 else (0.15 if not t > l4 else 0.6),
         reach=rk * (1 + (0.04 * math.sin(T * 12) if strain else 0)), lean=0.22 * rk, arms=0.2, tail=0.3 * math.sin(T * 3), blink=blink(T) and not strain,
         surprise=l2 - 0.2 < t < l3)
    # Zip swoops down to tap Dina's toes
    land = ease(clamp((t - l3 - 0.4) / 1.2))
    if t < l3 + 0.4:
        zx, zy = zip_path(T, 1350, 400, 100, 40, 1.5)
    else:
        zx0, zy0 = zip_path(sc.t0 + l3 + 0.4, 1350, 400, 100, 40, 1.5)
        tap = math.sin(clamp((t - l3 - 1.6) / 1.2) * math.pi * 3) * 25 if t > l3 + 1.6 else 0
        zx, zy = lerp(zx0, 860 + 120, land), lerp(zy0, GY - 70, land) + tap
    zip_fly(ctx, zx, zy, 221, T, face=-1, mouth=mouth(sc, t, 'Z'), blink=blink(T, 1.7))
    ctx.restore(); frame_leaves(ctx)
    move_label(ctx, t, "TOUCH YOUR TOES!", 'ff8fab', 0.1) if t < l2 else None
    pop_word(ctx, "reach...", 1350, 280, t, l1 + 0.6, size=90, color='ffffff', life=1.6)
    pop_word(ctx, "too short!", 1300, 260, t, l2 + 0.5, size=100, color='ff9f5a', life=1.8, rot=0.05)
    pop_word(ctx, "tap tap!", 1250, 520, t, l3 + 1.7, size=90, color='7ad3ff', life=1.6, rot=-0.06)

def s_bye(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.15, 1.0, ease(t / 3)), 960, 560)
    backdrop(ctx, T)
    lift = stomp_lift(T)
    dina(ctx, 860, GY, 500, T, look=(0.3, -0.1), mouth=mouth(sc, t, 'D') if mouth(sc, t, 'D') > 0.13 else 0.55, lift=lift,
         arms=0.6 + 0.4 * math.sin(T * 9), tail=math.sin(T * math.pi / BEAT) * 0.35, blink=blink(T))
    zx, zy = zip_path(T, 1350, 430, 120, 45, 1.6)
    zip_fly(ctx, zx, zy, 245, T, face=-1, mouth=mouth(sc, t, 'Z'), blink=blink(T, 1.7))
    for i in range(4):
        ph = ((t * 0.5) + i * 0.25) % 1
        heart(ctx, 1050 + i * 140 + math.sin(t * 3 + i) * 15, 560 - ph * 230, 28, ['ff5d8f', 'ff8fab', 'ffb703', 'ff5d8f'][i], a=1 - ph)
    notes(ctx, T)
    ctx.restore(); frame_leaves(ctx)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 140); ctx.scale(k, k); text(ctx, "Tiny arms, BIG dance!", 0, 0, 110, hexc('ffd23f')); ctx.restore()

# ---------------------------------------------------------------- words (original)
def S(draw, lines, pad=0.7, **kw):
    sc = Scene(draw, [l for l, w in lines], pad=pad, **kw); sc.who = [w for l, w in lines]; return sc
def ln(s, who='N', pause=0.0, cap=None): return (L(s, who, pause, cap), who)

scenes = [
    S(s_title, [ln("Dina's Dino Dance!")], pad=1.4),
    S(s_hello, [ln("Hi! I'm Dina the dinosaur!", 'D'), ln("I love to dance! Will you dance with me?", 'D'),
                ln("Me too! I'm Zip the dragonfly!", 'Z'), ln("Let's go! Stand up, everybody!")], pad=0.8),
    S(s_stomp, [ln("Stomp, stomp, stomp your feet,"), ln("Dina's got a dino beat!"), ln("Stomp so big the puddles jump,"),
                ln("Stomp, stomp, bumpity bump!", 'N', BAR * 0.9)], pad=0.4),
    S(s_clap, [ln("Clap, clap, clap your hands,"), ln("clap like a busy marching band!"), ln("My arms are tiny... tap, tap, tap!", 'D'),
               ln("Little arms can still go clap!", 'N', BAR * 0.9)], pad=0.4),
    S(s_tail, [ln("Now wiggle, wiggle, swish your tail,"), ln("swish it like a boat's big sail!"), ln("Wiggle, wiggle, side to side,"),
               ln("swishy, swishy, nice and wide!"), ln("Hey! I don't have a tail!", 'Z'), ln("So I'll wiggle my wings instead!", 'Z')], pad=0.6),
    S(s_roar, [ln("Now a roar, but small and sweet,"), ln("a happy roar from head to feet!"), ln("Roar!", 'D', 0.6),
               ln("One more time... a little louder!"), ln("ROAR!", 'D', 0.8), ln("Wow! What a windy roar!", 'Z')], pad=1.4),
    S(s_spin, [ln("Spin around, around, around,"), ln("spin and spin and... sit right down!", 'N', 0.6),
               ln("Whoa! The sky is spinning! Ha ha!", 'D')], pad=0.8),
    S(s_freeze, [ln("Now let's play the freeze game!"), ln("When the music stops... you freeze!"), ln("Dance, dance, dance!", 'N', BAR * 1.2),
                 ln("Freeze!", 'N', BAR * 0.95), ln("And... dance again!", 'N', BAR * 0.9), ln("Freeze!", 'N', 1.6),
                 ln("Ha ha! Zip, that tickles!", 'D')], pad=0.8),
    S(s_toes, [ln("Last move! Reach down and touch your toes!"), ln("Touch my toes? Okay... reach... reach...", 'D'),
               ln("Oh no! My arms are too short!", 'D'), ln("Don't worry, Dina! I'll touch them for you!", 'Z'),
               ln("Ha ha! Thank you, Zip!", 'D')], pad=1.0),
    S(s_bye, [ln("Tiny arms, but a big, big dance!", 'D'), ln("Thanks for dancing with me! Bye bye!", 'D'),
              ln("Bye bye!", 'Z')], pad=2.2),
]

# ---------------------------------------------------------------- sound effects (synthesized here)
def thump(v=0.5):
    tt = np.arange(int(0.25 * SR)) / SR
    f = 95 * np.exp(-tt * 9) + 45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 16) * v).astype(np.float32)
def clap_sfx(v=0.35, seed=0):
    r = np.random.RandomState(seed); n = int(0.12 * SR); tt = np.arange(n) / SR
    noise = r.uniform(-1, 1, n).astype(np.float32)
    env = np.exp(-tt * 45) + 0.6 * np.exp(-np.maximum(0, tt - 0.012) * 60) * (tt > 0.012)
    sig = noise * env
    sig = np.convolve(sig, np.array([1, -0.9], dtype=np.float32), 'same')   # brighten
    return (sig / (np.abs(sig).max() + 1e-6) * v).astype(np.float32)
def whoosh(dur=0.7, v=0.25, seed=1):
    r = np.random.RandomState(seed); n = int(dur * SR); tt = np.arange(n) / SR
    noise = r.uniform(-1, 1, n).astype(np.float32)
    k = np.ones(25, dtype=np.float32) / 25; noise = np.convolve(noise, k, 'same')
    return (noise / (np.abs(noise).max() + 1e-6) * np.sin(np.pi * tt / dur) ** 2 * v).astype(np.float32)

def post_sfx(scenes, track):
    def add(sig, T0, v=1.0):
        i = int(T0 * SR); j = min(len(track), i + len(sig))
        if j > i: track[i:j] += sig[:j - i] * v
    def beats_between(a, b):
        k = math.ceil(a / BEAT)
        while k * BEAT < b: yield k * BEAT; k += 1
    st = scenes[2]
    for b in beats_between(st.t0 + ls(st, 0), st.t0 + st.dur - 0.3): add(thump(0.55), b)
    cl = scenes[3]
    for n, b in enumerate(beats_between(cl.t0 + ls(cl, 0), cl.t0 + cl.dur - 0.3)): add(clap_sfx(0.3 if not (ls(cl, 2) < b - cl.t0 < le(cl, 2)) else 0.12, n), b)
    sp = scenes[6]; add(whoosh(1.0, 0.22), sp.t0 + 0.2); add(whoosh(1.0, 0.22, 2), sp.t0 + 1.3)
    sit_t = ls(sp, 1) + (le(sp, 1) - ls(sp, 1)) * 0.65; add(thump(0.6), sp.t0 + sit_t + 0.4)
    ro = scenes[5]; add(whoosh(1.2, 0.3, 3), ro.t0 + ls(ro, 4) + 0.1)
    fr = scenes[7]
    for b in beats_between(fr.t0 + ls(fr, 2), FREEZES[0][0] - 0.05): add(thump(0.35), b)
    for b in beats_between(FREEZES[0][1], FREEZES[1][0] - 0.05): add(thump(0.35), b)
    add(chime(0.9, 1568), FREEZES[0][0], 0.6); add(chime(0.9, 1568), FREEZES[1][0], 0.6)
    add(chime(0.9, 1320), scenes[0].t0 + 0.3, 0.8)
    to = scenes[8]
    for k in range(3): add(chime(0.4, 2093), to.t0 + ls(to, 3) + 1.75 + k * 0.4, 0.4)
    return track

_music = wt.music
def music_with_freezes(dur, **kw):
    m = _music(dur, **kw)
    env = np.ones(len(m), dtype=np.float32); f = int(0.06 * SR)
    for a, b in FREEZES:
        i, j = int(a * SR), int(b * SR)
        env[i:j] = 0; env[max(0, i - f):i] = np.minimum(env[max(0, i - f):i], np.linspace(1, 0, i - max(0, i - f)))
        env[j:j + f] = np.minimum(env[j:j + f], np.linspace(0, 1, len(env[j:j + f])))
    return m * env
wt.music = music_with_freezes

if __name__ == '__main__':
    scenes, track, total = build(scenes, grid=BEAT * 2, gap=0.05)
    fr = scenes[7]
    FREEZES[:] = [(fr.t0 + ls(fr, 3), fr.t0 + ls(fr, 4) - 0.05), (fr.t0 + ls(fr, 5), fr.t0 + le(fr, 6) + 0.4)]
    track = post_sfx(scenes, track)
    print("total", round(total, 1), "freezes", [(round(a, 2), round(b, 2)) for a, b in FREEZES])
    for i, sc in enumerate(scenes):
        print(i, round(sc.t0, 1), round(sc.dur, 1), [(round(a, 2), round(b, 2)) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.dirname(ST), exist_ok=True)
        st = [float(x) for x in sys.argv[2:]]
        print(still(scenes, W, H, st, ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Dinas_Dino_Dance_Rhyme_EN.mp4'),
               bpm=BPM, seed=30, key=63, mood='march')
