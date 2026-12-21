# WonderTales Kids - "Slow and Steady: Tortoise and Bunny" (Aesop's Tortoise & Hare retold in our own words)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1920, 1080
GROUND = H * 0.78
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-21')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/d746b7e6-c812-5ec5-b9be-85e2a266b657/scratchpad/st/race'

def land(ctx, T, scroll=0.0, flags=False, fx=1650):
    sky(ctx, W, H, '8ecae6', 'e0f4ff')
    sun(ctx, 1700, 150, 70, T)
    cloud(ctx, (300 + T * 15) % (W + 400) - 200, 150, 60)
    cloud(ctx, (1100 + T * 10) % (W + 400) - 200, 240, 45)
    hills(ctx, W, H, H * 0.58, ('a7d977', '86c45c'))
    for i in range(5):
        bx = (i * 520 - scroll) % (W + 400) - 200
        bush(ctx, bx, H * 0.66, 70, berries=(i % 2 == 0))
    path_road(ctx, W, H, GROUND - 40)
    if flags:
        tree(ctx, fx + 170, GROUND - 40, 230)
        finish_flags(ctx, fx, GROUND + 10, 300, T)
    for i, (x, c) in enumerate([(80, 'ff8fab'), (600, 'cdb4db'), (1250, 'ffd23f'), (1850, 'bde0fe')]):
        flower(ctx, (x - scroll * 1.3) % (W + 100) - 50, H - 25, 30, c, T)

def hop(t, sp=2.4, h=50): return -abs(math.sin(t * math.pi * sp)) * h

def s_title(ctx, W_, H_, t, sc, T):
    land(ctx, T, flags=True)
    k = appear(t, 0.2, 0.7)
    ctx.save(); ctx.translate(W / 2, H * 0.27); ctx.scale(k, k)
    text(ctx, "Slow and Steady", 0, -55, 120, hexc('ffffff'))
    text(ctx, "Tortoise and Bunny", 0, 75, 90, hexc('ffd23f'))
    ctx.restore()
    text(ctx, "WonderTales Kids", W / 2, 50, 40, hexc('ffffff'))
    tortoise(ctx, W * 0.38, GROUND + 20, 300, T)
    bunny(ctx, W * 0.62, GROUND + 20 + hop(t, 1.2, 35), 280, T, face=-1)

def s_bunny(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    x = lerp(-150, W * 0.55, ease(t / 2.5))
    bunny(ctx, x, GROUND + 20 + (hop(t) if t < 2.6 else 0), 290, T, talk=talk_level(sc, t))
    for i in range(3):
        a = clamp((t - 0.5 - i * 0.4) / 1.5)
        if 0 < a < 1: star(ctx, x - 160 - i * 70, GROUND - 120 - i * 30, 20 * (1 - a), 'ffd23f', rot=t * 4)

def s_tort(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    tx = lerp(W * 0.15, W * 0.35, clamp(t / 8))
    tortoise(ctx, tx, GROUND + 20, 290, T, walk=t, talk=talk_level(sc, t) if t > 4.5 else 0)
    bunny(ctx, W * 0.72, GROUND + 20, 280, T, face=-1, talk=talk_level(sc, t) if t < 4.5 else 0)

def s_invite(ctx, W_, H_, t, sc, T):
    land(ctx, T, flags=True, fx=1500)
    tortoise(ctx, W * 0.3, GROUND + 20, 290, T, talk=talk_level(sc, t))
    bunny(ctx, W * 0.55, GROUND + 20 + (hop(t, 2, 40) if t > 3.5 else 0), 280, T, face=-1)
    if t > 1.5:
        k = appear(t, 1.5, 0.5)
        ctx.save(); ctx.translate(1670, GROUND - 500); ctx.scale(k, k)
        text(ctx, "Big Oak", 0, 0, 50, hexc('ffffff')); ctx.restore()

def s_go(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    squirrel(ctx, W * 0.5, GROUND - 10, 230, T, talk=talk_level(sc, t))
    tortoise(ctx, W * 0.2 + max(0, t - 2.8) * 20, GROUND + 40, 260, T, walk=max(0, t - 2.8))
    bx = W * 0.75 + max(0, t - 2.8) ** 1.6 * 260
    bunny(ctx, bx, GROUND + 40 + (hop(t, 3, 50) if t > 2.8 else 0), 250, T)
    for i, w in enumerate(["Ready", "Set", "GO!"]):
        if 0.3 + i * 0.9 < t < 0.3 + (i + 1) * 0.9 + (1.5 if i == 2 else 0):
            k = appear(t, 0.3 + i * 0.9, 0.35)
            ctx.save(); ctx.translate(W / 2, H * 0.3); ctx.scale(k, k)
            text(ctx, w, 0, 0, 140, hexc(['ffd23f', 'fb8500', '52b043'][i])); ctx.restore()

def s_zoom(ctx, W_, H_, t, sc, T):
    land(ctx, T, scroll=t * 600)
    bunny(ctx, W * 0.55, GROUND + 20 + hop(t, 3, 55), 280, T)
    for i in range(4):
        y = GROUND - 120 - i * 40
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(W * 0.55 - 200 - i * 30, y); ctx.line_to(W * 0.55 - 360 - i * 40, y); ctx.stroke()

def nap_spot(ctx, T):
    sky(ctx, W, H, '8ecae6', 'e0f4ff'); sun(ctx, 1700, 150, 70, T)
    cloud(ctx, (500 + T * 15) % (W + 400) - 200, 170, 60)
    hills(ctx, W, H, H * 0.58, ('a7d977', '86c45c'))
    path_road(ctx, W, H, GROUND - 40)
    tree(ctx, 1300, GROUND - 40, 300)
    for x, c in [(200, 'ff8fab'), (700, 'ffd23f'), (1650, 'cdb4db')]: flower(ctx, x, H - 25, 30, c, T)

def zzz(ctx, x, y, t):
    for i in range(3):
        a = (t * 0.6 + i / 3) % 1
        text(ctx, "z", x + a * 80 + i * 10, y - a * 160, 40 + a * 30, hexc('ffffff', 1 - a))

def s_far(ctx, W_, H_, t, sc, T):
    nap_spot(ctx, T)
    bunny(ctx, W * 0.6, GROUND + 20, 280, T, talk=talk_level(sc, t), face=-1)
    if t > 1: think_dots(ctx, W * 0.6 - 160, GROUND - 330, 50, t)

def s_nap(ctx, W_, H_, t, sc, T):
    nap_spot(ctx, T)
    # sleeping bunny: closed eyes via blink offset trick -> draw normal then overlay lids
    ctx.save(); ctx.translate(1180, GROUND + 10); ctx.rotate(-0.08)
    bunny(ctx, 0, 0, 260, 0.05, blink_off=0.0)
    ctx.restore()
    zzz(ctx, 1240, GROUND - 260, t)
    butterfly(ctx, 600 + math.sin(t * 0.8) * 200, 450 + math.sin(t * 1.7) * 60, 40, T)

def s_steady(ctx, W_, H_, t, sc, T):
    land(ctx, T, scroll=t * 40)
    tortoise(ctx, W * 0.45, GROUND + 20, 290, T, walk=t, talk=talk_level(sc, t))
    butterfly(ctx, W * 0.45 + 250 + math.sin(t) * 60, GROUND - 330 + math.sin(t * 2) * 30, 45, T, 'bde0fe', '3a86ff')

def s_pass(ctx, W_, H_, t, sc, T):
    nap_spot(ctx, T)
    ctx.save(); ctx.translate(1180, GROUND + 10); ctx.rotate(-0.08)
    bunny(ctx, 0, 0, 260, 0.05, blink_off=0.0); ctx.restore()
    zzz(ctx, 1240, GROUND - 260, t)
    tortoise(ctx, lerp(150, 900, clamp(t / sc.dur)), GROUND + 40, 250, T, walk=t)

def s_wake(ctx, W_, H_, t, sc, T):
    nap_spot(ctx, T)
    bunny(ctx, 1180, GROUND + 10 + (hop(t, 2, 30) if t > 1.5 else 0), 270, T, talk=talk_level(sc, t), mood='think' if t < 1.5 else 'happy')
    for i in range(3):
        a = appear(t, 0.3 + i * 0.2, 0.3)
        if t < 2.5: text(ctx, "!", 1080 + i * 90, GROUND - 400, 90 * a, hexc('ffd23f'))

def s_finish(ctx, W_, H_, t, sc, T):
    land(ctx, T, flags=True, fx=1250)
    squirrel(ctx, 1600, GROUND + 20 + hop(t, 1.8, 35), 230, T, face=-1, talk=talk_level(sc, t) if t > 3 else 0)
    tx = lerp(700, 1300, clamp(t / 3.5))
    tortoise(ctx, tx, GROUND + 30, 260, T, walk=t if t < 3.5 else 0)
    bx = lerp(-200, 850, clamp((t - 1) / 3))
    bunny(ctx, bx, GROUND + 30 + hop(t, 3, 50) * (1 if t < 4 else 0), 250, T)
    if t > 3.5:
        for i in range(10):
            a = (t - 3.5) * 0.7 + i * 0.1
            star(ctx, 1250 + math.cos(i * 0.63) * a * 300, GROUND - 300 - math.sin(i * 0.63) * a * 200, 18, ['ffd23f', 'ff8fab', 'bde0fe'][i % 3], rot=t)

def s_sorry(ctx, W_, H_, t, sc, T):
    land(ctx, T, flags=True, fx=1700)
    bunny(ctx, W * 0.38, GROUND + 20, 280, T, talk=talk_level(sc, t) if t < sc.caps[0][1] + 0.3 else 0)
    tortoise(ctx, W * 0.62, GROUND + 20, 280, T, face=-1, talk=talk_level(sc, t) if t > sc.caps[0][1] + 0.3 else 0)
    if t > sc.caps[-1][0]:
        heart(ctx, W / 2, GROUND - 420 - (t - sc.caps[-1][0]) * 20, 50)

def s_moral(ctx, W_, H_, t, sc, T):
    land(ctx, T)
    k = appear(t, 0.3, 0.7)
    ctx.save(); ctx.translate(W / 2, H * 0.27); ctx.scale(k, k)
    text(ctx, "Slow and steady", 0, -55, 105, hexc('ffffff'))
    text(ctx, "keeps on going!", 0, 70, 105, hexc('ffd23f'))
    ctx.restore()
    tortoise(ctx, W * 0.33, GROUND + 20, 270, T, walk=t * 0.5)
    bunny(ctx, W * 0.55, GROUND + 20 + hop(t, 1.5, 30), 260, T, face=-1)
    squirrel(ctx, W * 0.72, GROUND + 20, 220, T, face=-1)

def s_end(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'b8e0d2', 'eaf4f4')
    for i in range(14):
        star(ctx, (i * 197) % W, (i * 131 + t * 40) % H, 18 + (i % 3) * 8, ['ffd23f', 'ffffff', 'ff8fab'][i % 3], rot=t + i)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, H * 0.36); ctx.scale(k, k)
    text(ctx, "The End", 0, -40, 150, hexc('ffffff'))
    text(ctx, "Keep going, little friends!", 0, 110, 56, hexc('3b2a4a'), outline=None)
    ctx.restore()
    tortoise(ctx, W * 0.42, H * 0.9, 230, T); bunny(ctx, W * 0.6, H * 0.9, 220, T, face=-1)

scenes = [
    Scene(s_title, [("Slow and Steady. A story of Tortoise and Bunny.", 'en', None)], pad=1.4, min_dur=4.5),
    Scene(s_bunny, [("Bunny was the fastest hopper in the whole green valley.", 'en', "Bunny was the fastest hopper in the whole green valley."),
                    ("Zip! Zoom! Look how fast I go! Bunny said.", 'en', "\"Zip! Zoom! Look how fast I go!\"")]),
    Scene(s_tort, [("One day, Bunny saw Tortoise walking along the path, one little step at a time.", 'en', "One day, Bunny saw Tortoise walking along the path, one little step at a time."),
                   ("You are sooo slow, Tortoise! Bunny giggled.", 'en', "\"You are sooo slow, Tortoise!\" Bunny giggled."),
                   ("Tortoise just smiled. Slow is okay. I always get there in the end.", 'en_m', "\"Slow is okay. I always get there in the end.\"")]),
    Scene(s_invite, [("Shall we have a friendly race? said Tortoise.", 'en_m', "\"Shall we have a friendly race?\""),
                     ("We can race to the Big Oak tree, by the pond.", 'en_m', "\"Let's race to the Big Oak tree by the pond.\""),
                     ("A race? Yes, yes! said Bunny, bouncing up and down.", 'en', "\"A race? Yes, yes!\" said Bunny.")]),
    Scene(s_go, [("Squirrel called out. Ready! Set! Go!", 'en', "Ready... Set... GO!")], pad=1.6, sfx=[(2.8, chime(0.6, 990))]),
    Scene(s_zoom, [("Bunny zoomed away, hop, hop, hop, faster than the wind!", 'en', "Bunny zoomed away, hop, hop, hop!")]),
    Scene(s_far, [("Soon, Tortoise was far, far behind.", 'en', "Soon, Tortoise was far, far behind."),
                  ("I have lots of time, said Bunny. I will just rest under this shady tree.", 'en', "\"I have lots of time. I'll rest under this shady tree.\"")]),
    Scene(s_nap, [("Bunny lay down in the cool grass, and closed both eyes.", 'en', "Bunny lay down in the cool grass..."),
                  ("And soon, Bunny was fast asleep!", 'en', "...and soon, Bunny was fast asleep!")], pad=1.2),
    Scene(s_steady, [("Meanwhile, Tortoise kept walking. Step, step, step.", 'en', "Meanwhile, Tortoise kept walking. Step, step, step."),
                     ("Tortoise did not stop. Little steps, little steps, I will keep on going.", 'en_m', "\"Little steps, little steps, I'll keep on going.\"")]),
    Scene(s_pass, [("Tortoise walked right past the sleeping Bunny, very quietly.", 'en', "Tortoise walked right past the sleeping Bunny, very quietly.")], pad=1.4),
    Scene(s_wake, [("Bunny woke up and stretched. Oh! The race!", 'en', "Bunny woke up and stretched. \"Oh! The race!\""),
                   ("Bunny hopped as fast as Bunny could.", 'en', "Bunny hopped as fast as Bunny could!")], sfx=[(0.3, chime(0.5, 1180))]),
    Scene(s_finish, [("But who was at the Big Oak tree already?", 'en', "But who reached the Big Oak tree first?"),
                     ("It was Tortoise! Hooray, Tortoise! cheered Squirrel.", 'en', "Tortoise did! \"Hooray, Tortoise!\" cheered Squirrel.")], pad=1.2, sfx=[(3.5, chime(0.8, 1320))]),
    Scene(s_sorry, [("Bunny said, I am sorry I laughed at you. You never gave up. Well done!", 'en', "\"I'm sorry I laughed at you. You never gave up. Well done!\""),
                    ("Thank you, Bunny, said Tortoise. You are very fast. Let's be friends!", 'en_m', "\"Thank you, Bunny. You are very fast. Let's be friends!\"")]),
    Scene(s_moral, [("Remember, friends. Slow and steady keeps on going. Never give up, and be kind to everyone!", 'en', "Never give up, and be kind to everyone!")], pad=1.5),
    Scene(s_end, [("The end! See you next time for another WonderTale!", 'en', None)], pad=2.5),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [scenes[i].t0 + min(2.5, scenes[i].dur - 0.4) for i in range(len(scenes))]
        print(still(scenes, W, H, st, ST))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Slow_and_Steady_Tortoise_and_Bunny_EN.mp4'), bpm=92, seed=11, key=57, mood='march')
