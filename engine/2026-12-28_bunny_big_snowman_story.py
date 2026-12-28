# WonderTales Kids - Story (long, 16:9) "Bunny's Big Snowman" - words, plot and chords written fresh.
# Moral: big jobs are easier together; it's okay to ask for help.
# Bunny wants to build the biggest snowman ALL BY MYSELF, can't lift the head ball (wobble... PLOP into soft snow),
# kids are asked what Bunny should do, Bunny asks friends, they lift it together, then Bunny eats the carrot nose (silly ending)
# and they use a pinecone instead.
# Rich style layer (wt_rich): shaded rim-lit characters, big eyes. New original characters: Toby the Fox cub, Ruby the Robin.
# Voices: narrator en_US-hfc_female (Karishma's pick), Bunny en_US-amy, Toby en_US-ryan, Ruby = amy pitched up.
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import (Scene, build, render, still, chime, SR, FPS, clamp, ease, lerp, appear, hexc, mixc, OUT,
                circle, ellipse, rrect, text, pop_word, sparkle, think_dots, heart, snowflake, sh_rrect)
import cairocffi as cairo
from wt_rich import *

W, H = 1920, 1080
GY = 860
BALLX, R1, R2 = 1150, 150, 95          # snowman base x, base radius, head radius
HEADY = GY - 2 * R1 - R2 + 22          # head ball centre when stacked
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-28')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/afcc8791-3b77-5b50-b70c-dac942b33462/scratchpad/st2/snow'

# ---------------------------------------------------------------- voices
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
def my_tts(txt, lang='en', speed=None):
    pause = 0.0
    if '<<' in txt:
        txt, p = txt.split('<<'); pause = float(p.strip('>'))
    if lang == 'en_r':                                     # Ruby the Robin: amy, pitched up a little
        a = _tts(txt, 'en_b', 0.95); k = 1.2
        a = np.interp(np.arange(0, len(a), k), np.arange(len(a)), a).astype(np.float32)
    else:
        a = _tts(txt, lang, 1.02 if lang == 'en' else 0.98)
    if pause: a = np.concatenate([a, np.zeros(int(pause * SR), dtype=np.float32)])
    return a
wt.tts = my_tts

VO = {'N': 'en', 'B': 'en_b', 'T': 'en_m', 'R': 'en_r'}
def L(s, who='N', pause=0.0):
    cap = s if who == 'N' else '"' + s + '"'
    return (s + (f'<<{pause}>>' if pause else ''), VO[who], cap)

def ls(sc, i): return sc.caps[i][0]
def le(sc, i): return sc.caps[i][1]
def frac(sc, t, i): return clamp((t - ls(sc, i)) / max(0.01, le(sc, i) - ls(sc, i)))
def mouth(sc, t, who):
    for i, (st, env) in enumerate(sc.env):
        if sc.who[i] == who:
            k = int((t - st) * FPS)
            if 0 <= k < len(env): return 0.12 + 0.85 * env[k]
    return 0.12
def blink(T, ph=0.0): return (T + ph) % 3.7 < 0.13
def hop(T, amp=26, sp=7): return abs(math.sin(T * sp)) * amp

def cam(ctx, z, cx, cy):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = clamp(cx, hw, W - hw); cy = clamp(cy, hh, H - hh)
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- scenery
rng = random.Random(28)
FLAKES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(7, 16), rng.uniform(25, 60), rng.uniform(0, 6)) for _ in range(70)]
SPARK = [(rng.uniform(0, W), rng.uniform(GY - 120, H), rng.uniform(4, 9), rng.uniform(0, 6)) for _ in range(40)]

def pine_r(ctx, x, y, s, haze=0.0):
    hz = lambda h: '%02x%02x%02x' % tuple(int(c * 255) for c in mixc(h, 'dce9f8', haze)[:3])
    ctx.new_path(); rrect(ctx, x - s * 0.06, y - s * 0.22, s * 0.12, s * 0.24, s * 0.03)
    grad_fill(ctx, hz('8a5a3c'), x, y - s * 0.1, s * 0.15, lw=max(2, s * 0.012))
    for i, (w, yy) in enumerate([(0.42, 0.18), (0.34, 0.45), (0.25, 0.7)]):
        top = y - (yy + 0.4) * s
        ctx.new_path(); ctx.move_to(x - w * s, y - yy * s)
        ctx.curve_to(x - w * s * 0.5, y - yy * s + s * 0.04, x + w * s * 0.5, y - yy * s + s * 0.04, x + w * s, y - yy * s)
        ctx.line_to(x, top); ctx.close_path()
        grad_fill(ctx, hz('2f7d5b'), x, y - (yy + 0.2) * s, w * s, lw=max(2, s * 0.012), rim='e9fbff')
        # snow cap
        ctx.new_path(); ctx.move_to(x, top)
        ctx.line_to(x + w * s * 0.42, top + s * 0.17)
        for k in range(3):
            ctx.curve_to(x + w * s * (0.42 - k * 0.28 - 0.05), top + s * 0.23, x + w * s * (0.42 - k * 0.28 - 0.2), top + s * 0.23, x + w * s * (0.42 - (k + 1) * 0.28), top + s * 0.18)
        ctx.close_path()
        grad_fill(ctx, hz('ffffff'), x, top + s * 0.1, w * s * 0.5, k_lo=0.12, lw=max(1.5, s * 0.009))

def cottage(ctx, x, y, s):
    """Bunny's little snowy cottage (x = centre, y = base)."""
    ctx.new_path(); rrect(ctx, x - s * 0.45, y - s * 0.55, s * 0.9, s * 0.55, s * 0.04); grad_fill(ctx, 'e9b07a', x, y - s * 0.3, s * 0.5, lw=4)
    ctx.set_source_rgba(0.55, 0.33, 0.2, 0.35); ctx.set_line_width(3)
    for k in range(1, 5):
        ctx.new_path(); ctx.move_to(x - s * 0.45, y - s * 0.55 + k * s * 0.11); ctx.line_to(x + s * 0.45, y - s * 0.55 + k * s * 0.11); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - s * 0.1, y - s * 0.34, s * 0.2, s * 0.34, s * 0.09); grad_fill(ctx, 'c0504d', x, y - s * 0.17, s * 0.2, lw=4)
    circle(ctx, x + s * 0.05, y - s * 0.17, s * 0.018, hexc('ffd23f'), False)
    for sx in (-0.29, 0.29):
        g = cairo.RadialGradient(x + sx * s, y - s * 0.32, 0, x + sx * s, y - s * 0.32, s * 0.12)
        g.add_color_stop_rgb(0, 1, 0.95, 0.65); g.add_color_stop_rgb(1, 1, 0.8, 0.4)
        rrect(ctx, x + sx * s - s * 0.08, y - s * 0.4, s * 0.16, s * 0.15, s * 0.03); ctx.set_source(g); ctx.fill_preserve()
        ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()
        ctx.new_path(); ctx.move_to(x + sx * s, y - s * 0.4); ctx.line_to(x + sx * s, y - s * 0.25); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - s * 0.58, y - s * 0.5); ctx.line_to(x, y - s * 0.95); ctx.line_to(x + s * 0.58, y - s * 0.5)
    for k in range(5):
        x0 = x + s * 0.58 - k * s * 0.232
        ctx.curve_to(x0 - s * 0.05, y - s * 0.4, x0 - s * 0.18, y - s * 0.4, x0 - s * 0.232, y - s * 0.5)
    ctx.close_path(); grad_fill(ctx, 'ffffff', x, y - s * 0.7, s * 0.6, k_lo=0.15, lw=4)

def backdrop(ctx, T, house=True):
    rich_sky(ctx, W, H, top='79b4e6', mid='bcdff6', low='f1f7ff', sunx=0.86, suny=0.13)
    soft_cloud(ctx, (320 + T * 8) % (W + 400) - 200, 170, 120)
    soft_cloud(ctx, (1180 + T * 5) % (W + 400) - 200, 110, 80, 0.85)
    hill_layer(ctx, W, H, 520, 60, 'e4eefa', 'cfdff2', 11, haze=0.25)
    for x, s in ((120, 230), (260, 190), (1380, 210), (1530, 250), (1700, 200)): pine_r(ctx, x, 560, s, haze=0.5)
    hill_layer(ctx, W, H, 640, 50, 'fbfdff', 'e3edf9', 5, haze=0.0, outline=True)
    if house: cottage(ctx, 360, 690, 330)
    for x, s in ((1820, 420), (1660, 300)): pine_r(ctx, x, 735, s)
    # snowy field
    g = cairo.LinearGradient(0, 700, 0, H); g.add_color_stop_rgb(0, *hexc('f6faff')[:3]); g.add_color_stop_rgb(1, *hexc('d3e2f4')[:3])
    ctx.new_path(); ctx.move_to(0, 735); ctx.curve_to(500, 700, 1300, 760, W, 715); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*hexc('9fb3cc')); ctx.set_line_width(3); ctx.stroke()
    for (x, y, s, ph) in SPARK:
        sparkle(ctx, x, y, s, 0.35 + 0.65 * abs(math.sin(T * 2 + ph)))

def falling_snow(ctx, T, a=0.9):
    for (x0, y0, s, sp, ph) in FLAKES:
        y = (y0 + T * sp) % (H + 40) - 20; x = x0 + math.sin(T * 0.8 + ph) * 25
        snowflake(ctx, x, y, s, rot=T * 0.5 + ph, a=a * 0.85)

def title_card(ctx, t, l1, l2, y=150, col='ff6f96', start=0.15):
    k = appear(t, start, 0.6)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, l1, 0, -60, 96, hexc('ffffff')); text(ctx, l2, 0, 55, 120, hexc(col)); ctx.restore()

# ---------------------------------------------------------------- props
def snowball(ctx, x, y, r, rot=0.0, shadow=True):
    if shadow: soft_shadow(ctx, x, y + r * 0.95, r * 0.95, r * 0.18, 0.25)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    grad_fill(ctx, 'f7fbff', x, y, r, k_hi=0.6, k_lo=0.2, lw=max(3, r * 0.035), rim='fff3d6')
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r * 0.97, 0, 2 * math.pi); ctx.clip()
    for k in range(7):                      # little lumps that turn as it rolls
        a = rot + k * 2.4; rr = r * (0.35 + 0.08 * (k % 3) + 0.4 * ((k * 37) % 10) / 10)
        ellipse(ctx, x + math.cos(a) * rr * 0.9, y + math.sin(a) * rr * 0.9, r * 0.12, r * 0.07, hexc('c9d8ee', 0.55), False, rot=a)
    ctx.restore()

def pebble(ctx, x, y, r):
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.scale(r, r * 0.85); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    grad_fill(ctx, '3d3a4a', x, y, r, k_hi=0.35, lw=2)

def stick(ctx, x0, y0, x1, y1, w=10):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    mx, my = lerp(x0, x1, 0.6), lerp(y0, y1, 0.6)
    fx, fy = mx + (y1 - y0) * 0.2 * (1 if x1 > x0 else -1) + (x1 - x0) * 0.25, my - abs(x1 - x0) * 0.25
    for lw_, c in ((w + 6, OUT), (w, hexc('8a5a3c'))):
        ctx.set_source_rgba(*c); ctx.set_line_width(lw_)
        ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.move_to(mx, my); ctx.line_to(fx, fy); ctx.stroke()

def carrot(ctx, x, y, s, rot=0.0, bite=0.0):
    """carrot pointing +x from (x,y); bite 0..1 eats it from the tip."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    L_ = s * (1 - 0.85 * bite)
    for i, a in enumerate((-0.5, 0, 0.5)):
        ctx.save(); ctx.rotate(math.pi + a); ctx.new_path(); ctx.move_to(0, 0)
        ctx.curve_to(s * 0.12, -s * 0.08, s * 0.3, -s * 0.06, s * 0.36, 0); ctx.curve_to(s * 0.3, s * 0.06, s * 0.12, s * 0.08, 0, 0)
        grad_fill(ctx, '52b043', s * 0.18, 0, s * 0.18, lw=2.5); ctx.restore()
    ctx.new_path(); ctx.move_to(0, -s * 0.13)
    if bite < 0.05: ctx.curve_to(L_ * 0.5, -s * 0.1, L_ * 0.9, -s * 0.03, L_, 0); ctx.curve_to(L_ * 0.9, s * 0.03, L_ * 0.5, s * 0.1, 0, s * 0.13)
    else:
        ctx.line_to(L_, -s * 0.1)
        for k in range(3): ctx.curve_to(L_ + s * 0.05, -s * 0.1 + (k + 0.3) * s * 0.067, L_ - s * 0.04, -s * 0.1 + (k + 0.6) * s * 0.067, L_, -s * 0.1 + (k + 1) * s * 0.067)
        ctx.line_to(0, s * 0.13)
    ctx.close_path(); grad_fill(ctx, 'fb8500', L_ * 0.4, 0, max(L_, s * 0.2) * 0.5, lw=3)
    ctx.set_source_rgba(0.6, 0.3, 0.05, 0.5); ctx.set_line_width(2.5)
    for k in (0.25, 0.45, 0.65):
        if k * s < L_ - s * 0.05:
            ctx.new_path(); ctx.move_to(k * s, -s * 0.07); ctx.line_to(k * s + s * 0.03, -s * 0.02); ctx.stroke()
    ctx.restore()

def pinecone(ctx, x, y, s, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); ctx.save(); ctx.scale(s * 0.5, s * 0.3); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    grad_fill(ctx, 'a0663f', 0, 0, s * 0.5, lw=3)
    for i in range(4):
        for j in range(2):
            cx_, cy_ = -s * 0.32 + i * s * 0.2, (j - 0.5) * s * 0.22
            ctx.new_path(); ctx.arc(cx_, cy_, s * 0.07, 0.2, math.pi - 0.2)
            ctx.set_source_rgba(0.35, 0.2, 0.1, 0.8); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

def snowman(ctx, T, head=True, eyes=0.0, arms=0.0, nose=None, nose_k=1.0, smile=0.0, scarf=False):
    snowball(ctx, BALLX, GY - R1, R1, rot=0.3)
    if not head: return
    hy = HEADY
    snowball(ctx, BALLX, hy, R2, rot=1.1, shadow=False)
    if arms > 0:
        k = ease(arms)
        stick(ctx, BALLX - R1 * 0.75, GY - R1 * 1.35, BALLX - R1 * 0.75 - 170 * k, GY - R1 * 1.35 - 90 * k)
        stick(ctx, BALLX + R1 * 0.75, GY - R1 * 1.35, BALLX + R1 * 0.75 + 170 * k, GY - R1 * 1.35 - 90 * k)
    if scarf:
        ctx.new_path(); rrect(ctx, BALLX - R2 * 0.95, hy + R2 * 0.72, R2 * 1.9, R2 * 0.32, R2 * 0.15); grad_fill(ctx, '3a86ff', BALLX, hy + R2 * 0.88, R2, lw=4)
        ctx.new_path(); rrect(ctx, BALLX + R2 * 0.3, hy + R2 * 0.85, R2 * 0.32, R2 * 0.75, R2 * 0.12); grad_fill(ctx, '3a86ff', BALLX + R2 * 0.46, hy + R2 * 1.2, R2 * 0.4, lw=4)
    if eyes > 0:
        k = appear(eyes, 0.0, 1.0) if eyes < 1 else 1.0
        for sx in (-1, 1): pebble(ctx, BALLX + sx * R2 * 0.36, hy - R2 * 0.22, R2 * 0.12 * k)
    if smile > 0:
        for i in range(5):
            if smile * 5 > i:
                a = math.pi * (0.25 + i * 0.125)
                pebble(ctx, BALLX + math.cos(a) * R2 * 0.5, hy + R2 * 0.1 + math.sin(a) * R2 * 0.4, R2 * 0.065)
    if nose == 'carrot': carrot(ctx, BALLX - 6, hy + R2 * 0.06, 110 * nose_k, rot=0.08)
    if nose == 'pine': pinecone(ctx, BALLX + 18, hy + R2 * 0.05, 70 * nose_k, rot=0.1)

# ---------------------------------------------------------------- characters
def scarf(ctx, x, neck_y, w, col='e63946', face=1):
    ctx.new_path(); rrect(ctx, x - w / 2, neck_y - w * 0.13, w, w * 0.26, w * 0.12); grad_fill(ctx, col, x, neck_y, w * 0.5, lw=3.5)
    ctx.new_path(); rrect(ctx, x + face * w * 0.18 - w * 0.09, neck_y, w * 0.18, w * 0.5, w * 0.07); grad_fill(ctx, col, x + face * w * 0.18, neck_y + w * 0.25, w * 0.25, lw=3.5)
    ctx.set_source_rgba(1, 1, 1, 0.6); ctx.set_line_width(w * 0.04)
    for k in (0.15, 0.3):
        ctx.new_path(); ctx.move_to(x + face * w * 0.18 - w * 0.08, neck_y + w * k + w * 0.12); ctx.line_to(x + face * w * 0.18 + w * 0.08, neck_y + w * k + w * 0.12); ctx.stroke()

def bunny_w(ctx, x, y, s, T, scarf_on=True, face=1, **kw):
    bunny_r(ctx, x, y, s, T, face=face, **kw)
    if scarf_on: scarf(ctx, x, y - s * 0.47, s * 0.36, 'e63946', face)

def fox_r(ctx, x, y, s, t, face=1, look=(0.3, -0.1), mouth=0.12, blink=False, arms_up=0.0, scarf_on=True):
    """Toby the Fox cub (original). x,y = feet."""
    soft_shadow(ctx, x, y + s * 0.01, s * 0.36, s * 0.065)
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    orc, wh, dk = 'f28c38', 'fff4e8', '6b3f2f'
    sw = math.sin(t * 2.6) * s * 0.04
    def tail_path():
        ctx.new_path(); ctx.move_to(-s * 0.12, -s * 0.12)
        ctx.curve_to(-s * 0.5, -s * 0.02, -s * 0.78 + sw, -s * 0.32, -s * 0.66 + sw, -s * 0.72)
        ctx.curve_to(-s * 0.52 + sw, -s * 0.5, -s * 0.36, -s * 0.36, -s * 0.12, -s * 0.33); ctx.close_path()
    tail_path(); grad_fill(ctx, orc, -s * 0.45, -s * 0.35, s * 0.4, rim='ffd08a', lw=s * 0.018)
    ctx.save(); tail_path(); ctx.clip(); ctx.new_path(); ctx.arc(-s * 0.66 + sw, -s * 0.7, s * 0.17, 0, 2 * math.pi)
    grad_fill(ctx, wh, -s * 0.66 + sw, -s * 0.7, s * 0.17, outline=False); ctx.restore()
    tail_path(); ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.018); ctx.stroke()
    for sgn in (-1, 1): g_ellipse(ctx, sgn * s * 0.1, -s * 0.04, s * 0.09, s * 0.05, dk)
    g_ellipse(ctx, 0, -s * 0.27, s * 0.18, s * 0.23, orc, rim='ffd08a')
    g_ellipse(ctx, s * 0.01, -s * 0.24, s * 0.1, s * 0.16, wh, outline=False)
    for sgn in (-1, 1):
        ang = sgn * (0.3 + arms_up * 2.3)
        ctx.save(); ctx.translate(sgn * s * 0.15, -s * 0.38); ctx.rotate(ang)
        g_ellipse(ctx, 0, s * 0.08, s * 0.05, s * 0.1, orc); g_ellipse(ctx, 0, s * 0.155, s * 0.045, s * 0.035, dk); ctx.restore()
    hx, hy = 0, -s * 0.64
    for sgn in (-1, 1):
        wig = math.sin(t * 3 + sgn) * 0.05
        ctx.save(); ctx.translate(hx + sgn * s * 0.12, hy - s * 0.1); ctx.rotate(sgn * 0.25 + wig)
        ctx.new_path(); ctx.move_to(-s * 0.08, 0); ctx.curve_to(-s * 0.07, -s * 0.12, -s * 0.03, -s * 0.22, 0, -s * 0.27)
        ctx.curve_to(s * 0.03, -s * 0.22, s * 0.07, -s * 0.12, s * 0.08, 0); ctx.close_path()
        grad_fill(ctx, orc, 0, -s * 0.12, s * 0.13, rim='ffd08a', lw=s * 0.015)
        ctx.new_path(); ctx.move_to(-s * 0.04, -s * 0.02); ctx.curve_to(-s * 0.03, -s * 0.1, -s * 0.01, -s * 0.17, 0, -s * 0.2)
        ctx.curve_to(s * 0.01, -s * 0.17, s * 0.03, -s * 0.1, s * 0.04, -s * 0.02); ctx.close_path()
        ctx.set_source_rgba(*hexc(dk)); ctx.fill()
        ctx.restore()
    g_ellipse(ctx, hx, hy, s * 0.21, s * 0.18, orc, rim='ffd08a')
    for sgn in (-1, 1): g_ellipse(ctx, hx + sgn * s * 0.085, hy + s * 0.075, s * 0.1, s * 0.075, wh, outline=False)
    blush(ctx, hx - s * 0.13, hy + s * 0.05, s * 0.045); blush(ctx, hx + s * 0.14, hy + s * 0.05, s * 0.045)
    for sgn in (-1, 1):
        big_eye(ctx, hx + sgn * s * 0.08, hy - s * 0.035, s * 0.82, iris='b8742a', look=look, blink=blink)
    ctx.new_path(); ctx.save(); ctx.translate(hx + s * 0.01, hy + s * 0.05); ctx.scale(s * 0.035, s * 0.025); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    grad_fill(ctx, '2b2030', hx, hy + s * 0.05, s * 0.035, lw=1.5)
    if mouth > 0.2: open_mouth(ctx, hx + s * 0.01, hy + s * 0.1, s * 0.8, mouth)
    else:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.014); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.arc(hx + s * 0.01, hy + s * 0.075, s * 0.045, 0.4, math.pi - 0.4); ctx.stroke()
    ctx.restore()
    if scarf_on: scarf(ctx, x, y - s * 0.46, s * 0.3, '52b043', face)

def robin_r(ctx, x, y, s, t, face=1, flap=0.0, mouth=0.12, blink=False, perched=False):
    """Ruby the Robin (original). x,y = feet; s ~ body height."""
    if perched: soft_shadow(ctx, x, y + s * 0.02, s * 0.35, s * 0.06, 0.2)
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    ctx.set_source_rgba(*hexc('c77b30')); ctx.set_line_width(s * 0.05); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-0.08, 0.08):
        ctx.new_path(); ctx.move_to(dx * s, -s * 0.15); ctx.line_to(dx * s, 0); ctx.stroke()
    ctx.new_path(); ctx.move_to(-s * 0.3, -s * 0.45); ctx.line_to(-s * 0.62, -s * 0.62); ctx.line_to(-s * 0.58, -s * 0.36); ctx.close_path()
    grad_fill(ctx, '7a5236', -s * 0.45, -s * 0.48, s * 0.15, lw=2.5)
    g_ellipse(ctx, 0, -s * 0.5, s * 0.4, s * 0.38, '9a6a45', rim='ffd9a0')
    ctx.save(); ctx.new_path(); ctx.save(); ctx.translate(0, -s * 0.5); ctx.scale(s * 0.4, s * 0.38); ctx.arc(0, 0, 0.97, 0, 2 * math.pi); ctx.restore(); ctx.clip()
    g_ellipse(ctx, s * 0.2, -s * 0.38, s * 0.3, s * 0.3, 'ff6b3d', outline=False)
    g_ellipse(ctx, s * 0.05, -s * 0.18, s * 0.3, s * 0.14, 'fff1e0', outline=False)
    ctx.restore()
    ang = -0.3 - math.sin(flap * math.pi * 2) * 0.9 if flap else -0.15
    ctx.save(); ctx.translate(-s * 0.08, -s * 0.55); ctx.rotate(ang)
    g_ellipse(ctx, -s * 0.15, 0, s * 0.24, s * 0.12, '7a5236'); ctx.restore()
    big_eye(ctx, s * 0.15, -s * 0.64, s * 1.15, iris='3b2a1a', look=(0.4, 0), blink=blink)
    op = clamp((mouth - 0.15) * 1.5) * s * 0.07
    ctx.new_path(); ctx.move_to(s * 0.33, -s * 0.6); ctx.line_to(s * 0.55, -s * 0.555 - op); ctx.line_to(s * 0.35, -s * 0.54 - op * 0.2); ctx.close_path()
    grad_fill(ctx, 'ffb703', s * 0.42, -s * 0.57, s * 0.1, lw=2)
    ctx.new_path(); ctx.move_to(s * 0.34, -s * 0.535); ctx.line_to(s * 0.52, -s * 0.53 + op); ctx.line_to(s * 0.33, -s * 0.5); ctx.close_path()
    grad_fill(ctx, 'f49d00', s * 0.42, -s * 0.52, s * 0.1, lw=2)
    blush(ctx, s * 0.25, -s * 0.5, s * 0.06, 0.4)
    ctx.restore()

def snow_hat(ctx, x, y, s):
    for dx, dy, r in ((0, 0, 0.13), (-0.11, 0.04, 0.09), (0.11, 0.04, 0.09), (0.03, -0.09, 0.08)):
        ctx.new_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); grad_fill(ctx, 'ffffff', x + dx * s, y + dy * s, r * s, k_lo=0.15, lw=3)

def cast_after(ctx, T, sc, t, bx=None, tx=1560, rx=1700, ry=None):
    """fox + robin standing on the right."""
    fox_r(ctx, tx, GY, 400, T, face=-1, look=(0.5, -0.1), mouth=mouth(sc, t, 'T'), blink=blink(T, 1.3))
    robin_r(ctx, rx, ry if ry else GY - 380 - hop(T, 8, 3), 95, T, face=-1, flap=(T * 1.8) % 1, mouth=mouth(sc, t, 'R'), blink=blink(T, 2.1))

# ---------------------------------------------------------------- scenes
def s_title(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.12, 1.0, ease(t / sc.dur)), W / 2, lerp(620, 540, ease(t / sc.dur)))
    backdrop(ctx, T)
    snowman(ctx, T, eyes=1, arms=1, nose='pine', smile=1, scarf=True)
    bunny_w(ctx, 760, GY - hop(T, 34, 6), 380, T, look=(0.6, -0.3), mouth=0.6, arms_up=0.6 + 0.2 * math.sin(T * 6), blink=blink(T))
    robin_r(ctx, BALLX + 5, HEADY - R2 + 6, 80, T, face=-1, flap=0, blink=blink(T, 1.5), perched=True)
    ctx.restore()
    falling_snow(ctx, T)
    title_card(ctx, t, "Bunny's", "BIG SNOWMAN!")

def s_morning(ctx, W_, H_, t, sc, T):
    z = lerp(1.0, 1.15, ease(t / sc.dur))
    ctx.save(); cam(ctx, z, 760, 560)
    backdrop(ctx, T)
    k = ease(t / max(0.1, le(sc, 0)))
    bx = lerp(430, 780, k)
    moving = k < 1
    excited = t > ls(sc, 2) - 0.1
    by = GY - (hop(T, 40, 7) if moving or excited else 0)
    bunny_w(ctx, bx, by, 380, T, look=(0.5, -0.4), mouth=mouth(sc, t, 'B'), surprise=ls(sc, 1) - 0.3 < t < ls(sc, 2),
            arms_up=0.9 if excited else 0.2, ear_wiggle=1.0 if excited else 0.0, blink=blink(T))
    ctx.restore()
    falling_snow(ctx, T)
    pop_word(ctx, "sparkle!", 1250, 330, t, ls(sc, 1) + 0.2, size=90, color='bde0fe', life=1.8, rot=0.06)
    pop_word(ctx, "SNOW!", 1150, 250, t, ls(sc, 2) + 0.05, size=130, color='ffffff', life=1.5)

def s_roll(ctx, W_, H_, t, sc, T):
    k = ease(clamp(t / (le(sc, 1) + 0.2)))
    x = lerp(520, BALLX, k); r = lerp(35, R1, k)
    ctx.save(); cam(ctx, 1.12, lerp(620, 1050, k), 600)
    backdrop(ctx, T)
    snowball(ctx, x, GY - r, r, rot=(x - 520) / max(r, 1) * 1.0)
    bunny_w(ctx, x - r - 110, GY - hop(T, 10, 9) * (k < 1), 340, T, look=(0.6, 0.3), mouth=0.35 if k < 1 else 0.6, arms_up=0.35, blink=blink(T))
    ctx.restore()
    falling_snow(ctx, T, 0.6)
    pop_word(ctx, "ROLL!", 640, 260, t, 0.2, size=100, color='ffd23f', life=1.3, rot=-0.1)
    pop_word(ctx, "ROLL!", 960, 220, t, 1.3, size=110, color='ffd23f', life=1.3, rot=0.06)
    pop_word(ctx, "BIGGER!", 1250, 260, t, ls(sc, 1) + 0.3, size=140, color='ff6f96', life=1.8, rot=-0.05)

def s_toby(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, 1.05, 1150, 560)
    backdrop(ctx, T)
    snowman(ctx, T, head=False)
    kt = ease(clamp((t - 0.1) / 1.4))
    tx = lerp(2100, 1560, kt)
    proud = ls(sc, 1) - 0.1 < t
    bunny_w(ctx, 830, GY, 360, T, look=(-0.6, -0.5) if proud else (0.6, -0.1), mouth=mouth(sc, t, 'B'), arms_up=0.1 if proud else 0.25,
            face=1, blink=blink(T))
    fox_r(ctx, tx, GY - (hop(T, 20, 8) if kt < 1 else 0), 400, T, face=-1, look=(0.5, -0.1), mouth=mouth(sc, t, 'T'), blink=blink(T, 1.3))
    rk = ease(clamp((t - ls(sc, 1)) / 1.2))
    robin_r(ctx, lerp(2050, 1720, rk), lerp(200, GY - 380, rk) - hop(T, 8, 3), 95, T, face=-1, flap=(T * 2.4) % 1, blink=blink(T, 2.1))
    ctx.restore()
    falling_snow(ctx, T, 0.6)
    pop_word(ctx, "WOW!", 1500, 300, t, ls(sc, 0) + 0.1, size=110, color='ffd23f', life=1.4)
    pop_word(ctx, "All by myself!", 760, 250, t, ls(sc, 1) + 0.8, size=80, color='ffffff', life=2.0, rot=-0.04)
    pop_word(ctx, "tweet!", 1640, 330, t, le(sc, 1) + 0.1, size=70, color='ff9b73', life=1.2, rot=0.1)

def s_heavy(ctx, W_, H_, t, sc, T):
    l1, l2, l3 = ls(sc, 1), ls(sc, 2), ls(sc, 4)
    plop = ls(sc, 3)
    z = lerp(1.0, 1.25, ease((t - l1) / 1.5)) if t < plop else lerp(1.25, 1.1, ease((t - plop) / 1.5))
    ctx.save(); cam(ctx, z, 800, 600)
    backdrop(ctx, T)
    snowman(ctx, T, head=False)
    bx = 760; s = 360
    grow = ease(clamp(t / max(0.1, le(sc, 0))))
    if t < l1 - 0.2:                                       # rolling the small ball
        r = lerp(30, R2, grow); x = lerp(400, bx + 150, grow)
        snowball(ctx, x, GY - r, r, rot=x / 40)
        bunny_w(ctx, x - r - 95, GY - hop(T, 8, 9) * (grow < 1), s, T, look=(0.6, 0.3), mouth=0.35, arms_up=0.35, blink=blink(T))
    elif t < plop:                                         # lift... wobble
        lift = ease((t - l1 + 0.2) / 0.8)
        wob = math.sin(T * 9) * (0.0 + 40 * clamp((t - l2) / 0.8))
        bxx = bx + 55
        bunny_w(ctx, bxx, GY, s, T, look=(0, -0.7), mouth=max(0.5, mouth(sc, t, 'B')), arms_up=0.45 + 0.3 * lift, surprise=t > l2, blink=False)
        snowball(ctx, bxx + 135 + wob, GY - lerp(R2, s * 0.55, lift) - math.sin(T * 30) * 3 * lift, R2, rot=1.0, shadow=False)
    else:                                                  # PLOP: ball lands behind, Bunny sits in soft snow
        u = clamp((t - plop) / 0.35)
        bxx = bx + 55
        fx = lerp(bxx + 135, 540, ease(u)); fy = lerp(GY - s * 0.6, GY - R2, u) - math.sin(u * math.pi) * 80
        snowball(ctx, fx, fy, R2, rot=u * 2)
        ctx.save(); ctx.translate(bxx, GY); ctx.scale(1.06, lerp(1.0, 0.88, ease(u))); ctx.translate(-bxx, -GY)
        bunny_w(ctx, bxx, GY, s, T, look=(0.2, -0.6), mouth=mouth(sc, t, 'B') if t > l3 else 0.7, surprise=t < l3 + 0.5,
                blink=blink(T) and t > l3)
        ctx.restore()
        if u >= 1: snow_hat(ctx, bxx, GY - s * 0.86 * 0.88 - 10, s)
        for i in range(6):                                 # snow puffs
            ph = clamp((t - plop) / 0.9)
            if ph < 1:
                a = -math.pi * (0.1 + i * 0.16)
                circle(ctx, bxx + math.cos(a) * 200 * ph, GY - 20 + math.sin(a) * 90 * ph, 22 * (1 - ph) + 4, hexc('ffffff', 1 - ph), False)
    ctx.restore()
    falling_snow(ctx, T, 0.5)
    pop_word(ctx, "HNNNGH!", 820, 230, t, l1 + 0.6, size=110, color='ffd23f', life=1.6, rot=-0.06)
    pop_word(ctx, "wobble... wobble...", 960, 200, t, l2 + 0.05, size=84, color='ffffff', life=1.6)
    pop_word(ctx, "PLOP!", 1000, 260, t, plop + 0.05, size=150, color='bde0fe', life=1.4, rot=0.08)

def s_question(ctx, W_, H_, t, sc, T):
    ans = ls(sc, 1)
    ctx.save(); cam(ctx, lerp(1.25, 1.4, ease(t / sc.dur)), 800, 600)
    backdrop(ctx, T)
    snowman(ctx, T, head=False)
    snowball(ctx, 540, GY - R2, R2, rot=2)
    bunny_w(ctx, 815, GY - (hop(T, 30, 7) if t > ans else 0), 360, T, look=(-0.5, -0.8) if t < ans else (0.6, -0.2),
            mouth=0.12 if t < ans else 0.7, ear_wiggle=1.0 if t > ans else 0.0, arms_up=0.8 if t > ans else 0.15, blink=blink(T))
    if t < ans + 0.2: snow_hat(ctx, 815, GY - 360 * 0.86 - 10, 360)
    if ls(sc, 0) + 1.0 < t < ans: think_dots(ctx, 930, 420, 40, T)
    ctx.restore()
    if ls(sc, 0) + 1.2 < t < ans:
        for i in range(3):
            ph = (T * 0.7 + i * 0.33) % 1
            text(ctx, "?", 1150 + i * 170, 420 - ph * 160, 120 + i * 10, hexc('ffd23f', 1 - ph))
    if t > ans:
        for i in range(8):
            a = i * math.pi / 4 + T; sparkle(ctx, 1000 + math.cos(a) * 140, 300 + math.sin(a) * 90, 28)
    pop_word(ctx, "ASK FOR HELP!", W / 2, 180, t, ans + 0.4, size=120, color='ffd23f', life=2.6, rot=-0.03)

def s_ask(ctx, W_, H_, t, sc, T):
    l1, l2 = ls(sc, 1), ls(sc, 2)
    ctx.save(); cam(ctx, 1.0, W / 2, H / 2)
    backdrop(ctx, T)
    snowman(ctx, T, head=False)
    snowball(ctx, 600, GY - R2, R2, rot=2)
    kf = ease(clamp((t - l1) / 1.6))
    fx = lerp(1560, 790, kf)
    bunny_w(ctx, 420, GY - (hop(T, 20, 7) if t < l1 else 0), 360, T, look=(0.6, -0.2), mouth=mouth(sc, t, 'B'), arms_up=0.7 if t < l1 else 0.3, blink=blink(T))
    fox_r(ctx, fx, GY - (hop(T, 22, 8) if 0 < kf < 1 else 0), 400, T, face=-1, look=(-0.5, -0.1), mouth=mouth(sc, t, 'T'), blink=blink(T, 1.3), arms_up=0.6 if t > l2 else 0)
    kr = ease(clamp((t - l2 + 0.6) / 1.4))
    robin_r(ctx, lerp(1720, 640, kr), lerp(GY - 380, 520, kr) - math.sin(T * 4) * 12, 95, T, face=-1, flap=(T * 3) % 1, mouth=mouth(sc, t, 'R'), blink=blink(T, 2.1))
    ctx.restore()
    falling_snow(ctx, T, 0.5)
    pop_word(ctx, "please?", 420, 300, t, ls(sc, 0) + 1.2, size=80, color='ffffff', life=1.6, rot=-0.06)
    pop_word(ctx, "OF COURSE!", 1150, 250, t, l1 + 0.2, size=110, color='ffd23f', life=1.6)
    pop_word(ctx, "tweet tweet!", 820, 300, t, l2 + 0.1, size=80, color='ff9b73', life=1.5, rot=0.08)

def s_lift(ctx, W_, H_, t, sc, T):
    l1, l2 = ls(sc, 4), ls(sc, 5)
    walk = ease(clamp((t - l1) / max(0.5, l2 + 1.0 - l1)))
    up = ease(clamp((t - l2 - 1.0) / 1.0))
    bx_ = lerp(600, BALLX, walk)
    hold = ease(clamp(t / 0.8))
    by_ = lerp(GY - R2, GY - 230, hold); by_ = lerp(by_, HEADY, up)
    ctx.save(); cam(ctx, 1.08, lerp(760, 1080, walk), 560)
    backdrop(ctx, T)
    snowman(ctx, T, head=False)
    cheer = t > l2 + 2.1
    bpos = bx_ - 190 - 20 * up; tpos = bx_ + 205 + 30 * up
    j = hop(T, 30, 7) if cheer else (hop(T, 8, 9) if 0 < walk < 1 else 0)
    bunny_w(ctx, bpos, GY - j, 360, T, look=(0.6, -0.5), mouth=0.6 if cheer else 0.35, arms_up=1.0 if cheer else 0.55 + 0.45 * up, blink=blink(T))
    snowball(ctx, bx_, by_, R2, rot=1.1 * up + 2 * (1 - up), shadow=up < 0.1 and hold < 0.2)
    if up >= 1: snowman(ctx, T)                            # stacked (draw stacked version on top)
    fox_r(ctx, tpos, GY - j, 400, T, face=-1, look=(-0.6, -0.5), mouth=0.6 if cheer else 0.3, arms_up=1.0 if cheer else 0.55 + 0.45 * up, blink=blink(T, 1.3))
    robin_r(ctx, bx_ + 20, by_ - R2 - 70 - math.sin(T * 5) * 15, 90, T, face=-1, flap=(T * 4) % 1, blink=blink(T, 2.1))
    ctx.restore()
    falling_snow(ctx, T, 0.5)
    for i, w_ in enumerate(("1", "2", "3", "LIFT!")):
        pop_word(ctx, w_, 560 + i * 250, 230, t, ls(sc, i + 1) + 0.05, size=140 if i < 3 else 150, color='ffd23f' if i < 3 else 'ff6f96', life=1.0 if i < 3 else 1.6)
    pop_word(ctx, "HOORAY!", W / 2, 200, t, l2 + 2.2, size=150, color='ffd23f', life=2.2)

def s_decorate(ctx, W_, H_, t, sc, T):
    l0, l1, l2 = ls(sc, 0), ls(sc, 1), ls(sc, 2)
    e_k = clamp((t - l0 - 0.8) / 0.5); a_k = clamp((t - l1 - 0.5) / 0.7)
    ctx.save(); cam(ctx, 1.12, 1100, 520)
    backdrop(ctx, T)
    snowman(ctx, T, eyes=e_k if t > l0 + 0.8 else 0, arms=a_k, smile=clamp((t - l0 - 1.0) / 0.8))
    kr = ease(clamp((t - l0) / 0.9))
    robin_r(ctx, lerp(1500, BALLX + 70, kr), lerp(300, HEADY - 140, kr) - math.sin(T * 5) * 10, 90, T, face=-1, flap=(T * 3.5) % 1, blink=blink(T, 2.1))
    if t < l0 + 0.8:
        for k in (-1, 1): pebble(ctx, lerp(1500, BALLX + 70, kr) + 18 * k, lerp(300, HEADY - 140, kr) + 10, 11)
    fox_r(ctx, 1450, GY, 400, T, face=-1, look=(-0.6, -0.4), mouth=0.35, blink=blink(T, 1.3), arms_up=0.6 if l1 < t < l1 + 0.6 else 0.2)
    if l1 - 0.2 < t < l1 + 0.5:
        stick(ctx, 1500, GY - 260, 1620, GY - 340)
    held = t > l2 - 0.2
    bunny_w(ctx, 800, GY - (hop(T, 24, 7) if held else 0), 360, T, look=(0.6, -0.3), mouth=mouth(sc, t, 'B') if held else 0.35, arms_up=0.75 if held else 0.25, blink=blink(T))
    if held:
        k = appear(t, l2 - 0.2, 0.5)
        carrot(ctx, 800 + 110, GY - 360 * 0.62 - 40, 120 * k, rot=-0.6)
    ctx.restore()
    falling_snow(ctx, T, 0.5)
    pop_word(ctx, "shiny!", 1350, 200, t, l0 + 1.0, size=90, color='ffffff', life=1.4)
    pop_word(ctx, "snap!", 1600, 330, t, l1 + 0.4, size=90, color='ffd23f', life=1.2, rot=0.1)
    pop_word(ctx, "CARROT!", 700, 190, t, l2 + 0.6, size=110, color='fb8500', life=1.6)

def s_munch(ctx, W_, H_, t, sc, T):
    l1, l2, l3 = ls(sc, 1), ls(sc, 2), ls(sc, 3)
    bite = ease(clamp((t - l1) / max(0.5, le(sc, 1) - l1)))
    zin = ease(clamp(t / 1.2)) * (1 - ease(clamp((t - l2) / 0.8)))
    ctx.save(); cam(ctx, 1.12 + 0.18 * zin, lerp(1100, 900, zin), lerp(520, 580, zin))
    backdrop(ctx, T)
    pine_nose = t > l3 + 1.4
    snowman(ctx, T, eyes=1, arms=1, smile=1, nose='pine' if pine_nose else None, nose_k=appear(t, l3 + 1.4, 0.5) if pine_nose else 1)
    laugh = l2 < t < l3 + 1.0
    robin_r(ctx, BALLX + 5, HEADY - R2 + 6 - (hop(T, 12, 8) if laugh else 0), 80, T, face=-1, mouth=0.6 if laugh else mouth(sc, t, 'R'), blink=blink(T, 2.1), perched=True)
    tx = lerp(1450, 1420, 0)
    fox_r(ctx, 1450, GY - (hop(T, 16, 8) if laugh else 0), 400, T, face=-1, look=(-0.6, -0.3), mouth=0.7 if laugh else mouth(sc, t, 'T'), blink=blink(T, 1.3) or laugh,
          arms_up=0.7 if t > l3 + 0.8 else 0.2)
    if l3 + 0.6 < t < l3 + 1.4: pinecone(ctx, 1520, GY - 330, 70, 0.3)
    eating = l1 - 0.2 < t < l2
    bunny_w(ctx, 800, GY, 360, T, look=(0.7, 0.2) if eating else (0.3, -0.3), mouth=(0.25 + 0.6 * abs(math.sin(T * 11))) if eating else mouth(sc, t, 'B'),
            arms_up=0.6, blink=blink(T) or (l2 < t < l3), ear_wiggle=1.0 if eating else 0.0, surprise=l2 - 0.1 < t < l2 + 1.5)
    if bite < 1: carrot(ctx, 800 + 30 + 60 * (1 - bite), GY - 360 * 0.6 - 30, 120, rot=math.pi - 0.15, bite=bite)
    if t < l1 - 0.1:                                       # yummy smell lines
        for i in range(3):
            ph = (T * 0.8 + i * 0.33) % 1
            ctx.set_source_rgba(1, 1, 1, 1 - ph); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            x0 = 900 + i * 40; y0 = GY - 330 - ph * 120
            ctx.new_path(); ctx.move_to(x0, y0); ctx.curve_to(x0 + 20, y0 - 20, x0 - 20, y0 - 40, x0, y0 - 60); ctx.stroke()
    ctx.restore()
    pop_word(ctx, "sniff sniff...", 760, 200, t, ls(sc, 0) + 0.5, size=84, color='ffffff', life=1.8)
    d = le(sc, 1) - l1
    pop_word(ctx, "MUNCH!", 600, 230, t, l1 + 0.05, size=120, color='fb8500', life=1.1, rot=-0.1)
    pop_word(ctx, "CRUNCH!", 1250, 250, t, l1 + d * 0.55, size=120, color='fb8500', life=1.1, rot=0.08)
    pop_word(ctx, "OOPS!", W / 2, 200, t, l2 + 0.05, size=150, color='ff6f96', life=1.6)
    pop_word(ctx, "HA HA HA!", 1350, 200, t, l2 + 1.4, size=100, color='ffd23f', life=1.8, rot=0.05)
    pop_word(ctx, "TA-DA!", 1500, 240, t, l3 + 1.5, size=120, color='ffd23f', life=1.6)

def s_moral(ctx, W_, H_, t, sc, T):
    l2 = ls(sc, 2)
    ctx.save(); cam(ctx, lerp(1.15, 1.0, ease(t / 3)), 1000, 560)
    backdrop(ctx, T)
    snowman(ctx, T, eyes=1, arms=1, smile=1, nose='pine', scarf=t > 0.5)
    wave = t > l2 - 0.3
    bunny_w(ctx, 760, GY - hop(T, 20, 5), 360, T, look=(0.5, -0.3), mouth=mouth(sc, t, 'B'), arms_up=(0.7 + 0.3 * math.sin(T * 8)) if wave else 0.5, blink=blink(T))
    fox_r(ctx, 1480, GY - hop(T, 20, 5 + 0.3), 400, T, face=-1, look=(-0.4, -0.3), mouth=0.5, arms_up=(0.7 + 0.3 * math.sin(T * 8 + 1)) if wave else 0.5, blink=blink(T, 1.3))
    robin_r(ctx, BALLX + 5, HEADY - R2 + 6 - hop(T, 14, 6), 80, T, face=-1, flap=(T * 2) % 1 if wave else 0, blink=blink(T, 2.1), perched=True)
    for i in range(4):
        ph = ((t * 0.5) + i * 0.25) % 1
        heart(ctx, 900 + i * 130 + math.sin(t * 3 + i) * 15, 520 - ph * 220, 28, ['ff5d8f', 'ff8fab', 'ffb703', 'ff5d8f'][i], a=1 - ph)
    ctx.restore()
    falling_snow(ctx, T, 0.7)
    k = appear(t, ls(sc, 0) + 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 150); ctx.scale(k, k)
    text(ctx, "Together is better!", 0, 0, 110, hexc('ffd23f')); ctx.restore()

# ---------------------------------------------------------------- words (original)
def S(draw, lines, pad=0.7, **kw):
    sc = Scene(draw, [l for l, w in lines], pad=pad, **kw); sc.who = [w for l, w in lines]; return sc
def ln(s, who='N', pause=0.0): return (L(s, who, pause), who)

scenes = [
    S(s_title, [ln("Bunny's Big Snowman!")], pad=1.6),
    S(s_morning, [ln("One snowy morning, Bunny hopped outside."), ln("Everything was white and sparkly!"),
                  ln("Snow! I'm going to build the biggest snowman ever!", 'B')], pad=0.6),
    S(s_roll, [ln("Roll, roll, roll! The snowball grew bigger..."), ln("and bigger... and BIGGER!")], pad=0.8),
    S(s_toby, [ln("Wow, Bunny! That's a giant snowball! Do you want some help?", 'T'),
               ln("No thanks, Toby! I can do it all by myself!", 'B')], pad=1.2),
    S(s_heavy, [ln("Bunny rolled a smaller snowball for the snowman's head."), ln("Now... up it goes! Hnnngh!", 'B'),
                ln("Wobble... wobble..."), ln("PLOP!"), ln("Oh dear. It's too heavy for one little bunny.", 'B')], pad=0.6),
    S(s_question, [ln("Hmm. What do you think Bunny should do?", 'N', 2.6), ln("Yes! Bunny can ask friends for help!")], pad=0.9),
    S(s_ask, [ln("Toby! Ruby! Can you help me, please?", 'B'), ln("Of course! That's what friends are for!", 'T'),
              ln("Tweet tweet! Me too!", 'R')], pad=0.6),
    S(s_lift, [ln("Bunny and Toby held the snowball together."), ln("One..."), ln("two..."), ln("three..."), ln("LIFT!"),
               ln("Up, up, up... and on it goes! Hooray!")], pad=1.4),
    S(s_decorate, [ln("Ruby brought two shiny pebbles for the eyes."), ln("Toby found two sticks for the arms."),
                   ln("And I have a crunchy carrot for the nose!", 'B')], pad=0.7),
    S(s_munch, [ln("But the carrot smelled sooo yummy..."), ln("Munch, munch, crunch!", 'B'),
                ln("Oops! Bunny ate the snowman's nose!"), ln("Ha ha! Let's use a pinecone instead!", 'T')], pad=2.2),
    S(s_moral, [ln("Big jobs are easier when friends work together."), ln("And it's always okay to ask for help!"),
                ln("Thank you, friends! Bye bye!", 'B')], pad=2.0),
]

def post_sfx(scenes, track):
    def at(sc, lt, f, v=0.8):
        sig = chime(0.9, f); i = int((sc.t0 + lt) * SR); j = min(len(track), i + len(sig)); track[i:j] += sig[:j - i] * v
    at(scenes[0], 0.3, 1320)
    h = scenes[4]; at(h, ls(h, 3), 660)          # plop
    at(scenes[5], ls(scenes[5], 1) + 0.1, 1568)                               # idea
    lf = scenes[7]; at(lf, ls(lf, 5) + 2.1, 1760); at(lf, ls(lf, 5) + 2.35, 2093)
    at(scenes[8], ls(scenes[8], 0) + 1.0, 1760, 0.5)
    m = scenes[9]; at(m, ls(m, 3) + 1.45, 1568); at(m, ls(m, 3) + 1.65, 2093)
    return track

if __name__ == '__main__':
    scenes, track, total = build(scenes, gap=0.3)
    track = post_sfx(scenes, track)
    print("total", round(total, 1))
    for i, sc in enumerate(scenes):
        print(i, round(sc.t0, 1), round(sc.dur, 1), [(round(a, 2), round(b, 2)) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.dirname(ST), exist_ok=True)
        st = [float(x) for x in sys.argv[2:]]
        print(still(scenes, W, H, st, ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Bunnys_Big_Snowman_Teamwork_Story_EN.mp4'),
               bpm=96, seed=28, key=64, mood='calm')
