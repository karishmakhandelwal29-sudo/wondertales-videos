# WonderTales Kids - Original rhyme "Ellie's Splashy Bath Time!" (long, spoken to a beat). Words and chords written fresh.
# New characters: Ellie the Elephant, Birdie (little yellow bird), Hippo. Setting: golden savanna waterhole.
# True fact used: elephants cover themselves in mud (and dust) to protect their skin from the sun, like sunscreen, and to stay cool.
# Voices: narrator en_US-hfc_female (Karishma's pick), Birdie en_US-amy, Hippo en_US-ryan.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import *

W, H = 1920, 1080
BPM = 80
BEAT = 60 / BPM
BAR = 4 * BEAT
GY = 840                       # bank feet line
PCX, PCY, PRX, PRY = 1150, 905, 720, 118   # waterhole
WL = 905                       # waterline for waders
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-26')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/28a51164-05e5-5b8c-adec-bc7987235518/scratchpad/st/ellie'
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
wt.tts = lambda txt, lang='en', speed=1.04: _tts(txt, lang, speed)   # a touch brisker so each line sits in one bar
rng = random.Random(26)
TUFTS = [(rng.uniform(-200, 2900), rng.uniform(700, 1060), rng.uniform(35, 70)) for _ in range(34)]
TUFTS = [tf for tf in TUFTS if not (abs(tf[0] - PCX) < PRX + 40 and abs(tf[1] - PCY) < PRY + 30)]
HASH = [(rng.random(), rng.random(), rng.random()) for _ in range(80)]

# ---------------------------------------------------------------- helpers
def talk_for(sc, lt, idxs):
    for i, (st, env) in enumerate(sc.env):
        if i in idxs:
            k = int((lt - st) * FPS)
            if 0 <= k < len(env): return env[k]
    return 0.0

def ls(sc, i): return sc.caps[i][0]          # local start time of line i
def bounce(T, amt=1.0): return abs(math.sin(math.pi * T / BEAT)) * amt

def savanna(ctx, T, pan=0.0, top='ffcf99', bot='fff3e0', sun_on=True):
    sky(ctx, W, H, top, bot)
    if sun_on: sun(ctx, 1560 - pan * 0.08, 200, 78, T)
    for i, (x, y, s) in enumerate([(300, 150, 60), (900, 110, 48), (1250, 260, 40)]):
        cloud(ctx, (x + T * (8 + i * 4) - pan * 0.1) % (W + 300) - 150, y, s)
    # far birds
    ctx.set_source_rgba(*hexc('7a5c61', 0.7)); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(4):
        bx = (600 + i * 70 + T * 30) % (W + 400) - 200 - pan * 0.15; by = 330 + (i % 2) * 25 + math.sin(T * 2 + i) * 6
        w_ = 14 + math.sin(T * 8 + i) * 5
        ctx.new_path(); ctx.move_to(bx - 16, by - w_ * 0.5); ctx.line_to(bx, by); ctx.line_to(bx + 16, by - w_ * 0.5); ctx.stroke()
    # mountains
    ox = -pan * 0.2
    ctx.new_path(); ctx.move_to(-50 + ox, 600)
    for px, py in [(150, 450), (330, 540), (520, 420), (760, 560), (980, 470), (1250, 560), (1480, 440), (1750, 540), (2000, 460), (2300, 560), (2600, 470), (2900, 600)]:
        ctx.line_to(px + ox, py)
    ctx.line_to(2900 + ox, 700); ctx.line_to(-50 + ox, 700); ctx.close_path()
    fill(ctx, hexc('d9b8d9', 0.8), hexc('3b2a4a', 0.35), 3)
    # far hill + small trees
    ox = -pan * 0.45
    ctx.new_path(); ctx.move_to(-100 + ox, 610); ctx.curve_to(500 + ox, 560, 1200 + ox, 640, 2900 + ox, 590); ctx.line_to(2900 + ox, 760); ctx.line_to(-100 + ox, 760); ctx.close_path()
    fill(ctx, hexc('f2cc8f'), OUT, 3)
    for x, s in [(380, 150), (1000, 120), (1350, 170), (2100, 140)]:
        acacia(ctx, x + ox, 615, s, top='7f9f55')
    # near ground
    ctx.new_path(); ctx.move_to(0, 690); ctx.curve_to(600, 660, 1300, 720, W, 680); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    g = cairo.LinearGradient(0, 680, 0, H); g.add_color_stop_rgb(0, *hexc('ecc56c')[:3]); g.add_color_stop_rgb(1, *hexc('d9a94e')[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()
    acacia(ctx, 170 - pan, 760, 470)
    acacia(ctx, 2650 - pan, 760, 430)

def tufts(ctx, T, pan=0.0, front=False):
    for (x, y, s) in TUFTS:
        if (y > 960) == front:
            xx = x - pan
            if -80 < xx < W + 80: grass_tuft(ctx, xx, y, s, 'a7b35f' if s > 50 else 'b8c06e', T)

def water_grad(cy, ry):
    g = cairo.LinearGradient(0, cy - ry, 0, cy + ry)
    g.add_color_stop_rgb(0, *hexc('8fd3ea')[:3]); g.add_color_stop_rgb(1, *hexc('4aa3c8')[:3]); return g

def pool(ctx, T, cx=PCX, cy=PCY, rx=PRX, ry=PRY):
    ellipse(ctx, cx, cy + 6, rx + 30, ry + 20, hexc('c9a06a'), lw=4)               # muddy rim
    for i in range(9):                                                               # rim pebbles
        a = math.pi * (0.05 + i * 0.11)
        ellipse(ctx, cx + math.cos(a) * (rx + 18), cy + 10 + math.sin(a) * (ry + 14), 22, 13, hexc('b8a48c'), lw=3)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source(water_grad(cy, ry)); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        ph = (T * 0.35 + i * 0.37) % 1
        x0 = cx - rx * 0.7 + (i * 0.27 % 1) * rx * 1.4 + ph * 40; y0 = cy - ry * 0.55 + (i * 0.41 % 1) * ry * 1.1
        ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + 60, y0); ctx.stroke()
    for x in (cx - rx - 10, cx + rx - 40):                                           # reeds
        grass_tuft(ctx, x, cy - 10, 80, '6a994e', T); grass_tuft(ctx, x + 40, cy + 5, 60, '7fb069', T)

def pool_front(ctx, T, wl=WL, rings=(), cx=PCX, cy=PCY, rx=PRX, ry=PRY):
    """hide waders below the waterline wl (same water colour) and draw ripple rings at x positions."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx - 3, ry - 3); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.save(); ctx.clip(); ctx.rectangle(0, wl, W, H); ctx.set_source(water_grad(cy, ry)); ctx.fill(); ctx.restore()
    for (x, w_) in rings:
        for k in range(2):
            ph = (T * 0.8 + k * 0.5) % 1
            ctx.save(); ctx.translate(x, wl + 4); ctx.scale(w_ * (0.75 + ph * 0.5), w_ * 0.12 * (0.75 + ph * 0.5)); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); ctx.set_line_width(5); ctx.stroke()

def mud_puddle(ctx, T, x, y, rx, ry):
    ellipse(ctx, x, y + 4, rx + 18, ry + 12, hexc('a87a4a'), lw=4)
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.LinearGradient(0, y - ry, 0, y + ry); g.add_color_stop_rgb(0, *hexc('9c6b3c')[:3]); g.add_color_stop_rgb(1, *hexc('6f4626')[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()
    for i in range(5):                                                               # glossy blobs + bubbles
        ellipse(ctx, x - rx * 0.5 + i * rx * 0.25, y - ry * 0.3 + (i % 2) * ry * 0.3, rx * 0.08, ry * 0.12, hexc('c49a6c', 0.6), False)
        ph = (T * 0.6 + i * 0.23) % 1
        if ph < 0.8:
            circle(ctx, x - rx * 0.6 + ((i * 0.37) % 1) * rx * 1.2, y - ry * 0.1 + ((i * 0.61) % 1) * ry * 0.5, 6 + ph * 14, hexc('b0814f', 0.9), lw=2)

def spray(ctx, ox, oy, vx, vy, t, since, n=34, spread=0.35, grav=1500, life=1.1, size=12, rate=1.0, col=None, alpha=1.0):
    """stream of drops from (ox, oy) with base velocity (vx, vy); only drops emitted after `since`."""
    sp = math.hypot(vx, vy); ang = math.atan2(vy, vx)
    for i in range(n):
        h1, h2, h3 = HASH[i % len(HASH)]
        age = ((t * rate + i / n) % 1) * life
        if t - since < age: continue
        a = ang + (h1 - 0.5) * spread; v = sp * (0.8 + 0.4 * h2)
        x = ox + math.cos(a) * v * age; y = oy + math.sin(a) * v * age + 0.5 * grav * age * age
        fa = clamp((life - age) / 0.25) * alpha
        if col:
            circle(ctx, x, y, size * (0.7 + h3 * 0.6), hexc(col, fa), lw=2)
        else:
            water_drop(ctx, x, y, size * (0.7 + h3 * 0.6), fa)

def sparkles(ctx, cx, cy, r, T, n=7, a=1.0):
    for i in range(n):
        h1, h2, h3 = HASH[i + 20]
        ph = (T * 0.9 + h1) % 1
        sparkle(ctx, cx + math.cos(i * 2.4) * r * (0.5 + h2 * 0.6), cy + math.sin(i * 2.4) * r * 0.7 * (0.5 + h3 * 0.6), 26 * math.sin(ph * math.pi), a)

def dust_puffs(ctx, x, y, t, a=1.0):
    for i in range(5):
        ph = (t * 1.6 + i * 0.2) % 1
        circle(ctx, x + (i - 2) * 40 + ph * 30 * (i - 2), y - ph * 50, 16 + ph * 26, hexc('e6c79c', 0.75 * (1 - ph) * a), False)

def title_text(ctx, l1, l2, k, y=230, c2='3a86ff'):
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, l1, 0, -70, 116, hexc('ffffff')); text(ctx, l2, 0, 70, 130, hexc(c2)); ctx.restore()

# ---------------------------------------------------------------- scenes
def s_title(ctx, W_, H_, t, sc, T):
    z = lerp(1.15, 1.0, ease(t / sc.dur))
    ctx.save(); camera(ctx, W, H, z, W / 2, H * 0.55)
    savanna(ctx, T); pool(ctx, T); tufts(ctx, T)
    elephant(ctx, 400, GY + 10 - bounce(T, 10), 440, T, dust=1.0, trunk=0.35 + 0.25 * math.sin(T * 2))
    bx, by = 1250 + math.cos(T * 1.3) * 300, 520 + math.sin(T * 2.6) * 70
    birdie(ctx, bx, by, 80, T, face=1 if math.sin(T * 1.3) < 0 else -1, flap=(T * 3) % 1)
    tufts(ctx, T, front=True); ctx.restore()
    title_text(ctx, "Ellie's Splashy", "Bath Time!", appear(t, 0.2, 0.7), y=215)
    text(ctx, "WonderTales Kids", W / 2, 40, 34, hexc('ffffff'))

def s_walk(ctx, W_, H_, t, sc, T):
    k = clamp(t / (sc.dur - 0.6))
    ex = lerp(250, 1350, k); pan = clamp(ex - 700, 0, 900)
    savanna(ctx, T, pan)
    pool(ctx, T, cx=PCX + 900 - pan)
    tufts(ctx, T, pan)
    stomp = bounce(T * 0.5, 14)
    elephant(ctx, ex - pan, GY + 10 - stomp, 500, T, walk=T, dust=1.0, trunk=0.2 + 0.1 * math.sin(T * 3))
    dust_puffs(ctx, ex - pan - 40, GY + 10, T, 1.0)
    for i in range(3):
        pop_word(ctx, "STOMP!", 360 + i * 300 + (ex - pan) * 0.4, 230 + (i % 2) * 70, t, ls(sc, 2) + i * BEAT, size=96, color='ffb703', life=1.2)
    tufts(ctx, T, pan, front=True)
    if t > ls(sc, 3): pop_word(ctx, "Ahh, cool water!", 1300, 330, t, ls(sc, 3), size=70, color='ffffff', life=2.4, rot=0.04)

def wader(ctx, T, t, x, s=520, **kw):
    return elephant(ctx, x, WL + 0.2 * s - bounce(T, 6) * kw.pop('bob', 1), s, T, **kw)

def s_slurp(ctx, W_, H_, t, sc, T):
    l0, l1, l2, l3 = ls(sc, 0), ls(sc, 1), ls(sc, 2), ls(sc, 3)
    z = lerp(1.0, 1.22, ease((t - l1) / (l2 - l1 + 0.5)))
    ctx.save(); camera(ctx, W, H, z, lerp(W / 2, 900, ease((t - l1) / 2)), lerp(H / 2, 600, ease((t - l1) / 2)))
    savanna(ctx, T); pool(ctx, T); tufts(ctx, T)
    tr = -0.32 if t < l1 else lerp(-0.32, 1.0, ease((t - l1) / 1.0))
    dust = 1.0 - clamp((t - l2) / (sc.dur - l2 - 0.8))
    tip, d = wader(ctx, T, t, 720, trunk=tr, dust=dust, happy=l1 + 0.6 < t < l2, talk=0)
    if t < l1 + 0.3:
        for i in range(5):                                                         # slurp bubbles
            ph = (T * 1.5 + i * 0.2) % 1
            circle(ctx, tip[0] - 40 + i * 20 + ph * 10, WL - ph * 40, 8 + i % 2 * 5, hexc('ffffff', 0.8 * (1 - ph)), lw=2)
    pool_front(ctx, T, rings=[(720, 260), (tip[0], 70)] if t < l1 + 0.6 else [(720, 260)])
    if t > l2 - 0.2:
        spray(ctx, tip[0], tip[1], d[0] * 260 - 120, -380, t, l2 - 0.2, n=40, spread=0.8, grav=1300, life=1.2, size=13)
    tufts(ctx, T, front=True); ctx.restore()
    pop_word(ctx, "SLURP!", 520, 260, t, l0 + 0.1, size=110, color='8ed8f8', life=1.8)
    pop_word(ctx, "WHOOSH!", 1300, 230, t, l2, size=120, color='8ed8f8', life=1.6)
    pop_word(ctx, "PLIP!", 1250, 330, t, l3 + 0.5, size=80, color='ffffff', life=1.0, rot=0.1)
    pop_word(ctx, "PLOP!", 1500, 400, t, l3 + 1.3, size=90, color='ffffff', life=1.0, rot=-0.12)

def s_chorus(ctx, W_, H_, t, sc, T, muddy=False):
    z = 1.04 + 0.02 * math.sin(T * math.pi / BEAT)
    ctx.save(); camera(ctx, W, H, z, W / 2, H / 2)
    savanna(ctx, T, top='ffc8a2' if muddy else 'ffd6a5')
    if muddy:
        pool(ctx, T, cx=1620, rx=360); mud_puddle(ctx, T, 760, 880, 360, 80); tufts(ctx, T)
        hippo(ctx, 1650, WL - 5 - bounce(T + 0.3, 14), 220, T, happy=True, face=-1)
        pool_front(ctx, T, rings=[(1590, 200)], cx=1620, rx=360)
        tip, d = elephant(ctx, 760, 900 - bounce(T, 18), 500, T, mud=1.0, happy=True, trunk=0.6 + 0.4 * math.sin(T * math.pi / BEAT), face=1 if int(T / BAR) % 2 == 0 else -1)
        spray(ctx, 760, 880, 0, -600, t, 0.0, n=26, spread=2.2, grav=1500, life=0.9, size=11, col='8b5a2b', rate=1.2)
        birdie(ctx, 1080 + math.sin(T * 2) * 60, 360 + bounce(T, 40), 80, T, flap=(T * 4) % 1, face=-1)
    else:
        pool(ctx, T); tufts(ctx, T)
        sway = math.sin(T * math.pi / BAR) * 60
        tip, d = wader(ctx, T, t, 860 + sway, trunk=0.75 + 0.25 * math.sin(T * math.pi / BEAT), happy=True, bob=3)
        pool_front(ctx, T, rings=[(860 + sway, 260)])
        spray(ctx, tip[0], tip[1], 120, -900, t, 0.0, n=46, spread=0.6, grav=1500, life=1.25, size=13, rate=1.2)
        sparkles(ctx, 960, 400, 500, T, n=8)
    tufts(ctx, T, front=True); ctx.restore()
    w1, w2, w3 = ("SQUELCH!", "SPLAT!", "YAY!") if muddy else ("SPLISH!", "SPLOSH!", "HOORAY!")
    c = '8b5a2b' if muddy else '3a86ff'
    pop_word(ctx, w1, 420, 220, t, ls(sc, 0), size=120, color='ffd23f' if not muddy else 'e9c46a', life=1.4, rot=-0.1)
    pop_word(ctx, w2, 1330, 440, t, ls(sc, 0) + BEAT, size=120, color='ff8fab', life=1.4, rot=0.08)
    pop_word(ctx, w3, W / 2, 170, t, ls(sc, 1) + BEAT * 1.5, size=130, color='ffffff', life=1.6, rot=0)

def s_chorus_mud(ctx, W_, H_, t, sc, T): s_chorus(ctx, W_, H_, t, sc, T, muddy=True)

def s_bird(ctx, W_, H_, t, sc, T):
    l0, l1, l2, l3 = ls(sc, 0), ls(sc, 1), ls(sc, 2), ls(sc, 3)
    savanna(ctx, T); pool(ctx, T); tufts(ctx, T)
    tr = 0.15 if t < l2 - 0.3 else lerp(0.15, 1.0, ease((t - l2 + 0.3) / 0.8))
    ex = 700
    tip, d = wader(ctx, T, t, ex, trunk=tr, happy=t > l3)
    pool_front(ctx, T, rings=[(ex, 260)])
    # birdie flies in and lands on Ellie's back
    land = (ex - 40, WL + 104 - 0.78 * 520 - 40)
    k = ease(clamp((t - 0.2) / max(0.5, l1 - 0.4)))
    bx = lerp(1900, land[0], k) + (1 - k) * math.sin(t * 4) * 60
    by = lerp(220, land[1], k) - math.sin(k * math.pi) * 120
    flying = k < 1
    flap = (T * 4) % 1 if flying or (l2 < t < l3 + 1.5) else 0
    birdie(ctx, bx, by - (bounce(T, 10) if not flying and t > l3 else 0), 78, T, face=-1 if flying else 1, flap=flap, perched=not flying, talk=talk_for(sc, t, (1, 3)))
    if t > l2:
        spray(ctx, tip[0], tip[1], -380, -260, t, l2 + 0.3, n=22, spread=0.5, grav=900, life=1.25, size=9)
    if t > l3 + 0.5:
        for i in range(3):
            heart(ctx, land[0] - 60 + i * 60, land[1] - 120 - ((t * 50 + i * 30) % 90), 26, 'ff8fab')
    tufts(ctx, T, front=True)
    pop_word(ctx, "TWEET!", 1500, 200, t, l0 + 0.1, size=100, color='ffd23f', life=1.6)
    pop_word(ctx, "sprinkle, sprinkle!", 1250, 300, t, l2 + 0.6, size=64, color='8ed8f8', life=2.0, rot=0.05)

def s_hippo(ctx, W_, H_, t, sc, T):
    l0, l1, l2, l3 = ls(sc, 0), ls(sc, 1), ls(sc, 2), ls(sc, 3)
    savanna(ctx, T); pool(ctx, T); tufts(ctx, T)
    hx = 1450
    rise = ease(clamp((t - l0 - 0.3) / 1.2))
    if t < l0 + 1.4:
        for i in range(6):
            ph = (T * 1.4 + i * 0.17) % 1
            circle(ctx, hx - 80 + i * 35, WL - 5 - ph * 30, 9 + (i % 3) * 4, hexc('ffffff', 0.85 * (1 - ph)), lw=2)
    ctx.save(); ctx.rectangle(0, 0, W, WL); ctx.save(); ctx.translate(PCX, PCY); ctx.scale(PRX - 3, PRY - 3); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.clip()
    hippo(ctx, hx, WL - 5 + (1 - rise) * 260 - bounce(T, 4) * rise, 250, T, face=-1, happy=t > l3, talk=talk_for(sc, t, (1, 3)))
    ctx.restore()
    tr = 0.2 if t < l2 - 0.2 else 0.55 + 0.08 * math.sin(T * 5)
    tip, d = wader(ctx, T, t, 520, trunk=tr, happy=t > l2)
    pool_front(ctx, T, rings=[(520, 260), (hx - 60, 230)])
    if t > l2:
        spray(ctx, tip[0], tip[1], 560, -560, t, l2, n=40, spread=0.25, grav=1400, life=1.15, size=12, rate=1.1)
        for i in range(9):                                                         # soap-like bubbles on Hippo
            h1, h2, h3 = HASH[i + 40]; ph = (T * 0.5 + h1) % 1
            bx, by = hx - 200 + h2 * 260, WL - 120 - ph * 220
            ctx.new_path(); ctx.arc(bx + math.sin(T * 2 + i) * 15, by, 14 + h3 * 16, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.25 * (1 - ph)); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.9 * (1 - ph)); ctx.set_line_width(3); ctx.stroke()
    tufts(ctx, T, front=True)
    for i, w_ in enumerate(("BLUB!", "BLUB!")):
        pop_word(ctx, w_, 1250 + i * 170, 330 - i * 50, t, l0 + 0.9 + i * 0.35, size=80, color='b9a6d8', life=1.0)
    pop_word(ctx, "SWISH!", 900, 220, t, l2 + 0.1, size=110, color='8ed8f8', life=1.5)
    pop_word(ctx, "hee hee hee!", 1450, 230, t, l3 + 0.2, size=70, color='ffd23f', life=2.2, rot=0.06)

def s_guess(ctx, W_, H_, t, sc, T):
    l0, l1 = ls(sc, 0), ls(sc, 1); end1 = sc.caps[1][1]
    z = lerp(1.0, 1.1, ease((t - end1) / 1.5))
    cx = lerp(W / 2, 1050, ease((t - end1 - 1.2) / 1.6)); cy = lerp(H / 2, 590, ease((t - end1) / 1.5))
    ctx.save(); camera(ctx, W, H, z, cx, cy)
    savanna(ctx, T); pool(ctx, T, cx=1680, rx=300); mud_puddle(ctx, T, 1150, 880, 250, 58); tufts(ctx, T)
    elephant(ctx, 600, GY + 10, 520, T, trunk=0.3 + 0.1 * math.sin(T * 2), happy=t < end1, flower='ffd23f')
    sparkles(ctx, 620, 520, 330, T, n=9)
    tufts(ctx, T, front=True)
    ctx.restore()
    if t > end1:
        think_dots(ctx, 880, 400, 40, T)
        k = appear(t, end1 + 0.2, 0.5)
        ctx.save(); ctx.translate(1080, 330 - bounce(T, 20)); ctx.scale(k, k); text(ctx, "?", 0, 0, 190, hexc('ffd23f')); ctx.restore()
    pop_word(ctx, "shiny!", 1000, 250, t, l0 + 0.9, size=90, color='ffffff', life=1.6)
    if t > end1 + 0.5:
        k = clamp((t - end1 - 0.5) / 0.4)
        text(ctx, "Can you guess?", W / 2, 100, 84, hexc('ffffff', k), outline=hexc('3b2a4a', k))

def s_mud(ctx, W_, H_, t, sc, T):
    l0, l1, l2, l3 = ls(sc, 0), ls(sc, 1), ls(sc, 2), ls(sc, 3)
    savanna(ctx, T); pool(ctx, T, cx=1760, rx=300); mud_puddle(ctx, T, 960, 880, 350, 85); tufts(ctx, T)
    walk = clamp(t / max(0.5, l1 - 0.2))
    ex = lerp(380, 920, ease(walk))
    mud = clamp((t - l1 - 0.3) / 2.5)
    if t < l1:
        elephant(ctx, ex, GY + 20, 500, T, walk=T if walk < 1 else 0, trunk=0.4, happy=walk >= 1)
    elif t < l3:
        roll = math.sin((t - l1) * 5) * 0.45
        ctx.save(); ctx.translate(ex, 905); ctx.rotate(roll); ctx.translate(-ex, -905)
        elephant(ctx, ex, 905 - bounce(T, 20), 500, T, mud=mud, trunk=0.7 + 0.3 * math.sin(T * 6), happy=True)
        ctx.restore()
        spray(ctx, ex, 880, 0, -620, t, l1, n=30, spread=2.4, grav=1500, life=0.9, size=12, col='8b5a2b', rate=1.3)
    else:
        elephant(ctx, ex, 905 - bounce(T, 8), 500, T, mud=1.0, trunk=0.9, happy=True)
        for i in range(3):
            heart(ctx, ex - 40 + i * 90, 300 - ((t * 50 + i * 30) % 90), 30, 'ff8fab')
    tufts(ctx, T, front=True)
    pop_word(ctx, "BLORP!", 1250, 330, t, l0 + 1.0, size=90, color='c49a6c', life=1.2)
    pop_word(ctx, "FLOP!", 600, 230, t, l1 + 0.05, size=130, color='ffb703', life=1.3)
    pop_word(ctx, "SQUELCH!", 450, 220, t, l2 + 0.05, size=115, color='e9c46a', life=1.3, rot=-0.1)
    pop_word(ctx, "SPLAT!", 1450, 240, t, l2 + BEAT * 1.5, size=120, color='ff8fab', life=1.3, rot=0.1)
    pop_word(ctx, "Silly Ellie!", 470, 250, t, l3 + 0.3, size=90, color='ffffff', life=2.2, rot=0.05)

def s_fact(ctx, W_, H_, t, sc, T):
    l0, l1, l2, l3 = ls(sc, 0), ls(sc, 1), ls(sc, 2), ls(sc, 3)
    savanna(ctx, T, sun_on=False); pool(ctx, T, cx=1480, rx=440)
    tufts(ctx, T)
    sx, sy = 1560, 200
    sun(ctx, sx, sy, 95, T)
    # sun rays bounce off the mud
    if l0 < t < l2 + 0.5:
        for i in range(3):
            ph = (T * 0.9 + i / 3) % 1
            ax, ay = lerp(sx - 80, 780, ph), lerp(sy + 60, 470 + i * 40, ph)
            ctx.set_source_rgba(*hexc('ffb703', 0.9)); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.move_to(ax, ay); ctx.line_to(ax + 110, ay - 40); ctx.stroke()
            if ph > 0.85: sparkle(ctx, 780, 470 + i * 40, 30, 1)
    hippo(ctx, 1520, WL - 5 - bounce(T, 5), 230, T, face=-1, happy=t < l3, talk=talk_for(sc, t, (3,)))
    pool_front(ctx, T, rings=[(1430, 220)], cx=1480, rx=440)
    elephant(ctx, 560, GY + 10 - bounce(T, 6), 520, T, mud=1.0, trunk=0.3 + 0.15 * math.sin(T * 2), happy=True)
    bx, by = (700 + math.cos(T * 1.6) * 200, 330 + math.sin(T * 3.2) * 50) if t > l2 - 0.5 else (330, 250)
    birdie(ctx, bx, by, 78, T, flap=(T * 4) % 1, face=1 if math.sin(T * 1.6) < 0 else -1, talk=talk_for(sc, t, (2,)))
    tufts(ctx, T, front=True)
    if l0 < t < l2 + 0.3:
        k = appear(t, l0 + 0.2, 0.5)
        ctx.save(); ctx.translate(W / 2 - 120, 120); ctx.scale(k, k)
        rrect(ctx, -380, -70, 760, 140, 40); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "Mud = sunscreen!", 0, 0, 72, hexc('8b5a2b'), outline=None); ctx.restore()

def s_end(ctx, W_, H_, t, sc, T):
    savanna(ctx, T, top='f7b2bd', bot='ffe5d0')
    pool(ctx, T, cx=1450, rx=480); tufts(ctx, T)
    hippo(ctx, 1520, WL - 5 - bounce(T, 10), 230, T, face=-1, happy=True)
    pool_front(ctx, T, rings=[(1430, 220)], cx=1450, rx=480)
    es = 430
    tip, d = elephant(ctx, 600, GY + 20 - bounce(T, 10), es, T, mud=1.0, trunk=0.45 + 0.2 * math.sin(T * 4), talk=talk_for(sc, t, (0,)))
    birdie(ctx, 600 + 0.1 * es, GY + 20 - 0.95 * es - 40 - bounce(T, 10), 66, T, perched=True, flap=(T * 3) % 1)
    tufts(ctx, T, front=True)
    title_text(ctx, "Bye bye, Ellie!", "See you soon!", appear(t, 0.3, 0.6), y=185, c2='ff8fab')

# ---------------------------------------------------------------- words (original)
E, B, Hm = 'en', 'en_b', 'en_m'
L = lambda s, v=E, c=None: (s, v, c if c else s)
CHORUS = [L("Splish, splosh, squirt and spray!"), L("Ellie's bath time, hip hip hooray!")]
CHORUS_MUD = [L("Splish, splosh, squelch and splat!"), L("Muddy Ellie is happy with that!")]
scenes = [
    Scene(s_title, [("Ellie's Splashy Bath Time!", E, None)], pad=1.0, min_dur=BAR * 2),
    Scene(s_walk, [L("Ellie the elephant, big and grey,"), L("Rolled in the dust and played all day!"),
                   L("Stomp, stomp, stomp to the water pool,"), L("Where the water's splashy, wet and cool!")], pad=0.8),
    Scene(s_slurp, [L("Slurp! Her trunk sucks the water in,"), L("Then lifts it high with a happy grin!"),
                    L("Whoosh goes the shower, drip, drop,"), L("On Ellie's head, plip, plip, plop!")], pad=0.8),
    Scene(s_chorus, list(CHORUS), pad=0.8),
    Scene(s_bird, [L("Tweet! A little bird flies down to see,"), L("Ellie, Ellie, spray on me!", B, '"Ellie, Ellie, spray on me!"'),
                   L("A tiny sprinkle, soft and small,"), L("Thanks, Ellie! Best bath of all!", B, '"Thanks, Ellie! Best bath of all!"')], pad=0.8),
    Scene(s_hippo, [L("Hippo pops up, blub, blub!"), L("Ellie, I'd love a big back scrub!", Hm, '"Ellie, I\'d love a big back scrub!"'),
                    L("Swish goes her trunk, a bubbly shower,"), L("Hee hee! I could stay here an hour!", Hm, '"Hee hee! I could stay here an hour!"')], pad=0.8),
    Scene(s_chorus, list(CHORUS), pad=0.8),
    Scene(s_guess, [L("Now Ellie's clean and shiny new,"), L("But guess what Ellie wants to do?")], pad=BAR * 1.6),
    Scene(s_mud, [L("Something squishy, something brown..."), L("Flop! In the mud she rolls around!"),
                  L("Squelch, splat, from head to toe,"), L("Silly Ellie, she loves it so!")], pad=0.8),
    Scene(s_fact, [L("Mud is like sunscreen, did you know?"), L("It keeps her skin safe from the sun's hot glow."),
                   L("Muddy Ellie! Ha ha, hooray!", B, '"Muddy Ellie! Ha ha, hooray!"'), L("Bath time again tomorrow, okay?", Hm, '"Bath time again tomorrow, okay?"')], pad=0.8),
    Scene(s_chorus_mud, list(CHORUS_MUD), pad=0.8),
    Scene(s_end, [("Bye bye from Ellie and friends! See you soon!", E, None)], pad=2.5),
]

def post_sfx(scenes, track):
    """soft chimes on a few sparkly moments (engine chime only)."""
    pts = [(scenes[7], ls(scenes[7], 0) + 0.9, 1568), (scenes[7], scenes[7].caps[1][1] + 0.2, 1175),
           (scenes[4], ls(scenes[4], 3) + 0.5, 1760), (scenes[0], 0.3, 1320)]
    for sc, lt, f in pts:
        sig = chime(0.9, f); i = int((sc.t0 + lt) * SR); j = min(len(track), i + len(sig)); track[i:j] += sig[:j - i] * 0.8
    return track

if __name__ == '__main__':
    scenes, track, total = build(scenes, grid=BAR, gap=0.05)
    track = post_sfx(scenes, track)
    print("total", round(total, 1), "bar", round(BAR, 2))
    for i, sc in enumerate(scenes):
        print(i, round(sc.t0, 1), round(sc.dur, 1), [round(b - a, 2) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.dirname(ST), exist_ok=True)
        st = [float(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else \
             [scenes[i].t0 + min(BAR * 1.5, scenes[i].dur - 0.4) for i in range(len(scenes))]
        print(still(scenes, W, H, st, ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Ellies_Splashy_Bath_Time_Elephant_Rhyme_EN.mp4'),
               bpm=BPM, seed=26, key=65, mood='bounce')
