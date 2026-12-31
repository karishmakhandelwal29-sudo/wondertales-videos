# WonderTales Kids - Learning video (long, 16:9) "The Counting Train: Count 1 to 10!" - words, pictures and sounds made fresh.
# Bunny drives a toy train; nine friends climb aboard one by one (each in their own funny way) and kids count 1..9.
# Little problem kids can guess: the ticket says TEN friends but Bunny counts nine... she forgot to count herself!
# Recap: count all ten again as the camera rides along the train. Silly ending: Bunny's whistle only goes "peep",
# Ellie trumpets for her and Bunny's driver cap flies onto Ellie's head.
# Characters: the channel's own Bunny, Squirrel, Tortoise, Pip the Penguin, Freddie the Frog, Lamb, Chick, Kitten,
# Ollie the Owl, Ellie the Elephant. Train, station and countryside drawn here in code. Music: engine music(), mood happy.
import sys, os, math, random, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import (Scene, build, render, still, chime, SR, FPS, clamp, ease, lerp, appear, hexc, mixc, OUT,
                circle, ellipse, rrect, text, pop_word, sparkle, heart, tortoise, penguin, owl, frog, sheep, chick, cat, elephant)
import cairocffi as cairo
from wt_rich import *

W, H = 1920, 1080
WW, Y0, Y1 = 4800, -800, 2000          # world size (wide train set, extra sky/ground for wide shots)
RAIL = 830
BPM = 100
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-31')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/91d445bd-36f2-536c-b81f-6c41a5a5be2f/scratchpad/st/train'

# ---------------------------------------------------------------- voices
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
VOX = {  # code: (piper lang, length_scale, pitch factor)
    'en': ('en', 1.0, 1.0), 'en_b': ('en_b', 0.97, 1.0),
    'en_s': ('en_m', 0.95, 1.22),   # Squirrel
    'en_t': ('en_m', 1.25, 0.93),   # Tortoise (slow)
    'en_f': ('en_m', 0.95, 1.1),    # Freddie
    'en_l': ('en_b', 0.95, 1.18),   # Lamb
    'en_o': ('en_m', 1.05, 1.0),    # Ollie
    'en_e': ('en_b', 1.08, 0.9),    # Ellie
}
def my_tts(txt, lang='en', speed=None):
    pause = 0.0
    if '<<' in txt:
        txt, p = txt.split('<<'); pause = float(p.strip('>'))
    base, ls_, k = VOX[lang]
    a = _tts(txt, base, ls_)
    if k != 1.0: a = np.interp(np.arange(0, len(a), k), np.arange(len(a)), a).astype(np.float32)
    if pause: a = np.concatenate([a, np.zeros(int(pause * SR), dtype=np.float32)])
    return a
TTS_CACHE = os.path.join(os.path.dirname(ST), 'tts_cache_train.pkl')
_cache = pickle.load(open(TTS_CACHE, 'rb')) if os.path.exists(TTS_CACHE) else {}
def cached_tts(txt, lang='en', speed=None):
    k = (txt, lang)
    if k not in _cache:
        _cache[k] = my_tts(txt, lang)
        os.makedirs(os.path.dirname(TTS_CACHE), exist_ok=True); pickle.dump(_cache, open(TTS_CACHE, 'wb'))
    return _cache[k]
wt.tts = cached_tts

VO = {'N': 'en', 'B': 'en_b', 'S': 'en_s', 'T': 'en_t', 'F': 'en_f', 'L': 'en_l', 'O': 'en_o', 'E': 'en_e'}
def ls(sc, i): return sc.caps[i][0]
def le(sc, i): return sc.caps[i][1]
def mouth(sc, t, who):
    for i, (st, env) in enumerate(sc.env):
        if sc.who[i] == who:
            k = int((t - st) * FPS)
            if 0 <= k < len(env): return env[k]
    return 0.0
def blink(T, ph=0.0): return (T + ph) % 3.9 < 0.13

# ---------------------------------------------------------------- camera
VIEW = [0, 0, 0, 0]
def cam(ctx, z, cx, cy):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = clamp(cx, hw, WW - hw); cy = clamp(cy, Y0 + hh, Y1 - hh)
    VIEW[:] = [cx - hw, cx + hw, cy - hh, cy + hh]
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)
def keys_at(t, keys):
    """keys: [(time, z, cx, cy)] -> eased interpolation"""
    if t <= keys[0][0]: return keys[0][1:]
    for (a, *p), (b, *q) in zip(keys, keys[1:]):
        if t <= b:
            u = ease((t - a) / max(1e-6, b - a)); return tuple(lerp(x, y, u) for x, y in zip(p, q))
    return keys[-1][1:]
def visible(x, margin=350): return VIEW[0] - margin < x < VIEW[1] + margin

# ---------------------------------------------------------------- layout
def CX(i): return 320 + (i - 1) * 400           # car i (1..9) centre
EX = 3980                                         # engine centre
CAR_COL = ['ff6b6b', 'ff9f1c', 'ffd23f', '6cc551', '2ec4b6', '4d96ff', '9d6bff', 'ff7eb6', '5c7cfa']
WORDS = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN']
BX, BY, BS = EX - 165, 760, 250                   # Bunny in the cab

# ---------------------------------------------------------------- scenery
def station_house(ctx, x, y):
    ctx.new_path(); rrect(ctx, x - 170, y - 230, 340, 230, 10); grad_fill(ctx, 'ffe8c7', x, y - 120, 220, lw=4, rim='fff6e0')
    ctx.new_path(); ctx.move_to(x - 210, y - 220); ctx.line_to(x, y - 360); ctx.line_to(x + 210, y - 220); ctx.close_path()
    grad_fill(ctx, 'd65a5a', x, y - 280, 200, lw=4)
    ctx.new_path(); rrect(ctx, x - 40, y - 140, 80, 140, 30); grad_fill(ctx, '8a5a3c', x, y - 70, 70, lw=4)
    for wx in (x - 115, x + 115):
        ctx.new_path(); rrect(ctx, wx - 35, y - 170, 70, 70, 10); grad_fill(ctx, 'bfe6ff', wx, y - 135, 50, lw=4)
    circle(ctx, x, y - 280, 34, hexc('ffffff'), lw=4)               # little clock (no numbers, just hands)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.new_path(); ctx.move_to(x, y - 280); ctx.line_to(x, y - 302)
    ctx.move_to(x, y - 280); ctx.line_to(x + 16, y - 280); ctx.stroke()

def _make_bg():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, WW, Y1 - Y0); ctx = cairo.Context(surf)
    ctx.translate(0, -Y0)
    g = cairo.LinearGradient(0, Y0, 0, 720)
    for p, c in ((0, '3f97df'), (0.35, '5fb4f0'), (0.7, 'a6dcff'), (1, 'ffe6c4')): g.add_color_stop_rgb(p, *hexc(c)[:3])
    ctx.rectangle(0, Y0, WW, Y1 - Y0); ctx.set_source(g); ctx.fill()
    sx, sy = 4300, 120
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 1100)
    glow.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.85); glow.add_color_stop_rgba(0.25, 1, 0.92, 0.7, 0.35); glow.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    ctx.set_source(glow); ctx.rectangle(0, Y0, WW, Y1 - Y0); ctx.fill()
    circle(ctx, sx, sy, 80, hexc('fff6cf'), False)
    for (x, y, s) in ((500, 120, 120), (1500, 60, 90), (2600, 150, 130), (3500, 40, 80), (900, -300, 140), (2200, -420, 110), (3800, -250, 150)):
        soft_cloud(ctx, x, y, s)
    hill_layer(ctx, WW, Y1, 520, 120, 'b8a6e0', '9f8ecb', 31, haze=0.4)
    hill_layer(ctx, WW, Y1, 600, 70, '93cf7c', '72b360', 8, haze=0.3)
    rnd = random.Random(31)
    for k in range(16):
        x = 150 + k * 300 + rnd.uniform(-60, 60); round_tree(ctx, x, 640 + rnd.uniform(-15, 10), rnd.uniform(170, 240), haze=0.4)
    hill_layer(ctx, WW, Y1, 700, 30, '8bd36a', '66b84c', 13, outline=True)
    station_house(ctx, 4520, 730)
    grass_field(ctx, WW, 740, Y1, seed=31, col='8bd36a', dark='4f9a3a', n=3500)
    # gravel bed + sleepers + rail
    ctx.rectangle(0, RAIL - 8, WW, 40); ctx.set_source_rgb(*hexc('b9a99a')[:3]); ctx.fill()
    for k in range(900):
        x = rnd.uniform(0, WW); y = RAIL + rnd.uniform(-4, 30)
        circle(ctx, x, y, rnd.uniform(2, 5), mixc('8c7b6c', 'ffffff', rnd.uniform(0, 0.4)), False)
    for x in range(0, WW, 70):
        ctx.new_path(); rrect(ctx, x, RAIL + 2, 44, 22, 4); grad_fill(ctx, '8a5a3c', x + 22, RAIL + 12, 26, lw=3)
    ctx.rectangle(0, RAIL - 4, WW, 12); ctx.set_source_rgb(*hexc('9aa3b5')[:3]); ctx.fill_preserve()
    ctx.set_source_rgba(*OUT); ctx.set_line_width(3); ctx.stroke()
    ctx.rectangle(0, RAIL - 3, WW, 3); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
    for i, x in enumerate(range(120, WW, 230)):
        y = 950 + (i * 37 % 5) * 40
        daisy(ctx, x + (i * 53 % 90), y, 16, petal=['ffffff', 'ff8fab', 'ffd23f'][i % 3], centre='ff9f1c' if i % 3 != 2 else 'ffffff')
    return surf
BG = None
def backdrop(ctx, T):
    global BG
    if BG is None: BG = _make_bg()
    ctx.set_source_surface(BG, 0, Y0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint()
    for (x0, y, s, sp) in ((300, 230, 100, 8), (2000, 260, 120, 6), (3300, 200, 90, 7)):
        soft_cloud(ctx, (x0 + T * sp) % (WW + 600) - 300, y, s, 0.9)

# ---------------------------------------------------------------- train (original toy train, no face)
def wheel(ctx, x, y, r, ang, col='3b3f5c'):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); grad_fill(ctx, col, x, y, r, lw=max(3, r * 0.1))
    ctx.new_path(); ctx.arc(x, y, r * 0.72, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('c9ced9')); ctx.fill()
    ctx.set_source_rgba(*OUT); ctx.set_line_width(max(2.5, r * 0.08)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        a = ang + k * math.pi / 4
        ctx.new_path(); ctx.move_to(x - math.cos(a) * r * 0.7, y - math.sin(a) * r * 0.7); ctx.line_to(x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7); ctx.stroke()
    circle(ctx, x, y, r * 0.2, hexc('ffd23f'), lw=max(2, r * 0.06))

def car_back(ctx, i, dx, ang):
    x = CX(i) + dx; col = CAR_COL[i - 1]
    for wx in (x - 95, x + 95): wheel(ctx, wx, RAIL - 36, 36, ang * 58 / 36)
    ctx.new_path(); rrect(ctx, x - 150, 610, 300, 40, 12); grad_fill(ctx, mixc(col, '3a2850', 0.35) and '%02x%02x%02x' % tuple(int(c * 255) for c in mixc(col, '3a2850', 0.3)[:3]), x, 630, 150, lw=4)
    if i > 1:   # coupler to the car behind
        ctx.new_path(); rrect(ctx, x - 205, 755, 60, 16, 8); grad_fill(ctx, '6b6f85', x - 175, 763, 30, lw=3)

def car_front(ctx, i, dx, bounce=0.0, glow=0.0):
    x = CX(i) + dx; col = CAR_COL[i - 1]
    ctx.new_path(); rrect(ctx, x - 155, 640, 310, 150, 22); grad_fill(ctx, col, x, 700, 170, lw=5, rim='fff1c8')
    ctx.new_path(); rrect(ctx, x - 160, 632, 320, 26, 13); grad_fill(ctx, 'ffffff', x, 645, 160, lw=4)
    for sx in (-120, 120): circle(ctx, x + sx, 755, 8, hexc('ffffff', 0.85), lw=3)
    k = 1 + 0.25 * bounce
    ctx.save(); ctx.translate(x, 718); ctx.scale(k, k)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 20, 0, 0, 110); g.add_color_stop_rgba(0, 1, 1, 0.7, 0.9 * glow); g.add_color_stop_rgba(1, 1, 1, 0.7, 0)
        ctx.set_source(g); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.fill()
    circle(ctx, 0, 0, 50, hexc('ffffff'), lw=5)
    text(ctx, str(i), 0, -2, 66, hexc(col), outline=hexc('3b2a4a'), ow=9)
    ctx.restore()

def puffs(ctx, T, dx_fn, rate=1.2, n=6):
    """steam puffs drifting up from the chimney."""
    for k in range(n):
        age = (T * rate + k / n) % 1.0
        te = T - age / rate
        x0 = EX + 175 + dx_fn(te)
        x = x0 - age * 160 + math.sin(age * 6 + k) * 12; y = 445 - age * 300
        soft_cloud(ctx, x, y, 40 + age * 80, a=min(1.0, 1.2 * (1 - age) ** 0.7))

def engine_back(ctx, dx, ang):
    x = EX + dx
    ctx.new_path(); rrect(ctx, x - 262, 410, 205, 380, 14); grad_fill(ctx, 'b8303c', x - 160, 600, 220, lw=5)   # cab back wall
    ctx.new_path(); rrect(ctx, x - 240, 440, 160, 160, 18); ctx.set_source_rgba(*hexc('ffe7b0', 0.9)); ctx.fill()  # inside light

def engine_front(ctx, dx, ang, T, whistle=0.0):
    x = EX + dx
    # boiler
    ctx.new_path(); rrect(ctx, x - 70, 600, 300, 180, 70); grad_fill(ctx, 'e63946', x + 80, 680, 190, lw=5, rim='ffd9a0')
    for bx_ in (x + 20, x + 120):
        ctx.new_path(); rrect(ctx, bx_ - 9, 600, 18, 180, 6); grad_fill(ctx, 'ffd23f', bx_, 690, 30, lw=3)
    ctx.new_path(); ctx.arc(x + 232, 690, 30, 0, 2 * math.pi); grad_fill(ctx, 'fff3b0', x + 232, 690, 30, lw=4)   # lamp
    g = cairo.RadialGradient(x + 232, 690, 10, x + 232, 690, 90); g.add_color_stop_rgba(0, 1, 1, 0.7, 0.5); g.add_color_stop_rgba(1, 1, 1, 0.7, 0)
    ctx.set_source(g); ctx.arc(x + 232, 690, 90, 0, 2 * math.pi); ctx.fill()
    # chimney
    ctx.new_path(); ctx.move_to(x + 150, 610); ctx.line_to(x + 155, 500); ctx.line_to(x + 195, 500); ctx.line_to(x + 200, 610); ctx.close_path()
    grad_fill(ctx, '35406b', x + 175, 560, 60, lw=4)
    ctx.new_path(); rrect(ctx, x + 135, 470, 80, 38, 14); grad_fill(ctx, '35406b', x + 175, 490, 50, lw=4, rim='a8b4ff')
    # dome + whistle
    ctx.new_path(); ctx.arc(x + 60, 602, 34, math.pi, 2 * math.pi); ctx.close_path(); grad_fill(ctx, 'ffd23f', x + 60, 590, 34, lw=4)
    wy = 560 - whistle * 6
    ctx.new_path(); rrect(ctx, x - 30, wy, 26, 46, 8); grad_fill(ctx, 'ffc93c', x - 17, wy + 23, 26, lw=3, rim='ffffff')
    # cowcatcher
    ctx.new_path(); ctx.move_to(x + 225, 760); ctx.line_to(x + 285, 812); ctx.line_to(x + 200, 812); ctx.close_path(); grad_fill(ctx, 'ffd23f', x + 240, 790, 50, lw=4)
    # base frame + wheels
    ctx.new_path(); rrect(ctx, x - 270, 765, 500, 30, 10); grad_fill(ctx, '35406b', x, 780, 250, lw=4)
    for wx, r in ((x - 160, 58), (x + 10, 58), (x + 160, 36)): wheel(ctx, wx, RAIL - r, r, ang * 58 / r, 'e63946' if r > 40 else '3b3f5c')
    rod = (math.cos(ang) * 30, math.sin(ang) * 30)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x - 160 + rod[0], RAIL - 58 + rod[1]); ctx.line_to(x + 10 + rod[0], RAIL - 58 + rod[1]); ctx.stroke()
    ctx.set_source_rgba(*hexc('c9ced9')); ctx.set_line_width(8)
    ctx.new_path(); ctx.move_to(x - 160 + rod[0], RAIL - 58 + rod[1]); ctx.line_to(x + 10 + rod[0], RAIL - 58 + rod[1]); ctx.stroke()

def engine_cab_front(ctx, dx):
    x = EX + dx
    ctx.new_path(); rrect(ctx, x - 268, 650, 215, 140, 14); grad_fill(ctx, 'e63946', x - 160, 720, 160, lw=5, rim='ffd9a0')   # lower panel
    ctx.new_path(); rrect(ctx, x - 272, 642, 223, 24, 10); grad_fill(ctx, 'ffd23f', x - 160, 654, 120, lw=4)
    for px in (x - 268, x - 75):                                                                   # roof posts
        ctx.new_path(); rrect(ctx, px, 420, 22, 230, 8); grad_fill(ctx, 'e63946', px + 11, 535, 40, lw=4)
    ctx.new_path(); rrect(ctx, x - 295, 390, 270, 42, 18); grad_fill(ctx, '35406b', x - 160, 410, 150, lw=5, rim='a8b4ff')  # roof
    circle(ctx, x - 160, 688, 28, hexc('ffd23f'), lw=4)
    text(ctx, "10", x - 160, 686, 32, hexc('e63946'), outline=hexc('3b2a4a'), ow=6)

def driver_cap(ctx, x, y, s, rot=0.0):
    """Bunny's train driver cap (blue with white stripes). x,y = bottom centre of the crown."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); ctx.move_to(-s * 0.2, 0); ctx.curve_to(-s * 0.22, -s * 0.16, s * 0.22, -s * 0.16, s * 0.2, 0); ctx.close_path()
    grad_fill(ctx, '3a5ba0', 0, -s * 0.06, s * 0.2, lw=max(2.5, s * 0.016), rim='bcd0ff')
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(s * 0.014)
    for k in (-1, 0, 1):
        ctx.new_path(); ctx.move_to(k * s * 0.08, -s * 0.11); ctx.line_to(k * s * 0.09, -s * 0.01); ctx.stroke()
    ctx.new_path(); ctx.move_to(s * 0.05, 0); ctx.curve_to(s * 0.15, s * 0.05, s * 0.3, s * 0.04, s * 0.32, -s * 0.005); ctx.line_to(s * 0.18, -s * 0.01); ctx.close_path()
    grad_fill(ctx, '22335e', s * 0.2, s * 0.02, s * 0.1, lw=max(2, s * 0.012))
    ctx.new_path(); rrect(ctx, -s * 0.205, -s * 0.03, s * 0.41, s * 0.04, s * 0.015); grad_fill(ctx, 'ffd23f', 0, -s * 0.01, s * 0.2, lw=max(2, s * 0.01))
    ctx.restore()

# ---------------------------------------------------------------- passengers
# (name, speaker, size, seat feet y, draw(ctx, x, y, s, T, m, pose))
def d_squirrel(ctx, x, y, s, T, m, p): squirrel_r(ctx, x, y, s, T, face=p.get('face', 1), look=p.get('look', (0.3, -0.1)), mouth=0.15 + 0.8 * m if m > 0.02 else (0.5 if p.get('happy') else 0.0), blink=blink(T, 0.6), arms_up=p.get('arms', False))
def d_tortoise(ctx, x, y, s, T, m, p): tortoise(ctx, x, y, s, T, talk=m, face=p.get('face', 1), walk=p.get('walk', 0.0))
def d_penguin(ctx, x, y, s, T, m, p): penguin(ctx, x, y, s, T, talk=m, face=p.get('face', 1), waddle=p.get('walk', 0.0), flap=p.get('flap', 0.0))
def d_frog(ctx, x, y, s, T, m, p): frog(ctx, x, y, s, T, talk=m, face=p.get('face', 1), hop=p.get('hop', 0.0))
def d_lamb(ctx, x, y, s, T, m, p): sheep(ctx, x, y, s, T, talk=m, face=p.get('face', 1), baby=True, happy=p.get('happy', False), hop=p.get('hop', 0.0))
def d_chick(ctx, x, y, s, T, m, p): chick(ctx, x, y, s, T, talk=m, face=p.get('face', 1), happy=p.get('happy', False), flap=p.get('flap', 0.0))
def d_kitten(ctx, x, y, s, T, m, p): cat(ctx, x, y, s, T, talk=m, face=p.get('face', 1), happy=p.get('happy', False), baby=True)
def d_owl(ctx, x, y, s, T, m, p): owl(ctx, x, y, s, T, talk=m, face=p.get('face', 1))
def d_ellie(ctx, x, y, s, T, m, p):
    sq = p.get('squish', 1.0)
    ctx.save(); ctx.translate(x, y); ctx.scale(0.72 * sq, 1.0 + (1 - sq) * 0.6)
    elephant(ctx, 0, 0, s, T, talk=m, face=p.get('face', 1), trunk=p.get('trunk', 0.0), happy=p.get('happy', False), walk=p.get('walk', 0.0))
    ctx.restore()

PASS = [None,
    dict(name='Squirrel', who='S', s=235, seat=690, fn=d_squirrel),
    dict(name='Tortoise', who='T', s=230, seat=662, fn=d_tortoise),
    dict(name='Pip', who='P', s=205, seat=700, fn=d_penguin),
    dict(name='Freddie', who='F', s=230, seat=668, fn=d_frog),
    dict(name='Lamb', who='L', s=215, seat=712, fn=d_lamb),
    dict(name='Chick', who='C', s=150, seat=742, fn=d_chick),
    dict(name='Kitten', who='K', s=220, seat=712, fn=d_kitten),
    dict(name='Ollie', who='O', s=210, seat=705, fn=d_owl),
    dict(name='Ellie', who='E', s=310, seat=752, fn=d_ellie),
]
GROUND = 905          # feet line for friends walking up in front of the train
TIMES = {}            # filled after build: per passenger enter/jump/land; global events

def depart_dx(T):
    t0 = TIMES.get('depart', 1e9)
    if T < t0: return 0.0
    u = T - t0
    return 55 * u * u if u < 4 else 55 * 16 + 440 * (u - 4)
def wheel_ang(T): return depart_dx(T) / 58.0

def hat_pose(T):
    """returns (x, y, rot) world pos of the cap, before depart dx."""
    bunny_top = (BX + 2, BY - BS * 0.9)
    s9 = PASS[9]['s']; ellie_top = (CX(9) + 0.34 * s9 * 0.72, PASS[9]['seat'] - 0.9 * s9)
    a = TIMES.get('hat', 1e9)
    u = clamp((T - a) / 1.4)
    if u <= 0: return bunny_top + (0.0,)
    if u >= 1: return ellie_top + (-0.15,)
    x = lerp(bunny_top[0], ellie_top[0], u); y = lerp(bunny_top[1], ellie_top[1], u) - math.sin(u * math.pi) * 330
    return (x, y, u * math.pi * 4 - 0.15 * u)

def pose_seated(i, T, sc=None, t=0.0):
    p = {}
    if i == 1: p = dict(look=(0.4, -0.2), happy=True)
    if i == 5: p = dict(happy=True)
    if i == 6: p = dict(happy=True)
    if i == 7: p = dict(happy=True)
    if i == 9:
        p = dict(happy=True)
        tr = TIMES.get('trumpet', None)
        if tr and tr[0] - 0.3 < T < tr[1] + 0.3: p['trunk'] = ease(clamp((T - tr[0] + 0.3) / 0.4)) * (1 - ease(clamp((T - tr[1]) / 0.3)))
    return p

def draw_passenger_seated(ctx, i, T, dx, m=0.0, extra=None):
    P = PASS[i]; p = pose_seated(i, T); p.update(extra or {})
    bob = math.sin(T * 2.3 + i * 1.3) * 3 + (math.sin(T * 14 + i) * 4 if dx > 1 else 0)
    if i == 6:   # tiny Chick: hops up to peek over the edge now and then
        bob -= max(0.0, math.sin(T * 3.0 + 1.0)) ** 2 * 75
    P['fn'](ctx, CX(i) + dx, P['seat'] + bob, P['s'], T, m, p)

def boarding_pos(i, T):
    """position + pose of passenger i while arriving (global time T). Returns (x, y, pose, in_front, extra_rot) or None."""
    tm = TIMES.get(i)
    if not tm: return None
    e0, j0, l0 = tm[:3]
    if T < e0 or T >= l0: return None
    P = PASS[i]; cx = CX(i)
    side = 1 if (i % 2 == 0 or i == 1) else -1      # come in from the right on even cars (and car 1, at the world edge)
    sx = cx + side * 950
    gx = cx + side * 210                             # stop next to the car, then jump
    if T < j0:
        u = clamp((T - e0) / max(0.01, j0 - e0))
        if i == 2: u = u ** 0.9                       # Tortoise: slowly
        x = lerp(sx, gx, ease(u) if i not in (3, 8) else u)
        y = GROUND; p = dict(face=-side, walk=T * 1.4 if i == 2 else T * 3)
        rot = 0.0
        if i == 3:   # Pip belly-slides
            p = dict(face=-side, flap=0.8); rot = side * 1.25; y = GROUND - 40
        if i == 4:   # Freddie hops
            ph = (T * 2.2) % 1.0; y = GROUND - math.sin(ph * math.pi) * 110; p = dict(face=-side, hop=math.sin(ph * math.pi))
        if i == 5:   # Lamb trots with little bounces
            y = GROUND - abs(math.sin(T * 7)) * 22; p = dict(face=-side, hop=abs(math.sin(T * 7)))
        if i == 1:   # Squirrel scampers in bounding leaps
            y = GROUND - abs(math.sin(T * 9)) * 40; p = dict(face=-side, look=(0.5, 0))
        if i == 6:   # Chick toddles, wings flapping
            y = GROUND - abs(math.sin(T * 10)) * 10; p = dict(face=-side, flap=abs(math.sin(T * 12)))
        if i == 7:   # Kitten tiptoes
            y = GROUND - abs(math.sin(T * 5)) * 8; p = dict(face=-side, happy=True)
        if i == 8:   # Ollie flies down from the sky in a swoop
            x = lerp(cx + side * 900, gx, ease(u)); y = lerp(80, GROUND - 120, ease(u)) - math.sin(u * math.pi) * 60
            p = dict(face=-side); rot = math.sin(T * 9) * 0.12
        if i == 9:   # Ellie plods (heavy steps)
            p = dict(face=-side, walk=T * 1.5, happy=False)
        return (x, y, p, True, rot)
    u = clamp((T - j0) / max(0.01, l0 - j0))
    x = lerp(gx, cx, u); y = lerp(GROUND if i != 8 else GROUND - 120, P['seat'], u) - math.sin(u * math.pi) * (300 if i != 9 else 200)
    p = dict(face=-side if u < 0.5 else 1, hop=math.sin(u * math.pi), flap=1.0 if i in (3, 6) else 0.0, arms=True)
    if i == 9:
        p['squish'] = 1.0 - 0.25 * clamp((u - 0.6) / 0.4)
    return (x, y, p, u < 0.55, 0.0)

def draw_train(ctx, T, sc=None, t=0.0, talk=None, glow=None, bounce=None, bunny_pose=None):
    """the whole train with passengers. talk: {passenger_index: mouth}; glow/bounce: {car: 0..1}"""
    dx = depart_dx(T); ang = wheel_ang(T)
    talk = talk or {}; glow = glow or {}; bounce = bounce or {}
    seated = [i for i in range(1, 10) if i in TIMES and T >= TIMES[i][2]]
    arriving = [(i, boarding_pos(i, T)) for i in range(1, 10)]
    arriving = [(i, b) for i, b in arriving if b]
    for i in range(1, 10):
        x = CX(i) + dx
        if not visible(x): continue
        car_back(ctx, i, dx, ang)
        if i in seated: draw_passenger_seated(ctx, i, T, dx, talk.get(i, 0.0))
        for j, b in arriving:
            if j == i and not b[3]:
                ctx.save(); ctx.translate(b[0], b[1]); ctx.rotate(b[4]); PASS[j]['fn'](ctx, 0, 0, PASS[j]['s'], T, talk.get(j, 0.0), b[2]); ctx.restore()
        car_front(ctx, i, dx, bounce.get(i, 0.0), glow.get(i, 0.0))
    if visible(EX + dx, 450):
        engine_back(ctx, dx, ang)
        bp = bunny_pose or {}
        bunny_r(ctx, BX + dx, BY + math.sin(T * 2) * 3, BS, T, face=1, look=bp.get('look', (0.4, -0.1)), mouth=bp.get('mouth', 0.4),
                surprise=bp.get('surprise', False), arms_up=bp.get('arms', 0.0), blink=blink(T, 1.2) and not bp.get('surprise'))
        hx, hy, hr = hat_pose(T)
        if T < TIMES.get('hat', 1e9): driver_cap(ctx, hx + dx, hy, BS * 1.05, -0.05)
        engine_cab_front(ctx, dx)
        engine_front(ctx, dx, ang, T, whistle=bp.get('whistle', 0.0))
        if glow.get(10):
            g = cairo.RadialGradient(BX + dx, BY - 200, 20, BX + dx, BY - 200, 260); g.add_color_stop_rgba(0, 1, 1, 0.7, 0.55 * glow[10]); g.add_color_stop_rgba(1, 1, 1, 0.7, 0)
            ctx.set_source(g); ctx.arc(BX + dx, BY - 200, 260, 0, 2 * math.pi); ctx.fill()
    puffs(ctx, T, depart_dx, rate=0.6 if dx < 1 else 1.6, n=5 if dx < 1 else 8)
    # cap flying or sitting on Ellie (drawn on top)
    if T >= TIMES.get('hat', 1e9):
        hx, hy, hr = hat_pose(T)
        on_ellie = T >= TIMES['hat'] + 1.4
        driver_cap(ctx, hx + (dx if on_ellie else 0), hy + (math.sin(T * 2.3 + 9 * 1.3) * 3 if on_ellie else 0), BS * 1.05 * 0.9, hr)
    for j, b in arriving:
        if b[3]:
            ctx.save(); ctx.translate(b[0], b[1]); ctx.rotate(b[4]); PASS[j]['fn'](ctx, 0, 0, PASS[j]['s'], T, talk.get(j, 0.0), b[2]); ctx.restore()

# ---------------------------------------------------------------- screen overlays
def hud(ctx, T, q=False):
    """counting row at the top: 10 slots fill as friends climb aboard."""
    n = sum(1 for i in range(1, 10) if i in TIMES and T >= TIMES[i][3 if len(TIMES[i]) > 3 else 2])
    ten = T >= TIMES.get('ten', 1e9)
    x0 = W / 2 - 4.5 * 88
    ctx.new_path(); rrect(ctx, x0 - 60, 22, 9 * 88 + 120, 96, 48); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('3b2a4a', 0.5)); ctx.set_line_width(3); ctx.stroke()
    for k in range(10):
        x = x0 + k * 88; y = 70
        filled = (k < n) or (k == 9 and ten)
        if k < 9 and k < n: born = TIMES[k + 1][3]
        elif k == 9 and ten: born = TIMES['ten']
        else: born = None
        sc_ = 1.0
        if born is not None: sc_ = 0.6 + 0.4 * ease_out(clamp((T - born) / 0.35)) + 0.25 * math.sin(clamp((T - born) / 0.5) * math.pi)
        col = (CAR_COL[k] if k < 9 else 'e63946')
        ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
        if filled:
            ctx.new_path(); ctx.arc(0, 0, 36, 0, 2 * math.pi); grad_fill(ctx, col, 0, 0, 36, lw=4, rim='ffffff')
            text(ctx, str(k + 1), 0, -1, 40 if k < 9 else 34, hexc('ffffff'), outline=hexc('3b2a4a'), ow=6)
        else:
            circle(ctx, 0, 0, 34, hexc('ffffff', 0.7), lw=3)
            if k == 9 and q:
                pul = 1 + 0.12 * math.sin(T * 7)
                ctx.scale(pul, pul); text(ctx, "?", 0, 0, 50, hexc('ff6b6b'), outline=hexc('3b2a4a'), ow=6)
            else:
                text(ctx, str(k + 1), 0, -1, 36 if k < 9 else 30, hexc('3b2a4a', 0.35), outline=None)
        ctx.restore()

def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3

def big_number(ctx, n, x, y, t, start, col, life=2.6):
    """world-space: bouncing numeral + number word"""
    if t < start or t > start + life: return
    k = appear(t, start, 0.45); a = clamp((start + life - t) / 0.35)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rotate(math.sin((t - start) * 5) * 0.05)
    for i in range(6):
        aa = i * math.pi / 3 + (t - start) * 1.5
        sparkle(ctx, math.cos(aa) * 150, math.sin(aa) * 110 + 40, 22, a * 0.9)
    text(ctx, str(n), 0, 0, 180, hexc(col, a), outline=hexc('3b2a4a', a), ow=20)
    text(ctx, WORDS[n - 1], 0, 122, 68, hexc('ffffff', a), outline=hexc('3b2a4a', a), ow=12)
    ctx.restore()

def ticket(ctx, x, y, k, T):
    if k <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rotate(-0.06 + math.sin(T * 1.5) * 0.02)
    ctx.new_path(); rrect(ctx, -250, -150, 500, 300, 26); grad_fill(ctx, 'fff6d8', 0, 0, 280, lw=6, rim='ffffff')
    ctx.set_source_rgba(*hexc('e63946', 0.9)); ctx.rectangle(-247, -147, 494, 70); ctx.fill()
    text(ctx, "TICKET", 0, -112, 52, hexc('ffffff'), outline=hexc('3b2a4a'), ow=7)
    text(ctx, "10 friends", 0, -10, 84, hexc('4d96ff'), outline=hexc('3b2a4a'), ow=10)
    for kk in range(10):
        circle(ctx, -198 + kk * 44, 95, 16, hexc(CAR_COL[kk] if kk < 9 else 'e63946'), lw=3)
    ctx.set_source_rgba(*hexc('3b2a4a', 0.4)); ctx.set_line_width(4); ctx.set_dash([12, 10])
    ctx.new_path(); ctx.move_to(170, -75); ctx.line_to(170, 145); ctx.stroke(); ctx.set_dash([])
    ctx.restore()

def hand_five(ctx, x, y, t, start, step, life):
    """an open hand; fingers light up 1..5"""
    if t < start - 0.3 or t > start + life: return
    k = appear(t, start - 0.3, 0.4); a = clamp((start + life - t) / 0.4)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    skin = 'ffd9b8'
    fingers = [(-95, -10, -0.9, 95), (-60, -95, -0.25, 125), (-5, -110, 0.0, 140), (50, -100, 0.2, 128), (95, -70, 0.42, 105)]
    for n, (fx, fy, rot, L_) in enumerate(fingers):
        lit = t >= start + n * step
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(rot)
        ctx.new_path(); rrect(ctx, -24, -L_, 48, L_ + 30, 24); grad_fill(ctx, 'ffe066' if lit else skin, 0, -L_ / 2, L_ / 2 + 10, lw=5)
        if lit: text(ctx, str(n + 1), 0, -L_ - 40, 56, hexc(CAR_COL[n]), outline=hexc('3b2a4a'), ow=8)
        ctx.restore()
    ctx.new_path(); rrect(ctx, -110, -60, 220, 200, 80); grad_fill(ctx, skin, 0, 30, 130, lw=5)
    ctx.restore()

def speech(ctx, x, y, msg, t, start, life, tail=(0, 80), size=50):
    if t < start or t > start + life: return
    k = appear(t, start, 0.3)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.select_font_face(wt.FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    w = ctx.text_extents(msg)[2] + 70
    speech_bubble(ctx, 0, 0, w, size * 1.8, tail, msg, size)
    ctx.restore()

def title_card(ctx, t, l1, l2, y=170, col='ffd23f', start=0.2):
    k = appear(t, start, 0.6)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k); ctx.rotate(-0.02)
    text(ctx, l1, 0, -62, 104, hexc('ffffff')); text(ctx, l2, 0, 62, 120, hexc(col)); ctx.restore()

# ---------------------------------------------------------------- scenes
def s_title(ctx, W_, H_, t, sc, T):
    z, cx, cy = keys_at(t, [(0, 0.47, 2380, 640), (sc.dur, 0.56, 2600, 600)])
    ctx.save(); cam(ctx, z, cx, cy); backdrop(ctx, T)
    draw_train(ctx, T, bunny_pose=dict(mouth=0.5, arms=0.5 + 0.4 * math.sin(T * 8)))
    ctx.restore()
    title_card(ctx, t, "The Counting Train", "Count 1 to 10!")

def s_intro(ctx, W_, H_, t, sc, T):
    z, cx, cy = keys_at(t, [(0, 0.9, 3700, 560), (2.0, 1.15, 3780, 520), (ls(sc, 2), 1.15, 3780, 520), (sc.dur, 1.0, 3500, 560)])
    ctx.save(); cam(ctx, z, cx, cy); backdrop(ctx, T)
    m = mouth(sc, t, 'B')
    draw_train(ctx, T, bunny_pose=dict(mouth=0.15 + 0.8 * m if m > 0.02 else 0.4, arms=(0.5 + 0.4 * math.sin(T * 8)) if t < le(sc, 0) else 0.0,
                                       look=(0.2, 0.0)))
    ctx.restore()
    pop_word(ctx, "CHOO CHOO!", 1500, 260, t, le(sc, 0) - 1.1, size=100, color='ffd23f', life=1.6, rot=0.06)
    ticket(ctx, 560, 380, ease_out(clamp((t - ls(sc, 1) - 0.4) / 0.5)) * (1 - ease(clamp((t - le(sc, 2) - 0.2) / 0.4))), T)
    if t > ls(sc, 2): hud(ctx, T)

POPS = {1: ("YIPPEE!", 'ffd23f'), 2: ("slow... slow...", 'ffffff'), 3: ("WHOOSH!", '7ad3ff'), 4: ("BOING!", '7be07b'),
        5: ("trot trot!", 'ffffff'), 6: ("PEEP!", 'ffd23f'), 7: ("tiptoe...", 'ffffff'), 8: ("SWOOP!", 'b388ff'), 9: ("SQUISH!", 'ff7eb6')}

def make_board(i):
    def s_board(ctx, W_, H_, t, sc, T):
        prev = CX(i - 1) if i > 1 else 3700
        z, cx, cy = keys_at(t, [(0, 1.0, prev, 560), (1.0, 1.05, CX(i), 545), (sc.dur, 1.08, CX(i), 540)])
        ctx.save(); cam(ctx, z, cx, cy); backdrop(ctx, T)
        tc = ls(sc, len(sc.caps) - 1)                                  # the counting line
        bnc = math.sin(clamp((t - tc) / 0.5) * math.pi) if t > tc else 0
        talk = {i: mouth(sc, t, PASS[i]['who'])}
        draw_train(ctx, T, talk=talk, bounce={i: bnc}, glow={i: bnc})
        if i == 9:   # Ellie's heavy steps shake... gently
            pass
        big_number(ctx, i, CX(i), 250, t, tc, CAR_COL[i - 1], life=sc.dur - tc + 0.3)
        ctx.restore()
        hud(ctx, T)
        word, col = POPS[i]
        sx = 960 + (1 if (i % 2 == 0 or i == 1) else -1) * 560
        e0, j0, l0 = TIMES[i][:3]
        pop_word(ctx, word, sx, 300, T, e0 + (j0 - e0) * 0.35, size=96 if len(word) < 9 else 80, color=col, life=1.8, rot=0.06 * (1 if i % 2 else -1))
        if i == 5: hand_five(ctx, 300, 420, t, ls(sc, 2) + 1.1, 0.32, sc.dur - ls(sc, 2) - 0.8)
    return s_board

def s_problem(ctx, W_, H_, t, sc, T):
    a2, a3, a4, a5 = ls(sc, 2), ls(sc, 3), ls(sc, 4), ls(sc, 5)
    keys = [(0, 1.12, 3800, 520), (a2 - 0.6, 1.12, 3800, 520), (a2 + 0.6, 0.455, 2200, 570), (a3 - 0.6, 0.455, 2200, 570),
            (a3 + 0.1, 1.1, 330, 520), (a4 - 0.2, 1.1, 330, 520), (a4 + 0.6, 1.15, 3800, 520), (sc.dur, 1.1, 3780, 530)]
    z, cx, cy = keys_at(t, keys)
    ctx.save(); cam(ctx, z, cx, cy); backdrop(ctx, T)
    m = mouth(sc, t, 'B')
    surprised = a4 - 0.1 < t < a5
    draw_train(ctx, T, talk={1: mouth(sc, t, 'S')},
               bunny_pose=dict(mouth=0.15 + 0.8 * m if m > 0.02 else (0.25 if t < a5 else 0.6), look=(-0.6, -0.2) if t < a2 else (0.2, 0.0),
                               surprise=surprised, arms=0.6 if t > a5 else 0.0),
               glow={10: math.sin(clamp((t - a5) / 1.2) * math.pi)})
    if t > a5: big_number(ctx, 10, EX + 60, 290, t, a5, 'e63946', life=sc.dur - a5 + 0.3)
    ctx.restore()
    hud(ctx, T, q=True)
    if a2 + 0.5 < t < a3:
        k = appear(t, a2 + 0.5, 0.4)
        ctx.save(); ctx.translate(W / 2, 300); ctx.scale(k, k)
        text(ctx, "Who is missing?", 0, 0, 96, hexc('ffd23f')); ctx.restore()
    speech(ctx, 640, 230, "You forgot YOU!", t, a3 + 0.15, (a4 - 0.25) - (a3 + 0.15), tail=(-150, 130))
    pop_word(ctx, "ME?!", 1350, 250, t, a4 + 0.1, size=120, color='ff7eb6', life=1.4, rot=0.08)

def s_recap(ctx, W_, H_, t, sc, T):
    starts = [ls(sc, k) for k in range(1, 11)]
    keys = [(0, 1.0, 3700, 560), (starts[0] - 0.4, 0.95, CX(1), 560)]
    for k in range(1, 9): keys.append((starts[k] - 0.15, 0.95, CX(k + 1), 560))
    keys.append((starts[9] - 0.15, 1.0, 3800, 540)); keys.append((sc.dur, 1.0, 3800, 540))
    z, cx, cy = keys_at(t, keys)
    ctx.save(); cam(ctx, z, cx, cy); backdrop(ctx, T)
    glow = {}; bounce = {}
    for k in range(10):
        g = math.sin(clamp((t - starts[k]) / 0.8) * math.pi) if t > starts[k] else 0
        if k < 9: glow[k + 1] = g; bounce[k + 1] = g
        else: glow[10] = g
    draw_train(ctx, T, glow=glow, bounce=bounce, bunny_pose=dict(mouth=0.6, arms=0.6 * glow.get(10, 0)))
    for k in range(9):
        big_number(ctx, k + 1, CX(k + 1), 250, t, starts[k], CAR_COL[k], life=1.3)
    big_number(ctx, 10, EX + 60, 290, t, starts[9], 'e63946', life=sc.dur - starts[9] + 0.3)
    ctx.restore()
    hud(ctx, T)

def s_depart(ctx, W_, H_, t, sc, T):
    l0, l1, l2, l3, l4, l5 = [ls(sc, k) for k in range(6)]
    z, cx, cy = keys_at(t, [(0, 1.05, 3300, 540), (l4, 1.05, 3300, 540), (l4 + 3.5, 0.9, 3900, 560), (sc.dur, 0.9, 3900, 560)])
    ctx.save(); cam(ctx, z, cx, cy); backdrop(ctx, T)
    m = mouth(sc, t, 'B')
    pull = le(sc, 0) - 1.15 < t < le(sc, 0) - 0.2
    draw_train(ctx, T, talk={9: mouth(sc, t, 'E')},
               bunny_pose=dict(mouth=0.15 + 0.8 * m if m > 0.02 else (0.15 if t < l2 else 0.6), arms=0.8 if pull else (0.5 + 0.4 * math.sin(T * 8) if t > l4 else 0.0),
                               surprise=l1 - 0.2 < t < l2 + 0.5 or TIMES['hat'] < T < TIMES['hat'] + 1.6, whistle=1.0 if pull else 0.0, look=(-0.6, -0.3) if t > l2 else (0.3, -0.3)))
    if TIMES['trumpet'][0] < T < TIMES['trumpet'][1]:
        tx = CX(9) + 0.62 * PASS[9]['s'] * 0.72; ty = PASS[9]['seat'] - 0.95 * PASS[9]['s']
        for k in range(4):   # sound rings from Ellie's trunk
            ph = (T * 2.5 + k * 0.25) % 1
            ctx.set_source_rgba(1, 1, 1, 0.9 * (1 - ph)); ctx.set_line_width(8); ctx.new_path()
            ctx.arc(tx, ty, 30 + ph * 160, -1.9, -0.6); ctx.stroke()
    ctx.restore()
    pop_word(ctx, "peep!", 1180, 300, T, TIMES['peep'], size=56, color='ffffff', life=1.3, rot=0.05)
    pop_word(ctx, "TOOOOT!", 760, 220, T, TIMES['trumpet'][0], size=150, color='ffd23f', life=1.8, rot=-0.06)
    pop_word(ctx, "HA HA!", 1400, 260, t, l3 + 0.2, size=110, color='ff7eb6', life=1.8, rot=0.06)
    pop_word(ctx, "CHOO CHOO!", 1300, 250, t, l4 + 0.6, size=120, color='ffd23f', life=2.2, rot=-0.05)
    if t > l5 - 0.3:   # closing: numbers 1..10 in a rainbow row
        for k in range(10):
            kk = appear(t, l5 - 0.3 + k * 0.12, 0.4)
            x = W / 2 + (k - 4.5) * 150; y = 200 + math.sin(T * 3 + k * 0.7) * 10
            ctx.save(); ctx.translate(x, y); ctx.scale(kk, kk)
            text(ctx, str(k + 1), 0, 0, 120, hexc(CAR_COL[k] if k < 9 else 'e63946'), outline=hexc('3b2a4a'), ow=16); ctx.restore()

# ---------------------------------------------------------------- words (original)
def S(draw, lines, pad=0.7, **kw):
    sc = Scene(draw, [l for l, w in lines], pad=pad, **kw); sc.who = [w for l, w in lines]; return sc
def ln(s, who='N', pause=0.0, cap=None):
    c = cap or s
    if who != 'N': c = '"' + c + '"'
    return ((s + (f'<<{pause}>>' if pause else ''), VO[who], c), who)

BOARD_LINES = {
    1: [ln("Here comes our first friend... Squirrel!"), ln("Yippee! The first seat is mine!", 'S'), ln("One! One friend on the train.")],
    2: [ln("Next comes Tortoise. Slowly... slowly..."), ln("I'm coming! Slow and steady!", 'T'), ln("Two! Two friends on the train.")],
    3: [ln("Whoosh! Pip the Penguin slides in on her tummy!", 'N', 0.4), ln("Three! Three friends on the train.")],
    4: [ln("Hop, hop, hop! Here's Freddie the Frog."), ln("Ribbit! Ready to ride!", 'F'), ln("Four! Four friends on the train.")],
    5: [ln("Little Lamb trots up to car number five."), ln("Hello, everybody!", 'L'), ln("Five! Hold up one hand. Five fingers, five friends!", 'N', 1.2)],
    6: [ln("Who is this tiny friend? Peep! It's Chick!"), ln("She's so small, she hops up to peek over the top!"), ln("Six! Six friends on the train.")],
    7: [ln("Kitten tiptoes in, quiet as a whisper.", 'N', 0.5), ln("Seven! Seven friends on the train.")],
    8: [ln("Swoop! Ollie the Owl flies down."), ln("Good morning, everyone!", 'O'), ln("Eight! Eight friends on the train.")],
    9: [ln("And here comes Ellie the Elephant!"), ln("Oh dear. Can I fit in?", 'E'), ln("Squish... squash... squeeze! She fits!", 'N', 0.3),
        ln("Nine! Nine friends on the train.")],
}

scenes = [
    S(s_title, [ln("All aboard the Counting Train!"), ln("Let's count from one to ten!")], pad=1.0),
    S(s_intro, [ln("Hello! I'm Bunny, the train driver! Choo choo!", 'B'), ln("Ten friends are riding my train today. My ticket says so!", 'B'),
                ln("Let's count them as they climb aboard!")], pad=0.8),
] + [S(make_board(i), BOARD_LINES[i], pad=1.6, min_dur=7.5 if i == 2 else 0.0) for i in range(1, 10)] + [
    S(s_problem, [ln("Nine friends! But my ticket says ten.", 'B'), ln("Who is missing?", 'B'),
                  ln("Can you guess? Who did Bunny forget to count?", 'N', 2.6), ln("Bunny! You forgot to count YOU!", 'S'),
                  ln("Me? Oh, silly me! I'm on the train too!", 'B'), ln("Ten! Ten friends on the Counting Train!")], pad=1.4),
    S(s_recap, [ln("Let's count everyone again!")] + [ln(w.capitalize() + "!", 'N', cap=f"{k + 1}") for k, w in enumerate(WORDS)], pad=1.0),
    S(s_depart, [ln("All aboard! Time to blow the whistle!", 'B', 1.4), ln("Oh! My whistle is too quiet.", 'B'),
                 ln("I can help!", 'E', 1.7), ln("Ha ha! Bunny's hat landed on Ellie!"), ln("Choo choo! Off we go!", 'B', 0.6),
                 ln("Bye bye, Counting Train!")], pad=3.6),
]

# ---------------------------------------------------------------- sound effects (synthesized here)
def thump(v=0.5):
    tt = np.arange(int(0.25 * SR)) / SR
    f = 90 * np.exp(-tt * 9) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 16) * v).astype(np.float32)
def boing(v=0.25):
    tt = np.arange(int(0.35 * SR)) / SR
    f = 220 + 380 * tt / 0.35 + 40 * np.sin(2 * np.pi * 18 * tt)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7) * v).astype(np.float32)
def whoosh(dur=0.7, v=0.22, seed=1):
    r = np.random.RandomState(seed); n = int(dur * SR); tt = np.arange(n) / SR
    noise = np.convolve(r.uniform(-1, 1, n).astype(np.float32), np.ones(25, dtype=np.float32) / 25, 'same')
    return (noise / (np.abs(noise).max() + 1e-6) * np.sin(np.pi * tt / dur) ** 2 * v).astype(np.float32)
def peep(v=0.12):
    tt = np.arange(int(0.28 * SR)) / SR
    f = 2300 + 60 * np.sin(2 * np.pi * 25 * tt)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt * 60) * np.exp(-tt * 6) * v).astype(np.float32)
def train_whistle(dur=1.1, v=0.16, seed=3):
    """two-tone toy whistle: three detuned sines + breath noise (made here)."""
    tt = np.arange(int(dur * SR)) / SR; r = np.random.RandomState(seed)
    env = np.minimum(1, tt * 12) * np.minimum(1, (dur - tt) * 6)
    sig = sum(np.sin(2 * np.pi * f * tt) for f in (622, 740, 932)) / 3
    breath = np.convolve(r.uniform(-1, 1, len(tt)), np.ones(6) / 6, 'same') * 0.25
    return ((sig + breath) * env * v).astype(np.float32)
def trumpet(dur=1.3, v=0.3):
    """elephant trumpet: bright harmonic tone gliding up, with wobble (made here)."""
    tt = np.arange(int(dur * SR)) / SR
    f = 260 + 260 * np.minimum(1, tt / 0.25) + 12 * np.sin(2 * np.pi * 7 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 9))
    env = np.minimum(1, tt * 15) * np.minimum(1, (dur - tt) * 4)
    sig = sig / np.abs(sig).max()
    return (sig * env * v).astype(np.float32)
def chug(dur, v=0.12, seed=5, t0_speed=0.0):
    r = np.random.RandomState(seed); n = int(dur * SR); out = np.zeros(n, dtype=np.float32)
    t = 0.0
    while t < dur:
        sp = 1.4 + 2.2 * min(1, t / 4)
        L = int(0.12 * SR); i = int(t * SR)
        burst = np.convolve(r.uniform(-1, 1, L), np.ones(8) / 8, 'same') * np.exp(-np.arange(L) / SR * 30)
        out[i:i + L] += (burst[:max(0, min(L, n - i))] * v).astype(np.float32)
        t += 1 / sp
    return out

NOTES = [523, 587, 659, 698, 784, 880, 988, 1047, 1175, 1319]   # rising chime for 1..10

def post_sfx(scenes, track):
    def add(sig, T0, v=1.0):
        i = int(T0 * SR); j = min(len(track), i + len(sig))
        if j > i: track[i:j] += sig[:j - i] * v
    add(train_whistle(), scenes[0].t0 + 0.35)
    add(train_whistle(0.8, 0.12), scenes[1].t0 + ls(scenes[1], 0) + 2.2)
    for i in range(1, 10):
        sc = scenes[1 + i]; e0, j0, l0, tc = TIMES[i]
        add(chime(0.9, NOTES[i - 1]), tc, 0.9)
        add(whoosh(0.5, 0.12, i), j0)
        if i == 3: add(whoosh(1.2, 0.25, 30), e0 + 0.2)
        if i == 4:
            t = e0
            while t < j0: add(boing(0.18), t + 0.05); t += 1 / 2.2
        if i == 8: add(whoosh(1.4, 0.22, 80), e0 + 0.3)
        if i == 9:
            t = e0 + 0.3
            while t < j0: add(thump(0.45), t); t += 1 / 0.75 / 1.0 * 0.66
            add(thump(0.6), l0)
    pr = scenes[11]; add(chime(1.0, NOTES[9]), TIMES['ten'], 0.9)
    rc = scenes[12]
    for k in range(10): add(chime(0.7, NOTES[k]), rc.t0 + ls(rc, k + 1), 0.7)
    add(peep(), TIMES['peep'])
    add(trumpet(TIMES['trumpet'][1] - TIMES['trumpet'][0]), TIMES['trumpet'][0])
    add(whoosh(1.2, 0.18, 9), TIMES['hat'] + 0.05)
    add(train_whistle(1.2, 0.18), TIMES['depart'] - 0.4)
    dp = scenes[13]
    add(chug(dp.t0 + dp.dur - TIMES['depart']), TIMES['depart'])
    return track

def set_times(scenes):
    for i in range(1, 10):
        sc = scenes[1 + i]; tc = ls(sc, len(sc.caps) - 1)
        e0 = sc.t0 + 0.4
        l0 = sc.t0 + tc - 0.35
        if i == 9: l0 = sc.t0 + ls(sc, 2) + 0.9      # Ellie squeezes in during "squish... squash..."
        j0 = l0 - (1.0 if i != 9 else 1.3)
        TIMES[i] = (e0, j0, l0, sc.t0 + tc)
    pr = scenes[11]; TIMES['ten'] = pr.t0 + ls(pr, 5)
    dp = scenes[13]
    TIMES['peep'] = dp.t0 + le(dp, 0) - 1.0
    TIMES['trumpet'] = (dp.t0 + le(dp, 2) - 1.55, dp.t0 + le(dp, 2) - 0.2)
    TIMES['hat'] = TIMES['trumpet'][0] + 0.25
    TIMES['depart'] = dp.t0 + ls(dp, 4) + 0.9

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    set_times(scenes)
    track = post_sfx(scenes, track)
    print("total", round(total, 1))
    for i, sc in enumerate(scenes):
        print(i, round(sc.t0, 1), round(sc.dur, 1), [(round(a, 2), round(b, 2)) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.dirname(ST), exist_ok=True)
        print(still(scenes, W, H, [float(x) for x in sys.argv[2:]], ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Counting_Train_Count_1_to_10_EN.mp4'),
               bpm=BPM, seed=31, key=62, mood='happy')
