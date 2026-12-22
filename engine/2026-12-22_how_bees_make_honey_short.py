# WonderTales Kids - Short fun fact: "How Do Bees Make Honey?" New character Bizzy the Bee, flower meadow + garden hive.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1080, 1920
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-22')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/0f4b7c65-6bd3-51ef-a18e-83cd8809655a/scratchpad/st/bee'
FLOW = [(120, 'ff8fab'), (300, 'ffd23f'), (800, 'c77dff'), (980, 'ff8fab'), (560, 'ffffff')]

def header(ctx):
    rrect(ctx, W / 2 - 230, 70, 460, 90, 45); fill(ctx, hexc('fb8500'), OUT, 5)
    text(ctx, 'WONDER FACT', W / 2, 115, 46, hexc('ffffff'), outline=None)

def meadow(ctx, T, top='87d3f8', bot='fff4d6'):
    sky(ctx, W, H, top, bot)
    sun(ctx, 880, 640, 60, T, face=False)
    hills(ctx, W, H, H * 0.62, ('b7e4a0', '95d47a'))
    for x, c in FLOW:
        flower(ctx, x, 1390, 60, c, T)

def title_block(ctx, t, l1, l2, c2='ffd23f', y=330):
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, l1, 0, -55, 86, hexc('ffffff'))
    if l2: text(ctx, l2, 0, 60, 96, hexc(c2))
    ctx.restore()

def honeyfill(level, glow=False, caps=0.0):
    def f(i, j):
        if (i + j * 3) % 7 < level * 7: return ('f4a300' if not glow else 'ffbe0b', 1.0)
        return ('fde8b0', 1.0)
    return f

def s_q(ctx, W_, H_, t, sc, T):
    meadow(ctx, T); header(ctx)
    title_block(ctx, t, "How do bees", "make HONEY?")
    bee(ctx, W / 2 + math.sin(T * 1.5) * 200, 820 + math.sin(T * 3) * 40, 300, T, talk=talk_level(sc, t), face=1 if math.cos(T * 1.5) > 0 else -1)

def s_nectar(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'a0e3ff', 'fff4d6'); header(ctx)
    hills(ctx, W, H, H * 0.66, ('b7e4a0', '95d47a'))
    flower(ctx, W / 2, 1380, 300, 'ff8fab', T)
    k = clamp(t / 1.5)
    bee(ctx, lerp(-150, W / 2 - 10, ease(k)), lerp(500, 820, ease(k)) + math.sin(T * 4) * 10, 230, T, talk=talk_level(sc, t))
    title_block(ctx, t, "Flowers make", "NECTAR", 'ff5d8f')
    if t > 1.6:
        for i in range(4):
            ph = (t * 0.7 + i / 4) % 1
            raindrop(ctx, W / 2 + 40 + (i - 1.5) * 40, 960 - ph * 120, 14, 1 - ph)

def s_tummy(ctx, W_, H_, t, sc, T):
    meadow(ctx, T, '87d3f8', 'ffe8c2'); header(ctx)
    hive(ctx, 820, 1350, 380)
    k = clamp(t / (sc.dur - 0.4))
    bx, by = lerp(150, 760, ease(k)), lerp(900, 1050, ease(k)) + math.sin(T * 4) * 15
    bee(ctx, bx, by, 260, T, talk=talk_level(sc, t))
    # see-through tummy glow
    circle(ctx, bx - 20, by + 5, 50, hexc('ffbe0b', 0.85), lw=4)
    raindrop(ctx, bx - 20, by + 10, 18)
    title_block(ctx, t, "A special", "HONEY TUMMY", 'ffd23f')
    ctx.set_source_rgba(*OUT); ctx.set_line_width(5)
    lx = max(190, bx - 60)
    ctx.new_path(); ctx.move_to(bx - 20, by + 60); ctx.line_to(lx, by + 160); ctx.stroke()
    text(ctx, "nectar inside", lx, by + 190, 46, hexc('ffffff'))

def comb_bg(ctx):
    sky(ctx, W, H, 'ffe29a', 'ffd166')

def s_comb(ctx, W_, H_, t, sc, T):
    comb_bg(ctx); header(ctx)
    lvl = clamp((t - 1.5) / 3.5)
    honeycomb(ctx, 90, 980, 80, 6, 3, honeyfill(lvl))
    title_block(ctx, t, "Wax rooms with", "6 SIDES!", 'e76f51', 360)
    # big highlighted hexagon counting sides
    n = int(clamp((t - 0.8) / 0.35, 0, 6))
    cx, cy, r = 470, 700, 130
    ctx.new_path()
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3; ctx.line_to(cx + math.cos(a) * r, cy + math.sin(a) * r)
    ctx.close_path(); fill(ctx, hexc('ffbe0b'), OUT, 6)
    for k in range(n):
        a = -math.pi / 3 + k * math.pi / 3
        text(ctx, str(k + 1), cx + math.cos(a) * r * 1.25, cy + math.sin(a) * r * 1.25, 56, hexc('ffffff'))
    bee(ctx, 860, 700 + math.sin(T * 3) * 20, 180, T, face=-1, talk=talk_level(sc, t))

def s_fan(ctx, W_, H_, t, sc, T):
    comb_bg(ctx); header(ctx)
    honeycomb(ctx, 90, 820, 80, 6, 4, honeyfill(1.0, glow=(t > 2.5)))
    for i, x in enumerate([270, 540, 810]):
        bee(ctx, x, 640 + math.sin(T * 5 + i) * 12, 170, T * 1.5 + i, talk=talk_level(sc, t) if i == 1 else 0)
        for j in range(3):
            ph = (t * 1.5 + j / 3) % 1
            ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); yy = 740 + ph * 80
            ctx.move_to(x - 60, yy); ctx.curve_to(x - 20, yy - 15, x + 20, yy + 15, x + 60, yy); ctx.stroke()
    title_block(ctx, t, "Fan, fan, fan!", "Thick honey!", 'e76f51', 360)

def s_lid(ctx, W_, H_, t, sc, T):
    comb_bg(ctx); header(ctx)
    capped = clamp((t - 0.8) / 3.0)
    def f(i, j):
        if (i + j * 6) / 24 < capped: return ('fff3c4', 1.0)
        return ('f4a300', 1.0)
    honeycomb(ctx, 90, 700, 80, 6, 5, f)
    title_block(ctx, t, "A wax lid on top.", "HONEY!", 'e76f51', 360)
    bee(ctx, lerp(150, 930, (t / sc.dur)), 600 + math.sin(T * 4) * 25, 160, T, talk=talk_level(sc, t))
    for i in range(5):
        sparkle(ctx, 150 + i * 200, 1300 + math.sin(T * 3 + i) * 20, 28, 0.6 + 0.4 * math.sin(T * 4 + i))

def s_pollen(ctx, W_, H_, t, sc, T):
    meadow(ctx, T, '87d3f8', 'fff4d6'); header(ctx)
    k = (t * 0.35) % 1
    xs = [x for x, _ in FLOW]
    bx = lerp(170, 880, 1 - abs(2 * k - 1)); fc = 1 if k < 0.5 else -1; by = 1150 - abs(math.sin(k * math.pi * 4)) * 200
    bee(ctx, bx, by, 220, T, talk=talk_level(sc, t), face=fc)
    for i in range(10):
        ph = (t * 0.8 + i / 10) % 1
        circle(ctx, bx - fc * (60 + ph * 160) + math.sin(i) * 20, by + 40 + math.cos(i * 2) * 30, 9, hexc('ffbe0b', 1 - ph), lw=2)
    title_block(ctx, t, "Bees help flowers", "make SEEDS too!", '52b043')

def s_end(ctx, W_, H_, t, sc, T):
    meadow(ctx, T, 'ffd6a5', 'fff4d6')
    hive(ctx, 800, 1340, 330)
    title_block(ctx, t, "Busy, busy bees!", "Buzz, buzz!", 'ffd23f', 330)
    bee(ctx, 360 + math.sin(T * 2) * 120, 850 + math.sin(T * 4) * 30, 300, T, talk=talk_level(sc, t))
    for i in range(3):
        bee(ctx, 160 + i * 120 + math.sin(T * 3 + i) * 30, 1130 + (i % 2) * 60, 90, T + i)

E = 'en'
scenes = [
    Scene(s_q, [("Buzz! I'm Bizzy the Bee. Do you know how bees make honey?", E, "Buzz! How do bees make honey?")], pad=0.6),
    Scene(s_nectar, [("First, bees visit flowers and sip a sweet juice called nectar.", E, "Bees sip a sweet flower juice called nectar.")], pad=0.5),
    Scene(s_tummy, [("They carry the nectar home in a special honey tummy.", E, "They carry it home in a special honey tummy.")], pad=0.5, min_dur=4.0),
    Scene(s_comb, [("At the hive, bees put the nectar into tiny wax rooms. Each room has six sides!", E, "They put it in tiny wax rooms with six sides!")], pad=0.8, min_dur=5.0),
    Scene(s_fan, [("Then bees fan their wings to dry the nectar, until it turns thick and sticky.", E, "Bees fan their wings until it turns thick and sticky.")], pad=0.6),
    Scene(s_lid, [("Last, they close each room with a little wax lid. Now it's honey!", E, "They close each room with a wax lid. Honey!")], pad=0.8, min_dur=4.2),
    Scene(s_pollen, [("And while bees visit flowers, they carry pollen that helps flowers make seeds.", E, "Bees carry pollen that helps flowers make seeds!")], pad=0.6),
    Scene(s_end, [("Thank you, busy bees! Buzz, buzz!", E, None)], pad=1.6),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [sc.t0 + min(2.8, sc.dur - 0.3) for sc in scenes]
        print(still(scenes, W, H, st, ST, vertical=True))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_How_Do_Bees_Make_Honey_Short_EN.mp4'), bpm=116, seed=77, key=65, mood='happy', vertical=True)
