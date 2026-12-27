# WonderTales Kids - Learning Short "Guess the Baby Animal!" (vertical). Words and chords written fresh.
# Mama animals look for their babies hiding in a bush; kids guess, then the baby pops out.
# True facts: a baby sheep is a lamb, a baby hen is a chick, a baby cat is a kitten,
# a baby kangaroo is a joey (and a joey rides in its mother's pouch).
# New characters: Mama Sheep + lamb, Hen + chick, Mama Cat + kitten, Mama Kangaroo + joey; Squirrel cameo.
# Voices: narrator en_US-hfc_female (Karishma's pick), mamas en_US-amy, Squirrel en_US-ryan.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wt
from wt import *

W, H = 1080, 1920
GY = 1330
MX, BX = 300, 790                 # mama x, bush x
BUSH = 430
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-27')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/40d72e63-0c10-5bf9-a9ef-ef686ce24a36/scratchpad/st/baby'
wt.VOICES['en_b'] = 'en_US-amy-medium'
_tts = wt.tts
wt.tts = lambda txt, lang='en', speed=1.0: _tts(txt, lang, speed)
rng = random.Random(27)
TUFTS = [(rng.uniform(0, W), rng.uniform(1250, 1900), rng.uniform(30, 55)) for _ in range(22)]

def ls(sc, i): return sc.caps[i][0]
def le(sc, i): return sc.caps[i][1]
def talk_for(sc, lt, idxs):
    for i, (st, env) in enumerate(sc.env):
        if i in idxs:
            k = int((lt - st) * FPS)
            if 0 <= k < len(env): return env[k]
    return 0.0

# ---------------------------------------------------------------- scenery
def header(ctx, txt='BABY ANIMALS', col='ff8fab'):
    rrect(ctx, W / 2 - 250, 70, 500, 90, 45); fill(ctx, hexc(col), OUT, 5)
    text(ctx, txt, W / 2, 115, 46, hexc('ffffff'), outline=None)

def ground(ctx, T, top='9bd770', bot='6fbf4a', y=1180):
    ctx.new_path(); ctx.move_to(0, y + 20); ctx.curve_to(300, y - 20, 700, y + 30, W, y); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    g = cairo.LinearGradient(0, y, 0, H); g.add_color_stop_rgb(0, *hexc(top)[:3]); g.add_color_stop_rgb(1, *hexc(bot)[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()

def tufts(ctx, T, col='5aa83f'):
    for (x, y, s) in TUFTS:
        grass_tuft(ctx, x, y, s, col, T)

def fence(ctx, y, x0=-20, x1=W + 20, col='f6e7c1'):
    for x in range(int(x0), int(x1), 120):
        sh_rrect(ctx, x, y - 120, 34, 130, 10, col, lw=3)
    for yy in (y - 90, y - 45):
        sh_rrect(ctx, x0, yy, x1 - x0, 22, 8, col, lw=3)

def barn(ctx, x, y, s):
    sh_rrect(ctx, x - s * 0.5, y - s * 0.6, s, s * 0.6, 8, 'd64545', lw=4)
    ctx.new_path(); ctx.move_to(x - s * 0.6, y - s * 0.58); ctx.line_to(x, y - s * 0.98); ctx.line_to(x + s * 0.6, y - s * 0.58); ctx.close_path()
    shade(ctx, '8d3b3b', x, y - s * 0.75, s * 0.5, 4)
    sh_rrect(ctx, x - s * 0.17, y - s * 0.38, s * 0.34, s * 0.38, 6, 'fff3e0', lw=4)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(4)
    for a, b in (((x - s * 0.17, y - s * 0.38), (x + s * 0.17, y)), ((x + s * 0.17, y - s * 0.38), (x - s * 0.17, y))):
        ctx.new_path(); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    circle(ctx, x, y - s * 0.72, s * 0.07, hexc('fff3e0'), lw=4)

def farm(ctx, T, kind):
    if kind == 'sheep':
        sky(ctx, W, H, '86cff5', 'e3f6ff'); sun(ctx, 900, 590, 66, T)
        for i, (x, y, s) in enumerate([(200, 420, 55), (650, 520, 45)]):
            cloud(ctx, (x + T * (10 + i * 5)) % (W + 300) - 150, y, s)
        hills(ctx, W, H, 980, ('b5e48c', '99d98c'))
        for x, s in [(120, 170), (980, 200)]: tree(ctx, x, 1060, s * 0.6)
        ground(ctx, T); fence(ctx, 1190)
    elif kind == 'hen':
        sky(ctx, W, H, 'ffd6a5', 'fff1e0'); sun(ctx, 150, 590, 66, T)
        cloud(ctx, (700 + T * 12) % (W + 300) - 150, 470, 50)
        hills(ctx, W, H, 1000, ('c7e9a0', 'a7d87a'))
        barn(ctx, 820, 1110, 360)
        ground(ctx, T, 'b7dd7a', '8cc152')
        for x in (60, 170): sh_ellipse(ctx, x, 1190, 70, 40, 'f4d35e', lw=3)          # hay bales
    elif kind == 'cat':
        sky(ctx, W, H, 'b8e0ff', 'f3fbff')
        sh_rrect(ctx, -20, 520, W + 40, 700, 0, 'ffe5b4', lw=4)                         # cottage wall
        for x in (210, 870):
            sh_rrect(ctx, x - 120, 680, 240, 230, 16, '9ad1f5', lw=5)
            ctx.set_source_rgba(*OUT); ctx.set_line_width(6)
            ctx.new_path(); ctx.move_to(x, 680); ctx.line_to(x, 910); ctx.move_to(x - 120, 795); ctx.line_to(x + 120, 795); ctx.stroke()
            sh_rrect(ctx, x - 140, 905, 280, 40, 12, 'c98b5a', lw=4)
            for k in range(4): flower(ctx, x - 100 + k * 65, 905, 30, ['ff8fab', 'ffd23f', 'c77dff', 'ff8fab'][k], T)
        ctx.new_path(); ctx.move_to(-40, 540); ctx.line_to(W / 2, 330); ctx.line_to(W + 40, 540); ctx.close_path(); shade(ctx, 'e07a5f', W / 2, 450, 500, 5)
        ground(ctx, T, 'a8dd7c', '7cc35a', 1200)
        for x in range(-40, W + 40, 90): sh_rrect(ctx, x, 1205, 70, 22, 8, 'e6d3b3', lw=3)   # stepping-stone path edge
    elif kind == 'roo':
        sky(ctx, W, H, 'ffb38a', 'ffe8c7'); sun(ctx, 880, 600, 75, T)
        ctx.new_path(); ctx.move_to(80, 1120); ctx.curve_to(120, 900, 200, 860, 420, 860); ctx.curve_to(640, 860, 700, 900, 740, 1120); ctx.close_path()
        shade(ctx, 'd8572a', 400, 980, 330, 4)                                            # big red rock
        ctx.set_source_rgba(*hexc('a63d1c', 0.5)); ctx.set_line_width(5)
        for k in range(3):
            ctx.new_path(); ctx.move_to(170 + k * 160, 900 + k * 10); ctx.curve_to(190 + k * 160, 980, 170 + k * 160, 1050, 200 + k * 160, 1110); ctx.stroke()
        ground(ctx, T, 'f2c078', 'dda15e', 1150)
        for x, s in [(960, 260)]: acacia(ctx, x, 1170, s, '8a9a5b')
    elif kind == 'end':
        sky(ctx, W, H, 'ffc2d1', 'fff0e0')
        for i, (x, y, s) in enumerate([(180, 420, 50), (880, 560, 45)]):
            cloud(ctx, (x + T * (8 + i * 4)) % (W + 300) - 150, y, s)
        hills(ctx, W, H, 1050, ('c9f2a6', 'a6e07f'))
        ground(ctx, T, 'b5e48c', '7cc35a', 1220)

def name_banner(ctx, t, start, small, big, col):
    if t < start: return
    k = appear(t, start, 0.45)
    ctx.save(); ctx.translate(W / 2, 330); ctx.scale(k, k)
    text(ctx, small, 0, -70, 64, hexc('ffffff'))
    text(ctx, big, 0, 60, 150, hexc(col)); ctx.restore()

def question(ctx, t, T, x, y, start, end):
    if not (start < t < end): return
    k = appear(t, start, 0.4) * clamp((end - t) / 0.25)
    ctx.save(); ctx.translate(x, y - abs(math.sin(T * 3)) * 25); ctx.scale(k, k)
    text(ctx, "?", 0, 0, 170, hexc('ffd23f')); ctx.restore()

def hearts(ctx, x, y, t, start):
    if t < start: return
    for i in range(3):
        ph = ((t - start) * 0.7 + i * 0.33) % 1
        heart(ctx, x - 60 + i * 60 + math.sin(t * 3 + i) * 10, y - ph * 160, 26, 'ff5d8f', a=1 - ph)

# ---------------------------------------------------------------- generic "who's in the bush" scene
def bush_jump(t, rv, hide_y, land_x):
    """baby path: behind bush at hide_y, pops up at rv, arcs to land_x on GY. returns (x, y, in_front, landed)."""
    if t < rv: return BX, hide_y, False, False
    u = (t - rv)
    if u < 0.35: return BX, lerp(hide_y, GY - BUSH * 0.75, ease(u / 0.35)), False, False
    k = clamp((u - 0.55) / 0.9)
    if u < 0.55: return BX, GY - BUSH * 0.75, False, False
    x = lerp(BX, land_x, ease(k)); y = lerp(GY - BUSH * 0.75, GY, k) - math.sin(k * math.pi) * 150
    return x, y, k > 0.25, k >= 1

def pair_scene(kind, draw_mama, draw_baby, hint, small, big, col, word, baby_h, hide_peek):
    def f(ctx, W_, H_, t, sc, T):
        l0, l1, l2 = ls(sc, 0), ls(sc, 1), ls(sc, 2)
        zin = ease((t - l1 + 0.2) / 1.2) * (1 - ease((t - l2) / 0.6))
        ctx.save(); camera(ctx, W, H, 1.0 + 0.14 * zin, lerp(W / 2, 640, zin), lerp(H / 2, 1080, zin))
        farm(ctx, T, kind); tufts(ctx, T)
        hide_y = GY - hide_peek * ease((t - l1) / 0.4) if t > l1 else GY
        x, y, front, landed = bush_jump(t, l2, hide_y, 560)
        happy_b = t > l2 + 0.3
        hop = abs(math.sin(T * 6)) * 18 if landed else 0
        if not front: draw_baby(ctx, x, y - hop, T, sc, t, happy_b, landed)
        rustle = 1.0 if (l1 - 0.2 < t < l2 + 0.4) and int(T * 2.5) % 2 == 0 else 0.0
        leafy_bush(ctx, BX, GY, BUSH, T, rustle)
        if l1 < t < l2: hint(ctx, t, T, sc)
        if front: draw_baby(ctx, x, y - hop, T, sc, t, happy_b, landed)
        draw_mama(ctx, T, sc, t, landed)
        if landed: hearts(ctx, 430, GY - 470, t, l2 + 1.45)
        question(ctx, t, T, BX, GY - BUSH - 90, l1 + 0.2, l2)
        ctx.restore()
        header(ctx)
        if t < l2:
            k = clamp((t - 0.2) / 0.4)
            text(ctx, "Who's hiding?", W / 2, 300, 92, hexc('ffffff', k), outline=hexc('3b2a4a', k))
        name_banner(ctx, t, l2 + 0.25, small, big, col)
        pop_word(ctx, word, 800, 720, t, l2 + 0.2, size=110, color='ffffff', life=1.6, rot=0.08)
    return f

# --- sheep
def mama_sheep(ctx, T, sc, t, landed):
    sheep(ctx, MX, GY, 420, T, talk=talk_for(sc, t, (0,)), happy=landed)
def baby_lamb(ctx, x, y, T, sc, t, happy, landed):
    sheep(ctx, x, y, 240, T, baby=True, happy=happy, face=-1 if landed else 1)
def hint_lamb(ctx, t, T, sc):
    pop_word(ctx, "baa!", 930, 960, t, ls(sc, 1) + 0.5, size=70, color='ffffff', life=1.2, rot=0.1)

# --- hen
def mama_hen(ctx, T, sc, t, landed):
    hen(ctx, MX, GY, 400, T, talk=talk_for(sc, t, (0,)), happy=landed, peck=0.0)
def baby_chick(ctx, x, y, T, sc, t, happy, landed):
    chick(ctx, x, y, 170, T, happy=happy, face=-1 if landed else 1, flap=(T * 3) % 1 if not landed else 0)
def hint_chick(ctx, t, T, sc):
    for i in range(2):
        pop_word(ctx, "peep!", 700 + i * 220, 950 - i * 60, t, ls(sc, 1) + 0.15 + i * 0.45, size=74, color='ffd23f', life=1.1, rot=-0.1 + i * 0.2)

# --- cat
def mama_cat(ctx, T, sc, t, landed):
    cat(ctx, MX, GY, 440, T, talk=talk_for(sc, t, (0,)), happy=landed, look=1)
def baby_kitten(ctx, x, y, T, sc, t, happy, landed):
    cat(ctx, x, y, 250, T, baby=True, happy=happy, face=-1 if landed else 1)
def hint_kitten(ctx, t, T, sc):
    # a stripy kitten tail waving out of the bush top
    k = ease((t - ls(sc, 1)) / 0.5)
    bx, by = BX + 60, GY - BUSH * 0.62
    tip = (bx + 40 + math.sin(T * 4) * 40, by - 150 * k)
    for lw_, c in ((40, OUT), (28, hexc('f4a261'))):
        ctx.new_path(); ctx.move_to(bx, by + 30); ctx.curve_to(bx + 10, by - 60 * k, tip[0] - 30, tip[1] + 40, *tip)
        ctx.set_source_rgba(*c); ctx.set_line_width(lw_); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for u in (0.45, 0.7, 0.92):
        px, py = wt._bez((bx, by + 30), (bx + 10, by - 60 * k), (tip[0] - 30, tip[1] + 40), tip, u)
        circle(ctx, px, py, 9, hexc('b5652d'), False)
    leafy_bush(ctx, BX, GY, BUSH, T, 1.0 if int(T * 2.5) % 2 == 0 else 0.0)   # bush in front of the tail base
    question(ctx, t, T, BX, GY - BUSH - 90, ls(sc, 1) + 0.2, ls(sc, 2))

# --- kangaroo (twist: the bush is empty, baby is in the pouch)
def s_roo(ctx, W_, H_, t, sc, T):
    l0, l1, l2 = ls(sc, 0), ls(sc, 1), ls(sc, 2)
    rx = 360
    zin = ease((t - l1 + 0.2) / 1.0) * (1 - ease((t - l2) / 0.6))
    ctx.save(); camera(ctx, W, H, 1.0 + 0.3 * zin, lerp(W / 2, rx + 60, zin), lerp(H / 2, 1000, zin))
    farm(ctx, T, 'roo'); tufts(ctx, T, 'b08d3f')
    rustle = 1.0 if (l0 < t < l0 + 1.2) and int(T * 2.5) % 2 == 0 else 0.0
    leafy_bush(ctx, 830, GY, 340, T, rustle, col='7a9e4a')
    hop = abs(math.sin(T * 5)) * 40 if t < l0 - 0.1 or t > l2 + 1.0 else 0
    wig = math.sin(T * 30) * 6 if l1 < t < l2 else 0
    joey = 0.0 if t < l2 else ease((t - l2) / 0.5)
    ctx.save(); ctx.translate(wig, 0)
    pouch = kangaroo(ctx, rx, GY, 640, T, talk=talk_for(sc, t, (0,)), happy=t > l2 + 0.3, joey=joey, hop=hop)
    ctx.restore()
    if t > l2 + 0.6: hearts(ctx, pouch[0], pouch[1] - 80, t, l2 + 0.6)
    ctx.restore()
    header(ctx)
    if t < l2:
        k = clamp((t - 0.2) / 0.4)
        text(ctx, "Who's hiding?", W / 2, 300, 92, hexc('ffffff', k), outline=hexc('3b2a4a', k))
    pop_word(ctx, "BOING!", 760, 600, t, 0.2, size=110, color='ffb703', life=1.2)
    pop_word(ctx, "empty!", 800, 880, t, l0 + 1.0, size=80, color='ffffff', life=1.3, rot=0.1)
    pop_word(ctx, "wiggle wiggle!", W / 2, 450, t, l1 + 0.3, size=74, color='ffd23f', life=1.8, rot=-0.05)
    pop_word(ctx, "PEEKABOO!", 770, 720, t, l2 + 0.15, size=90, color='ffffff', life=1.5, rot=0.04)
    name_banner(ctx, t, l2 + 0.6, "baby kangaroo =", "JOEY!", 'ffb703')

# --- title, squirrel twist, review
def s_title(ctx, W_, H_, t, sc, T):
    z = lerp(1.12, 1.0, ease(t / sc.dur))
    ctx.save(); camera(ctx, W, H, z, W / 2, lerp(H * 0.6, H / 2, ease(t / sc.dur)))
    farm(ctx, T, 'sheep'); tufts(ctx, T)
    leafy_bush(ctx, BX - 20, GY, BUSH, T, 1.0 if int(T * 3) % 2 == 0 else 0.0)
    for i in range(2):
        ph = (T * 0.8 + i * 0.5) % 1
        text(ctx, "?", BX - 120 + i * 200, GY - BUSH - 40 - ph * 100, 110, hexc('ffd23f', 1 - ph))
    chick(ctx, 260, GY - abs(math.sin(T * 5)) * 30, 190, T, happy=True)
    ctx.restore()
    header(ctx)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 400); ctx.scale(k, k)
    text(ctx, "Guess the", 0, -80, 110, hexc('ffffff')); text(ctx, "BABY ANIMAL!", 0, 60, 118, hexc('ff8fab')); ctx.restore()

def s_squirrel(ctx, W_, H_, t, sc, T):
    l0, l1 = ls(sc, 0), ls(sc, 1)
    farm(ctx, T, 'end'); tufts(ctx, T)
    pop = ease(clamp((t - l1 + 0.3) / 0.4))
    sy = lerp(GY + 260, GY - BUSH * 0.55, pop) - (abs(math.sin(T * 5)) * 20 if pop >= 1 else 0)
    squirrel(ctx, W / 2 + 10, sy, 300, T, talk=talk_for(sc, t, (1,)))
    rustle = 1.0 if t < l1 and int(T * 3) % 2 == 0 else 0.0
    leafy_bush(ctx, W / 2, GY, 520, T, rustle)
    header(ctx, 'ONE MORE?', 'fb8500')
    question(ctx, t, T, W / 2, GY - 520 * 0.66 - 110, 0.3, l1 - 0.3)
    pop_word(ctx, "wiggle wiggle...", W / 2, 520, t, l0 + 0.3, size=76, color='ffffff', life=2.0)
    pop_word(ctx, "SURPRISE!", W / 2, 470, t, l1 - 0.1, size=120, color='ffb703', life=1.5)
    pop_word(ctx, "hee hee!", 820, 690, t, l1 + 2.2, size=80, color='ffd23f', life=2.0, rot=0.1)

def s_review(ctx, W_, H_, t, sc, T):
    farm(ctx, T, 'end')
    header(ctx, 'BABY ANIMALS')
    l0 = ls(sc, 0)
    spots = [(290, 760, 'LAMB'), (790, 760, 'CHICK'), (290, 1220, 'KITTEN'), (790, 1220, 'JOEY')]
    for i, (x, y, nm) in enumerate(spots):
        k = appear(t, 0.2 + i * 0.25, 0.5)
        lit = l0 + i * 0.75 < t < l0 + (i + 1) * 0.75 + 0.3
        ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.translate(-x, -y)
        sh_rrect(ctx, x - 215, y - 330, 430, 400, 40, 'fffaf2' if not lit else 'fff1a8', lw=5)
        b = abs(math.sin(T * 5 + i)) * 16
        yy = y - 10 - b
        if i == 0: sheep(ctx, x + 10, yy, 230, T, baby=True, happy=True)
        elif i == 1: chick(ctx, x, yy, 200, T, happy=True)
        elif i == 2: cat(ctx, x, yy, 250, T, baby=True, happy=True)
        else: kangaroo(ctx, x - 20, yy, 270, T, happy=True)
        text(ctx, nm, x, y + 25, 64 if not lit else 74, hexc('ff8fab' if lit else '3a86ff'))
        ctx.restore()

# ---------------------------------------------------------------- words (original)
E, M, Q = 'en', 'en_b', 'en_m'
L = lambda s, v=E, c=None: (s, v, c if c else s)
scenes = [
    Scene(s_title, [L("Guess the baby animal! Ready?")], pad=0.5),
    Scene(pair_scene('sheep', mama_sheep, baby_lamb, hint_lamb, "baby sheep =", "LAMB!", '3a86ff', "BAA!", 240, 120),
          [L("Baa! Where's my baby?", M, '"Baa! Where\'s my baby?"'), L("Something fluffy in the bush! Who is it?"),
           L("It's a lamb! A baby sheep is called a lamb!")], pad=0.8),
    Scene(pair_scene('hen', mama_hen, baby_chick, hint_chick, "baby hen =", "CHICK!", 'ffb703', "PEEP!", 170, 135),
          [L("Cluck, cluck! Where's my baby?", M, '"Cluck, cluck! Where\'s my baby?"'), L("Peep, peep! Who is that?"),
           L("It's a chick! A baby hen is called a chick!")], pad=0.8),
    Scene(pair_scene('cat', mama_cat, baby_kitten, hint_kitten, "baby cat =", "KITTEN!", 'e76f51', "MEW!", 250, 0),
          [L("Meow! Where's my baby?", M, '"Meow! Where\'s my baby?"'), L("A tiny stripy tail! Who is it?"),
           L("It's a kitten! A baby cat is called a kitten!")], pad=0.8),
    Scene(s_roo, [L("Boing! My baby is not in the bush!", M, '"Boing! My baby is not in the bush!"'), L("Hmm... Mama's pouch is wiggling!"),
                  L("Peekaboo! It's a joey! A baby kangaroo is called a joey!")], pad=1.0),
    Scene(s_squirrel, [L("Look! One more bush is wiggling..."),
                       L("Surprise! I'm not a baby. I'm just playing hide and seek!", Q, '"Surprise! I\'m not a baby. I\'m just playing hide-and-seek!"')], pad=0.8),
    Scene(s_review, [L("Lamb, chick, kitten, joey! Bye bye!")], pad=1.4),
]

def post_sfx(scenes, track):
    pts = [(scenes[i], ls(scenes[i], 2) + 0.25, f) for i, f in ((1, 1568), (2, 1760), (3, 1319), (4, 1568))]
    pts += [(scenes[5], ls(scenes[5], 1) - 0.1, 1760), (scenes[0], 0.3, 1320)]
    for sc, lt, f in pts:
        sig = chime(0.9, f); i = int((sc.t0 + lt) * SR); j = min(len(track), i + len(sig)); track[i:j] += sig[:j - i] * 0.8
    return track

if __name__ == '__main__':
    scenes, track, total = build(scenes, gap=0.25)
    track = post_sfx(scenes, track)
    print("total", round(total, 1))
    for i, sc in enumerate(scenes):
        print(i, round(sc.t0, 1), round(sc.dur, 1), [(round(a, 2), round(b, 2)) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.dirname(ST), exist_ok=True)
        st = [float(x) for x in sys.argv[2:]]
        print(still(scenes, W, H, st, ST, vertical=True))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Guess_the_Baby_Animal_Short_EN.mp4'),
               bpm=104, seed=27, key=62, mood='happy', vertical=True)
