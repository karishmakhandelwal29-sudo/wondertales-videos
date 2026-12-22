# WonderTales Kids - Moral story (long): "Bunny's Little Seed" (patience: good things take time). Original story.
# Setting: hillside burrow garden. Props new today: sunflower growth stages, watering can, smiling rain cloud, burrow door.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1920, 1080
GY = 830
PX = 1000          # planting spot
BX, SQX = 720, 1330
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-22')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/0f4b7c65-6bd3-51ef-a18e-83cd8809655a/scratchpad/st/seed'

def burrow_door(ctx, x, y, s):
    ctx.new_path(); ctx.arc(x, y - s * 0.5, s * 0.5, math.pi, 2 * math.pi); ctx.line_to(x + s * 0.5, y); ctx.line_to(x - s * 0.5, y); ctx.close_path()
    fill(ctx, hexc('b5651d'), OUT, 5)
    ctx.set_source_rgba(*hexc('8a4b14')); ctx.set_line_width(4)
    for dx in (-0.25, 0, 0.25):
        ctx.new_path(); ctx.move_to(x + dx * s, y - s * (0.95 if dx == 0 else 0.85)); ctx.line_to(x + dx * s, y); ctx.stroke()
    circle(ctx, x + s * 0.3, y - s * 0.4, s * 0.05, hexc('ffd23f'), lw=2)

def land(ctx, T, top='8fd3ff', bot='e9f8ff', night=0.0, sunny=True):
    sky(ctx, W, H, top, bot)
    if sunny: sun(ctx, 1700, 170, 75, T)
    cloud(ctx, 260 + (T * 10) % 200, 140, 60)
    # big hill with burrow on the left
    ctx.new_path(); ctx.move_to(0, 380); ctx.curve_to(200, 300, 420, 360, 560, GY - 40); ctx.line_to(0, GY); ctx.close_path()
    fill(ctx, hexc('9bd77b'), OUT, 4)
    burrow_door(ctx, 230, GY - 120, 230)
    for x in (380, 470): flower(ctx, x, GY - 80, 30, 'ff8fab', T)
    ctx.rectangle(0, GY - 60, W, H); ctx.set_source_rgba(*hexc('86c96a')); ctx.fill()
    ctx.new_path(); ctx.move_to(0, GY - 60); ctx.line_to(W, GY - 60); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()
    bush(ctx, 1750, GY - 40, 120, berries=True)
    soil_mound(ctx, PX, GY + 10, 260)

def day_badge(ctx, s, col='ff5d8f'):
    rrect(ctx, 40, 40, 260, 90, 45); fill(ctx, hexc(col), OUT, 5)
    text(ctx, s, 170, 85, 50, hexc('ffffff'), outline=None)

def s_title(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    sunflower(ctx, PX, GY - 10, 600, 0.16, T)
    k = appear(t, 0.2, 0.7)
    ctx.save(); ctx.translate(W / 2 + 40, 250); ctx.scale(k, k)
    text(ctx, "Bunny's", -340, -10, 120, hexc('ffffff'), ow=20)
    text(ctx, "Little Seed", 300, -10, 120, hexc('ffd23f'), ow=20); ctx.restore()
    text(ctx, "WonderTales Kids", W / 2, 50, 40, hexc('ffffff'))
    bunny(ctx, BX, GY + 30, 320, T, talk=talk_level(sc, t))

def s_gift(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    sx = lerp(1800, SQX, ease(t / 2.0))
    lt = talk_level(sc, t)
    who = sc.caps and [i for i, (a, b, c) in enumerate(sc.caps) if a <= t <= b + 0.2]
    i = who[0] if who else -1
    bunny(ctx, BX, GY + 30, 320, T, talk=lt if i in (0, 3) else 0)
    squirrel(ctx, sx, GY + 30, 300, T, talk=lt if i in (1, 2) else 0, face=-1)
    if t > 2.0:
        k = appear(t, 2.0, 0.4)
        ctx.save(); ctx.translate(SQX - 110, GY - 190); ctx.scale(k * 2.2, k * 2.2)
        ellipse(ctx, 0, 0, 14, 9, hexc('6b4226')); ctx.restore()
        for j in range(3): sparkle(ctx, SQX - 110 + math.cos(T * 3 + j * 2) * 60, GY - 190 + math.sin(T * 3 + j * 2) * 40, 18, 0.9)

def s_plant(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    bob = abs(math.sin(t * 5)) * 15 if t < 3 else 0
    bunny(ctx, PX - 190, GY + 30 - bob, 320, T, talk=talk_level(sc, t))
    if t < 2.5:
        ctx.save(); ctx.translate(PX, lerp(GY - 220, GY - 20, clamp(t / 2.0))); ctx.scale(2, 2)
        ellipse(ctx, 0, 0, 14, 9, hexc('6b4226')); ctx.restore()
    else:
        for j in range(4):
            circle(ctx, PX - 40 + j * 27, GY - 20 - abs(math.sin(t * 4 + j)) * 12, 9, hexc('8d5a3b'), lw=2)

def s_wait(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    mood = 'think' if t > 2.5 else 'happy'
    bunny(ctx, PX - 190, GY + 30, 320, T, mood=mood, talk=talk_level(sc, t))
    think_dots(ctx, PX - 60, GY - 330, 40, T)
    # tapping foot clock
    ctx.save(); ctx.translate(PX + 220, GY - 360)
    circle(ctx, 0, 0, 80, hexc('ffffff'))
    ctx.set_source_rgba(*OUT); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    a = T * 2; ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(math.sin(a) * 60, -math.cos(a) * 60); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(math.sin(a / 12) * 38, -math.cos(a / 12) * 38); ctx.stroke()
    ctx.restore()

def s_advice(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    lt = talk_level(sc, t)
    who = [i for i, (a, b, c) in enumerate(sc.caps) if a <= t <= b + 0.2]
    i = who[0] if who else -1
    bunny(ctx, BX, GY + 30, 320, T, mood='think' if i == 0 else 'happy', talk=lt if i == 0 else 0)
    squirrel(ctx, SQX, GY + 30, 300, T, talk=lt if i in (1, 2) else 0, face=-1)
    if i >= 1:
        for j, (lbl, col) in enumerate([("time", 'c77dff'), ("water", '4cc9f0'), ("sunshine", 'ffb703')]):
            k = appear(t, sc.caps[1][0] + 0.6 + j * 0.7, 0.4)
            ctx.save(); ctx.translate(560 + j * 400, 300); ctx.scale(k, k)
            rrect(ctx, -160, -55, 320, 110, 55); fill(ctx, hexc(col), OUT, 5)
            text(ctx, lbl, 0, 0, 60, hexc('ffffff')); ctx.restore()

def s_water(ctx, W_, H_, t, sc, T):
    d = min(3, 1 + int(t / (sc.dur / 3)))
    land(ctx, T, ['8fd3ff', 'a0dcff', '7fcbf5'][d - 1])
    day_badge(ctx, f"Day {d}")
    bunny(ctx, PX - 220, GY + 30, 320, T, talk=talk_level(sc, t))
    watering_can(ctx, PX - 130, GY - 160, 150, 0.55, True, T)
    for i in range(3):
        sparkle(ctx, 1650 + math.cos(T + i * 2) * 60, 170 + math.sin(T + i * 2) * 60, 22, 0.8)

def s_rain(ctx, W_, H_, t, sc, T):
    land(ctx, T, 'a9b8cc', 'dfe7f0', sunny=False)
    rain_cloud(ctx, PX, 230, 150, T, rain=True, drops_h=520)
    bunny(ctx, 520, GY + 30, 300, T, talk=talk_level(sc, t))
    # big leaf umbrella
    ctx.save(); ctx.translate(520, GY - 360)
    ctx.new_path(); ctx.arc(0, 0, 200, math.pi, 2 * math.pi); ctx.close_path(); fill(ctx, hexc('52b043'), OUT, 5)
    ctx.set_source_rgba(*hexc('2d6a4f')); ctx.set_line_width(5); ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(0, -200); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(60, 80, 200, 150, 210, 390); ctx.set_line_width(14); ctx.set_source_rgba(*OUT); ctx.stroke_preserve()
    ctx.set_line_width(9); ctx.set_source_rgba(*hexc('4caf50')); ctx.stroke()
    ctx.restore()

def s_sprout(ctx, W_, H_, t, sc, T):
    land(ctx, T, '8fd3ff', 'fff3d6')
    day_badge(ctx, "Day 5", '52b043')
    g = lerp(0.03, 0.18, ease((t - 0.5) / 1.5))
    sunflower(ctx, PX, GY - 10, 600, g, T)
    jump = abs(math.sin(t * 5)) * 70 if t > 1.8 else 0
    bunny(ctx, PX - 230, GY + 30 - jump, 320, T, talk=talk_level(sc, t))
    if t > 1.8:
        for j in range(5):
            heart(ctx, PX - 230 + math.cos(j * 1.3) * 160, GY - 420 - ((t * 60 + j * 40) % 120), 26, 'ff8fab')

def s_grow(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    frac = clamp(t / (sc.dur - 0.5))
    d = 6 + int(frac * 20)
    day_badge(ctx, f"Day {d}", 'fb8500')
    g = lerp(0.2, 0.6, ease(frac))
    sunflower(ctx, PX, GY - 10, 600, g, T)
    bunny(ctx, PX - 240, GY + 30, 320, T, talk=talk_level(sc, t))
    if int(t / 2.5) % 2 == 0:
        watering_can(ctx, PX - 150, GY - 160, 150, 0.55, True, T)
    squirrel(ctx, SQX + 80, GY + 30, 280, T, face=-1)

def s_bloom(ctx, W_, H_, t, sc, T):
    land(ctx, T, 'ffd6a5', 'fff3d6')
    g = lerp(0.6, 1.0, ease((t - 0.4) / 2.0))
    sunflower(ctx, PX, GY - 10, 560, g, T)
    lt = talk_level(sc, t)
    who = [i for i, (a, b, c) in enumerate(sc.caps) if a <= t <= b + 0.2]
    i = who[0] if who else -1
    bunny(ctx, PX - 280, GY + 30, 320, T, talk=lt if i == 1 else 0)
    squirrel(ctx, PX + 300, GY + 30, 290, T, face=-1)
    if t > 2.4:
        for j in range(8):
            a = j * math.pi / 4 + t
            sparkle(ctx, PX + math.cos(a) * 260, 300 + math.sin(a) * 200, 26, 0.6 + 0.4 * math.sin(T * 3 + j))

def s_moral(ctx, W_, H_, t, sc, T):
    land(ctx, T, 'ffd6a5', 'fff3d6')
    sunflower(ctx, PX, GY - 10, 520, 1.0, T)
    bunny(ctx, PX - 280, GY + 30, 320, T, talk=talk_level(sc, t))
    squirrel(ctx, PX + 300, GY + 30, 290, T, face=-1)
    k = appear(t, 0.4, 0.6)
    ctx.save(); ctx.translate(W / 2, 115); ctx.scale(k, k)
    rrect(ctx, -560, -75, 1120, 150, 75); fill(ctx, hexc('ffffff', 0.92), OUT, 6)
    text(ctx, "Good things take time!", 0, 0, 84, hexc('ff5d8f'), ow=14); ctx.restore()

def s_share(ctx, W_, H_, t, sc, T):
    land(ctx, T, '8fd3ff', 'e9f8ff')
    for j, x in enumerate([1180, 1350, 1520]):
        soil_mound(ctx, x, GY + 10, 140)
        sunflower(ctx, x, GY - 5, 300, 0.12 if t < 3.5 else 0.18, T)
    bunny(ctx, 650, GY + 30, 320, T, talk=talk_level(sc, t))
    squirrel(ctx, 880, GY + 30, 280, T, face=-1)
    # basket of seeds
    ctx.new_path(); ctx.move_to(450, GY - 90); ctx.line_to(570, GY - 90); ctx.line_to(550, GY - 10); ctx.line_to(470, GY - 10); ctx.close_path()
    fill(ctx, hexc('d4a373'), OUT, 4)
    for j in range(7):
        ellipse(ctx, 470 + j * 13, GY - 95 - (j % 2) * 8, 8, 5, hexc('6b4226'), lw=1.5)

def s_end(ctx, W_, H_, t, sc, T):
    land(ctx, T, 'ffd6e0', 'fff5f8')
    for j, x in enumerate([1180, 1350, 1520]):
        sunflower(ctx, x, GY - 5, 380, 1.0, T + j)
    sunflower(ctx, PX - 100, GY - 10, 480, 1.0, T)
    bunny(ctx, 620, GY + 30, 300, T, talk=talk_level(sc, t))
    k = appear(t, 0.3, 0.6)
    ctx.save(); ctx.translate(W / 2, 160); ctx.scale(k, k)
    text(ctx, "The End", 0, 0, 130, hexc('ffffff'), ow=22); ctx.restore()

N, B, S = 'en', 'en', 'en_m'
scenes = [
    Scene(s_title, [("Bunny's Little Seed.", N, None)], pad=1.2, min_dur=3.4),
    Scene(s_gift, [("One sunny morning, Bunny's friend Squirrel came hopping by.", N, "One sunny morning, Squirrel came hopping by."),
                   ("Good morning, Bunny! I brought you a present. It's a tiny seed!", S, "Good morning, Bunny! Here's a tiny seed for you!"),
                   ("Plant it in the ground, and something wonderful will grow.", S, "Plant it, and something wonderful will grow."),
                   ("Ooh, thank you, Squirrel!", B, "Ooh, thank you, Squirrel!")], pad=0.8),
    Scene(s_plant, [("Bunny made a little hole, dropped the seed inside, and patted the soil. Pat, pat, pat.", N, "Bunny planted the seed. Pat, pat, pat!"),
                    ("There! Grow, little seed!", B, "There! Grow, little seed!")], pad=0.8),
    Scene(s_wait, [("Bunny sat down and waited. And waited. And waited.", N, "Bunny waited. And waited. And waited."),
                   ("Hmm. Why isn't it growing? I want my flower right now!", B, "Why isn't it growing? I want my flower now!")], pad=0.8),
    Scene(s_advice, [("It's still just soil, Squirrel.", B, "It's still just soil, Squirrel."),
                     ("Seeds can't grow in one minute, Bunny. They need time, water, and sunshine.", S, "Seeds need time, water, and sunshine."),
                     ("Let's take care of it together, a little bit every day.", S, "Let's take care of it together, every day.")], pad=1.0),
    Scene(s_water, [("So every morning, Bunny gave the seed a drink of water.", N, "Every morning, Bunny gave the seed some water."),
                    ("Day one. Day two. Day three. The sun shone warm and bright.", N, "Day one, day two, day three. The sun shone bright.")], pad=0.8, min_dur=8.0),
    Scene(s_rain, [("One day, a rain cloud came by and gave the seed a big drink too.", N, "One day, a rain cloud gave the seed a drink too."),
                   ("Thank you, cloud! You're helping my seed!", B, "Thank you, cloud! You're helping my seed!")], pad=0.8),
    Scene(s_sprout, [("And then, one morning, Bunny saw something tiny and green.", N, "Then one morning, Bunny saw something tiny and green."),
                     ("A sprout! My seed is growing! Hooray!", B, "A sprout! My seed is growing! Hooray!")], pad=1.0),
    Scene(s_grow, [("Bunny kept watering, day after day. The little sprout grew taller, and taller, and taller.", N, "Day after day, the sprout grew taller and taller."),
                   ("Bunny didn't rush it anymore. Bunny just kept caring for it, with a happy heart.", N, "Bunny didn't rush it. Bunny kept caring for it.")], pad=1.0, min_dur=10.0),
    Scene(s_bloom, [("Then one bright morning, the bud opened wide. It was a big, beautiful sunflower, taller than Bunny!", N, "The bud opened. A big, beautiful sunflower!"),
                    ("Wow! It was worth the wait!", B, "Wow! It was worth the wait!")], pad=1.0),
    Scene(s_moral, [("Bunny learned that good things take time.", N, "Good things take time."),
                    ("When we are patient, and keep on caring, wonderful things can grow.", N, "When we're patient and keep caring, wonderful things grow.")], pad=1.0),
    Scene(s_share, [("And the best part? The sunflower made lots of new seeds.", N, "The sunflower made lots of new seeds!"),
                    ("Let's plant them together, Squirrel. Enough for all our friends!", B, "Let's plant them together. Enough for all our friends!")], pad=1.0),
    Scene(s_end, [("The end.", N, None)], pad=2.6),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [sc.t0 + min(4.5, sc.dur - 0.4) for sc in scenes]
        print(still(scenes, W, H, st, ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Bunnys_Little_Seed_Patience_Story_EN.mp4'), bpm=92, seed=58, key=60, mood='calm')
