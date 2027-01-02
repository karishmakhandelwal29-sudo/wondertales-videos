# WonderTales Kids - Fun Fact (long, 16:9) "Where Does Rain Come From? The Water Cycle" - words, drawings and chords written fresh.
# Settled science used: the sun warms water in the sea; some of it turns into invisible water vapour and rises (evaporation);
# high up the air is colder, vapour cools into tiny droplets, and lots of droplets make a cloud (condensation);
# droplets join and grow until they are too heavy to float and fall as rain (or as snow when the air is very cold);
# rain runs into streams and rivers that flow back to the sea, and the cycle repeats: Earth's water goes round again and again.
# New original characters: Drip the Raindrop (host), Sunny the Sun. New setting: seaside valley with a snowy mountain and a river.
# Voices: narrator en_US-hfc_female, Drip en_US-amy pitched up, Sunny en_US-ryan.
import sys, os, math, random, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import (Scene, build, render, still, chime, SR, FPS, clamp, ease, lerp, appear, hexc, mixc, OUT,
                circle, ellipse, rrect, text, pop_word, sparkle, heart, raindrop, snowflake)
import cairocffi as cairo
from wt_rich import *

W, H = 1920, 1080
SEA_Y = 690                       # sea surface
SHORE = 1180                      # shore x at the sea surface
SUN = (1690, 165)
DS = 110                          # Drip size
DRIP_SEA = (1470, 712)            # where Drip floats in the sea (bottom point)
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2027-01-02')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/56b25b4d-3639-5d4e-a1b8-0c31a2a700ed/scratchpad/st/rain'

# ---------------------------------------------------------------- voices
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
VOX = {'en': ('en', 1.02, 1.0),            # narrator
       'en_d': ('en_b', 0.96, 1.16),        # Drip the raindrop
       'en_s': ('en_m', 1.02, 1.0)}         # Sunny the sun
def my_tts(txt, lang='en', speed=None):
    pause = 0.0
    if '<<' in txt:
        txt, p = txt.split('<<'); pause = float(p.strip('>'))
    base, ls_, k = VOX[lang]
    a = _tts(txt, base, ls_)
    if k != 1.0: a = np.interp(np.arange(0, len(a), k), np.arange(len(a)), a).astype(np.float32)
    if pause: a = np.concatenate([a, np.zeros(int(pause * SR), dtype=np.float32)])
    return a
TTS_CACHE = os.path.join(os.path.dirname(ST), 'tts_cache_rain.pkl')
_cache = pickle.load(open(TTS_CACHE, 'rb')) if os.path.exists(TTS_CACHE) else {}
def cached_tts(txt, lang='en', speed=None):
    k = (txt, lang)
    if k not in _cache:
        _cache[k] = my_tts(txt, lang)
        os.makedirs(os.path.dirname(TTS_CACHE), exist_ok=True); pickle.dump(_cache, open(TTS_CACHE, 'wb'))
    return _cache[k]
wt.tts = cached_tts

VO = {'N': 'en', 'D': 'en_d', 'S': 'en_s'}
def L(s, who='N', pause=0.0, cap=None):
    c = cap or s
    c = c if who == 'N' else '"' + c + '"'
    return (s + (f'<<{pause}>>' if pause else ''), VO[who], c)
def ls(sc, i): return sc.caps[i][0]
def le(sc, i): return sc.caps[i][1]
def mouth(sc, t, who, rest=0.12):
    for i, (st, env) in enumerate(sc.env):
        if sc.who[i] == who:
            k = int((t - st) * FPS)
            if 0 <= k < len(env): return rest + 0.85 * env[k]
    return rest
def blink(T, ph=0.0): return (T + ph) % 3.7 < 0.13
def bob(T, amp=8, sp=2.2): return math.sin(T * sp) * amp

def cam(ctx, z, cx, cy):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = clamp(cx, hw, W - hw); cy = clamp(cy, hh, H - hh)
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)

def hx_(c): return '%02x%02x%02x' % tuple(int(v * 255) for v in c[:3])

# ---------------------------------------------------------------- characters (original)
def drip(ctx, x, y, s, T, look=(0.0, 0.0), mouth=0.15, blink_=False, alpha=1.0, squash=0.0, arms=0.0, snow=False,
         col='4aa8ff', surprise=False, spin=0.0):
    """Drip the Raindrop. (x, y) = bottom of the drop."""
    if alpha < 0.999: ctx.push_group()
    ctx.save(); ctx.translate(x, y)
    if spin: ctx.translate(0, -s * 0.6); ctx.rotate(spin); ctx.translate(0, s * 0.6)
    ctx.scale(1 + squash * 0.5, 1 - squash); ctx.translate(-x, -y)
    cy = y - s * 0.5
    if not (alpha < 0.999): soft_shadow(ctx, x, y + 2, s * 0.42, s * 0.07, 0.18)
    if snow:                                             # six icy snowflake spikes behind the body
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(6):
            a = i * math.pi / 3 + T * 0.4
            ex, ey = x + math.cos(a) * s * 0.92, cy + math.sin(a) * s * 0.92
            for lw_, c in ((s * 0.13, OUT), (s * 0.08, hexc('d9f1ff'))):
                ctx.set_source_rgba(*c); ctx.set_line_width(lw_)
                ctx.new_path(); ctx.move_to(x, cy); ctx.line_to(ex, ey)
                for sg in (-1, 1):
                    mx, my = x + math.cos(a) * s * 0.66, cy + math.sin(a) * s * 0.66
                    ctx.move_to(mx, my); ctx.line_to(mx + math.cos(a + sg * 0.8) * s * 0.2, my + math.sin(a + sg * 0.8) * s * 0.2)
                ctx.stroke()
        col = 'cfeeff'
    # arms (little stubby ones, raise with arms 0..1)
    for sg in (-1, 1):
        ang = sg * (0.5 + arms * 1.6) if sg > 0 else math.pi - (0.5 + arms * 1.6)
        ax, ay = x + sg * s * 0.46, cy + s * 0.05
        ex, ey = ax + math.cos(-ang if sg > 0 else ang) * s * 0.0, ay
        hx, hy = ax + sg * s * 0.18 * math.cos(arms * 1.2), ay - s * 0.22 * arms + s * 0.08 * (1 - arms)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for lw_, c in ((s * 0.11, OUT), (s * 0.065, hexc(col))):
            ctx.set_source_rgba(*c); ctx.set_line_width(lw_)
            ctx.new_path(); ctx.move_to(ax, ay); ctx.line_to(hx, hy); ctx.stroke()
    # body
    ctx.new_path(); ctx.move_to(x, y - s * 1.35)
    ctx.curve_to(x + s * 0.12, y - s * 1.08, x + s * 0.5, y - s * 0.86, x + s * 0.5, cy)
    ctx.arc(x, cy, s * 0.5, 0, math.pi)
    ctx.curve_to(x - s * 0.5, y - s * 0.86, x - s * 0.12, y - s * 1.08, x, y - s * 1.35); ctx.close_path()
    grad_fill(ctx, col, x, cy - s * 0.1, s * 0.6, lw=max(2.5, s * 0.045), rim='e8fbff', k_hi=0.5)
    # shine
    g_ellipse(ctx, x - s * 0.26, cy - s * 0.3, s * 0.07, s * 0.14, 'ffffff', rot=0.5, outline=False)
    circle(ctx, x - s * 0.18, cy - s * 0.5, s * 0.035, hexc('ffffff', 0.9), False)
    # face
    es = s * 1.45
    big_eye(ctx, x - s * 0.17, cy - s * 0.02, es, iris='1f5fae', look=look, blink=blink_, wide=1.25 if surprise else 1.0)
    big_eye(ctx, x + s * 0.17, cy - s * 0.02, es, iris='1f5fae', look=look, blink=blink_, wide=1.25 if surprise else 1.0)
    blush(ctx, x - s * 0.31, cy + s * 0.16, s * 0.09, 0.55); blush(ctx, x + s * 0.31, cy + s * 0.16, s * 0.09, 0.55)
    if surprise:
        ellipse(ctx, x, cy + s * 0.22, s * 0.05, s * 0.07, hexc('8c1c3b'), lw=s * 0.02)
    else:
        open_mouth(ctx, x, cy + s * 0.17, es * 1.1, open_=mouth)
    ctx.restore()
    if alpha < 0.999:
        ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)

def sunny(ctx, x, y, r, T, mouth=0.12, look=(0.0, 0.0), blink_=False, glow=1.0):
    """Sunny the Sun: soft glow, turning rays, shaded face."""
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 3.2)
    g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.55 * glow); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.set_source(g); ctx.arc(x, y, r * 3.2, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.translate(x, y); ctx.rotate(T * 0.25)
    for i in range(14):
        ctx.save(); ctx.rotate(i * 2 * math.pi / 14)
        L_ = 1.5 + 0.08 * math.sin(T * 3 + i)
        ctx.new_path(); ctx.move_to(r * 1.08, -r * 0.16); ctx.curve_to(r * 1.3, -r * 0.1, r * L_, -r * 0.03, r * L_, 0)
        ctx.curve_to(r * L_, r * 0.03, r * 1.3, r * 0.1, r * 1.08, r * 0.16); ctx.close_path()
        grad_fill(ctx, 'ffb703' if i % 2 else 'ffc93c', r * 1.3, 0, r * 0.3, lw=max(2, r * 0.03))
        ctx.restore()
    ctx.restore()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); grad_fill(ctx, 'ffd23f', x, y, r, lw=max(3, r * 0.05), rim='fff6cf', k_hi=0.55)
    es = r * 2.0
    big_eye(ctx, x - r * 0.33, y - r * 0.12, es, iris='c0620d', look=look, blink=blink_)
    big_eye(ctx, x + r * 0.33, y - r * 0.12, es, iris='c0620d', look=look, blink=blink_)
    blush(ctx, x - r * 0.58, y + r * 0.25, r * 0.2, 0.6); blush(ctx, x + r * 0.58, y + r * 0.25, r * 0.2, 0.6)
    open_mouth(ctx, x, y + r * 0.28, es * 1.15, open_=mouth)

PUFFS = [(-0.95, 0.2, 0.5), (-0.5, -0.18, 0.62), (0.05, -0.42, 0.66), (0.55, -0.15, 0.6), (0.98, 0.2, 0.48), (0.0, 0.22, 0.62), (-0.5, 0.3, 0.45), (0.5, 0.3, 0.45)]
rng0 = random.Random(7)
FRIENDS = [(rng0.uniform(-0.95, 0.95), rng0.uniform(-0.35, 0.35), rng0.uniform(0, 6.28)) for _ in range(40)]
def big_cloud(ctx, x, y, s, T, grey=0.0, wob=0.0, friends=0, fsize=0.13, faces=True, fa=1.0):
    col = hx_(mixc('ffffff', '8e9ab0', grey))
    for i, (dx, dy, r) in enumerate(PUFFS):
        w_ = 1 + math.sin(T * 7 + i) * 0.03 * wob
        ctx.new_path(); ctx.arc(x + dx * s, y + dy * s, r * s * w_, 0, 2 * math.pi)
        grad_fill(ctx, col, x + dx * s, y + dy * s, r * s, lw=max(3, s * 0.03), k_hi=0.6, k_lo=0.18)
    # cover inner outlines so it reads as one fluffy cloud
    for i, (dx, dy, r) in enumerate(PUFFS):
        w_ = 1 + math.sin(T * 7 + i) * 0.03 * wob
        g = cairo.RadialGradient(x + dx * s - r * s * 0.3, y + dy * s - r * s * 0.4, 0, x + dx * s, y + dy * s, r * s * 0.93)
        g.add_color_stop_rgb(0, *mixc(col, 'ffffff', 0.6)[:3]); g.add_color_stop_rgb(1, *hexc(col)[:3])
        ctx.set_source(g); ctx.arc(x + dx * s, y + dy * s, r * s * 0.93 * w_, 0, 2 * math.pi); ctx.fill()
    n = int(friends)
    for k in range(n):
        fx, fy, ph = FRIENDS[k]
        px, py = x + fx * s * 0.95, y + fy * s * 0.8 + math.sin(T * 2 + ph) * s * 0.03
        tiny_drop(ctx, px, py, s * fsize, T, ph, faces=faces, a=fa)

def tiny_drop(ctx, x, y, s, T, ph=0.0, faces=True, a=1.0, col='6bbcff'):
    """little droplet friend; (x, y) = centre."""
    ctx.new_path(); ctx.move_to(x, y - s * 0.95)
    ctx.curve_to(x + s * 0.1, y - s * 0.6, x + s * 0.45, y - s * 0.4, x + s * 0.45, y)
    ctx.arc(x, y, s * 0.45, 0, math.pi)
    ctx.curve_to(x - s * 0.45, y - s * 0.4, x - s * 0.1, y - s * 0.6, x, y - s * 0.95); ctx.close_path()
    if a < 1:
        ctx.set_source_rgba(*hexc(col, a)); ctx.fill_preserve(); ctx.set_source_rgba(*hexc('3b2a4a', a * 0.8)); ctx.set_line_width(max(1.5, s * 0.06)); ctx.stroke()
    else:
        grad_fill(ctx, col, x, y - s * 0.1, s * 0.5, lw=max(1.5, s * 0.06))
    if faces and s > 9:
        bl = (T + ph) % 3.1 < 0.12
        for sg in (-1, 1):
            if bl:
                ctx.set_source_rgba(*hexc('1a1020', a)); ctx.set_line_width(max(1, s * 0.06)); ctx.new_path(); ctx.move_to(x + sg * s * 0.17 - s * 0.06, y); ctx.line_to(x + sg * s * 0.17 + s * 0.06, y); ctx.stroke()
            else:
                circle(ctx, x + sg * s * 0.17, y, s * 0.08, hexc('1a1020', a), False)
                circle(ctx, x + sg * s * 0.17 + s * 0.03, y - s * 0.03, s * 0.03, hexc('ffffff', a), False)
        ctx.set_source_rgba(*hexc('1a1020', a)); ctx.set_line_width(max(1, s * 0.05)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.arc(x, y + s * 0.1, s * 0.12, 0.3, math.pi - 0.3); ctx.stroke()

# ---------------------------------------------------------------- scenery (all drawn here)
RIVER = [(560, 590), (585, 618), (630, 640), (690, 650), (740, 668), (780, 690), (850, 702), (920, 724), (970, 752), (1020, 775), (1070, 795), (1135, 815)]
def catmull(pts, n=16):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(2)))
    out.append(pts[-1]); return out
RIV = catmull(RIVER)
def along(path, u):
    """point at fraction u (0..1) of a polyline's length."""
    d = [0.0]
    for i in range(1, len(path)): d.append(d[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))
    tgt = clamp(u) * d[-1]
    for i in range(1, len(path)):
        if d[i] >= tgt:
            k = (tgt - d[i - 1]) / max(1e-6, d[i] - d[i - 1])
            return (lerp(path[i - 1][0], path[i][0], k), lerp(path[i - 1][1], path[i][1], k))
    return path[-1]

def mountain(ctx, px, py, w, base, col='8b8fb8', snow=True, haze=0.0):
    hz = lambda h: hx_(mixc(h, 'd6ecff', haze))
    ctx.new_path(); ctx.move_to(px - w, base)
    ctx.curve_to(px - w * 0.6, base - (base - py) * 0.45, px - w * 0.18, py + 30, px - 20, py + 6)
    ctx.curve_to(px - 6, py - 4, px + 6, py - 4, px + 20, py + 6)
    ctx.curve_to(px + w * 0.2, py + 40, px + w * 0.6, base - (base - py) * 0.4, px + w, base); ctx.close_path()
    g = cairo.LinearGradient(px - w * 0.5, 0, px + w * 0.5, 0)
    g.add_color_stop_rgb(0, *mixc(hz(col), 'ffffff', 0.25)[:3]); g.add_color_stop_rgb(0.5, *hexc(hz(col))[:3]); g.add_color_stop_rgb(1, *mixc(hz(col), '3a2850', 0.3)[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*mixc('3b2a4a', 'd6ecff', haze)); ctx.set_line_width(4); ctx.stroke()
    if snow:
        sh = (base - py) * 0.3
        ctx.new_path(); ctx.move_to(px - w * 0.26, py + sh)
        ctx.curve_to(px - w * 0.18, py + 50, px - 30, py + 8, px - 20, py + 6)
        ctx.curve_to(px - 6, py - 4, px + 6, py - 4, px + 20, py + 6)
        ctx.curve_to(px + 40, py + 14, px + w * 0.2, py + 50, px + w * 0.27, py + sh * 0.95)
        for k in range(6, -1, -1):                          # wavy snow edge
            u = k / 6; ex = lerp(px - w * 0.26, px + w * 0.27, u)
            ctx.line_to(ex, py + sh * (0.8 + 0.25 * (k % 2)))
        ctx.close_path()
        grad_fill(ctx, hz('f4fbff'), px, py + sh * 0.5, w * 0.3, lw=3, k_lo=0.12)

def _make_bg():
    K = 1.5
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * K), int(H * K)); ctx = cairo.Context(surf); ctx.scale(K, K)
    rich_sky(ctx, W, H, top='4aa8f0', mid='a8dcff', low='fff1d2', sunx=SUN[0] / W, suny=SUN[1] / H)
    mountain(ctx, 820, 380, 360, 700, col='9aa3cc', haze=0.45)
    mountain(ctx, 380, 235, 560, 720, col='8b8fb8')
    hill_layer(ctx, W, H, 640, 30, '86cf62', '67b64a', 12, outline=True)
    # sea (right) with a curved shore
    ctx.new_path(); ctx.move_to(SHORE - 60, SEA_Y)
    ctx.line_to(W + 10, SEA_Y); ctx.line_to(W + 10, H + 10); ctx.line_to(SHORE - 300, H + 10)
    ctx.curve_to(SHORE - 220, 900, SHORE - 120, 760, SHORE - 60, SEA_Y); ctx.close_path()
    g = cairo.LinearGradient(0, SEA_Y, 0, H); g.add_color_stop_rgb(0, *hexc('3fa9e8')[:3]); g.add_color_stop_rgb(1, *hexc('1f6fc2')[:3])
    ctx.set_source(g); ctx.fill()
    # sandy beach along the shore
    ctx.new_path(); ctx.move_to(SHORE - 110, SEA_Y - 4)
    ctx.curve_to(SHORE - 70, SEA_Y - 8, SHORE - 30, SEA_Y - 4, SHORE - 50, SEA_Y + 2)
    ctx.curve_to(SHORE - 110, 760, SHORE - 210, 900, SHORE - 290, H + 10)
    ctx.line_to(SHORE - 380, H + 10); ctx.curve_to(SHORE - 300, 900, SHORE - 200, 760, SHORE - 110, SEA_Y - 4); ctx.close_path()
    grad_fill(ctx, 'f6dca0', SHORE - 200, 850, 200, lw=3, k_lo=0.12)
    # far horizon line + distant island
    ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(3); ctx.new_path(); ctx.move_to(SHORE - 20, SEA_Y + 1); ctx.line_to(W, SEA_Y + 1); ctx.stroke()
    # land below the hills (left), grass texture
    ctx.save()
    ctx.new_path(); ctx.move_to(-10, 660); ctx.line_to(SHORE - 110, 660); ctx.line_to(SHORE - 110, SEA_Y - 4)
    ctx.curve_to(SHORE - 200, 760, SHORE - 300, 900, SHORE - 380, H + 10); ctx.line_to(-10, H + 10); ctx.close_path(); ctx.clip()
    grass_field(ctx, W, 650, H, seed=5, col='7fca58', dark='4f9a3a', n=1600)
    ctx.restore()
    # river: a ribbon that widens toward the sea
    N = len(RIV); left, right = [], []
    for j in range(N):
        a_, b_ = RIV[max(0, j - 1)], RIV[min(N - 1, j + 1)]
        tx, ty = b_[0] - a_[0], b_[1] - a_[1]; tn = math.hypot(tx, ty) + 1e-6
        nx, ny = -ty / tn, tx / tn; w_ = lerp(9, 30, j / (N - 1))
        left.append((RIV[j][0] + nx * w_, RIV[j][1] + ny * w_)); right.append((RIV[j][0] - nx * w_, RIV[j][1] - ny * w_))
    ctx.new_path(); ctx.move_to(*left[0])
    for q in left[1:]: ctx.line_to(*q)
    for q in reversed(right): ctx.line_to(*q)
    ctx.close_path()
    g = cairo.LinearGradient(0, 590, 0, 810); g.add_color_stop_rgb(0, *hexc('5cbcf2')[:3]); g.add_color_stop_rgb(1, *hexc('3fa9e8')[:3])
    ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(*hexc('2b6ea8', 0.9)); ctx.set_line_width(3)
    for side in (left, right):
        ctx.new_path(); ctx.move_to(*side[0])
        for q in side[1:int(len(side) * 0.9)]: ctx.line_to(*q)
        ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(1, N - 6):
        ctx.set_source_rgba(1, 1, 1, 0.45); ctx.set_line_width(lerp(3, 8, j / N))
        ctx.new_path(); ctx.move_to(*RIV[j - 1]); ctx.line_to(*RIV[j]); ctx.stroke()
    # little spring pool where the stream begins
    g_ellipse(ctx, 555, 590, 34, 12, '3fa9e8', lw=3)
    # trees and flowers on the land
    for (x, y, s, lf) in ((120, 700, 190, '5aa845'), (250, 760, 230, '4f9d3c'), (980, 650, 150, '62b04a'), (460, 800, 200, '5aa845'),
                          (560, 900, 170, '4f9d3c'), (760, 1000, 210, '5aa845'), (300, 980, 200, '62b04a')):
        round_tree(ctx, x, y, s, leaf=lf, apples=3 if s > 200 else 0)
    for i, (x, y, s) in enumerate(((330, 830, 16), (640, 720, 14), (700, 880, 18), (560, 900, 15), (900, 800, 14), (180, 900, 17), (840, 960, 15))):
        daisy(ctx, x, y, s, petal=['ffffff', 'ffd6e8', 'fff3b0'][i % 3])
    return surf
BG = None
def world(ctx, T, clouds=True):
    global BG
    if BG is None: BG = _make_bg()
    ctx.save(); ctx.scale(1 / 1.5, 1 / 1.5); ctx.set_source_surface(BG, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
    # gentle waves and sparkles on the sea
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for row in range(5):
        y = SEA_Y + 30 + row * 60
        for k in range(8):
            x = SHORE - 60 + row * -50 + ((k * 170 + T * (25 + row * 6)) % 900) + row * 40
            if x < SHORE - 120 - row * 60 or x > W + 40: continue
            ctx.set_source_rgba(1, 1, 1, 0.55 - row * 0.07); ctx.set_line_width(4)
            ctx.new_path(); ctx.arc(x, y + math.sin(T * 2 + k) * 4, 26, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
    # river shimmer flowing toward the sea
    for k in range(10):
        u = ((T * 0.06) + k / 10) % 1
        px, py = along(RIV, u)
        ctx.set_source_rgba(1, 1, 1, 0.75 * math.sin(u * math.pi)); ctx.set_line_width(4)
        ctx.new_path(); ctx.move_to(px - 9, py); ctx.line_to(px + 9, py); ctx.stroke()
    if clouds:
        soft_cloud(ctx, (200 + T * 8) % (W + 500) - 250, 110, 80, 0.85)
        soft_cloud(ctx, (1100 + T * 5) % (W + 500) - 250, 70, 60, 0.8)

def title_card(ctx, t, l1, l2, y=150, col='ffd23f', start=0.15, s1=92, s2=116):
    k = appear(t, start, 0.6)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, l1, 0, -55, s1, hexc('ffffff')); text(ctx, l2, 0, 55, s2, hexc(col)); ctx.restore()

def word_card(ctx, t, start, word, sub, x=W / 2, y=150, col='8fd8ff', life=99):
    if t < start or t > start + life: return
    k = appear(t, start, 0.5)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.select_font_face(wt.FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(96)
    w = max(ctx.text_extents(word)[2], 520) + 120
    rrect(ctx, -w / 2, -95, w, 190, 40); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill_preserve()
    ctx.set_source_rgba(*OUT); ctx.set_line_width(6); ctx.stroke()
    text(ctx, word, 0, -20, 96, hexc(col)); text(ctx, sub, 0, 58, 46, hexc('3b2a4a'), outline=None)
    ctx.restore()

def vapour(ctx, x, y, s, T, a=1.0):
    """invisible-ish water vapour: shimmer lines and tiny glints rising."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(5):
        ph = (T * 0.6 + i * 0.2) % 1
        xx = x + (i - 2) * s * 0.35; yy = y - ph * s * 2.2
        ctx.set_source_rgba(1, 1, 1, a * 0.7 * math.sin(ph * math.pi)); ctx.set_line_width(s * 0.06)
        ctx.new_path(); ctx.move_to(xx, yy)
        ctx.curve_to(xx + s * 0.15, yy - s * 0.2, xx - s * 0.15, yy - s * 0.4, xx, yy - s * 0.6); ctx.stroke()
    for i in range(10):
        ph = (T * 0.45 + i * 0.1) % 1
        sparkle(ctx, x + math.sin(i * 2.3) * s * 0.9, y - ph * s * 2.4, s * 0.08, a * math.sin(ph * math.pi))

def rain(ctx, x0, x1, ytop, ybot, T, dens=1.0, seed=3):
    rnd = random.Random(seed)
    n = int(40 * dens)
    for i in range(n):
        x = rnd.uniform(x0, x1); sp = rnd.uniform(0.9, 1.3); ph = (T * sp * 1.1 + rnd.random()) % 1
        y = lerp(ytop, ybot, ph)
        raindrop(ctx, x, y, rnd.uniform(6, 9), 0.9)

# ---------------------------------------------------------------- scenes
def s_title(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.08, 1.0, ease(t / sc.dur)), W / 2, 540)
    world(ctx, T)
    sunny(ctx, *SUN, 85, T, mouth=0.35, look=(-0.6, 0.4), blink_=blink(T, 0.6))
    big_cloud(ctx, 700, 330, 150, T, friends=0)
    rain(ctx, 590, 830, 400, 620, T, 0.5)
    drip(ctx, DRIP_SEA[0], DRIP_SEA[1] + bob(T), DS, T, look=(-0.3, -0.5), mouth=0.55, arms=0.8 + 0.2 * math.sin(T * 7), blink_=blink(T))
    ctx.restore()
    title_card(ctx, t, "Where Does Rain", "Come From?", y=150)

def s_meet(ctx, W_, H_, t, sc, T):
    z = lerp(1.0, 1.7, ease(t / 1.8))
    ctx.save(); cam(ctx, z, lerp(W / 2, 1470, ease(t / 1.8)), lerp(540, 560, ease(t / 1.8)))
    world(ctx, T)
    sunny(ctx, *SUN, 85, T, look=(-0.6, 0.5), blink_=blink(T, 0.6))
    splash_t = ls(sc, 1) + 0.7
    hopk = math.sin(clamp((t - ls(sc, 1) - 0.1) / 0.6) * math.pi) * 90 if ls(sc, 1) + 0.1 < t < ls(sc, 1) + 0.7 else 0
    dx, dy = DRIP_SEA[0], DRIP_SEA[1] + bob(T) - hopk
    for i in range(3):                                          # ripples
        ph = (T * 0.5 + i / 3) % 1
        ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - ph)); ctx.set_line_width(4)
        ctx.save(); ctx.translate(dx, DRIP_SEA[1] + 4); ctx.scale(1, 0.22); ctx.new_path(); ctx.arc(0, 0, 60 + ph * 120, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
    if splash_t < t < splash_t + 0.6:
        k = (t - splash_t) / 0.6
        for i in range(7):
            a = -math.pi / 2 + (i - 3) * 0.35
            tiny_drop(ctx, dx + math.cos(a) * 120 * k, DRIP_SEA[1] - math.sin(k * math.pi) * 70 + math.sin(a) * 40 * k, 14, T, faces=False, a=1 - k)
    wave = t < le(sc, 0) + 0.3
    drip(ctx, dx, dy, DS, T, look=(-0.2, -0.2), mouth=mouth(sc, t, 'D'), arms=(0.7 + 0.3 * math.sin(T * 9)) if wave else (0.5 if t < le(sc, 1) else 0.2),
         blink_=blink(T), squash=0.12 if splash_t < t < splash_t + 0.2 else 0)
    ctx.restore()
    pop_word(ctx, "Hi!", 1300, 330, t, ls(sc, 0) + 0.05, size=110, color='ffd23f', life=1.4)
    pop_word(ctx, "SPLISH! SPLASH!", 1250, 250, t, splash_t - 0.1, size=100, color='ffffff', life=1.6, rot=0.05)

def s_sun(ctx, W_, H_, t, sc, T):
    up0 = ls(sc, 2) + 0.4                                  # Drip starts floating up
    gone = ls(sc, 3) - 0.5
    z = lerp(1.35, 1.2, ease(t / 3))
    ctx.save(); cam(ctx, z, 1560, lerp(500, 470, ease((t - up0) / 3)))
    world(ctx, T)
    warm = ease(clamp((t - ls(sc, 1)) / 1.2))
    sunny(ctx, *SUN, 85 + 6 * warm * math.sin(T * 3), T, mouth=mouth(sc, t, 'S'), look=(-0.7, 0.6), blink_=blink(T, 0.6), glow=1 + warm * 0.6)
    if warm > 0:                                           # warm light beams onto the sea
        for i in range(4):
            ph = (T * 0.8 + i / 4) % 1
            x0, y0 = SUN[0] - 60, SUN[1] + 80
            x1, y1 = lerp(x0, 1380 + i * 90, ph), lerp(y0, SEA_Y, ph)
            ctx.set_source_rgba(1, 0.85, 0.3, 0.7 * warm * math.sin(ph * math.pi)); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.move_to(x1, y1); ctx.line_to(lerp(x1, x0, 0.12), lerp(y1, y0, 0.12)); ctx.stroke()
    u = ease(clamp((t - up0) / max(1.0, gone - up0 + 1.2)))
    dx = lerp(DRIP_SEA[0], 1420, u); dy = lerp(DRIP_SEA[1], 380, u) + bob(T) * (1 - u)
    alpha = lerp(1.0, 0.28, ease(clamp((t - up0) / 1.6)))
    if t > ls(sc, 1) + 0.5:
        vapour(ctx, 1500, SEA_Y + 20, 120, T, a=warm)
        vapour(ctx, 1300, SEA_Y + 20, 100, T + 1.3, a=warm)
        vapour(ctx, 1700, SEA_Y + 20, 100, T + 0.6, a=warm)
    shake = math.sin(T * 40) * 4 if ls(sc, 1) < t < up0 else 0
    drip(ctx, dx + shake, dy, DS, T, look=(0.5, -0.6) if t < ls(sc, 3) else (-0.2, 0.5), mouth=mouth(sc, t, 'D'), arms=0.9 if t > up0 else 0.3,
         blink_=blink(T), alpha=alpha, surprise=ls(sc, 3) - 0.1 < t < ls(sc, 3) + 0.4)
    if t > up0: vapour(ctx, dx, dy, 70, T, a=0.9)
    ctx.restore()
    pop_word(ctx, "warm!", 1300, 420, t, ls(sc, 1) + 0.3, size=90, color='ffb703', life=1.6, rot=0.06)
    pop_word(ctx, "UP, UP, UP!", 760, 300, t, up0 + 0.6, size=110, color='ffffff', life=2.2, rot=-0.05)
    pop_word(ctx, "Where did I go?", 1250, 520, t, ls(sc, 3) + 0.2, size=70, color='ffd6e8', life=2.0, rot=0.04)
    word_card(ctx, t, ls(sc, 4) + 2.2, "EVAPORATION", "warm water floats up as vapour", x=760, y=170, col='ffb703')

CLOUD1 = (1380, 300)
def s_cloud(ctx, W_, H_, t, sc, T):
    l1, l2 = ls(sc, 1), ls(sc, 2)
    ctx.save(); cam(ctx, lerp(1.35, 1.5, ease(t / sc.dur)), CLOUD1[0] - 250, 380)
    world(ctx, T)
    sunny(ctx, *SUN, 85, T, look=(-0.7, 0.2), blink_=blink(T, 0.6))
    # cold air: a few drifting snow-ish glints
    for i in range(8):
        ph = (T * 0.2 + i / 8) % 1
        snowflake(ctx, 1000 + i * 110, 120 + math.sin(T + i) * 30, 14, rot=T + i, a=0.7 * math.sin(ph * math.pi))
    form = ease(clamp((t - l1) / 2.2))
    cw = ease(clamp((t - ls(sc, 3) + 0.4) / 1.6))            # cloud appears as the droplets gather
    # gathering tiny droplets
    nfr = 0
    if form > 0:
        for k in range(24):
            fx, fy, ph = FRIENDS[k]
            tx_, ty_ = CLOUD1[0] + fx * 190, CLOUD1[1] + fy * 110
            sx_, sy_ = tx_ + math.cos(ph) * 420, ty_ + 260 + math.sin(ph) * 120
            kk = ease(clamp(form * 1.4 - k * 0.018))
            tiny_drop(ctx, lerp(sx_, tx_, kk), lerp(sy_, ty_, kk) + math.sin(T * 2 + ph) * 6, 24, T, ph, a=lerp(0.35, 1.0, kk) * (1 - cw * 0.0))
    if cw > 0:
        ctx.push_group()
        big_cloud(ctx, CLOUD1[0], CLOUD1[1], 200, T, friends=24, fsize=0.12)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(cw)
    # Drip: from vapour to droplet
    solid = ease(clamp((t - ls(sc, 1) - 0.8) / 1.0))
    ddx, ddy = lerp(1420, CLOUD1[0] + 10, ease(clamp(t / 2))), lerp(380, CLOUD1[1] + 150, ease(clamp(t / 2)))
    drip(ctx, ddx, ddy + bob(T, 5), 80, T, look=(0.2, -0.3) if t < l2 else (-0.6, -0.2), mouth=mouth(sc, t, 'D'), arms=0.9 if l2 < t < le(sc, 2) else 0.35,
         blink_=blink(T), alpha=lerp(0.28, 1.0, solid))
    ctx.restore()
    pop_word(ctx, "cold!", 1000, 240, t, ls(sc, 0) + 0.4, size=90, color='d9f1ff', life=1.6)
    word_card(ctx, t, ls(sc, 3) + 2.4, "CONDENSATION", "vapour cools into tiny droplets", x=470, y=160, col='3a86ff')

def cloud_path(u):      # from above the sea to above the hills
    return (lerp(CLOUD1[0], 700, u), lerp(CLOUD1[1], 300, u))
def s_wind(ctx, W_, H_, t, sc, T):
    l1, l3 = ls(sc, 1), ls(sc, 3)
    u = ease(clamp(t / max(2.0, l1 + 0.5)))
    cx_, cy_ = cloud_path(u)
    grow = ease(clamp((t - l1) / 3.0))
    grey = ease(clamp((t - l3 + 0.3) / 1.5)) * 0.75
    s = 200 + 40 * grow
    ctx.save(); cam(ctx, lerp(1.2, 1.25, u), lerp(1200, 800, u), 470)
    world(ctx, T)
    sunny(ctx, *SUN, 85, T, look=(-0.8, 0.3), blink_=blink(T, 0.6))
    if t < l1 + 1.0:
        for i in range(4):                                  # wind lines
            ph = (T * 0.9 + i / 4) % 1
            wx, wy = lerp(1700, 700, ph), 200 + i * 70
            ctx.set_source_rgba(1, 1, 1, 0.8 * math.sin(ph * math.pi)); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.move_to(wx, wy); ctx.curve_to(wx - 60, wy - 20, wx - 120, wy + 20, wx - 180, wy); ctx.stroke()
    # more droplets fly in from below and join
    if t > l1:
        for k in range(6):
            ph = ((t - l1) * 0.6 + k / 6) % 1
            tiny_drop(ctx, cx_ - 250 + k * 100, lerp(cy_ + 300, cy_ + 60, ph), 20, T, k, a=0.9 * (1 - ph))
    squish = 1.0 if ls(sc, 2) < t < le(sc, 2) + 0.3 else 0.0
    big_cloud(ctx, cx_, cy_, s, T, grey=grey, wob=1 + squish * 3, friends=24 + 16 * grow, fsize=0.12 - 0.02 * grow)
    drip(ctx, cx_ + 20 + math.sin(T * 14) * 6 * squish, cy_ + s * 0.55, 72, T, look=(-0.3, -0.3), mouth=mouth(sc, t, 'D'), arms=0.8 * squish + 0.2,
         blink_=blink(T), squash=0.18 * squish * abs(math.sin(T * 7)), surprise=squish > 0 and T % 1.0 < 0.5)
    ctx.restore()
    pop_word(ctx, "WHOOSH!", 700, 250, t, 0.3, size=110, color='ffffff', life=1.8, rot=-0.05)
    pop_word(ctx, "bigger!", 1300, 250, t, l1 + 1.5, size=90, color='ffd23f', life=1.5)
    pop_word(ctx, "SQUISH! SQUASH!", 1250, 330, t, ls(sc, 2) + 0.9, size=90, color='ffd6e8', life=1.8, rot=0.05)
    pop_word(ctx, "heavy...", 1250, 280, t, l3 + 0.8, size=90, color='c8d2e4', life=1.8, rot=-0.04)

CLOUD2 = (700, 300)
CS = 240
def s_question(ctx, W_, H_, t, sc, T):
    ans = ls(sc, 1)
    ctx.save(); cam(ctx, lerp(1.25, 1.33, ease(t / sc.dur)), 760, 450)
    world(ctx, T)
    if t > ans - 0.1: rain(ctx, 500, 920, CLOUD2[1] + 150, 640, T, 0.8 * ease(clamp((t - ans + 0.1) / 0.6)))
    big_cloud(ctx, CLOUD2[0], CLOUD2[1] + math.sin(T * 3) * 6, CS, T, grey=0.75, wob=2.0, friends=40, fsize=0.11)
    drip(ctx, CLOUD2[0] + 20, CLOUD2[1] + CS * 0.55, 72, T, look=(-0.5, 0.6), mouth=0.2 if t < ans else 0.6, blink_=blink(T), surprise=t > ans)
    ctx.restore()
    if ls(sc, 0) + 0.6 < t < ans:
        for i in range(3):
            ph = (T * 0.7 + i * 0.33) % 1
            text(ctx, "?", 1350 + i * 170, 520 - ph * 160, 120 + i * 10, hexc('ffd23f', 1 - ph), outline=hexc('3b2a4a', 1 - ph))
    pop_word(ctx, "RAIN!", 1450, 330, t, ans + 0.3, size=160, color='8fd8ff', life=2.4)

LAND = (610, 600)          # where Drip lands on the hill, near the spring
def s_rain(ctx, W_, H_, t, sc, T):
    l2 = ls(sc, 2)
    fall0 = l2 + 0.2
    fall = ease(clamp((t - fall0) / 2.2))
    ctx.save(); cam(ctx, lerp(1.2, 1.5, fall), lerp(720, 660, fall), lerp(420, 480, fall))
    world(ctx, T)
    rain(ctx, 490, 940, CLOUD2[1] + 150, 660, T, 1.2)
    big_cloud(ctx, CLOUD2[0], CLOUD2[1], CS, T, grey=lerp(0.75, 0.45, ease(t / sc.dur)), friends=40, fsize=0.11)
    # puddle splashes on the ground
    for i in range(6):
        ph = (T * 1.3 + i / 6) % 1
        x = 500 + i * 80; y = 640 + (i % 2) * 20
        ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); ctx.set_line_width(3)
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.35); ctx.new_path(); ctx.arc(0, 0, 8 + ph * 26, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
    y0 = CLOUD2[1] + CS * 0.55
    dx = lerp(CLOUD2[0] + 20, LAND[0], fall) + math.sin(fall * 9) * 20 * (1 - fall)
    dy = lerp(y0, LAND[1], fall)
    landed = t > fall0 + 2.2
    drip(ctx, dx, dy, 78, T, look=(0.2, 0.7) if not landed else (-0.2, -0.4), mouth=mouth(sc, t, 'D', 0.4 if not landed else 0.2), arms=1.0 if not landed else 0.5,
         blink_=blink(T), squash=0.25 if fall0 + 2.2 < t < fall0 + 2.45 else 0, spin=math.sin(T * 4) * 0.2 * (1 - fall))
    ctx.restore()
    pop_word(ctx, "pitter patter!", 1350, 300, t, ls(sc, 1), size=90, color='8fd8ff', life=2.0, rot=0.05)
    pop_word(ctx, "WHEEE!", 1250, 250, t, fall0 + 0.3, size=130, color='ffffff', life=1.8, rot=-0.05)
    pop_word(ctx, "plop!", 1100, 380, t, fall0 + 2.2, size=90, color='ffd23f', life=1.2)

def s_river(ctx, W_, H_, t, sc, T):
    l1, l3, l4 = ls(sc, 1), ls(sc, 3), ls(sc, 4)
    roll = ease(clamp((t - 0.6) / 1.2))                     # roll from the hill into the stream
    ride = clamp((t - l1 - 0.6) / max(1.0, l4 - l1 - 0.2))   # float along the river
    if t < l1 + 0.6:
        px, py = lerp(LAND[0], RIV[0][0] + 20, roll), lerp(LAND[1], RIV[0][1] + 20, roll)
    elif ride < 1:
        px, py = along(RIV, ease(ride)); py += 16
    else:
        k = ease(clamp((t - l4 + 0.2) / 1.2))
        px, py = lerp(RIV[-1][0], 1360, k), lerp(RIV[-1][1] + 16, DRIP_SEA[1], k)
    ctx.save(); cam(ctx, 1.55, px + 120, py - 80)
    world(ctx, T)
    sunny(ctx, *SUN, 85, T, look=(-0.8, 0.4), blink_=blink(T, 0.6))
    if l1 - 0.2 < t < l1 + 0.6:
        k = (t - l1 + 0.2) / 0.8
        for i in range(6):
            a = -math.pi / 2 + (i - 2.5) * 0.4
            tiny_drop(ctx, px + math.cos(a) * 80 * k, py - 30 - math.sin(k * math.pi) * 50 + math.sin(a) * 20 * k, 11, T, faces=False, a=1 - k)
    drip(ctx, px, py + bob(T, 5, 4), 66, T, look=(0.7, -0.2), mouth=mouth(sc, t, 'D', 0.35), arms=0.9 if t > le(sc, 4) - 0.1 or l1 < t < le(sc, 1) else 0.4,
         blink_=blink(T), spin=(roll * math.pi * 2) if t < l1 + 0.6 else math.sin(T * 3) * 0.08)
    ctx.restore()
    pop_word(ctx, "roll, roll!", 960, 300, t, 0.6, size=90, color='ffffff', life=1.6)
    pop_word(ctx, "SPLASH!", 1000, 260, t, l1 - 0.1, size=130, color='8fd8ff', life=1.4, rot=0.05)
    pop_word(ctx, "flow, flow...", 900, 300, t, ls(sc, 2) + 0.5, size=90, color='ffffff', life=2.0, rot=-0.04)
    pop_word(ctx, "HOME!", 1050, 280, t, l4 + 1.0, size=140, color='ffd23f', life=1.8)

LOOP = [(1470, 700), (1500, 560), (1420, 400), (1250, 290), (1000, 240), (760, 250), (600, 320), (560, 460), (580, 600), (660, 668), (790, 700),
        (930, 748), (1040, 790), (1200, 765), (1350, 725), (1470, 700)]
LP = catmull(LOOP, 14)
STOPS = [0.0, 0.2, 0.5, 0.62, 1.0]       # sea -> up -> cloud -> rain -> river -> sea (fractions)
def arrow_loop(ctx, p, T, a=1.0):
    n = int(len(LP) * clamp(p))
    if n < 2: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw_, c in ((20, hexc('3b2a4a', 0.75 * a)), (11, hexc('ffffff', a))):
        ctx.set_source_rgba(*c); ctx.set_line_width(lw_)
        ctx.set_dash([34, 22], -T * 60)
        ctx.new_path(); ctx.move_to(*LP[0])
        for q in LP[1:n]: ctx.line_to(*q)
        ctx.stroke()
    ctx.set_dash([])
    for k in range(1, 5):                              # arrowheads along the loop
        i = int(len(LP) * k / 5)
        if i >= n - 1: continue
        (x0, y0), (x1, y1) = LP[i - 1], LP[i + 1]
        ang = math.atan2(y1 - y0, x1 - x0)
        ctx.save(); ctx.translate(*LP[i]); ctx.rotate(ang)
        ctx.new_path(); ctx.move_to(26, 0); ctx.line_to(-16, -20); ctx.line_to(-16, 20); ctx.close_path()
        ctx.set_source_rgba(*hexc('ffd23f', a)); ctx.fill_preserve(); ctx.set_source_rgba(*hexc('3b2a4a', a)); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()

def badge(ctx, x, y, label, col, t, start):
    k = appear(t, start, 0.5)
    if k < 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.select_font_face(wt.FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(54)
    w = ctx.text_extents(label)[2] + 60
    rrect(ctx, -w / 2, -42, w, 84, 30); ctx.set_source_rgba(*hexc(col)); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(5); ctx.stroke()
    text(ctx, label, 0, 0, 54, hexc('ffffff'), outline=hexc('3b2a4a'), ow=4); ctx.restore()

def s_recap(ctx, W_, H_, t, sc, T):
    l0, e0 = ls(sc, 0), le(sc, 0)
    seg = [l0 + (e0 - l0) * f for f in (0.0, 0.25, 0.52, 0.76, 1.0)]
    # progress along the loop follows the words of line 0, then keeps going round on line 1
    if t < e0:
        p = 0.0
        for i in range(4):
            if t >= seg[i]: p = lerp(STOPS[i], STOPS[i + 1], ease(clamp((t - seg[i]) / (seg[i + 1] - seg[i]))))
    else:
        p = 1.0 + (t - e0) * 0.28
    ctx.save(); cam(ctx, 1.0, W / 2, H / 2)
    world(ctx, T)
    sunny(ctx, *SUN, 80, T, look=(-0.6, 0.5), blink_=blink(T, 0.6), mouth=0.3)
    rain(ctx, 800, 1000, 330, 600, T, 0.4)
    big_cloud(ctx, 900, 260, 150, T, friends=16, fsize=0.12)
    ctx.restore()
    arrow_loop(ctx, min(1.0, p * 1.02 + 0.02), T)
    badge(ctx, 1640, 520, "UP", 'ff9f1c', t, seg[0] + 0.2)
    badge(ctx, 1240, 150, "CLOUD", '8e9ab0', t, seg[1])
    badge(ctx, 420, 440, "RAIN", '3a86ff', t, seg[2])
    badge(ctx, 700, 820, "TO THE SEA", '52b043', t, seg[3])
    ux = along(LP, p % 1.0)
    fr = p % 1.0
    snowless = True
    drip(ctx, ux[0], ux[1] + 30, 62, T, look=(0.3, -0.3), mouth=0.55, arms=0.8, blink_=blink(T), alpha=0.45 if 0.03 < fr < 0.2 else 1.0)
    if t > ls(sc, 1) + 1.2:
        k = appear(t, ls(sc, 1) + 1.2, 0.6)
        ctx.save(); ctx.translate(330, 110); ctx.scale(k, k)
        text(ctx, "The Water", 0, -45, 74, hexc('ffffff')); text(ctx, "Cycle!", 0, 40, 96, hexc('ffd23f')); ctx.restore()

def s_fact(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.0, 1.08, ease(t / sc.dur)), W / 2, 540)
    world(ctx, T)
    sunny(ctx, *SUN, 80, T, look=(-0.6, 0.5), blink_=blink(T, 0.6), mouth=0.3)
    rain(ctx, 800, 1000, 330, 600, T, 0.4)
    big_cloud(ctx, 900, 260, 150, T, friends=16, fsize=0.12)
    ctx.restore()
    arrow_loop(ctx, 1.0, T * 2.2, a=0.9)
    # several droplets racing round and round the loop
    for k in range(5):
        u = (T * 0.09 + k / 5) % 1
        px, py = along(LP, u)
        tiny_drop(ctx, px, py + 10, 30, T, k, a=0.5 if 0.03 < u < 0.2 else 1.0)
    # counter of trips
    laps = int(clamp((t - ls(sc, 1)) / 0.35, 0, 40)) if t > ls(sc, 1) else 0
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(330, 105); ctx.scale(k * 0.8, k * 0.8)
    rrect(ctx, -330, -80, 660, 160, 40); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(6); ctx.stroke()
    text(ctx, "FUN FACT!", 0, 0, 100, hexc('ff5d8f')); ctx.restore()

PEAK = (380, 235)
def s_snow(ctx, W_, H_, t, sc, T):
    l1, l2, l3 = ls(sc, 1), ls(sc, 2), ls(sc, 3)
    flake = t > l1 - 0.6
    fall = ease(clamp((t - l1 + 1.2) / (l2 - l1 + 1.6)))
    z = lerp(1.2, 1.7, ease(t / 3))
    ctx.save(); cam(ctx, z, lerp(700, 600, ease(t / 3)), lerp(360, 300, ease(t / 3)))
    world(ctx, T)
    cx_ = lerp(860, 620, ease(clamp(t / 2.5)))
    big_cloud(ctx, cx_, 135, 120, T, grey=0.3, friends=16, fsize=0.13)
    if t > l1 - 1.0:                                      # gentle snowfall over the peak
        for i in range(26):
            rnd = random.Random(i)
            ph = (T * rnd.uniform(0.15, 0.25) + rnd.random()) % 1
            x = cx_ - 380 + rnd.uniform(0, 560) + math.sin(T * 1.5 + i) * 14
            snowflake(ctx, x, lerp(190, 560, ph), rnd.uniform(9, 15), rot=T + i, a=0.95 * ease(clamp((t - l1 + 1.0) / 1.0)))
    start = (cx_ + 10, 135 + 120 * 0.6)
    dx = lerp(start[0], PEAK[0] + 40, fall) + math.sin(fall * 8) * 30 * (1 - fall)
    dy = lerp(start[1], PEAK[1] + 30, fall)
    on = fall >= 1
    wave = t > ls(sc, 3) - 0.2
    drip(ctx, dx, dy, 74, T, look=(0.2, 0.6) if not on else (0.4, 0.3), mouth=mouth(sc, t, 'D', 0.3), arms=(0.7 + 0.3 * math.sin(T * 9)) if wave else 0.8,
         blink_=blink(T), snow=flake, surprise=l1 - 0.6 < t < l1 + 0.4, spin=0 if on else math.sin(T * 2) * 0.3)
    if flake and t < l1 + 1.2:
        for i in range(8):
            a = i * math.pi / 4 + T; ph = clamp((t - l1 + 0.6) / 1.5)
            sparkle(ctx, dx + math.cos(a) * (70 + 60 * ph), dy - 40 + math.sin(a) * (70 + 60 * ph), 20 * (1 - ph * 0.5))
    ctx.restore()
    pop_word(ctx, "SPARKLE!", 1300, 300, t, l1 + 0.1, size=110, color='d9f1ff', life=1.8, rot=0.05)
    if t > ls(sc, 2) + 0.3:
        k = appear(t, ls(sc, 2) + 0.3, 0.6)
        ctx.save(); ctx.translate(1450, 430); ctx.scale(k, k)
        text(ctx, "Cold air = SNOW!", 0, 0, 84, hexc('ffffff')); ctx.restore()

def s_bye(ctx, W_, H_, t, sc, T):
    ctx.save(); cam(ctx, lerp(1.15, 1.0, ease(t / 3)), W / 2, 540)
    world(ctx, T)
    sunny(ctx, *SUN, 85, T, look=(-0.6, 0.5), blink_=blink(T, 0.6), mouth=0.45)
    big_cloud(ctx, 880, 200, 140, T, friends=14, fsize=0.12)
    drip(ctx, DRIP_SEA[0], DRIP_SEA[1] + bob(T), DS, T, look=(-0.3, -0.5), mouth=mouth(sc, t, 'D', 0.5), arms=0.7 + 0.3 * math.sin(T * 9), blink_=blink(T))
    drip(ctx, PEAK[0] + 40, PEAK[1] + 30, 60, T, look=(0.5, 0.3), mouth=0.5, arms=0.7 + 0.3 * math.sin(T * 9 + 1), blink_=blink(T, 1.2), snow=True)
    ctx.restore()
    k = appear(t, 0.3, 0.6)
    ctx.save(); ctx.translate(W / 2, 490); ctx.scale(k, k)
    text(ctx, "Round and round", 0, -60, 96, hexc('ffffff')); text(ctx, "goes the water!", 0, 55, 110, hexc('8fd8ff')); ctx.restore()

# ---------------------------------------------------------------- words (original)
def S(draw, lines, pad=0.7, **kw):
    sc = Scene(draw, [l for l, w in lines], pad=pad, **kw); sc.who = [w for l, w in lines]; return sc
def ln(s, who='N', pause=0.0, cap=None): return (L(s, who, pause, cap), who)

scenes = [
    S(s_title, [ln("Where does rain come from?")], pad=1.6),
    S(s_meet, [ln("Hi! I'm Drip, a tiny drop of water!", 'D'), ln("I live in the big blue sea. Splish, splash!", 'D'),
               ln("Today, Drip is going on an amazing trip, all the way up to the sky, and back again!")], pad=0.8),
    S(s_sun, [ln("Good morning, Drip! Let me warm you up!", 'S'), ln("When the sun shines on the sea, it warms the water."),
              ln("Some of the water turns into water vapour, and floats up, up, up into the air!"),
              ln("Hey! Where did I go? I'm invisible!", 'D'),
              ln("Water vapour is so tiny, we can't see it. This is called evaporation!", 'N', 0.8)], pad=2.0),
    S(s_cloud, [ln("High up in the sky, the air is cold."), ln("The water vapour cools down, and turns back into teeny tiny droplets."),
                ln("Look! I'm a droplet again, and I've got lots of friends!", 'D'),
                ln("Millions of tiny droplets together make a cloud! This is called condensation.", 'N', 0.8)], pad=2.2),
    S(s_wind, [ln("The wind blows the cloud over the land."), ln("More and more droplets join in. They bump together and grow bigger and bigger."),
               ln("It's getting crowded in here! Squish, squash!", 'D'), ln("The cloud turns grey and heavy.")], pad=0.8),
    S(s_question, [ln("What do you think will happen next?", 'N', 2.6), ln("Yes! It rains!")], pad=1.0),
    S(s_rain, [ln("The drops get too heavy to float, so they fall down as rain!"), ln("Pitter, patter, pitter, patter!"),
               ln("Here I go! Wow, what a ride!", 'D')], pad=2.2),
    S(s_river, [ln("Drip lands on a hill, and rolls down into a little stream."), ln("Splash! Hello, stream!", 'D'),
                ln("The stream joins a big river, and the river flows all the way..."), ln("back to the sea!"),
                ln("Hooray! I'm home again!", 'D')], pad=1.4),
    S(s_recap, [ln("Up to the sky, into a cloud, down as rain, and back to the sea."),
                ln("Round and round it goes, again and again. That's the water cycle!")], pad=1.6),
    S(s_fact, [ln("Here's a fun fact!"), ln("The water on Earth keeps going round and round like this."),
               ln("So the rain that falls today has made this trip many, many times before!")], pad=1.2),
    S(s_snow, [ln("On Drip's next trip, the cloud floats over a tall, cold mountain..."), ln("Hey! I'm a snowflake now!", 'D'),
               ln("When the air is very cold, water falls as snow instead of rain!"), ln("Sparkly me! It's chilly up here!", 'D')], pad=1.0),
    S(s_bye, [ln("Bye bye, friends! See you on my next trip!", 'D')], pad=2.4),
]

# ---------------------------------------------------------------- sound effects (synthesized here)
def whoosh(dur=0.7, v=0.22, seed=1):
    r = np.random.RandomState(seed); n = int(dur * SR); tt = np.arange(n) / SR
    noise = np.convolve(r.uniform(-1, 1, n).astype(np.float32), np.ones(25, dtype=np.float32) / 25, 'same')
    return (noise / (np.abs(noise).max() + 1e-6) * np.sin(np.pi * tt / dur) ** 2 * v).astype(np.float32)
def splash(v=0.25, seed=3):
    r = np.random.RandomState(seed); n = int(0.55 * SR); tt = np.arange(n) / SR
    noise = r.uniform(-1, 1, n); noise = np.convolve(noise, np.ones(4) / 4, 'same')
    env = np.minimum(1, tt * 120) * np.exp(-tt * 7)
    bl = np.sin(2 * np.pi * np.cumsum(500 + 900 * tt / 0.55) / SR) * np.exp(-tt * 14) * 0.35
    return ((noise / (np.abs(noise).max() + 1e-6) + bl) * env * v).astype(np.float32)
def plip(v=0.2, f0=700):
    tt = np.arange(int(0.18 * SR)) / SR
    f = f0 + 1100 * tt / 0.18
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 22) * v).astype(np.float32)
def rain_noise(dur, v=0.07, seed=5):
    r = np.random.RandomState(seed); n = int(dur * SR); tt = np.arange(n) / SR
    noise = r.uniform(-1, 1, n); noise = noise - np.convolve(noise, np.ones(8) / 8, 'same')
    out = noise / (np.abs(noise).max() + 1e-6) * 0.5
    t = 0.0
    while t < dur - 0.2:                                   # little drop plinks in the rain
        i = int(t * SR); d = plip(0.5, r.uniform(600, 1100)); out[i:i + len(d)] += d[:max(0, min(len(d), n - i))]
        t += r.uniform(0.08, 0.25)
    env = np.minimum(1, tt * 2) * np.minimum(1, (dur - tt) * 2)
    return (out * env * v).astype(np.float32)
def rise(dur=2.0, v=0.12):
    """shimmering upward glide for evaporation."""
    tt = np.arange(int(dur * SR)) / SR
    f = 500 * 2 ** (tt / dur * 1.5)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
    return (s * np.sin(np.pi * tt / dur) * v).astype(np.float32)
def sparkle_snd(v=0.12):
    out = np.zeros(int(1.2 * SR), dtype=np.float32)
    for k, f in enumerate((1568, 1976, 2349, 2637, 3136)):
        c = chime(0.7, f) * v * 3; i = int(k * 0.09 * SR); out[i:i + len(c)] += c[:len(out) - i]
    return out

def post_sfx(scenes, track):
    def add(sig, T0, v=1.0):
        i = int(T0 * SR); j = min(len(track), i + len(sig))
        if j > i: track[i:j] += sig[:j - i] * v
    add(chime(0.9, 1320), scenes[0].t0 + 0.3)
    m = scenes[1]; add(splash(0.22), m.t0 + ls(m, 1) + 0.7)
    s = scenes[2]; up0 = ls(s, 2) + 0.4; add(rise(2.4, 0.1), s.t0 + up0); add(chime(0.8, 1760), s.t0 + ls(s, 4) + 2.2)
    c = scenes[3]; add(sparkle_snd(0.08), c.t0 + ls(c, 1) + 0.9); add(chime(0.8, 1568), c.t0 + ls(c, 3) + 2.4)
    w = scenes[4]; add(whoosh(1.6, 0.22, 4), w.t0 + 0.2)
    q = scenes[5]; add(chime(0.9, 1568), q.t0 + ls(q, 1) + 0.1); add(rain_noise(q.dur - ls(q, 1), 0.05), q.t0 + ls(q, 1))
    r = scenes[6]; add(rain_noise(r.dur, 0.07), r.t0); add(whoosh(1.8, 0.16, 9), r.t0 + ls(r, 2) + 0.4); add(plip(0.3, 500), r.t0 + ls(r, 2) + 2.4)
    v = scenes[7]; add(splash(0.22, 5), v.t0 + ls(v, 1) - 0.15); add(splash(0.18, 7), v.t0 + ls(v, 4) + 0.6)
    add(chime(0.9, 1760), v.t0 + ls(v, 4) + 1.0)
    rc = scenes[8]
    for k, f in enumerate((1320, 1568, 1760, 2093)):
        add(chime(0.7, f), rc.t0 + ls(rc, 0) + (le(rc, 0) - ls(rc, 0)) * [0.02, 0.27, 0.53, 0.77][k])
    add(sparkle_snd(0.1), rc.t0 + ls(rc, 1) + 1.2)
    sn = scenes[10]; add(sparkle_snd(0.12), sn.t0 + ls(sn, 1) - 0.5)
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
        mus = music(total, bpm=92, seed=33, key=66, mood='calm')
        mix = track[:len(mus)] * 0.95 + mus[:len(track)]
        with wave.open(ST + '_audio.wav', 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Where_Does_Rain_Come_From_Water_Cycle_EN.mp4'),
               bpm=92, seed=33, key=66, mood='calm')
