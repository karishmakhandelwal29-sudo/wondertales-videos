import sys, math, random
sys.path.insert(0, '/home/claude/engine')
from wt import *

W, H = 1080, 1920
RAIN = ['e63946', 'fb8500', 'ffd23f', '52b043', '3a86ff', '5e3bd1', '9d4edd']
rng = random.Random(4)
DOTS = [(rng.uniform(80, W - 80), rng.uniform(250, 1150), rng.uniform(0, 6.28)) for _ in range(40)]

def header(ctx, label='WONDER FACT'):
    rrect(ctx, W / 2 - 230, 70, 460, 90, 45); fill(ctx, hexc('ff5d8f'), OUT, 5)
    text(ctx, label, W / 2, 115, 46, hexc('ffffff'), outline=None)

def kid_ground(ctx, T, sky_top='5aa9e6', sky_bot='bde0fe'):
    sky(ctx, W, H, sky_top, sky_bot)
    hills(ctx, W, H, H * 0.72)

def s_q(ctx, W_, H_, t, sc, T):
    kid_ground(ctx, T)
    header(ctx)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 520); ctx.scale(k, k)
    text(ctx, "Why is the", 0, -80, 110, hexc('ffffff'))
    text(ctx, "sky BLUE?", 0, 60, 130, hexc('3a86ff'))
    ctx.restore()
    for i in range(3):
        a = appear(t, 1.0 + i * 0.25, 0.4)
        if a: text(ctx, "?", 220 + i * 320, 900 + math.sin(t * 3 + i) * 25, 140 * a, hexc('ffd23f'))
    bunny(ctx, W / 2, H * 0.8, 380, T, talk=talk_level(sc, t))

def s_white(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, '1d1b3a', '3b2a6a')
    sun(ctx, 200, 330, 110, T)
    # white beam then split into rainbow
    sp = ease((t - 2.0) / 1.2)
    x0, y0 = 300, 420; x1, y1 = W / 2, 900
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(1, 1, 1, 1); ctx.set_line_width(34)
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(lerp(x0, x1, ease(t / 1.2)), lerp(y0, y1, ease(t / 1.2))); ctx.stroke()
    if sp > 0:
        for i, c in enumerate(RAIN):
            ang = math.radians(35 + (i - 3) * 9 * sp)
            ex, ey = x1 + math.cos(ang) * 700 * sp, y1 + math.sin(ang) * 700 * sp
            ctx.set_source_rgba(*hexc(c)); ctx.set_line_width(26)
            ctx.new_path(); ctx.move_to(x1, y1); ctx.line_to(ex, ey); ctx.stroke()
        star(ctx, x1, y1, 50, 'ffffff', rot=t)

def air_scene(ctx, t, scatter):
    sky(ctx, W, H, lerp_hex('1d1b3a', '5aa9e6', scatter), lerp_hex('3b2a6a', 'bde0fe', scatter))
    sun(ctx, 160, 260, 90, t)
    for i, (x, y, ph) in enumerate(DOTS):
        circle(ctx, x + math.sin(t * 1.5 + ph) * 12, y + math.cos(t * 1.2 + ph) * 12, 14, hexc('ffffff', 0.55), False)

def lerp_hex(a, b, k):
    ca, cb = hexc(a), hexc(b)
    return '%02x%02x%02x' % tuple(int(255 * lerp(ca[i], cb[i], clamp(k))) for i in range(3))

def s_bump(ctx, W_, H_, t, sc, T):
    air_scene(ctx, T, 0)
    for i, c in enumerate(RAIN):
        p = (t * 0.35 + i * 0.13) % 1
        x = lerp(200, W + 100, p); y = lerp(300, 1150, p) + (i - 3) * 30
        circle(ctx, x, y, 22, hexc(c))
    k = appear(t, 0.5, 0.5)
    ctx.save(); ctx.translate(W / 2, 1300); ctx.scale(k, k)
    text(ctx, "tiny bits of air", 0, 0, 80, hexc('ffffff')); ctx.restore()

def s_blue(ctx, W_, H_, t, sc, T):
    sc_k = ease(t / 4.0)
    air_scene(ctx, T, sc_k)
    for j in range(26):
        ph = j * 0.77
        r = (t * 160 + j * 40) % 700
        ang = ph * 3.1
        x = W / 2 + math.cos(ang) * r; y = 720 + math.sin(ang) * r * 0.9
        circle(ctx, x, y, 20, hexc('3a86ff'))
    for i, c in enumerate(['e63946', 'fb8500', 'ffd23f']):
        x = lerp(150, W + 100, (t * 0.25 + i * 0.2) % 1)
        circle(ctx, x, 1200 + i * 40, 20, hexc(c, 0.9))

def s_look(ctx, W_, H_, t, sc, T):
    kid_ground(ctx, T)
    header(ctx)
    cloud(ctx, (300 + T * 20) % (W + 300) - 150, 450, 80)
    bunny(ctx, W * 0.35, H * 0.8, 360, T, talk=talk_level(sc, t))
    squirrel(ctx, W * 0.7, H * 0.8, 330, T, face=-1)
    k = appear(t, 0.8, 0.6)
    ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
    text(ctx, "Blue light", 0, -60, 110, hexc('3a86ff'))
    text(ctx, "spreads the most!", 0, 70, 86, hexc('ffffff'))
    ctx.restore()

def s_sunset(ctx, W_, H_, t, sc, T):
    k = ease(t / 3)
    sky(ctx, W, H, lerp_hex('5aa9e6', 'ff7b54', k), lerp_hex('bde0fe', 'ffd56b', k))
    sun(ctx, W / 2, lerp(400, 950, k), 140, T)
    hills(ctx, W, H, H * 0.55, ('b5838d', '6d597a'))
    bunny(ctx, W * 0.36, H * 0.69, 320, T)
    squirrel(ctx, W * 0.66, H * 0.69, 300, T, face=-1)

def s_end(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'ffafcc', 'ffe5ec')
    for i in range(16):
        star(ctx, (i * 197) % W, (i * 151 + t * 60) % H, 20 + (i % 3) * 8, ['ffd23f', 'ffffff', 'bde0fe'][i % 3], rot=t + i)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 640); ctx.scale(k, k)
    text(ctx, "Now you know!", 0, -60, 105, hexc('ffffff'))
    text(ctx, "Sunlight + air = blue sky", 0, 70, 62, hexc('3b2a4a'), outline=None)
    ctx.restore()
    bunny(ctx, W / 2, H * 0.78, 380, T + 0.5)

scenes = [
    Scene(s_q, [("Have you ever wondered... why is the sky blue?", 'en', None)], pad=0.9),
    Scene(s_white, [("Sunlight looks white. But it is really made of all the colours of the rainbow!", 'en', "Sunlight is made of ALL the colours of the rainbow!")], pad=0.9),
    Scene(s_bump, [("When sunlight comes into our air, it bumps into tiny, tiny bits of air.", 'en', "Sunlight bumps into tiny, tiny bits of air.")]),
    Scene(s_blue, [("Blue light bounces around the most, so it spreads all over the sky!", 'en', "Blue light bounces the most and spreads all over the sky!")], pad=0.8),
    Scene(s_look, [("That's why, when we look up, the sky looks blue!", 'en', None)]),
    Scene(s_sunset, [("And at sunset, the light travels a longer way, so we see orange and red instead.", 'en', "At sunset, we see orange and red instead!")], pad=1.0),
    Scene(s_end, [("Now you know why the sky is blue! Tell a friend today!", 'en', None)], pad=1.8),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [scenes[i].t0 + min(3.0, scenes[i].dur - 0.4) for i in range(len(scenes))]
        print(still(scenes, W, H, st, '/home/claude/out/st_v2', vertical=True))
    else:
        render(scenes, track, total, W, H, '/home/claude/out/WonderTales_Why_Is_the_Sky_Blue_Short_EN.mp4', bpm=104, seed=7, key=62, vertical=True)
