# WonderTales Kids - Original rhyme Short "Hop, Hop, Freddie Frog!" (spoken to a beat). Words and chords written fresh.
# New character Freddie the Frog; sunset pond setting. True fact used: frogs start life as tadpoles with tails and no legs.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1080, 1920
BPM = 100
BAR = 4 * 60 / BPM
PY = 1230                      # lily pad line
PADS = [200, 540, 880]
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-22')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/0f4b7c65-6bd3-51ef-a18e-83cd8809655a/scratchpad/st/frog'

def reeds(ctx, x, y, s, T):
    for k, dx in enumerate((-0.15, 0, 0.18)):
        sw = math.sin(T * 1.5 + x + k) * s * 0.04
        ctx.set_source_rgba(*OUT); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(x + dx * s, y); ctx.curve_to(x + dx * s, y - s * 0.5, x + dx * s + sw, y - s * 0.8, x + dx * s + sw, y - s * (0.9 + k * 0.1)); ctx.stroke_preserve()
        ctx.set_source_rgba(*hexc('6a994e')); ctx.set_line_width(5); ctx.stroke()
        if k != 1:
            ellipse(ctx, x + dx * s + sw, y - s * (0.9 + k * 0.1) + s * 0.08, s * 0.035, s * 0.1, hexc('8d5a3b'), lw=3)

def pond(ctx, T, top='ffb4a2', bot='ffe5d9', water=('7ec4cf', '4a9bb0')):
    sky(ctx, W, H, top, bot)
    sun(ctx, 780, 560, 85, T, face=True)
    for x, y, s in [(200, 330, 55), (900, 260, 45)]: cloud(ctx, x + math.sin(T * 0.3) * 20, y, s)
    ctx.new_path(); ctx.move_to(0, 720); ctx.curve_to(300, 640, 700, 690, W, 650); ctx.line_to(W, 900); ctx.line_to(0, 900); ctx.close_path()
    fill(ctx, hexc('a7c957'), OUT, 4)
    ctx.rectangle(0, 860, W, H - 860); g = cairo.LinearGradient(0, 860, 0, H)
    g.add_color_stop_rgb(0, *hexc(water[0])[:3]); g.add_color_stop_rgb(1, *hexc(water[1])[:3]); ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.75); ctx.set_line_width(5)
    ctx.new_path()
    for i in range(0, W + 30, 30): ctx.line_to(i, 862 + math.sin(i * 0.03 + T * 2) * 6)
    ctx.stroke()
    for i in range(5):
        yy = 950 + i * 90; ph = (T * 0.4 + i * 0.3) % 1
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(4)
        ctx.new_path(); ctx.move_to(100 + i * 170 + ph * 60, yy); ctx.line_to(170 + i * 170 + ph * 60, yy); ctx.stroke()
    reeds(ctx, 60, 900, 360, T); reeds(ctx, 1020, 890, 300, T)

def pads(ctx, flowers=True):
    for i, x in enumerate(PADS):
        lily_pad(ctx, x, PY, 140, ('ff8fab' if i != 1 else 'ffffff') if flowers else None)

def hop_pos(t, period, seq):
    """frog hops along pad indices in seq; one hop per period. returns x, y, hop"""
    n = int(t / period); u = (t % period) / period
    a = PADS[seq[n % len(seq)]]; b = PADS[seq[(n + 1) % len(seq)]]
    if u < 0.55:
        return a, PY + 10, 0.0
    k = (u - 0.55) / 0.45
    return lerp(a, b, ease(k)), PY + 10 - math.sin(k * math.pi) * 260, math.sin(k * math.pi)

def title(ctx, t, l1, l2=None, c2='52b043', y=300, size=100):
    k = appear(t, 0.15, 0.5)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    text(ctx, l1, 0, -55 if l2 else 0, size, hexc('ffffff'))
    if l2: text(ctx, l2, 0, 65, size, hexc(c2))
    ctx.restore()

def s_title(ctx, W_, H_, t, sc, T):
    pond(ctx, T); pads(ctx)
    title(ctx, t, "Hop, Hop,", "Freddie Frog!", '52b043', 260, 110)
    text(ctx, "WonderTales Kids", W / 2, 70, 40, hexc('ffffff'))
    x, y, hp = hop_pos(t, BAR / 2, [1, 1])
    frog(ctx, PADS[1], PY + 10 - abs(math.sin(t * math.pi * 2 / BAR * 2)) * 60, 300, T, talk=talk_level(sc, t))

def s_v1(ctx, W_, H_, t, sc, T):
    pond(ctx, T); pads(ctx)
    frog(ctx, PADS[1], PY + 10, 340, T, talk=talk_level(sc, t))
    if t > sc.caps[1][0]:
        k = appear(t, sc.caps[1][0], 0.4)
        ctx.save(); ctx.translate(PADS[1] + 230, PY - 420); ctx.scale(k, k)
        text(ctx, "Ribbit!", 0, 0, 90, hexc('ffd23f')); ctx.restore()

def s_v2(ctx, W_, H_, t, sc, T):
    pond(ctx, T); pads(ctx)
    x, y, hp = hop_pos(t, BAR / 2, [1, 0, 1, 2])
    frog(ctx, x, y, 280, T, talk=talk_level(sc, t), hop=hp)
    n = int(t / (BAR / 2)) % 4
    lbl = ["LEFT!", "", "RIGHT!", ""][n]
    if lbl: text(ctx, lbl, W / 2, 330, 120, hexc('ffffff'))

def s_chorus(ctx, W_, H_, t, sc, T):
    pond(ctx, T, 'ffc8dd', 'fff0f3'); pads(ctx)
    x, y, hp = hop_pos(t, BAR / 2, [0, 1, 2, 1])
    frog(ctx, x, y, 280, T, talk=talk_level(sc, t), hop=hp)
    for i in range(4):
        ph = (t * 1.2 + i / 4) % 1
        circle(ctx, x + (i - 1.5) * 50, PY + 30 - ph * 60, 10 + i % 2 * 5, hexc('ffffff', 0.8 * (1 - ph)), False)
    title(ctx, t, "Hop, hop,", "Freddie, go!", 'ff5d8f', 300)

def s_count(ctx, W_, H_, t, sc, T):
    pond(ctx, T, 'ffd6a5', 'fff1e6'); pads(ctx, flowers=False)
    period = BAR / 2
    n = int(t / period)
    idx = min(2, max(0, n - 1)) if n >= 1 else -1
    x = PADS[idx] if idx >= 0 else PADS[0] - 160
    u = (t % period) / period
    jump = math.sin(clamp((u - 0.5) / 0.5) * math.pi) * 200 if n < 3 else 0
    for i in range(3):
        if i <= idx:
            k = appear(t, (i + 1) * period, 0.4)
            ctx.save(); ctx.translate(PADS[i], PY - 420); ctx.scale(k, k)
            circle(ctx, 0, 0, 75, hexc(['e63946', 'ffd23f', '3a86ff'][i])); text(ctx, str(i + 1), 0, 0, 90, hexc('ffffff')); ctx.restore()
    frog(ctx, x, PY + 10 - jump, 260, T, talk=talk_level(sc, t), hop=jump / 200)

def tadpole(ctx, x, y, s, t, face=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    ctx.new_path(); ctx.move_to(-s * 0.3, 0)
    for i in range(12):
        u = i / 11
        ctx.line_to(-s * 0.3 - u * s * 0.9, math.sin(t * 10 - u * 5) * s * 0.18 * u)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc('52796f')); ctx.set_line_width(s * 0.1); ctx.stroke()
    ellipse(ctx, 0, 0, s * 0.4, s * 0.32, hexc('52796f'), lw=s * 0.04)
    circle(ctx, s * 0.18, -s * 0.08, s * 0.08, hexc('ffffff'), False); circle(ctx, s * 0.2, -s * 0.08, s * 0.045, hexc('2b2033'), False)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.03); ctx.new_path(); ctx.arc(s * 0.2, s * 0.06, s * 0.08, 0.3, math.pi - 0.3); ctx.stroke()
    ctx.restore()

def underwater(ctx, T):
    sky(ctx, W, H, '90e0ef', '0077b6')
    for i in range(7):
        bx = (i * 157 + 80) % W; by = H - (T * 70 + i * 230) % (H * 0.9)
        circle(ctx, bx, by, 10 + (i % 3) * 6, hexc('ffffff', 0.5), False)
    for x in (120, 960):
        ctx.set_source_rgba(*hexc('2d6a4f')); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(x, H)
        for k in range(10): ctx.line_to(x + math.sin(T * 2 + k) * 25, H - k * 70)
        ctx.stroke()

def s_tadpole(ctx, W_, H_, t, sc, T):
    underwater(ctx, T)
    sw = sc.caps[2][0] - 0.2
    grown = t > sw
    if not grown:
        tadpole(ctx, W / 2 + math.sin(t * 1.2) * 250, 900 + math.sin(t * 2.4) * 80, 260, T, face=1 if math.cos(t * 1.2) > 0 else -1)
        title(ctx, t, "Once a", "TADPOLE!", 'ffd23f', 330)
    else:
        lt = t - sw
        k = appear(lt, 0, 0.5)
        ctx.save(); ctx.translate(W / 2, 1150); ctx.scale(k, k)
        frog(ctx, 0, 0, 340, T, talk=talk_level(sc, t), hop=abs(math.sin(lt * 4)) * 0.8); ctx.restore()
        k2 = appear(lt, 0.2, 0.5)
        ctx.save(); ctx.translate(W / 2, 330); ctx.scale(k2, k2)
        text(ctx, "Now a", 0, -55, 100, hexc('ffffff')); text(ctx, "FROG!", 0, 65, 110, hexc('52b043')); ctx.restore()

def s_end(ctx, W_, H_, t, sc, T):
    pond(ctx, T, 'cdb4db', 'ffc8dd'); pads(ctx)
    for i, c in enumerate(['6cc551', '90be6d', '43aa8b']):
        b = abs(math.sin(t * 4 + i)) * 50
        frog(ctx, PADS[i], PY + 10 - b, 220 if i != 1 else 280, T + i, color=c, talk=talk_level(sc, t) if i == 1 else 0)
    title(ctx, t, "Ribbit,", "bye bye!", 'ffd23f', 300)

E = 'en'
L = lambda s: (s, E, s)
CH = [L("Hop, hop, Freddie, go!"), L("Ribbit, ribbit, high and low!")]
scenes = [
    Scene(s_title, [("Hop, hop, Freddie Frog!", E, None)], pad=0.4, min_dur=BAR * 1.5),
    Scene(s_v1, [L("Freddie Frog is green and small,"), L("Ribbit! Hear his happy call!")], pad=0.25),
    Scene(s_v2, [L("Hop to the left, hop to the right,"), L("Lily pads so round and bright!")], pad=0.25),
    Scene(s_chorus, list(CH), pad=0.25),
    Scene(s_count, [L("Count the pads, one, two, three,"), L("Hop, hop, hop, as quick as can be!")], pad=0.25),
    Scene(s_tadpole, [L("Once he was a tadpole small,"), L("Wiggly tail and no legs at all!"),
                      L("Now he's grown with legs so strong,"), L("Hopping, hopping all day long!")], pad=0.25),
    Scene(s_chorus, list(CH), pad=0.25),
    Scene(s_end, [("Ribbit! Bye bye!", E, None)], pad=0.9),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes, grid=BAR / 2)
    print("total", round(total, 1))
    for sc in scenes: print(round(sc.t0, 1), round(sc.dur, 1), [(round(a, 1), round(b, 1)) for a, b, c in sc.caps])
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [sc.t0 + min(BAR * 1.3, sc.dur - 0.3) for sc in scenes] + [scenes[5].t0 + BAR * 2.6, scenes[4].t0 + BAR * 1.1]
        print(still(scenes, W, H, st, ST, vertical=True))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Hop_Hop_Freddie_Frog_Rhyme_Short_EN.mp4'), bpm=BPM, seed=23, key=67, mood='march', vertical=True)
