# WonderTales Kids - Short: "Build a House with Shapes" (learning: shapes) with Ollie the Owl
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1080, 1920
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-21')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/d746b7e6-c812-5ec5-b9be-85e2a266b657/scratchpad/st/shape'
GY = 1300
CX = 470
# house parts: (kind, x, y, size, colour, label, label colour)
PARTS = [('square', CX, 1080, 200, 'ffd23f', 'SQUARE', 'ffd23f'),
         ('triangle', CX, 676, 240, 'e63946', 'TRIANGLE', 'ff6b6b'),
         ('rectangle', CX + 75, 1159, 110, '3a86ff', 'RECTANGLE', '5aa9ff'),
         ('circle', CX - 95, 1010, 62, '8ecae6', 'CIRCLE', 'bde0fe')]

def bg(ctx, T):
    sky(ctx, W, H, 'cdb4db', 'ffe5ec')
    cloud(ctx, (200 + T * 14) % (W + 300) - 150, 420, 55, 0.9)
    hills(ctx, W, H, GY - 40, ('95d5b2', '74c69d'))

def header(ctx):
    rrect(ctx, W / 2 - 230, 70, 460, 90, 45); fill(ctx, hexc('9d4edd'), OUT, 5)
    text(ctx, 'SHAPE FUN', W / 2, 115, 46, hexc('ffffff'), outline=None)

def draw_part(ctx, i, k, t):
    kind, x, y, s, col, *_ = PARTS[i]
    if k <= 0.001: return
    yy = lerp(y - 500, y, ease(k)) if k < 1 else y
    shape(ctx, kind, x, yy, s * min(1, k + 0.3), col)
    if kind == 'circle' and k >= 1:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(5)
        ctx.new_path(); ctx.move_to(x - s, y); ctx.line_to(x + s, y); ctx.move_to(x, y - s); ctx.line_to(x, y + s); ctx.stroke()
    if kind == 'rectangle' and k >= 1:
        circle(ctx, x + s * 0.4, y + s * 0.1, 9, hexc('ffd23f'))

def house(ctx, upto, t, cur_k=1.0):
    for i in range(upto):
        draw_part(ctx, i, 1.0, t)
    if upto < len(PARTS): draw_part(ctx, upto, cur_k, t)

def label(ctx, i, t, start=0.6):
    k = appear(t, start, 0.5)
    if t > start:
        ctx.save(); ctx.translate(W / 2, 245); ctx.scale(k, k)
        text(ctx, PARTS[i][5], 0, 0, 120, hexc(PARTS[i][6])); ctx.restore()

def owl_here(ctx, sc, t, T):
    owl(ctx, 880, GY + 10, 300, T, talk=talk_level(sc, t))

def s_intro(ctx, W_, H_, t, sc, T):
    bg(ctx, T); header(ctx)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 420); ctx.scale(k, k)
    text(ctx, "Let's build", 0, -70, 110, hexc('ffffff'))
    text(ctx, "a HOUSE!", 0, 70, 130, hexc('ffd23f'))
    ctx.restore()
    for i, (kind, col) in enumerate([('square', 'ffd23f'), ('triangle', 'e63946'), ('rectangle', '3a86ff'), ('circle', '8ecae6')]):
        a = appear(t, 1.2 + i * 0.3, 0.4)
        shape(ctx, kind, 170 + i * 180, 820 + math.sin(t * 3 + i) * 20, 55 * a, col)
    owl(ctx, W / 2, GY + 10, 360, T, talk=talk_level(sc, t))

def mk(i):
    def f(ctx, W_, H_, t, sc, T):
        bg(ctx, T); header(ctx)
        house(ctx, i, t, clamp((t - 0.3) / 0.9))
        label(ctx, i, t)
        owl_here(ctx, sc, t, T)
        if t > 1.3:  # little side counters
            n = {0: 4, 1: 3, 2: 4, 3: 0}[i]
            for j in range(n):
                a = appear(t, 1.6 + j * 0.45, 0.3)
                circle(ctx, W / 2 - (n - 1) * 45 + j * 90, 355, 30 * a, hexc('ffffff'))
                text(ctx, str(j + 1), W / 2 - (n - 1) * 45 + j * 90, 355, 38 * a, hexc('3b2a4a'), outline=None)
    return f

def s_done(ctx, W_, H_, t, sc, T):
    bg(ctx, T); header(ctx)
    house(ctx, 4, t)
    k = appear(t, 0.3, 0.6)
    ctx.save(); ctx.translate(W / 2, 265); ctx.scale(k, k)
    text(ctx, "We built", 0, -60, 100, hexc('ffffff'))
    text(ctx, "a house!", 0, 60, 110, hexc('ffd23f'))
    ctx.restore()
    owl(ctx, 880, GY + 10 - abs(math.sin(t * 4)) * 30, 300, T, talk=talk_level(sc, t))
    for i in range(8):
        star(ctx, 120 + (i * 137) % 860, 520 + (i * 61) % 120 + math.sin(t * 3 + i) * 15, 18, ['ffd23f', 'ffffff', 'ff8fab'][i % 3], rot=t)

def s_end(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'b5e48c', 'f1faee')
    for i, kind in enumerate(['circle', 'square', 'triangle', 'star', 'heart', 'rectangle'] * 3):
        shape(ctx, kind, (i * 211) % W, (i * 157 + t * 70) % H, 30, ['ffd23f', 'e63946', '3a86ff', '9d4edd', 'ff8fab', '52b043'][i % 6], rot=t * 0.5)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 560); ctx.scale(k, k)
    text(ctx, "Shapes are", 0, -60, 110, hexc('ffffff'))
    text(ctx, "everywhere!", 0, 70, 110, hexc('9d4edd'))
    ctx.restore()
    owl(ctx, W / 2, 1330, 380, T, talk=talk_level(sc, t))

V = 'en_m'
scenes = [
    Scene(s_intro, [("Hoot hoot! I'm Ollie the Owl. Let's build a house, with shapes!", V, "Hoot hoot! Let's build a house with shapes!")], pad=0.6),
    Scene(mk(0), [("First, a big yellow square. A square has four sides, all the same size.", V, "A SQUARE has 4 sides, all the same size.")], pad=0.6, sfx=[(1.2, chime(0.5, 990))]),
    Scene(mk(1), [("Next, a red triangle for the roof. A triangle has three sides.", V, "A TRIANGLE has 3 sides.")], pad=0.6, sfx=[(1.2, chime(0.5, 1110))]),
    Scene(mk(2), [("Now a blue rectangle for the door. Two long sides, and two short sides.", V, "A RECTANGLE has 2 long sides and 2 short sides.")], pad=0.6, sfx=[(1.2, chime(0.5, 1250))]),
    Scene(mk(3), [("And a round circle for the window. A circle has no corners at all!", V, "A CIRCLE is round, with no corners!")], pad=0.6, sfx=[(1.2, chime(0.5, 1320))]),
    Scene(s_done, [("Square, triangle, rectangle, circle. We built a house!", V, "Square, triangle, rectangle, circle!")], pad=0.8),
    Scene(s_end, [("Shapes are everywhere. Hoot hoot, bye bye!", V, None)], pad=1.6),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [scenes[i].t0 + min(2.6, scenes[i].dur - 0.3) for i in range(len(scenes))]
        print(still(scenes, W, H, st, ST, vertical=True))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Build_a_House_with_Shapes_Short_EN.mp4'), bpm=108, seed=21, key=64, mood='bounce', vertical=True)
