# WonderTales Kids - Fun Fact Short (vertical) "Octopus Fun Facts!" - words, drawings and chords written fresh.
# Settled facts used: an octopus has 8 arms; it has 3 hearts; its blood is blue (copper-based hemocyanin);
# it can change colour (and skin pattern) to blend in and hide; its suckers can taste what they touch.
# New original characters: Opal the Octopus (host), Finn the little fish.
# Voices: narrator en_US-hfc_female (Karishma's pick), Opal en_US-amy, Finn = ryan pitched up a little.
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import (Scene, build, render, still, chime, SR, FPS, clamp, ease, lerp, appear, hexc, mixc, OUT,
                circle, ellipse, rrect, text, pop_word, sparkle, heart, star)
import cairocffi as cairo
from wt_rich import grad_fill, g_ellipse, soft_shadow, big_eye, blush, open_mouth

W, H = 1080, 1920
SAND = 1330
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-29')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/0218b139-f3c6-5b7d-a0ea-90bb7499a8e1/scratchpad/st/octo'
PINK, ROCK = 'ff7eb6', '9a8574'
MIDS = [(0, 0)] * 8

# ---------------------------------------------------------------- voices
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
def my_tts(txt, lang='en', speed=None):
    if lang == 'en_f':                                     # Finn the fish: ryan, pitched up
        a = _tts(txt, 'en_m', 0.95); k = 1.18
        return np.interp(np.arange(0, len(a), k), np.arange(len(a)), a).astype(np.float32)
    return _tts(txt, lang, 1.0 if lang == 'en' else 0.98)
wt.tts = my_tts

def ls(sc, i): return sc.caps[i][0]
def talk_for(sc, t, idxs):
    for i, (st, env) in enumerate(sc.env):
        if i in idxs:
            k = int((t - st) * FPS)
            if 0 <= k < len(env): return env[k]
    return 0.0

rng = random.Random(29)
BUBS = [(rng.uniform(40, W - 40), rng.uniform(0, 1), rng.uniform(8, 22), rng.uniform(0.05, 0.12)) for _ in range(26)]
SPECK = [(rng.uniform(0, W), rng.uniform(SAND + 40, H), rng.uniform(3, 7)) for _ in range(70)]

# ---------------------------------------------------------------- scenery
def sea(ctx, T, top='7fe0ff', bot='2f7fd6'):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc(top)[:3]); g.add_color_stop_rgb(1, *hexc(bot)[:3])
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    for i in range(5):                                               # soft light rays
        x0 = 80 + i * 230 + math.sin(T * 0.5 + i) * 40
        ctx.new_path(); ctx.move_to(x0 - 40, -10); ctx.line_to(x0 + 40, -10); ctx.line_to(x0 + 200, SAND); ctx.line_to(x0 + 60, SAND); ctx.close_path()
        lg = cairo.LinearGradient(0, 0, 0, SAND); lg.add_color_stop_rgba(0, 1, 1, 1, 0.22); lg.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(lg); ctx.fill()
    # far reef silhouettes
    ctx.new_path(); ctx.move_to(0, SAND - 120)
    for k in range(7):
        ctx.curve_to(k * 160 + 50, SAND - 230 - (k % 3) * 40, k * 160 + 110, SAND - 200, (k + 1) * 160, SAND - 130 - (k % 2) * 30)
    ctx.line_to(W, SAND + 10); ctx.line_to(0, SAND + 10); ctx.close_path()
    ctx.set_source_rgba(*mixc(bot, '7fe0ff', 0.35, 0.55)); ctx.fill()

def sand(ctx, T):
    ctx.new_path(); ctx.move_to(0, SAND + 20); ctx.curve_to(300, SAND - 30, 700, SAND + 40, W, SAND - 5); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    g = cairo.LinearGradient(0, SAND, 0, H); g.add_color_stop_rgb(0, *hexc('f9dfa5')[:3]); g.add_color_stop_rgb(1, *hexc('e0b36a')[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()
    for (x, y, r) in SPECK: circle(ctx, x, y, r, hexc('c9944e', 0.5), False)

def seaweed(ctx, x, y, h, T, col='3fbf6a', ph=0.0):
    pts = []
    for k in range(13):
        u = k / 12; pts.append((x + math.sin(T * 1.6 + ph + u * 3.5) * 30 * u, y - h * u))
    for lw_, c in ((30, OUT), (22, hexc(col))):
        ctx.new_path(); ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.set_source_rgba(*c); ctx.set_line_width(lw_); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    for k in range(2, 12, 2):                                         # little leaves
        px, py = pts[k]; sgn = 1 if k % 4 == 0 else -1
        g_ellipse(ctx, px + sgn * 26, py, 28, 12, col, rot=sgn * -0.5, lw=3)

def coral(ctx, x, y, s, T, col='ff8a65'):
    branches = [(0, 0, 0, -1.0), (0, -0.45, -0.45, -0.95), (0, -0.4, 0.5, -0.85), (-0.25, -0.7, -0.6, -1.05), (0.28, -0.62, 0.62, -0.95)]
    for lw_, c in ((s * 0.16, OUT), (s * 0.12, hexc(col))):
        for (x0, y0, x1, y1) in branches:
            ctx.new_path(); ctx.move_to(x + x0 * s, y + y0 * s); ctx.line_to(x + x1 * s, y + y1 * s)
            ctx.set_source_rgba(*c); ctx.set_line_width(lw_); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for (x0, y0, x1, y1) in branches:
        circle(ctx, x + x1 * s, y + y1 * s, s * 0.035, mixc(col, 'ffffff', 0.5), False)

def starfish(ctx, x, y, s, rot=0.0, col='ffb703'):
    ctx.new_path()
    for k in range(10):
        a = rot - math.pi / 2 + k * math.pi / 5; r = s if k % 2 == 0 else s * 0.45
        (ctx.move_to if k == 0 else ctx.line_to)(x + math.cos(a) * r, y + math.sin(a) * r)
    ctx.close_path(); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    grad_fill(ctx, col, x, y, s, lw=4)
    for k in range(5):
        a = rot - math.pi / 2 + k * 2 * math.pi / 5
        circle(ctx, x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.5, s * 0.07, mixc(col, 'ffffff', 0.55), False)

def shell(ctx, x, y, s, col='ffb4a2'):
    ctx.new_path(); ctx.move_to(x, y)
    ctx.arc(x, y, s, math.pi + 0.15, 2 * math.pi - 0.15); ctx.close_path()
    grad_fill(ctx, col, x, y - s * 0.5, s, lw=4)
    ctx.set_source_rgba(*hexc('3b2a4a', 0.55)); ctx.set_line_width(3)
    for k in range(1, 6):
        a = math.pi + 0.15 + k * (math.pi - 0.3) / 6
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + math.cos(a) * s * 0.92, y + math.sin(a) * s * 0.92); ctx.stroke()
    sh = [(x - s * 0.22, y), (x + s * 0.22, y)]
    ctx.new_path(); ctx.move_to(*sh[0]); ctx.line_to(x - s * 0.3, y + s * 0.18); ctx.line_to(x + s * 0.3, y + s * 0.18); ctx.line_to(*sh[1]); ctx.close_path()
    grad_fill(ctx, col, x, y + s * 0.1, s * 0.3, lw=3)

def rock(ctx, x, y, s, col=ROCK):
    ctx.new_path(); ctx.move_to(x - s, y)
    ctx.curve_to(x - s * 1.05, y - s * 0.6, x - s * 0.5, y - s * 1.0, x + s * 0.05, y - s * 0.95)
    ctx.curve_to(x + s * 0.7, y - s * 0.92, x + s * 1.05, y - s * 0.5, x + s, y); ctx.close_path()
    grad_fill(ctx, col, x, y - s * 0.5, s, lw=5)
    for (dx, dy, r) in [(-0.5, -0.5, 0.09), (0.1, -0.7, 0.12), (0.5, -0.35, 0.08), (-0.15, -0.3, 0.07), (0.35, -0.65, 0.06)]:
        circle(ctx, x + dx * s, y + dy * s, r * s, mixc(col, '3a2850', 0.25), False)

def bubbles(ctx, T, a=1.0):
    for (x, ph, r, sp) in BUBS:
        u = (ph + T * sp) % 1.0; y = H - u * (H + 60)
        xx = x + math.sin(T * 2 + ph * 9) * 14
        ctx.new_path(); ctx.arc(xx, y, r, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.75 * a); ctx.set_line_width(2.5); ctx.stroke()
        circle(ctx, xx - r * 0.35, y - r * 0.35, r * 0.22, hexc('ffffff', 0.9 * a), False)

def reef(ctx, T, kind='home'):
    sea(ctx, T)
    seaweed(ctx, 70, SAND + 30, 420, T, '3fbf6a', 0.0); seaweed(ctx, 150, SAND + 40, 300, T, '2fa35a', 1.3)
    seaweed(ctx, 1000, SAND + 30, 380, T, '3fbf6a', 2.1)
    sand(ctx, T)
    coral(ctx, 880, SAND + 60, 260, T, 'ff8a65'); coral(ctx, 230, SAND + 70, 190, T, 'c77dff')
    if kind == 'home':
        starfish(ctx, 140, SAND + 150, 52, 0.2); shell(ctx, 960, SAND + 160, 50)
    bubbles(ctx, T)

def header(ctx, txt='OCTOPUS FACTS', col='ff5d8f'):
    rrect(ctx, W / 2 - 280, 70, 560, 90, 45); ctx.set_source_rgba(*hexc(col)); ctx.fill_preserve()
    ctx.set_source_rgba(*OUT); ctx.set_line_width(5); ctx.stroke()
    text(ctx, txt, W / 2, 115, 46, hexc('ffffff'), outline=None)

def banner(ctx, t, start, small, big, col, y=330, size=140):
    if t < start: return
    k = appear(t, start, 0.45)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    if small: text(ctx, small, 0, -75, 64, hexc('ffffff'))
    text(ctx, big, 0, 55, size, hexc(col)); ctx.restore()

# ---------------------------------------------------------------- characters (original)
def arm_path(x0, y0, a0, L, w0, T, i, wave=1.0, curl=1.0):
    """centreline + polygon for one tapered tentacle. returns (poly, centre points)."""
    n = 26; pts = []; d = a0; x, y = x0, y0; side = 1 if math.cos(a0) > 0 else -1
    for k in range(n + 1):
        u = k / n; pts.append((x, y))
        d += wave * 0.07 * math.sin(T * 2.3 + i * 0.9 - u * 4.0)
        if u > 0.5: d -= side * curl * 0.28 * (u - 0.5) / 0.5
        x += math.cos(d) * L / n; y += math.sin(d) * L / n
    left, right = [], []
    for k, (px, py) in enumerate(pts):
        u = k / n; w = w0 * (1 - 0.82 * u)
        qx, qy = pts[min(n, k + 1)][0] - pts[max(0, k - 1)][0], pts[min(n, k + 1)][1] - pts[max(0, k - 1)][1]
        ln = math.hypot(qx, qy) + 1e-6; nx, ny = -qy / ln, qx / ln
        left.append((px + nx * w, py + ny * w)); right.append((px - nx * w, py - ny * w))
    return left + right[::-1], pts

def octopus(ctx, x, y, s, T, col=PINK, talk=0.0, happy=False, look=(0, 0.2), arm_hi=None, wave=1.0,
            up=0.0, camo=0.0, wiggle=0.0, reach=None):
    """front-view octopus. x,y = head centre; s ~ total height. up 0..1 raises all arms (high fives).
    arm_hi: set of arm indices to glow. camo 0..1 fades body into the rock (eyes stay). reach: arm 0 aims at (x,y).
    returns list of arm tip points (index 0 = rightmost)."""
    R, RY = s * 0.27, s * 0.3
    body = hexc(col); dark = mixc(col, '3a2850', 0.25)
    if camo > 0: ctx.push_group()
    tips = []; arms = []
    order = [0, 7, 1, 6, 2, 5, 3, 4]
    for i in range(8):
        off = (i - 3.5)
        a_down = math.pi / 2 - off * 0.5
        a_up = -math.pi / 2 - off * 0.42
        a0 = lerp(a_down, a_up if abs(off) > 1 else a_down - off * 0.6, ease(up))
        x0 = x - off * R * 0.25; y0 = y + RY * 0.5
        L = s * (0.56 - abs(off) * 0.02)
        cu = 1.0 - ease(up) * 0.8
        if reach is not None and i == 0:
            a0 = lerp(a0, math.atan2(reach[2] - y0, reach[1] - x0), reach[0]); cu = 1 - reach[0] * 0.8
            L = lerp(L, math.hypot(reach[2] - y0, reach[1] - x0), reach[0])
        poly, pts = arm_path(x0, y0, a0, L, s * 0.068, T + wiggle * math.sin(T * 20) * 0.2, i, wave, cu)
        arms.append((poly, pts)); tips.append(pts[-1]); MIDS[i] = pts[16]
    for i in order:
        poly, pts = arms[i]
        if arm_hi and i in arm_hi:
            ctx.new_path(); [ctx.line_to(*p) for p in poly]; ctx.close_path()
            ctx.set_source_rgba(*hexc('ffe066')); ctx.set_line_width(22); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        ctx.new_path(); [ctx.line_to(*p) for p in poly]; ctx.close_path()
        mx, my = pts[len(pts) // 2]
        grad_fill(ctx, col, mx, my, s * 0.3, lw=s * 0.008)
        circle(ctx, pts[-1][0], pts[-1][1], s * 0.012, body, False)
        for k in range(4, 24, 3):                                     # suckers
            px, py = pts[k]; u = k / 26; w = s * 0.068 * (1 - 0.82 * u)
            circle(ctx, px, py, w * 0.42, mixc(col, 'fff4f8', 0.6), lw=max(1.5, s * 0.003))
    # head
    ctx.new_path(); ctx.move_to(x - R, y + RY * 0.35)
    ctx.curve_to(x - R * 1.15, y - RY * 0.6, x - R * 0.55, y - RY * 1.15, x, y - RY * 1.1)
    ctx.curve_to(x + R * 0.55, y - RY * 1.15, x + R * 1.15, y - RY * 0.6, x + R, y + RY * 0.35)
    ctx.curve_to(x + R * 0.8, y + RY * 0.75, x - R * 0.8, y + RY * 0.75, x - R, y + RY * 0.35); ctx.close_path()
    grad_fill(ctx, col, x, y - RY * 0.3, R * 1.1, lw=s * 0.01, rim='ffffff')
    for (dx, dy, r) in [(-0.45, -0.6, 0.1), (0.3, -0.75, 0.13), (0.62, -0.3, 0.08), (-0.2, -0.85, 0.07)]:
        circle(ctx, x + dx * R, y + dy * RY, r * R, mixc(col, 'ffffff', 0.35, 0.9) if camo < 0.5 else dark, False)
    if camo > 0:
        ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - 0.88 * camo)
    # face (always visible, even when hiding)
    blink = (T + 0.4) % 3.6 < 0.12
    ey = y + RY * 0.1
    for sgn in (-1, 1):
        ex = x + sgn * R * 0.42
        if happy:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.014); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.arc(ex, ey + s * 0.01, s * 0.045, math.pi + 0.3, 2 * math.pi - 0.3); ctx.stroke()
        else:
            big_eye(ctx, ex, ey, s * 1.05, iris='7b4bb7', look=look, blink=blink)
    if camo < 0.5:
        for sgn in (-1, 1): blush(ctx, x + sgn * R * 0.68, ey + RY * 0.33, R * 0.17, 0.55)
        if talk > 0.05: open_mouth(ctx, x, y + RY * 0.42, s * 0.7, talk)
        else:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.011); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.arc(x, y + RY * 0.32, R * 0.16, 0.35, math.pi - 0.35); ctx.stroke()
    return tips

def fish(ctx, x, y, s, T, face=1, talk=0.0, col='ffb703', happy=False, spin=0.0):
    """little round fish. x,y = body centre; s ~ length."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(spin); ctx.scale(face, 1)
    tw = math.sin(T * 9) * 0.25
    ctx.new_path(); ctx.move_to(-s * 0.38, 0)
    ctx.line_to(-s * 0.7, -s * (0.28 + tw * 0.2)); ctx.curve_to(-s * 0.62, 0, -s * 0.62, 0, -s * 0.7, s * (0.28 - tw * 0.2)); ctx.close_path()
    grad_fill(ctx, 'fb8500', -s * 0.55, 0, s * 0.25, lw=s * 0.02)
    ctx.new_path(); ctx.move_to(-s * 0.2, -s * 0.3); ctx.curve_to(-s * 0.1, -s * 0.52, s * 0.15, -s * 0.5, s * 0.15, -s * 0.3); ctx.close_path()
    grad_fill(ctx, 'fb8500', 0, -s * 0.4, s * 0.2, lw=s * 0.02)
    g_ellipse(ctx, 0, 0, s * 0.45, s * 0.34, col, lw=s * 0.022, rim='ffffff')
    ctx.save(); ctx.translate(0, 0); ctx.scale(s * 0.45, s * 0.34); ctx.arc(0, 0, 0.97, 0, 2 * math.pi); ctx.restore(); ctx.clip()
    for bx in (-0.12, 0.08):
        ctx.rectangle(bx * s, -s, s * 0.08, 2 * s); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()
    ctx.reset_clip()
    g_ellipse(ctx, -s * 0.02, s * 0.12, s * 0.11, s * 0.06, 'fb8500', rot=0.5 + math.sin(T * 7) * 0.3, lw=s * 0.015)
    if happy:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.03); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.arc(s * 0.22, -s * 0.06, s * 0.06, math.pi + 0.3, 2 * math.pi - 0.3); ctx.stroke()
    else:
        big_eye(ctx, s * 0.22, -s * 0.06, s * 1.3, iris='2a6fdb', look=(0.5, 0), blink=(T + 1.3) % 3.2 < 0.12)
    blush(ctx, s * 0.25, s * 0.12, s * 0.07, 0.6)
    if talk > 0.05: ellipse(ctx, s * 0.38, s * 0.1, s * 0.035, s * 0.015 + s * 0.04 * talk, hexc('8c1c3b'), lw=s * 0.012)
    else:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.02); ctx.new_path(); ctx.arc(s * 0.34, s * 0.07, s * 0.05, 0.2, math.pi - 0.9); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- scenes
OX, OY, OS = 540, 640, 760

def s_title(ctx, W_, H_, t, sc, T):
    z = lerp(1.15, 1.0, ease(t / 2.5))
    ctx.save(); wt.camera(ctx, W, H, z, W / 2, lerp(H * 0.62, H / 2, ease(t / 2.5)))
    reef(ctx, T)
    l1 = ls(sc, 1)
    rise = ease((t - 0.6) / 1.4)
    oy = lerp(SAND + 500, OY + 120, rise) + math.sin(T * 1.8) * 14
    octopus(ctx, OX, oy, OS, T, talk=talk_for(sc, t, (1,)), up=0.55 * ease((t - l1) / 0.4) * (0.6 + 0.4 * math.sin(T * 5)))
    fish(ctx, lerp(-150, 210, ease((t - 1.0) / 1.5)), 1140 + math.sin(T * 2.2) * 18, 170, T)
    ctx.restore()
    header(ctx)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 330); ctx.scale(k, k)
    text(ctx, "OCTOPUS", 0, -70, 130, hexc('ff5d8f')); text(ctx, "FUN FACTS!", 0, 70, 112, hexc('ffffff')); ctx.restore()
    pop_word(ctx, "Hello!", 830, 560, t, l1 + 0.1, size=80, color='ffe066', life=1.6, rot=0.1)

def s_arms(ctx, W_, H_, t, sc, T):
    l = [ls(sc, i) for i in range(len(sc.caps))]
    n = sum(1 for i in range(1, 9) if t > l[i] - 0.05)
    hi = set(range(8 - n, 8)) if n < 8 or t < l[9] else (set(range(8)) if int(T * 4) % 2 == 0 else set())
    z = 1.0 + 0.06 * ease(t / sc.dur)
    ctx.save(); wt.camera(ctx, W, H, z, W / 2, H / 2 + 40)
    reef(ctx, T)
    tips = octopus(ctx, OX, OY + 120, OS * 0.95, T, talk=talk_for(sc, t, (9,)), arm_hi=hi, wave=0.25,
                   up=0.5 * ease((t - l[9]) / 0.4), happy=t > l[9] + 1.2)
    for j in range(n if t < l[9] + 0.2 else 0):
        i = 7 - j; ang = math.pi / 2 - (i - 3.5) * 0.42; S_ = OS * 0.95
        bx, by = OX - (i - 3.5) * S_ * 0.27 * 0.25, OY + 120 + S_ * 0.3 * 0.5
        tx, ty = bx + math.cos(ang) * S_ * 0.53, by + 30 + math.sin(ang) * S_ * 0.5; k = appear(t, l[j + 1], 0.3)
        ctx.save(); ctx.translate(tx, ty); ctx.scale(k, k)
        circle(ctx, 0, 0, 44, hexc('ffe066'), lw=5); text(ctx, str(j + 1), 0, -2, 56, hexc('3b2a4a'), outline=None)
        ctx.restore()
    ctx.restore()
    header(ctx)
    if t < l[1]:
        k = clamp((t - 0.2) / 0.4)
        text(ctx, "How many arms?", W / 2, 300, 92, hexc('ffffff', k), outline=hexc('3b2a4a', k))
    banner(ctx, t, l[8] + 0.4, "", "8 ARMS!", 'ffe066', y=250)
    pop_word(ctx, "hug hug!", 820, 470, t, l[9] + 0.6, size=78, color='ff8fab', life=1.8, rot=0.1)

def s_hearts(ctx, W_, H_, t, sc, T):
    l = [ls(sc, i) for i in range(len(sc.caps))]
    n = sum(1 for i in (1, 2, 3) if t > l[i] - 0.05)
    ctx.save(); wt.camera(ctx, W, H, 1.08, W / 2, H / 2 - 20)
    reef(ctx, T)
    octopus(ctx, OX - 60, OY + 140, OS * 0.9, T, look=(0.6, -0.4), happy=t > l[3] + 0.4, wave=0.7)
    fish(ctx, 880, 920 + math.sin(T * 2) * 16, 190, T, face=-1, talk=talk_for(sc, t, (4,)), happy=False)
    for j in range(n):
        k = appear(t, l[j + 1], 0.35); b = math.sin(T * 4 + j) * 10
        hx = [300, 480, 660][j]; hy = 470 + b
        ctx.save(); ctx.translate(hx, hy); ctx.scale(k, k)
        heart(ctx, 0, 0, 80, 'ff4d6d'); ctx.restore()
    ctx.restore()
    header(ctx)
    if t < l[1]:
        k = clamp((t - 0.2) / 0.4)
        text(ctx, "How many hearts?", W / 2, 300, 88, hexc('ffffff', k), outline=hexc('3b2a4a', k))
        for i in range(2):
            ph = (T * 0.8 + i * 0.5) % 1
            text(ctx, "?", 170 + i * 740, 600 - ph * 90, 110, hexc('ffe066', 1 - ph))
    banner(ctx, t, l[3] + 0.3, "", "3 HEARTS!", 'ff4d6d', y=250)
    pop_word(ctx, "WOW!", 880, 720, t, l[4] + 0.1, size=100, color='ffe066', life=1.5, rot=0.1)

def s_blue(ctx, W_, H_, t, sc, T):
    l = [ls(sc, i) for i in range(len(sc.caps))]
    turn = ease((t - l[0] - 0.8) / 0.8)
    ctx.save(); wt.camera(ctx, W, H, 1.08, W / 2, H / 2 - 20)
    reef(ctx, T)
    octopus(ctx, OX - 60, OY + 140, OS * 0.9, T, look=(0.6, -0.4), wave=0.7, happy=t > ls(sc, 1) + 1.0)
    fish(ctx, 880, 920 + math.sin(T * 2) * 16, 190, T, face=-1, talk=talk_for(sc, t, (1,)))
    for j in range(3):
        b = math.sin(T * 4 + j) * 10; hx = [300, 480, 660][j]
        r_ = lerp(1.0, 0.23, turn); g_ = lerp(0.3, 0.52, turn); bb = lerp(0.43, 1.0, turn)
        c = '%02x%02x%02x' % (int(r_ * 255), int(g_ * 255), int(bb * 255))
        heart(ctx, hx, 470 + b, 80, c)
        if 0.05 < turn < 1 or (t - l[0] - 1.6) % 1.2 < 0.5: sparkle(ctx, hx + 55, 420 + b, 22)
    for i in range(4):                                                     # little blue drops floating up
        ph = (T * 0.5 + i * 0.25) % 1
        wt.water_drop(ctx, 260 + i * 140, 620 - ph * 160, 22, a=turn * (1 - ph))
    ctx.restore()
    header(ctx)
    banner(ctx, t, l[0] + 1.0, "octopus blood is", "BLUE!", '3a86ff', y=270, size=120)

def s_hide(ctx, W_, H_, t, sc, T):
    l = [ls(sc, i) for i in range(len(sc.caps))]
    RX, RYY = 560, SAND + 60
    # Opal swims onto the rock and blends in, then pops back pink on "Peekaboo"
    hide = ease((t - l[0] - 0.4) / 1.2) * (1 - ease((t - l[3] + 0.1) / 0.35))
    pk = t > l[3] - 0.1
    blend = hide
    col = '%02x%02x%02x' % tuple(int(255 * lerp(hexc(PINK)[k], hexc(ROCK)[k], blend)) for k in range(3))
    zin = ease((t - l[1]) / 1.0) * (1 - ease((t - l[3]) / 0.5))
    ctx.save(); wt.camera(ctx, W, H, 1.0 + 0.18 * zin, lerp(W / 2, RX, zin), lerp(H / 2, 1000, zin))
    reef(ctx, T, 'rock')
    rock(ctx, RX, RYY, 360)
    oy = lerp(OY, RYY - 420, ease((t - 0.2) / 1.4)) - (abs(math.sin(T * 6)) * 30 if pk else 0)
    octopus(ctx, RX, oy, OS * 0.8, T, col=col, camo=0.85 * blend if not pk else 0, wave=0.4 * (1 - hide) + 0.15,
            talk=talk_for(sc, t, (3,)), look=(math.sin(T * 1.5), 0.1), up=0.6 * ease((t - l[3]) / 0.3), happy=pk and t > l[3] + 1.4)
    fx = lerp(1250, 860, ease((t - l[1] + 1.0) / 1.2)); fy = 700 + math.sin(T * 2) * 20
    fish(ctx, fx, fy, 180, T, face=-1, talk=talk_for(sc, t, (1,)))
    ctx.restore()
    header(ctx, 'HIDE AND SEEK', '2a9d8f')
    if l[1] < t < l[3] - 0.1:
        for i in range(2):
            ph = (T * 0.8 + i * 0.5) % 1
            text(ctx, "?", 760 + i * 170, 540 - ph * 90, 100, hexc('ffe066', 1 - ph))
    banner(ctx, t, l[0] + 0.6, "octopuses can", "CHANGE COLOUR!", 'ff8fab', y=290, size=96) if t < l[1] + 0.2 else None
    if l[2] - 0.1 < t < l[3]:
        k = clamp((t - l[2]) / 0.3)
        text(ctx, "Can you spot her?", W / 2, 320, 84, hexc('ffffff', k), outline=hexc('3b2a4a', k))
    pop_word(ctx, "PEEKABOO!", W / 2, 360, t, l[3] + 0.05, size=120, color='ff5d8f', life=1.8, rot=-0.05)

def s_taste(ctx, W_, H_, t, sc, T):
    l = [ls(sc, i) for i in range(len(sc.caps))]
    SX, SY = 850, SAND + 140
    rch = ease((t - l[0] - 0.4) / 0.9)
    zin = ease((t - l[0] - 0.4) / 1.2)
    ctx.save(); wt.camera(ctx, W, H, 1.0 + 0.12 * zin, lerp(W / 2, 590, zin), lerp(H / 2, 1060, zin))
    reef(ctx, T, 'taste')
    shell(ctx, SX, SY, 90, 'ffc6a5')
    tips = octopus(ctx, 400, 820, OS * 0.8, T, talk=talk_for(sc, t, (1,)), look=(0.8, 0.6), wave=0.5,
                   reach=(rch, SX - 20, SY - 50), happy=t > l[1] + 0.2 and talk_for(sc, t, (1,)) < 0.05 and t > l[1] + 1.6)
    if rch > 0.95:
        for i in range(3):
            ph = (T * 1.2 + i * 0.33) % 1
            sparkle(ctx, SX - 60 + i * 60, SY - 120 - ph * 90, 18, a=1 - ph)
    ctx.restore()
    header(ctx)
    banner(ctx, t, l[0] + 0.5, "octopus arms can", "TASTE!", 'ffe066', y=270, size=120)
    pop_word(ctx, "mmm!", 860, 900, t, l[1] + 0.2, size=96, color='ff8fab', life=1.8, rot=0.12)
    pop_word(ctx, "tap tap!", 820, 1000, t, l[0] + 1.3, size=72, color='ffffff', life=1.3, rot=-0.08)

def s_five(ctx, W_, H_, t, sc, T):
    l = [ls(sc, i) for i in range(len(sc.caps))]
    up = ease((t - l[1]) / 0.35)
    spin = 0.0
    if t > l[1] + 0.6: spin = min(1.0, (t - l[1] - 0.6) / 1.4) * 2 * math.pi
    ctx.save(); wt.camera(ctx, W, H, 1.05, W / 2, H / 2)
    reef(ctx, T)
    octopus(ctx, 440, OY + 60, OS * 0.9, T, talk=talk_for(sc, t, (1,)), up=up * (0.8 + 0.2 * math.sin(T * 12)), look=(0.7, 0),
            happy=t > l[1] + 0.8 and talk_for(sc, t, (1,)) < 0.05)
    fish(ctx, 850, 780 + math.sin(T * 2) * 14, 200, T, face=-1, talk=talk_for(sc, t, (0, 2)), spin=spin * -1, happy=l[1] + 0.6 < t < l[2])
    ctx.restore()
    header(ctx, 'HIGH FIVE!', 'fb8500')
    for i, (x, y) in enumerate([(220, 330), (520, 260), (820, 330), (300, 520), (720, 520)]):
        pop_word(ctx, "TAP!", x, y, t, l[1] + 0.15 + i * 0.12, size=78, color=['ffe066', 'ff8fab', 'ffffff', '8ee3ff', 'ffe066'][i], life=1.1, rot=-0.1 + i * 0.05)
    pop_word(ctx, "hee hee!", 820, 600, t, l[2] + 1.2, size=80, color='ffe066', life=1.6, rot=0.1)

def s_review(ctx, W_, H_, t, sc, T):
    reef(ctx, T, 'end')
    header(ctx)
    l0 = ls(sc, 0)
    cards = [(290, 720, '8 ARMS'), (790, 720, '3 HEARTS'), (290, 1150, 'BLUE BLOOD'), (790, 1150, 'COLOURS')]
    d0 = sc.caps[0][1] - l0
    seg = [l0 + d0 * f for f in (0.0, 0.17, 0.36, 0.56, 0.82)]
    for i, (x, y, nm) in enumerate(cards):
        k = appear(t, 0.2 + i * 0.25, 0.5)
        lit = seg[i] < t < seg[i + 1]
        ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.translate(-x, -y)
        rrect(ctx, x - 225, y - 300, 450, 380, 40)
        ctx.set_source_rgba(*hexc('fff1a8' if lit else 'fffaf2')); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(5); ctx.stroke()
        b = abs(math.sin(T * 4 + i)) * 12
        if i == 0:
            octopus(ctx, x, y - 170 - b, 300, T + i, wave=0.8, happy=True)
        elif i == 1:
            for j in range(3): heart(ctx, x - 110 + j * 110, y - 120 - b - (20 if j == 1 else 0), 50, 'ff4d6d')
        elif i == 2:
            for j in range(3): heart(ctx, x - 110 + j * 110, y - 120 - b - (20 if j == 1 else 0), 50, '3a86ff')
        else:
            ph = (T * 0.6) % 2
            cc = PINK if ph < 1 else ROCK
            octopus(ctx, x, y - 170 - b, 300, T + i, col=cc, wave=0.8, happy=True)
        text(ctx, nm, x, y + 25, 56 if not lit else 64, hexc('ff5d8f' if lit else '3a86ff'))
        ctx.restore()

# ---------------------------------------------------------------- words (original)
N, O, F = 'en', 'en_b', 'en_f'
L = lambda s, v=N, c=None: (s, v, c if c else s)
Q = lambda s: '"' + s + '"'
nums = ["One!", "Two!", "Three!", "Four!", "Five!", "Six!", "Seven!", "Eight!"]
scenes = [
    Scene(s_title, [L("Let's meet an amazing sea animal!"),
                    L("Hello! I'm Opal the Octopus!", O, Q("Hello! I'm Opal the Octopus!"))], pad=0.5),
    Scene(s_arms, [L("How many arms does Opal have? Let's count!")] + [L(x) for x in nums] +
                  [L("Eight arms for big hugs!", O, Q("Eight arms for big hugs!"))], pad=0.5),
    Scene(s_hearts, [L("Guess! How many hearts?"), L("One..."), L("Two..."), L("Three hearts!"),
                     L("Three hearts? Wow!", F, Q("Three hearts? Wow!"))], pad=0.5),
    Scene(s_blue, [L("Surprise! Octopus blood is blue!"),
                   L("Blue? Like the sea?", F, Q("Blue? Like the sea?"))], pad=0.8),
    Scene(s_hide, [L("Octopuses change colour to hide. Watch!"),
                   L("Opal? Where did you go?", F, Q("Opal? Where did you go?")),
                   L("Can you spot her?"),
                   L("Peekaboo! Here I am!", O, Q("Peekaboo! Here I am!"))], pad=0.6),
    Scene(s_taste, [L("Guess what? Octopuses taste with their arms!"),
                    L("Mmm! Salty!", O, Q("Mmm! Salty!"))], pad=0.5),
    Scene(s_five, [L("High five, Opal!", F, Q("High five, Opal!")),
                   L("Eight high fives!", O, Q("Eight high fives!")),
                   L("Whoa! I only have two fins!", F, Q("Whoa! I only have two fins!"))], pad=0.6),
    Scene(s_review, [L("Eight arms, three hearts, blue blood, and colour changing! Bye bye!")], pad=1.0),
]

def post_sfx(scenes, track):
    def at(sc, lt, f, v=0.7):
        sig = chime(0.9, f); i = int((sc.t0 + lt) * SR); j = min(len(track), i + len(sig)); track[i:j] += sig[:j - i] * v
    at(scenes[0], 0.3, 1320)
    a = scenes[1]
    for k in range(1, 9): at(a, ls(a, k), [1047, 1175, 1319, 1397, 1568, 1760, 1976, 2093][k - 1], 0.45)
    h = scenes[2]
    for k in (1, 2, 3): at(h, ls(h, k), [1319, 1568, 2093][k - 1], 0.6)
    at(scenes[3], ls(scenes[3], 0) + 1.0, 1760)
    at(scenes[4], ls(scenes[4], 3), 2093)
    at(scenes[5], ls(scenes[5], 0) + 1.3, 1568, 0.5)
    f = scenes[6]
    for k in range(5): at(f, ls(f, 1) + 0.15 + k * 0.12, 1760 + k * 110, 0.35)
    return track

if __name__ == '__main__':
    scenes, track, total = build(scenes, gap=0.22)
    track = post_sfx(scenes, track)
    print("total", round(total, 1))
    for i, sc in enumerate(scenes):
        print(i, round(sc.t0, 1), round(sc.dur, 1), [(round(a, 2), round(b, 2)) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.dirname(ST), exist_ok=True)
        st = [float(x) for x in sys.argv[2:]]
        print(still(scenes, W, H, st, ST, vertical=True))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Octopus_Fun_Facts_Short_EN.mp4'),
               bpm=92, seed=29, key=67, mood='dreamy', vertical=True)
