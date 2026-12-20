import sys, math
sys.path.insert(0, '/home/claude/engine')
import wt
from wt import *

W, H = 1920, 1080
GROUND = H * 0.84
FY = H * 0.80
FS = 88
BPM = 92
BAR = 60 / BPM * 4

VERSES = [
    ("title", [("छोटी तितली! चलो, साथ में गाएं!", "Chhoti Titli! Chalo, saath mein gaayein!")]),
    ("v1", [("छोटी तितली, उड़ती जाए,", "Chhoti titli, udti jaaye,"),
            ("लाल फूल पे, बैठ के गाए।", "Laal phool pe, baith ke gaaye."),
            ("पीली, नीली, हरी, गुलाबी,", "Peeli, neeli, hari, gulaabi,"),
            ("तितली रानी, सबसे प्यारी!", "Titli rani, sabse pyaari!")]),
    ("v2", [("हवा चली तो, तितली डोली,", "Hawa chali toh, titli doli,"),
            ("फूलों से वो, हँस के बोली।", "Phoolon se woh, hans ke boli."),
            ("सूरज चमका, हुई सुबह,", "Suraj chamka, hui subah,"),
            ("तितली बोली, वाह जी वाह!", "Titli boli, \"Waah ji waah!\"")]),
    ("v3", [("रेड फूल! येलो फूल!", "RED phool! YELLOW phool!"),
            ("ब्लू फूल! पिंक फूल!", "BLUE phool! PINK phool!"),
            ("तितली को सब, लगते कूल!", "Titli ko sab lagte cool!")]),
    ("v4", [("शाम हुई तो, तितली सोई,", "Shaam hui toh, titli soyi,"),
            ("फूल की गोद में, चुपके से खोई।", "Phool ki god mein, chupke se khoyi."),
            ("कल फिर मिलना, तितली रानी,", "Kal phir milna, titli rani,"),
            ("खत्म हुई, हमारी कहानी!", "Khatam hui hamari kahaani!")]),
]

def meadow(ctx, T, night=0.0):
    if night > 0:
        sky(ctx, W, H, '1d1b3a', '4a3f7a')
    else:
        sky(ctx, W, H, '8ed2f7', 'e2f5ff')
    hills(ctx, W, H, H * 0.7, ('8fd16a', '6fbf4a') if night == 0 else ('4f7d5c', '3d6b4a'))

FL = [(260, 'e63946'), (620, 'ffd23f'), (980, '3a86ff'), (1340, 'ff8fab'), (1680, '9d4edd')]

def flowers(ctx, T, scale=1.0, sel=None):
    for i, (x, c) in enumerate(FL):
        s = FS * scale * (1.25 if sel == i else 1)
        flower(ctx, x, FY, s, c, T)

def s_title(ctx, W_, H_, t, sc, T):
    meadow(ctx, T); sun(ctx, 1700, 170, 80, T)
    flowers(ctx, T)
    k = appear(t, 0.2, 0.7)
    ctx.save(); ctx.translate(W / 2, H * 0.3); ctx.scale(k, k)
    text(ctx, "Chhoti Titli", 0, 0, 150, hexc('ff5d8f'))
    text(ctx, "a WonderTales rhyme", 0, 120, 52, hexc('3b2a4a'), outline=None)
    ctx.restore()
    butterfly(ctx, W / 2 + math.sin(T * 1.3) * 500, H * 0.55 + math.sin(T * 2.6) * 60, 70, T)

def s_v1(ctx, W_, H_, t, sc, T):
    meadow(ctx, T); sun(ctx, 1700, 170, 80, T)
    li = line_index(sc, t)
    flowers(ctx, T, sel=0 if li == 1 else None)
    if li <= 0:
        bx, by = lerp(-100, W * 0.5, ease(t / 3)), H * 0.4 + math.sin(T * 2.5) * 70
    elif li == 1:
        bx, by = lerp(W * 0.5, FL[0][0], ease((t - sc.caps[1][0]) / 1.2)), lerp(H * 0.4, FY - FS * 1.25 * 1.4 - 45, ease((t - sc.caps[1][0]) / 1.2))
    else:
        bx, by = FL[0][0] + math.sin(T * 1.5) * 400 + 400, H * 0.45 + math.sin(T * 3) * 60
    butterfly(ctx, bx, by, 75, T)
    if li == 2:
        lt = t - sc.caps[2][0]; d = sc.caps[2][1] - sc.caps[2][0]
        cols = [('Peeli', 'ffd23f'), ('Neeli', '3a86ff'), ('Hari', '52b043'), ('Gulaabi', 'ff8fab')]
        for i, (nm, c) in enumerate(cols):
            a = appear(lt, i * d / 4, 0.35)
            if a > 0.01:
                circle(ctx, 360 + i * 400, 330, 95 * a, hexc(c))
                text(ctx, nm, 360 + i * 400, 470, 54 * a, hexc(c))
    if li == 3:
        for i in range(5):
            heart(ctx, bx + math.cos(T * 2 + i * 1.25) * 140, by + math.sin(T * 2 + i * 1.25) * 110, 26)

def s_v2(ctx, W_, H_, t, sc, T):
    meadow(ctx, T)
    li = line_index(sc, t)
    sy = lerp(520, 170, ease((t - sc.caps[2][0]) / 1.5)) if li >= 2 else 520
    sun(ctx, 1650, sy, 90, T)
    if li < 2:
        ctx.save(); ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0.3, 0.3, 0.5, 0.18); ctx.fill(); ctx.restore()
    # wind lines
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(10)
    for i in range(6):
        x = (T * 500 + i * 360) % (W + 400) - 200; y = 200 + i * 90
        ctx.set_source_rgba(1, 1, 1, 0.7); ctx.new_path(); ctx.move_to(x, y)
        ctx.curve_to(x + 80, y - 30, x + 160, y + 30, x + 260, y); ctx.stroke()
    for i, (x, c) in enumerate(FL):
        ctx.save(); ctx.translate(x, FY); ctx.rotate(math.sin(T * 3 + i) * 0.08); flower(ctx, 0, 0, FS, c, T); ctx.restore()
    bx = W * 0.45 + math.sin(T * 2.2) * 250; by = H * 0.42 + math.sin(T * 4.4) * 50
    ctx.save(); ctx.translate(bx, by); ctx.rotate(math.sin(T * 2.2) * 0.35); butterfly(ctx, 0, 0, 80, T); ctx.restore()
    if li == 3:
        a = appear(t, sc.caps[3][0], 0.4)
        text(ctx, "Waah ji waah!", bx, by - 160, 70 * a, hexc('ffd23f'))

def s_v3(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'fff1d6', 'ffe5ec')
    names = [('RED', 'e63946'), ('YELLOW', 'ffd23f'), ('BLUE', '3a86ff'), ('PINK', 'ff8fab')]
    starts = []
    if len(sc.caps) >= 2:
        a0, b0, _ = sc.caps[0]; a1, b1, _ = sc.caps[1]
        starts = [a0, a0 + (b0 - a0) / 2, a1, a1 + (b1 - a1) / 2]
    for i, (nm, c) in enumerate(names):
        a = appear(t, starts[i] if starts else i, 0.45)
        if a > 0.01:
            x = 300 + i * 440
            flower(ctx, x, 690, 120 * a, c, T)
            text(ctx, nm, x, 770, 72 * a, hexc(c))
    li = line_index(sc, t)
    bx = W / 2 + math.sin(T * 1.6) * 650; by = 230 + math.sin(T * 3.2) * 50
    butterfly(ctx, bx, by, 80, T)
    if li == 2:
        k = appear(t, sc.caps[2][0], 0.5)
        ctx.save(); ctx.translate(W / 2, 330); ctx.scale(k, k)
        text(ctx, "SO COOL!", 0, 0, 120, hexc('9d4edd')); ctx.restore()
        for i in range(8):
            star(ctx, W / 2 + math.cos(T * 2 + i) * 420, 330 + math.sin(T * 2 + i) * 140, 24, rot=T)

def s_v4(ctx, W_, H_, t, sc, T):
    k = ease(t / 3)
    sky(ctx, W, H, '%02x%02x%02x' % tuple(int(255 * lerp(a, b, k)) for a, b in zip(hexc('ffb38a')[:3], hexc('1d1b3a')[:3])),
        '%02x%02x%02x' % tuple(int(255 * lerp(a, b, k)) for a, b in zip(hexc('ffe1a8')[:3], hexc('4a3f7a')[:3])))
    for i in range(22):
        tw = 0.5 + 0.5 * math.sin(T * 3 + i)
        if k > 0.3: star(ctx, (i * 211 + 50) % W, (i * 97 + 40) % (H * 0.55), 8 + 6 * tw, 'fff3b0', rot=i)
    # moon
    mk = ease((t - 1.0) / 2)
    circle(ctx, 1650, lerp(700, 190, mk), 85, hexc('fff3b0'))
    circle(ctx, 1690, lerp(700, 190, mk) - 20, 75, hexc('1d1b3a', mk * 0.0 + 0.0), False)
    hills(ctx, W, H, H * 0.7, ('4f7d5c', '3d6b4a'))
    for i, (x, c) in enumerate(FL):
        flower(ctx, x, FY, FS, c, T * 0.3)
    li = line_index(sc, t)
    rest = (FL[0][0] + FL[1][0]) / 2 + 180
    tx, ty = FL[1][0], FY - FS * 1.4 - 45
    if li <= 0:
        bx, by = lerp(W * 0.5, tx, ease(t / 2.5)), lerp(H * 0.35, ty, ease(t / 2.5))
    else:
        bx, by = tx, ty
    butterfly(ctx, bx, by, 60 if li >= 1 else 70, T * (0.15 if li >= 1 else 1))
    if li >= 1:
        for i in range(3):
            p = ((T * 0.6) + i / 3) % 1
            text(ctx, "z", bx + 60 + p * 120, by - 60 - p * 160, 40 + p * 40, hexc('ffffff', 1 - p), outline=None)

def s_end(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, 'ffafcc', 'ffe5ec')
    for i in range(14):
        star(ctx, (i * 197) % W, (i * 131 + t * 40) % H, 18 + (i % 3) * 8, ['ffd23f', 'ffffff', 'bde0fe'][i % 3], rot=t + i)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, H * 0.4); ctx.scale(k, k)
    text(ctx, "Shabaash!", 0, -40, 150, hexc('ffffff'))
    text(ctx, "Ek aur rhyme kal, WonderTales Kids par!", 0, 110, 50, hexc('3b2a4a'), outline=None)
    ctx.restore()
    butterfly(ctx, W / 2 + math.sin(T) * 300, H * 0.8, 70, T)

def line_index(sc, t):
    li = -1
    for i, (a, b, c) in enumerate(sc.caps):
        if t >= a - 0.1: li = i
    return li

DRAW = {'title': s_title, 'v1': s_v1, 'v2': s_v2, 'v3': s_v3, 'v4': s_v4}

def build_rhyme():
    """lay each line on a bar grid so the rhyme keeps the beat"""
    scenes = []; clips = []; t = 0.0
    for key, lines in VERSES:
        sc = Scene(DRAW[key]); sc.t0 = t; sc.caps = []; sc.env = []
        cur = BAR * (1 if key == 'title' else 0.5)
        for (hi, cap) in lines:
            a = tts(hi, 'hi', speed=1.05); d = len(a) / SR
            clips.append((t + cur, a)); sc.caps.append((cur, cur + d, cap)); sc.env.append((cur, envelope(a)))
            slot = BAR if d < BAR * 0.92 else BAR * 1.5 if d < BAR * 1.4 else BAR * 2
            cur += slot
        sc.dur = cur + (BAR * 0.5 if key != 'title' else 0); t += sc.dur
        scenes.append(sc)
    end = Scene(s_end); end.t0 = t; end.caps = []; end.env = []
    a = tts("शाबाश! कल फिर मिलेंगे, एक नई राइम के साथ!", 'hi'); d = len(a) / SR
    clips.append((t + 0.4, a)); end.caps.append((0.4, 0.4 + d, "Shabaash! Kal phir milenge, ek nayi rhyme ke saath!")); end.env.append((0.4, envelope(a)))
    end.dur = 0.4 + d + 2.0; t += end.dur; scenes.append(end)
    track = np.zeros(int((t + 1) * SR), dtype=np.float32)
    for t0, a in clips:
        i = int(t0 * SR); track[i:i + len(a)] += a
    return scenes, track[:int(t * SR)], t

if __name__ == '__main__':
    scenes, track, total = build_rhyme()
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = []
        for sc in scenes:
            for (a, b, c) in sc.caps[:4]: st.append(sc.t0 + (a + b) / 2)
        print(still(scenes, W, H, st, '/home/claude/out/st_v4'))
    else:
        render(scenes, track, total, W, H, '/home/claude/out/WonderTales_Chhoti_Titli_Rhyme_Hinglish.mp4', bpm=BPM, seed=21, key=60, mood='calm')
