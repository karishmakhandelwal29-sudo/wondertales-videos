# WonderTales Kids - Original rhyme "Waddle, Waddle, Little Pip" (spoken to a beat). Words and chords written fresh.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1920, 1080
GY = H * 0.8
BPM = 84
BAR = 4 * 60 / BPM
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-21')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/d746b7e6-c812-5ec5-b9be-85e2a266b657/scratchpad/st/pip'
rng = random.Random(9)
FLAKES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(10, 26), rng.uniform(0, 6)) for _ in range(45)]

def snowfall(ctx, T, a=0.9, n=45):
    for (x, y, s, ph) in FLAKES[:n]:
        yy = (y + T * (40 + s * 2)) % (H + 60) - 30
        snowflake(ctx, x + math.sin(T + ph) * 30, yy, s, rot=T * 0.5 + ph, a=a)

def snowland(ctx, T, top='a2d2ff', bot='e7f3ff', trees=True):
    sky(ctx, W, H, top, bot)
    if trees:
        for x, s in [(150, 200), (330, 150), (1600, 190), (1780, 230)]:
            pine(ctx, x, GY - 60, s)
    snow_ground(ctx, W, H, GY - 40)

def fish(ctx, x, y, s, col='ffb703', face=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    ctx.new_path(); ctx.move_to(-s * 0.6, 0); ctx.line_to(-s * 1.0, -s * 0.35); ctx.line_to(-s * 1.0, s * 0.35); ctx.close_path(); fill(ctx, hexc(col), OUT, 3)
    ellipse(ctx, 0, 0, s * 0.7, s * 0.4, hexc(col)); circle(ctx, s * 0.35, -s * 0.08, s * 0.08, hexc('2b2033'), False)
    ctx.restore()

def s_title(ctx, W_, H_, t, sc, T):
    snowland(ctx, T); snowfall(ctx, T)
    k = appear(t, 0.2, 0.7)
    ctx.save(); ctx.translate(W / 2, H * 0.27); ctx.scale(k, k)
    text(ctx, "Waddle, Waddle,", 0, -60, 120, hexc('ffffff'))
    text(ctx, "Little Pip!", 0, 80, 130, hexc('3a86ff'))
    ctx.restore()
    text(ctx, "WonderTales Kids", W / 2, 50, 40, hexc('ffffff'))
    penguin(ctx, W / 2, GY + 30, 330, T, waddle=t, talk=talk_level(sc, t))

def s_waddle(ctx, W_, H_, t, sc, T):
    snowland(ctx, T); snowfall(ctx, T, 0.7, 25)
    x = lerp(250, 1650, (t / sc.dur))
    fl = abs(math.sin(t * 4)) if 2 * BAR < t < 3 * BAR else 0
    penguin(ctx, x + 140 * math.sin(t * 2) * (1 if t > 3 * BAR else 0), GY + 30, 330, T, waddle=t, talk=talk_level(sc, t), flap=fl)

def s_swim(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'a2d2ff', 'e7f3ff')
    ctx.rectangle(0, H * 0.3, W, H * 0.7); g = cairo.LinearGradient(0, H * 0.3, 0, H)
    g.add_color_stop_rgb(0, *hexc('48cae4')[:3]); g.add_color_stop_rgb(1, *hexc('0077b6')[:3]); ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(6)
    ctx.new_path()
    for i in range(0, W + 40, 40): ctx.line_to(i, H * 0.3 + math.sin(i * 0.02 + T * 2) * 8)
    ctx.stroke()
    ellipse(ctx, 300, H * 0.3, 260, 40, hexc('f1f7ff'))  # ice floe
    for i in range(8):
        bx = (i * 251 + 100) % W; by = (H * 1.0 - (T * 60 + i * 97) % (H * 0.65))
        circle(ctx, bx, by, 8 + i % 3 * 4, hexc('ffffff', 0.6), False)
    for i, (fy, col) in enumerate([(0.55, 'ffb703'), (0.68, 'ff8fab'), (0.47, 'b5e48c')]):
        fish(ctx, (W + 200) - (T * (90 + i * 30) + i * 500) % (W + 400), H * fy, 40, col, face=-1)
    px = lerp(-200, W + 200, clamp(t / sc.dur)); py = H * 0.6 + math.sin(t * 2.5) * 70
    ctx.save(); ctx.translate(px, py); ctx.rotate(math.pi / 2 + math.cos(t * 2.5) * 0.2)
    penguin(ctx, 0, 140, 300, T, flap=abs(math.sin(t * 6)), talk=talk_level(sc, t)); ctx.restore()

def s_chorus(ctx, W_, H_, t, sc, T):
    snowland(ctx, T, '90e0ef', 'caf0f8', trees=False); snowfall(ctx, T)
    for i, c in enumerate(['e63946', '52b043', 'ffd23f']):
        b = abs(math.sin(t * 3 + i)) * 40
        penguin(ctx, W * (0.3 + i * 0.2), GY + 30 - b, 280, T + i, waddle=t + i, scarf=c, flap=abs(math.sin(t * 3 + i)), talk=talk_level(sc, t) if i == 1 else 0)
    k = appear(t, 0.2, 0.5)
    ctx.save(); ctx.translate(W / 2, H * 0.17); ctx.scale(k, k)
    text(ctx, "Waddle! Waddle!", 0, 0, 110, hexc('ffffff')); ctx.restore()

def s_flakes(ctx, W_, H_, t, sc, T):
    snowland(ctx, T, 'bde0fe', 'f1faff'); snowfall(ctx, T, 1.0)
    for i in range(6):
        a = t * 0.8 + i * math.pi / 3
        snowflake(ctx, W / 2 + math.cos(a) * 300, GY - 330 + math.sin(a) * 170, 40, rot=t, a=1)
    spin = 1 if math.sin(t * 2) > 0 else -1
    penguin(ctx, W / 2, GY + 30, 320, T, face=spin, flap=0.8 if t > 2 * BAR else 0.2, talk=talk_level(sc, t))

def s_slide(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, '8ecae6', 'e0f4ff'); snowfall(ctx, T, 0.6, 20)
    ctx.new_path(); ctx.move_to(0, H * 0.35); ctx.curve_to(W * 0.4, H * 0.45, W * 0.6, H * 0.85, W, H * 0.82)
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); fill(ctx, hexc('f1f7ff'), OUT, 4)
    pine(ctx, 1500, H * 0.86, 180)
    for rep in range(2):
        k = clamp((t - rep * sc.dur / 2) / (sc.dur / 2 - 0.3))
        if 0 < k < 1:
            # cubic bezier point
            P = [(0, H * 0.35), (W * 0.4, H * 0.45), (W * 0.6, H * 0.85), (W, H * 0.82)]
            u = k; px = sum(c * p[0] for c, p in zip([(1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3], P))
            py = sum(c * p[1] for c, p in zip([(1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3], P))
            ang = math.atan2(H * 0.4, W * 0.6) * (1 - abs(2 * u - 1) * 0.6)
            ctx.save(); ctx.translate(px, py); ctx.rotate(ang - math.pi / 2)
            penguin(ctx, 0, 110, 260, T, flap=0.9, talk=talk_level(sc, t)); ctx.restore()
            for j in range(4):
                circle(ctx, px - 60 - j * 50, py - 10 - j * 12, 14 - j * 3, hexc('ffffff', 0.8), False)
    k = appear(t, 0.4, 0.4)
    ctx.save(); ctx.translate(W * 0.72, H * 0.2); ctx.scale(k, k); text(ctx, "Wheee!", 0, 0, 110, hexc('ffd23f')); ctx.restore()

def s_huddle(ctx, W_, H_, t, sc, T):
    snowland(ctx, T, 'cdb4db', 'f3e8ff'); snowfall(ctx, T, 0.8, 30)
    n = 1 + min(3, int(t / (BAR * 0.7)))
    pos = [(W * 0.5, 0), (W * 0.38, 0), (W * 0.62, 0), (W * 0.5, -1)]
    cols = ['e63946', '52b043', 'ffd23f', '9d4edd']
    order = [3, 1, 2, 0]
    for idx in order:
        if idx < n:
            x, back = pos[idx]
            sway = math.sin(t * 2 + idx) * 10
            penguin(ctx, x + sway, GY + 30 + back * 50, 300 - 40 * (back != 0), T + idx, scarf=cols[idx], talk=talk_level(sc, t) if idx == 0 else 0)
    if t > 2 * BAR:
        for i in range(3):
            heart(ctx, W * 0.5 + (i - 1) * 120, GY - 430 - ((t * 40 + i * 30) % 80), 40, 'ff8fab')

def s_night(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, '1d1b3a', '3d3a7a')
    for i in range(40):
        r = 3 + (i % 3) * 2; tw = 0.5 + 0.5 * math.sin(T * 2 + i)
        circle(ctx, (i * 173) % W, (i * 97) % int(H * 0.55), r, hexc('ffffff', 0.4 + 0.6 * tw), False)
    circle(ctx, 1550, 200, 90, hexc('fff3c4')); circle(ctx, 1590, 180, 80, hexc('1d1b3a', 1), False)
    for x, s in [(150, 200), (1750, 230)]: pine(ctx, x, GY - 60, s)
    snow_ground(ctx, W, H, GY - 40)
    sleepy = t > 2 * BAR
    penguin(ctx, W / 2, GY + 30, 320, 1.4 if sleepy else T, talk=0 if sleepy else talk_level(sc, t))
    if sleepy:
        for i in range(3):
            a = (t * 0.5 + i / 3) % 1
            text(ctx, "z", W / 2 + 150 + a * 80, GY - 330 - a * 150, 40 + a * 30, hexc('ffffff', 1 - a))

def s_end(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'a2d2ff', 'f1faff'); snowfall(ctx, T)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, H * 0.32); ctx.scale(k, k)
    text(ctx, "Waddle, waddle,", 0, -50, 110, hexc('ffffff'))
    text(ctx, "see you soon!", 0, 80, 110, hexc('3a86ff'))
    ctx.restore()
    for i, c in enumerate(['52b043', 'e63946', 'ffd23f']):
        penguin(ctx, W * (0.38 + i * 0.12), H * 0.95, 240, T + i, scarf=c, waddle=t + i)

E = 'en'
L = lambda s: (s, E, s)
CHORUS = [L("Waddle, waddle, little Pip,"), L("Slide and swim and skip, skip, skip!")]
scenes = [
    Scene(s_title, [("Waddle, Waddle, Little Pip!", E, None)], pad=1.0, min_dur=BAR * 2),
    Scene(s_waddle, [L("Waddle, waddle, little Pip,"), L("On the ice I slide and slip!"),
                     L("Flappy wings go up and down,"), L("Waddle, waddle, round and round!")], pad=0.8),
    Scene(s_swim, [L("Pip can't fly up in the sky,"), L("But Pip can swim, oh me, oh my!"),
                   L("Splish and splash, so fast and free,"), L("Zooming through the deep blue sea!")], pad=0.8),
    Scene(s_chorus, list(CHORUS), pad=0.8),
    Scene(s_flakes, [L("Snowflakes falling, soft and white,"), L("Twirling, swirling, oh so light!"),
                     L("Pip spins round with flippers wide,"), L("Dancing on the snowy side!")], pad=0.8),
    Scene(s_slide, [L("Belly slide! Down Pip goes,"), L("Snowflakes tickle Pip's small nose!"),
                    L("Up the hill and down once more,"), L("Sliding is what bellies are for!")], pad=0.8),
    Scene(s_chorus, list(CHORUS), pad=0.8),
    Scene(s_huddle, [L("Here come friends, one, two, three,"), L("Waddling over, happy as can be!"),
                     L("Huddle close and snuggle tight,"), L("Penguins keep warm, day and night!")], pad=0.8),
    Scene(s_night, [L("Stars come out, the sky is deep,"), L("Yawn, says Pip, it's time to sleep."),
                    L("Waddle, waddle, little Pip,"), L("Sweet dreams of a snowy trip!")], pad=1.2),
    Scene(s_end, [("Waddle, waddle! See you soon, friends!", E, None)], pad=2.5),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes, grid=BAR)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [scenes[i].t0 + min(BAR * 1.5, scenes[i].dur - 0.4) for i in range(len(scenes))] + [scenes[5].t0 + BAR * 0.6, scenes[8].t0 + BAR * 3.2]
        print(still(scenes, W, H, st, ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Waddle_Waddle_Little_Pip_Penguin_Rhyme_EN.mp4'), bpm=BPM, seed=5, key=62, mood='dreamy')
