# WonderTales Kids - Learning video (long): "Colours with Mo the Chameleon" - a pretend colour game. New character Mo.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1920, 1080
GY = 820
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-22')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/0f4b7c65-6bd3-51ef-a18e-83cd8809655a/scratchpad/st/mo'
GREEN0 = '7fc97f'

def garden(ctx, T, top='9bd7f5', bot='e8f8ff'):
    sky(ctx, W, H, top, bot)
    cloud(ctx, 300 + (T * 12) % 300, 150, 70); cloud(ctx, 1500 - (T * 8) % 200, 210, 55)
    hills(ctx, W, H, H * 0.68, ('a7de88', '86c96a'))
    # little picket fence
    for i in range(14):
        x = 40 + i * 140
        ctx.new_path(); ctx.move_to(x, 760); ctx.line_to(x, 690); ctx.line_to(x + 20, 670); ctx.line_to(x + 40, 690); ctx.line_to(x + 40, 760); ctx.close_path()
        fill(ctx, hexc('fff8ec'), OUT, 3)
    rrect(ctx, 0, 705, W, 18, 6); fill(ctx, hexc('fff8ec'), OUT, 3)
    ctx.rectangle(0, 760, W, H - 760); ctx.set_source_rgba(*hexc('86c96a')); ctx.fill()

def big_word(ctx, s, col, t, start=0.3, y=150):
    k = appear(t, start, 0.5)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, s, 0, 0, 140, hexc(col), ow=22); ctx.restore()

def mo_col(t, frm, to, at):
    """blend chameleon colour from frm to to at local time at (0.6s)"""
    k = ease((t - at) / 0.6)
    a, b = hexc(frm), hexc(to)
    c = [lerp(a[i], b[i], k) for i in range(3)]
    return '%02x%02x%02x' % tuple(int(v * 255) for v in c)

def blue_ball(ctx, x, y, r):
    circle(ctx, x, y, r, hexc('3a86ff'))
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(r * 0.18)
    ctx.new_path(); ctx.arc(x - r * 1.3, y, r * 1.1, -0.8, 0.8); ctx.stroke()
    ctx.new_path(); ctx.arc(x + r * 1.3, y, r * 1.1, math.pi - 0.8, math.pi + 0.8); ctx.stroke()
    ctx.restore()
    circle(ctx, x - r * 0.35, y - r * 0.4, r * 0.12, hexc('ffffff', 0.6), False)

def carrot(ctx, x, y, s, rot=0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    for a in (-0.4, 0, 0.4):
        ellipse(ctx, math.sin(a) * s * 0.2, -s * 0.62, s * 0.08, s * 0.25, hexc('52b043'), rot=a, lw=3)
    ctx.new_path(); ctx.move_to(-s * 0.22, -s * 0.42); ctx.curve_to(-s * 0.2, s * 0.1, -s * 0.05, s * 0.5, 0, s * 0.6)
    ctx.curve_to(s * 0.05, s * 0.5, s * 0.2, s * 0.1, s * 0.22, -s * 0.42); ctx.close_path(); fill(ctx, hexc('fb8500'), OUT, 4)
    ctx.set_source_rgba(*hexc('c45f00')); ctx.set_line_width(3)
    for yy in (-0.2, 0.05, 0.3):
        ctx.new_path(); ctx.move_to(-s * 0.15, yy * s); ctx.line_to(-s * 0.03, yy * s + s * 0.03); ctx.stroke()
    ctx.restore()

def tulip(ctx, x, y, s, col='9d4edd', t=0):
    ctx.set_source_rgba(*hexc('4caf50')); ctx.set_line_width(s * 0.1)
    ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x, y - s * 1.3); ctx.stroke()
    ellipse(ctx, x + s * 0.25, y - s * 0.5, s * 0.25, s * 0.1, hexc('52b043'), rot=-0.6, lw=3)
    cy = y - s * 1.45
    ctx.new_path(); ctx.move_to(x - s * 0.35, cy - s * 0.3); ctx.line_to(x - s * 0.17, cy - s * 0.05); ctx.line_to(x, cy - s * 0.35)
    ctx.line_to(x + s * 0.17, cy - s * 0.05); ctx.line_to(x + s * 0.35, cy - s * 0.3)
    ctx.curve_to(x + s * 0.38, cy + s * 0.25, x - s * 0.38, cy + s * 0.25, x - s * 0.35, cy - s * 0.3); ctx.close_path()
    fill(ctx, hexc(col), OUT, 4)

def s_title(ctx, W_, H_, t, sc, T):
    garden(ctx, T)
    rainbow(ctx, W / 2, 620, 520, 36, a=0.9)
    k = appear(t, 0.2, 0.7)
    ctx.save(); ctx.translate(W / 2, 260); ctx.scale(k, k)
    text(ctx, "Colours", 0, -40, 150, hexc('ffffff'), ow=24)
    text(ctx, "with Mo!", 0, 100, 110, hexc('ff5d8f'), ow=20); ctx.restore()
    text(ctx, "WonderTales Kids", W / 2, 50, 40, hexc('ffffff'))
    chameleon(ctx, W / 2 - 60, GY, 440, T, GREEN0, talk=talk_level(sc, t))

def s_hello(ctx, W_, H_, t, sc, T):
    garden(ctx, T)
    x = lerp(-300, 760, ease(t / 2.5))
    chameleon(ctx, x, GY, 460, T, GREEN0, talk=talk_level(sc, t), walk=t if t < 2.5 else 0)
    if t > 3.0:
        for i in range(6):
            a = t * 1.2 + i * math.pi / 3
            c = ['e63946', 'fb8500', 'ffd23f', '52b043', '3a86ff', '9d4edd'][i]
            circle(ctx, 1350 + math.cos(a) * 180, 420 + math.sin(a) * 180, 50, hexc(c))
        text(ctx, "Let's play!", 1350, 420, 70, hexc('ffffff'))

def make_colour(name, col, objs, wordcol=None):
    def d(ctx, W_, H_, t, sc, T):
        garden(ctx, T)
        prev = sc.prev
        at = sc.caps[1][0]
        mc = mo_col(t, prev, col, at)
        objs(ctx, t, T)
        x = lerp(380, 560, ease(t / 1.5))
        chameleon(ctx, x, GY, 440, T, mc, talk=talk_level(sc, t), walk=t if t < 1.5 else 0)
        if at < t < at + 1.0:
            for i in range(8):
                a = i * math.pi / 4; rr = 120 + (t - at) * 250
                sparkle(ctx, x + 50 + math.cos(a) * rr, GY - 180 + math.sin(a) * rr * 0.7, 30, 1 - (t - at))
        big_word(ctx, name, wordcol or col, t, 0.4)
    return d

def o_red(ctx, t, T):
    k1, k2 = appear(t, 0.6), appear(t, 1.2)
    ctx.save(); ctx.translate(1250, 470); ctx.scale(k1, k1); apple(ctx, 0, 0, 120); ctx.restore()
    ctx.save(); ctx.translate(1580, 500); ctx.scale(k2, k2); strawberry(ctx, 0, 0, 95); ctx.restore()

def o_orange(ctx, t, T):
    k1, k2 = appear(t, 0.6), appear(t, 1.2)
    ctx.save(); ctx.translate(1250, 480); ctx.scale(k1, k1); orange(ctx, 0, 0, 120); ctx.restore()
    ctx.save(); ctx.translate(1580, 470); ctx.scale(k2, k2); carrot(ctx, 0, 0, 200, 0.3); ctx.restore()

def o_yellow(ctx, t, T):
    k1, k2 = appear(t, 0.6), appear(t, 1.2)
    ctx.save(); ctx.translate(1250, 500); ctx.scale(k1, k1); banana(ctx, 0, 0, 140, -0.2); ctx.restore()
    ctx.save(); ctx.translate(1580, 450); ctx.scale(k2, k2); star(ctx, 0, 0, 120, 'ffd23f', math.sin(T) * 0.2); ctx.restore()

def o_green(ctx, t, T):
    k1, k2 = appear(t, 0.6), appear(t, 1.2)
    ctx.save(); ctx.translate(1300, 760); ctx.scale(k1, k1); tree(ctx, 0, 0, 260); ctx.restore()
    ctx.save(); ctx.translate(1650, 760); ctx.scale(k2, k2); bush(ctx, 0, 0, 170); ctx.restore()

def o_blue(ctx, t, T):
    k1, k2 = appear(t, 0.6), appear(t, 1.2)
    ctx.save(); ctx.translate(1250, 560 - abs(math.sin(T * 3)) * 60); ctx.scale(k1, k1); blue_ball(ctx, 0, 0, 120); ctx.restore()
    ctx.save(); ctx.translate(1580, 640); ctx.scale(k2, k2); watering_can(ctx, 0, 0, 230, 0, False); ctx.restore()

def o_purple(ctx, t, T):
    k1, k2 = appear(t, 0.6), appear(t, 1.2)
    ctx.save(); ctx.translate(1250, 480); ctx.scale(k1, k1); grapes(ctx, 0, 0, 140); ctx.restore()
    ctx.save(); ctx.translate(1580, 760); ctx.scale(k2, k2); tulip(ctx, 0, 0, 220, '9d4edd', T); ctx.restore()

COLS = [('RED', 'e63946', o_red), ('ORANGE', 'fb8500', o_orange), ('YELLOW', 'ffd23f', o_yellow),
        ('GREEN', '52b043', o_green), ('BLUE', '3a86ff', o_blue), ('PURPLE', '9d4edd', o_purple)]

def s_review(ctx, W_, H_, t, sc, T):
    garden(ctx, T, 'b8e2fb', 'f2fbff')
    n = clamp(int(t / 0.75) + 1, 0, 6) if t > 0.4 else 0
    rainbow(ctx, W / 2, 700, 560, 46, upto=int(n))
    for i in range(int(n)):
        nm, c, _ = COLS[i]
        x = 230 + i * 292
        text(ctx, nm, x, 820 if i % 2 == 0 else 790, 56, hexc(c), ow=12)
    k = appear(t, 5.0, 0.5)
    ctx.save(); ctx.translate(W / 2, 140); ctx.scale(k, k); text(ctx, "A rainbow!", 0, 0, 120, hexc('ffffff'), ow=20); ctx.restore()
    cyc = int(T * 1.5) % 6
    chameleon(ctx, W / 2 - 60, 690, 300, T, COLS[cyc][1] if t > 4.5 else '9d4edd', talk=talk_level(sc, t))

def s_quiz(ctx, W_, H_, t, sc, T):
    garden(ctx, T)
    # Mo hides by turning green in the bushes -> playful find
    for i, x in enumerate([350, 760, 1170, 1580]):
        bush(ctx, x, 770, 190, berries=(i == 0))
    rv = sc.caps[1][0]
    show = t > rv
    chameleon(ctx, 1170 - 60, 660 if show else 720, 300, T, '52b043', talk=talk_level(sc, t))
    bush(ctx, 1170, 790, 180)
    if show:
        k = appear(t, rv, 0.5)
        ctx.save(); ctx.translate(1170, 300); ctx.scale(k, k); text(ctx, "Peek-a-boo!", 0, 0, 90, hexc('ffd23f'), ow=16); ctx.restore()
    big_word(ctx, "Where is Mo?", 'ffffff', t, 0.2, 140)

def s_end(ctx, W_, H_, t, sc, T):
    garden(ctx, T, 'ffd6e0', 'fff5f8')
    rainbow(ctx, W / 2, 760, 600, 40, a=0.85)
    for i, (nm, c, _) in enumerate(COLS):
        chameleon(ctx, 260 + i * 290, GY + 30, 230, T + i, c, talk=talk_level(sc, t) if i == 2 else 0)
    k = appear(t, 0.3, 0.6)
    ctx.save(); ctx.translate(W / 2, 200); ctx.scale(k, k)
    text(ctx, "Colours everywhere!", 0, 0, 110, hexc('ffffff'), ow=20); ctx.restore()

E = 'en'
lines_for = {
    'RED': [("Red! Mo finds a shiny red apple, and a juicy red strawberry.", E, "Mo finds a red apple and a red strawberry."),
            ("Swish! Now Mo is red! Can you say red?", E, "Now Mo is RED! Can you say red?")],
    'ORANGE': [("Next, an orange orange! And a crunchy orange carrot.", E, "An orange orange and an orange carrot!"),
               ("Swish! Mo is orange! Orange, like a sunny evening sky.", E, "Mo is ORANGE! Can you say orange?")],
    'YELLOW': [("Look! A yellow banana, and a bright yellow star.", E, "A yellow banana and a yellow star!"),
               ("Swish! Mo turns yellow, as cheerful as sunshine!", E, "Mo is YELLOW! Can you say yellow?")],
    'GREEN': [("Here is a big green tree, and a round green bush.", E, "A green tree and a green bush!"),
              ("Swish! Mo is green again, the colour of leaves and grass.", E, "Mo is GREEN! Can you say green?")],
    'BLUE': [("Boing, boing! A blue ball! And a blue watering can.", E, "A blue ball and a blue watering can!"),
             ("Swish! Mo is blue, just like the sky up high.", E, "Mo is BLUE! Can you say blue?")],
    'PURPLE': [("Last one! Purple grapes, and a pretty purple flower.", E, "Purple grapes and a purple flower!"),
               ("Swish! Mo is purple! Purple, purple, what a fun colour!", E, "Mo is PURPLE! Can you say purple?")],
}
scenes = [
    Scene(s_title, [("Colours with Mo!", E, None)], pad=1.0, min_dur=3.2),
    Scene(s_hello, [("Hello! I'm Mo, and I love colours.", E, "Hello! I'm Mo, and I love colours."),
                    ("Let's play a pretend colour game. When I find something, I turn the same colour. Ready?", E, "Let's play a pretend colour game! Ready?")], pad=0.8, min_dur=4.0),
]
prev = GREEN0
for nm, c, o in COLS:
    sc = Scene(make_colour(nm, c, o), lines_for[nm], pad=1.0, min_dur=7.0); sc.prev = prev; prev = c
    scenes.append(sc)
scenes += [
    Scene(s_review, [("Let's say them all together!", E, "Let's say them all together!"),
                     ("Red, orange, yellow, green, blue, and purple.", E, "Red, orange, yellow, green, blue, purple!"),
                     ("Put them together, and we make a rainbow!", E, "Together they make a rainbow!")], pad=1.0, min_dur=7.0),
    Scene(s_quiz, [("Now Mo is green and hiding in the bushes. Where is Mo?", E, "Mo is green and hiding. Where is Mo?"),
                   ("Peek-a-boo! There I am!", E, "Peek-a-boo! There I am!")], pad=1.0),
    Scene(s_end, [("Thank you for playing with me! Look around you. What colours can you see today?", E, "What colours can you see today?"),
                  ("Bye bye, colour friends!", E, "Bye bye, colour friends!")], pad=2.5),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [sc.t0 + min(3.5, sc.dur - 0.4) for sc in scenes] + [scenes[-3].t0 + scenes[-3].dur - 0.5]
        print(still(scenes, W, H, st, ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Colours_with_Mo_the_Chameleon_EN.mp4'), bpm=108, seed=41, key=64, mood='bounce')
