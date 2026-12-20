import sys, math
sys.path.insert(0, '/home/claude/engine')
from wt import *

W, H = 1080, 1920
BG = [('ffafcc', 'ffe5ec'), ('ffd6a5', 'fff1d6'), ('caffbf', 'eefee9'), ('a0c4ff', 'e3edff'), ('bdb2ff', 'ece8ff')]
FRUITS = [
    (1, apple, 'एक सेब!', 'Ek seb!', 'One apple!', 85),
    (2, lambda c, x, y, r: banana(c, x, y, r, 0.2), 'दो केले!', 'Do kele!', 'Two bananas!', 115),
    (3, orange, 'तीन संतरे!', 'Teen santre!', 'Three oranges!', 80),
    (4, strawberry, 'चार स्ट्रॉबेरी!', 'Chaar strawberry!', 'Four strawberries!', 70),
    (5, grapes, 'पांच अंगूर के गुच्छे!', 'Paanch angoor!', 'Five bunches of grapes!', 80),
]

def positions(n):
    rows = {1: [1], 2: [2], 3: [3], 4: [2, 2], 5: [3, 2]}[n]
    pts = []
    for ri, cnt in enumerate(rows):
        for i in range(cnt):
            pts.append((W / 2 + (i - (cnt - 1) / 2) * 290, 900 + ri * 290 - (len(rows) - 1) * 145))
    return pts

def bg(ctx, i, T):
    a, b = BG[i % len(BG)]
    sky(ctx, W, H, a, b)
    for j in range(10):
        star(ctx, (j * 233 + 60) % W, (j * 177 + 120) % (H * 0.6), 14, 'ffffff', rot=T * 0.5 + j)

def s_intro(ctx, W_, H_, t, sc, T):
    bg(ctx, 0, T)
    rrect(ctx, W / 2 - 260, 80, 520, 90, 45); fill(ctx, hexc('8e44ad'), OUT, 5)
    text(ctx, "GINTI TIME!", W / 2, 125, 50, hexc('ffffff'), outline=None)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 450); ctx.scale(k, k)
    text(ctx, "Chalo fruits", 0, -60, 110, hexc('ffffff'))
    text(ctx, "ginte hain!", 0, 70, 110, hexc('ff5d8f'))
    ctx.restore()
    for i, f in enumerate([apple, orange, strawberry]):
        f(ctx, 260 + i * 280, 850 + math.sin(T * 3 + i) * 20, 75)
    squirrel(ctx, W / 2, 1380, 380, T, talk=talk_level(sc, t))

def make_count(idx):
    n, fn, _, _, _, r = FRUITS[idx]
    def draw(ctx, W_, H_, t, sc, T):
        bg(ctx, idx, T)
        k = appear(t, 0.1, 0.5)
        ctx.save(); ctx.translate(W / 2, 360); ctx.scale(k, k)
        circle(ctx, 0, 0, 170, hexc('ffffff'))
        text(ctx, str(n), 0, -10, 230, hexc(['e63946', 'fb8500', 'ff9f1c', 'e63946', '8e44ad'][idx]))
        ctx.restore()
        for j, (x, y) in enumerate(positions(n)):
            a = appear(t, 0.4 + j * 0.35, 0.45)
            if a > 0.01:
                bob = math.sin(T * 3 + j) * 10
                fn(ctx, x, y + bob, r * a)
                if t > 0.4 + j * 0.35 + 0.2:
                    text(ctx, str(j + 1), x + r * 0.9, y - r * 1.0, 54, hexc('ffffff'))
    return draw

def s_recount(ctx, W_, H_, t, sc, T):
    bg(ctx, 2, T)
    k = appear(t, 0.1, 0.5)
    ctx.save(); ctx.translate(W / 2, 260); ctx.scale(k, k)
    text(ctx, "Shabaash!", 0, 0, 120, hexc('ffd23f')); ctx.restore()
    hl = -1
    for (a, b, _c) in sc.caps[1:3]:
        if a <= t <= b: hl = min(4, int((t - a) / (b - a) * 5))
    for i in range(5):
        x = 140 + i * 200; y = 620
        big = 1.25 if i == hl else 1.0
        circle(ctx, x, y, 80 * big, hexc('ffffff'))
        text(ctx, str(i + 1), x, y - 6, 100 * big, hexc(['e63946', 'fb8500', 'ff9f1c', '52b043', '8e44ad'][i]))
    fruits = [apple, lambda c, x, y, r: banana(c, x, y, r, 0.2), orange, strawberry, grapes]
    for i, f in enumerate(fruits):
        f(ctx, 140 + i * 200, 860 + (math.sin(T * 6) * 15 if i == hl else 0), 60)
    bunny(ctx, W * 0.35, 1380, 330, T, talk=talk_level(sc, t))
    squirrel(ctx, W * 0.68, 1380, 300, T, face=-1)

def s_end(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'ffafcc', 'ffe5ec')
    for i in range(16):
        star(ctx, (i * 197) % W, (i * 151 + t * 60) % H, 20 + (i % 3) * 8, ['ffd23f', 'ffffff', 'bde0fe'][i % 3], rot=t + i)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 600); ctx.scale(k, k)
    text(ctx, "Bye bye!", 0, -50, 130, hexc('ffffff'))
    text(ctx, "Kal phir milenge!", 0, 90, 80, hexc('ff5d8f'))
    ctx.restore()
    bunny(ctx, W * 0.38, 1380, 340, T); squirrel(ctx, W * 0.65, 1380, 310, T, face=-1)

scenes = [Scene(s_intro, [("चलो बच्चों! आज हम फ्रूट्स गिनेंगे!", 'hi', "Chalo bachchon! Aaj hum fruits ginenge!")], pad=0.6)]
for i, (n, fn, hi, hi_cap, en, r) in enumerate(FRUITS):
    scenes.append(Scene(make_count(i), [(hi, 'hi', hi_cap), (en, 'en', en)], pad=0.5, min_dur=0.6 + n * 0.35 + 1.2,
                        sfx=[(0.4 + j * 0.35, chime(0.35, 1100 + j * 120)) for j in range(n)]))
scenes += [
    Scene(s_recount, [("शाबाश! अब फिर से गिनते हैं!", 'hi', "Shabaash! Ab phir se ginte hain!"),
                      ("एक, दो, तीन, चार, पांच!", 'hi', "Ek, do, teen, chaar, paanch!"),
                      ("One, two, three, four, five!", 'en', "One, two, three, four, five!")], pad=0.8),
    Scene(s_end, [("बहुत बढ़िया! कल फिर मिलेंगे! बाय बाय!", 'hi', "Bahut badhiya! Kal phir milenge! Bye bye!")], pad=1.6),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [scenes[i].t0 + min(3.2, scenes[i].dur - 0.3) for i in range(len(scenes))]
        print(still(scenes, W, H, st, '/home/claude/out/st_v3', vertical=True))
    else:
        render(scenes, track, total, W, H, '/home/claude/out/WonderTales_Fruits_Ginti_1_to_5_Short_Hinglish.mp4', bpm=108, seed=11, key=64, vertical=True)
