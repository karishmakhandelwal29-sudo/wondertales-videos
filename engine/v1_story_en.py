import sys, math
sys.path.insert(0, '/home/claude/engine')
from wt import *

W, H = 1920, 1080
GROUND = H * 0.82

def meadow(ctx, W, H, T, tree_x=1450, fruit=False):
    sky(ctx, W, H)
    sun(ctx, 230, 190, 85, T)
    cloud(ctx, (500 + T * 18) % (W + 400) - 200, 170, 70)
    cloud(ctx, (1300 + T * 12) % (W + 400) - 200, 260, 55)
    hills(ctx, W, H, H * 0.68)
    tree(ctx, tree_x, GROUND + 10, 330, fruit)
    for i, (fx, col) in enumerate([(120, 'ff8fab'), (380, 'ffd23f'), (900, 'bde0fe'), (1120, 'ff8fab'), (1780, 'cdb4db')]):
        flower(ctx, fx, H - 40, 34, col, T)

def hop(t, speed=2.2, h=60):
    return -abs(math.sin(t * math.pi * speed)) * h

def s_title(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    k = appear(t, 0.2, 0.7)
    ctx.save(); ctx.translate(W / 2, H * 0.33); ctx.scale(k, k)
    text(ctx, "Bunny Shares", 0, -60, 130, hexc('ffffff'))
    text(ctx, "the Apple", 0, 90, 130, hexc('ffd23f'))
    ctx.restore()
    bunny(ctx, W * 0.42, GROUND + hop(t, 1.2, 40), 300, T)
    apple(ctx, W * 0.6, GROUND - 60 + math.sin(t * 3) * 10, 60)
    text(ctx, "WonderTales Kids", W / 2, H * 0.06, 44, hexc('ffffff'))

def s_intro(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    x = lerp(-150, W * 0.45, ease(t / 4.5))
    bunny(ctx, x, GROUND + hop(t), 300, T, talk=0)

def s_find(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    bunny(ctx, W * 0.55, GROUND, 300, T)
    k = appear(t, 2.0, 0.6)
    if k > 0:
        apple(ctx, 1330, GROUND - 50, 55 * k)
        for i in range(4):
            a = t * 2 + i * 1.6
            sparkle(ctx, 1330 + math.cos(a) * 110, GROUND - 60 + math.sin(a) * 80, 22 * k, 0.5 + 0.5 * math.sin(t * 6 + i))

def s_mine(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    bunny(ctx, W * 0.45, GROUND, 320, T, talk=talk_level(sc, t))
    apple(ctx, W * 0.45 + 110, GROUND - 150 + math.sin(t * 4) * 6, 55)

def s_squirrel(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    bunny(ctx, W * 0.32, GROUND, 320, T)
    apple(ctx, W * 0.32 + 110, GROUND - 150, 55)
    sx = lerp(W + 200, W * 0.66, ease(t / 2.5))
    squirrel(ctx, sx, GROUND, 300, T, mood='sad', talk=talk_level(sc, t) if t > 3 else 0, face=-1)

def s_think(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    bunny(ctx, W * 0.32, GROUND, 320, T, mood='think')
    apple(ctx, W * 0.32 + 110, GROUND - 150, 55)
    think_dots(ctx, W * 0.32 + 130, GROUND - 380, 60, t)
    squirrel(ctx, W * 0.66, GROUND, 300, T, mood='sad', face=-1)

def s_share(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    bunny(ctx, W * 0.32, GROUND, 320, T, talk=talk_level(sc, t))
    split = ease((t - 3.0) / 1.0)
    ax = lerp(W * 0.32 + 110, W * 0.49, ease((t - 2.5) / 0.8)) if t > 2.5 else W * 0.32 + 110
    ay = GROUND - 150
    if split <= 0:
        apple(ctx, ax, ay, 55)
    else:
        apple(ctx, ax - 70 * split, ay, 55, half=-1)
        apple(ctx, ax + 70 * split, ay, 55, half=1)
    happy = t > 4.0
    squirrel(ctx, W * 0.66, GROUND + (hop(t, 2, 30) if happy else 0), 300, T, mood='happy' if happy else 'sad', face=-1)

def s_eat(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T, tree_x=W * 0.5)
    bunny(ctx, W * 0.38, GROUND, 300, T, talk=0.3 * abs(math.sin(t * 5)) if t < 4 else 0)
    apple(ctx, W * 0.38 + 100, GROUND - 140, 50, half=1)
    squirrel(ctx, W * 0.62, GROUND, 280, T, talk=0.3 * abs(math.sin(t * 5 + 1)) if t < 4 else 0, face=-1)
    apple(ctx, W * 0.62 - 90, GROUND - 130, 50, half=-1)
    for i in range(3):
        a = clamp((t - 1 - i * 0.8) / 2.5)
        if 0 < a < 1: heart(ctx, W * 0.5 + (i - 1) * 160, GROUND - 520 - a * 220, 55, a=min(1, (1 - a) * 2))

def s_nuts(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    bunny(ctx, W * 0.36, GROUND + hop(t, 1.5, 25), 300, T)
    squirrel(ctx, W * 0.6, GROUND, 280, T, face=-1)
    for i in range(5):
        k = appear(t, 2.5 + i * 0.3, 0.5)
        if k > 0: nut(ctx, W * 0.43 + i * 60, GROUND - 25 - (i % 2) * 40, 30 * k)

def s_moral(ctx, W, H, t, sc, T):
    meadow(ctx, W, H, T)
    bunny(ctx, W * 0.3, GROUND + hop(t, 1.6, 40), 280, T, talk=talk_level(sc, t))
    squirrel(ctx, W * 0.7, GROUND + hop(t + 0.3, 1.6, 40), 270, T, face=-1)
    k = appear(t, 0.3, 0.7)
    ctx.save(); ctx.translate(W / 2, H * 0.3); ctx.scale(k, k)
    text(ctx, "When we share,", 0, -55, 100, hexc('ffffff'))
    text(ctx, "everyone smiles!", 0, 70, 100, hexc('ffd23f'))
    ctx.restore()
    for i in range(6):
        star(ctx, W / 2 + math.cos(t + i) * 600, H * 0.3 + math.sin(t * 1.3 + i) * 200, 22, rot=t)

def s_end(ctx, W, H, t, sc, T):
    sky(ctx, W, H, 'ffafcc', 'ffe5ec')
    for i in range(14):
        star(ctx, (i * 197) % W, (i * 131 + t * 40) % H, 18 + (i % 3) * 8, ['ffd23f', 'ffffff', 'bde0fe'][i % 3], rot=t + i)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, H * 0.4); ctx.scale(k, k)
    text(ctx, "The End", 0, -40, 150, hexc('ffffff'))
    text(ctx, "More stories every day on WonderTales Kids!", 0, 110, 50, hexc('3b2a4a'), outline=None)
    ctx.restore()
    bunny(ctx, W * 0.42, H * 0.92, 220, T); squirrel(ctx, W * 0.58, H * 0.92, 210, T, face=-1)

C = lambda s: s
scenes = [
    Scene(s_title, [("Bunny Shares the Apple.", 'en', None)], pad=1.6, min_dur=4.0),
    Scene(s_intro, [("In a sunny green meadow, there lived a little rabbit named Bunny.", 'en', "In a sunny green meadow lived a little rabbit named Bunny."),
                    ("Bunny loved to hop, hop, hop, all day long!", 'en', "Bunny loved to hop, hop, hop all day long!")]),
    Scene(s_find, [("One morning, Bunny saw something shiny under a big tree.", 'en', "One morning, Bunny saw something shiny under a big tree."),
                   ("It was a big, red, juicy apple!", 'en', "It was a big, red, juicy apple!")], sfx=[(2.0, chime())]),
    Scene(s_mine, [("Yummy! said Bunny. This apple is all mine!", 'en', "\"Yummy!\" said Bunny. \"This apple is all mine!\"")]),
    Scene(s_squirrel, [("Just then, Bunny's friend Squirrel came by.", 'en', "Just then, Bunny's friend Squirrel came by."),
                       ("Squirrel looked very hungry. I could not find any food today, said Squirrel sadly.", 'en', "\"I could not find any food today,\" said Squirrel sadly.")]),
    Scene(s_think, [("Bunny looked at the apple. Then Bunny looked at Squirrel.", 'en', "Bunny looked at the apple. Then Bunny looked at Squirrel."),
                    ("Bunny thought, and thought, and thought.", 'en', "Bunny thought, and thought, and thought...")], pad=1.0),
    Scene(s_share, [("Then Bunny smiled. Let's share it! said Bunny.", 'en', "Then Bunny smiled. \"Let's share it!\""),
                    ("Bunny broke the apple into two halves.", 'en', "Bunny broke the apple into two halves.")], pad=1.2, sfx=[(3.0, chime(0.6, 990))]),
    Scene(s_eat, [("Squirrel was so happy! The two friends sat under the tree and ate the apple together.", 'en', "The two friends ate the apple together under the tree."),
                  ("And guess what? It tasted even sweeter, because they shared it.", 'en', "It tasted even sweeter, because they shared it!")]),
    Scene(s_nuts, [("The very next day, Squirrel found lots and lots of nuts.", 'en', "The very next day, Squirrel found lots and lots of nuts."),
                   ("And Squirrel shared them with Bunny!", 'en', "And Squirrel shared them with Bunny!")], pad=1.0),
    Scene(s_moral, [("Remember, friends. When we share, everyone smiles!", 'en', None)], pad=1.5),
    Scene(s_end, [("The end! See you tomorrow for another WonderTale!", 'en', None)], pad=2.5),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        print(still(scenes, W, H, [2.5, sum(s.dur for s in scenes[:3]) + 3, sum(s.dur for s in scenes[:5]) + 4, sum(s.dur for s in scenes[:7]) + 5, sum(s.dur for s in scenes[:8]) + 2.5, total - 2], '/home/claude/out/st_v1'))
    else:
        render(scenes, track, total, W, H, '/home/claude/out/WonderTales_Bunny_Shares_the_Apple_EN.mp4', bpm=96, seed=3, key=60)
