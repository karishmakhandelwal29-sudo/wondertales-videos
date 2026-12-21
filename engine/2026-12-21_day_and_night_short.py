# WonderTales Kids - Short fun fact: "Why Do We Have Day and Night?" (Earth spins once about every 24 hours)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt import *

W, H = 1080, 1920
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', '2026-12-21')
ST = '/tmp/claude-0/-home-claude-wondertales-videos/d746b7e6-c812-5ec5-b9be-85e2a266b657/scratchpad/st/dn'
rng = random.Random(12)
STARS = [(rng.uniform(0, W), rng.uniform(0, H * 0.75), rng.uniform(2, 6), rng.uniform(0, 6)) for _ in range(70)]
EX, EY, ER = 650, 860, 290   # earth (top view) centre
SX, SY = 110, 860            # sun

def header(ctx):
    rrect(ctx, W / 2 - 230, 70, 460, 90, 45); fill(ctx, hexc('ff5d8f'), OUT, 5)
    text(ctx, 'WONDER FACT', W / 2, 115, 46, hexc('ffffff'), outline=None)

def space(ctx, T):
    sky(ctx, W, H, '0b1a3a', '2a1b5a')
    for (x, y, r, ph) in STARS:
        circle(ctx, x, y, r, hexc('ffffff', 0.4 + 0.6 * (0.5 + 0.5 * math.sin(T * 2 + ph))), False)

def earth_top(ctx, x, y, r, ang):
    """Earth seen from above the North Pole, spinning (angle in radians). Negative angle = counter-clockwise on screen, like the real Earth seen from above the North Pole."""
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r); ctx.set_source_rgba(*hexc('3a86ff')); ctx.fill()
    for k, (d, rx, ry) in enumerate([(0.62, 0.3, 0.2), (0.6, 0.22, 0.3), (0.55, 0.35, 0.18), (0.7, 0.2, 0.15), (0.45, 0.2, 0.22)]):
        a = ang + k * 2 * math.pi / 5
        ellipse(ctx, x + math.cos(a) * d * r, y + math.sin(a) * d * r, rx * r, ry * r, hexc('52b043'), False, rot=a)
    circle(ctx, x, y, r * 0.22, hexc('ffffff'), False)
    # night half (side away from the sun, which is on the left)
    g = cairo.LinearGradient(x - r * 0.1, 0, x + r * 0.15, 0)
    g.add_color_stop_rgba(0, 0.03, 0.03, 0.15, 0.0); g.add_color_stop_rgba(1, 0.03, 0.03, 0.15, 0.62)
    ctx.rectangle(x - r * 0.1, y - r, r * 1.2, 2 * r); ctx.set_source(g); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*OUT); ctx.set_line_width(6); ctx.stroke()

def rays(ctx, T, a=1.0):
    for i in range(7):
        yy = EY + (i - 3) * 85
        ph = (T * 0.8 + i * 0.13) % 1
        ctx.set_source_rgba(1, 0.85, 0.3, 0.55 * a); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(SX + 130 + ph * 150, yy); ctx.line_to(SX + 200 + ph * 150, yy); ctx.stroke()

def you_marker(ctx, ang, label="YOU", col='ff5d8f', icon=None):
    mx, my = EX + math.cos(ang) * ER * 0.8, EY + math.sin(ang) * ER * 0.8
    circle(ctx, mx, my, 26, hexc(col))
    if icon == 'sun': sun(ctx, mx, my - 70, 26, 0, face=False)
    if icon == 'moon':
        circle(ctx, mx, my - 70, 26, hexc('fff3c4')); circle(ctx, mx + 12, my - 78, 22, hexc('0b1a3a'), False)
    if label: text(ctx, label, mx, my + 55, 40, hexc('ffffff'))

def s_q(ctx, W_, H_, t, sc, T):
    sky(ctx, W, H, '5aa9e6', 'ffe5b4')
    sun(ctx, 200, 520, 90, T)
    ctx.new_path(); ctx.arc(880, 520, 80, 0, 2 * math.pi); fill(ctx, hexc('fff3c4'), OUT, 4)
    circle(ctx, 915, 495, 70, hexc('9fc6ee'), False)
    hills(ctx, W, H, H * 0.72)
    header(ctx)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 300); ctx.scale(k, k)
    text(ctx, "Why do we have", 0, -55, 88, hexc('ffffff'))
    text(ctx, "DAY and NIGHT?", 0, 60, 100, hexc('ffd23f'))
    ctx.restore()
    squirrel(ctx, W / 2, H * 0.78, 380, T, talk=talk_level(sc, t))

def s_ball(ctx, W_, H_, t, sc, T):
    space(ctx, T); header(ctx)
    earth(ctx, W / 2, 820, 330, spin=T * 1.2)
    k = appear(t, 0.8, 0.5)
    ctx.save(); ctx.translate(W / 2, 300); ctx.scale(k, k)
    text(ctx, "Earth SPINS!", 0, 0, 110, hexc('52b043')); ctx.restore()
    for i in range(2):
        a = T * 2 + i * math.pi
        ctx.set_source_rgba(1, 1, 1, 0.7); ctx.set_line_width(8)
        ctx.new_path(); ctx.arc(W / 2, 820, 400, a, a + 0.7); ctx.stroke()

def s_light(ctx, W_, H_, t, sc, T):
    space(ctx, T); header(ctx)
    sun(ctx, SX, SY, 120, T)
    rays(ctx, T, clamp(t / 1.0))
    earth_top(ctx, EX, EY, ER, -T * 0.4)
    k = appear(t, 1.0, 0.5)
    ctx.save(); ctx.translate(W / 2, 290); ctx.scale(k, k)
    text(ctx, "Half is lit up!", 0, 0, 95, hexc('ffd23f')); ctx.restore()

def s_dn(ctx, W_, H_, t, sc, T):
    space(ctx, T); header(ctx)
    sun(ctx, SX, SY, 120, T); rays(ctx, T)
    earth_top(ctx, EX, EY, ER, -T * 0.4)
    k1 = appear(t, 0.5, 0.4); k2 = appear(t, 2.0, 0.4)
    ctx.save(); ctx.translate(EX - 150, 470); ctx.scale(k1, k1); text(ctx, "DAY", 0, 0, 90, hexc('ffd23f')); ctx.restore()
    ctx.save(); ctx.translate(EX + 170, 470); ctx.scale(k2, k2); text(ctx, "NIGHT", 0, 0, 90, hexc('bde0fe')); ctx.restore()
    you_marker(ctx, math.pi + 0.3 * math.sin(t))

def s_spin(ctx, W_, H_, t, sc, T):
    space(ctx, T); header(ctx)
    sun(ctx, SX, SY, 120, T); rays(ctx, T)
    ang = math.pi - 2 * math.pi * clamp(t / (sc.dur - 0.6))
    earth_top(ctx, EX, EY, ER, ang)
    night = math.cos(ang) > 0.15
    you_marker(ctx, ang, icon='moon' if night else 'sun')
    k = appear(t, 0.4, 0.5)
    ctx.save(); ctx.translate(W / 2, 300); ctx.scale(k, k)
    text(ctx, "1 spin = 1 day", 0, -40, 90, hexc('ffffff'))
    text(ctx, "about 24 hours", 0, 60, 64, hexc('ffd23f')); ctx.restore()

def s_other(ctx, W_, H_, t, sc, T):
    space(ctx, T); header(ctx)
    sun(ctx, SX, SY, 120, T); rays(ctx, T)
    earth_top(ctx, EX, EY, ER, -T * 0.3)
    you_marker(ctx, 0.1, "YOU", 'ff5d8f', icon='moon')
    you_marker(ctx, math.pi + 0.1, "FRIEND", 'ffd23f', icon='sun')
    k = appear(t, 0.5, 0.5)
    ctx.save(); ctx.translate(W / 2, 300); ctx.scale(k, k)
    text(ctx, "Night here,", 0, -45, 90, hexc('bde0fe'))
    text(ctx, "day over there!", 0, 60, 90, hexc('ffd23f')); ctx.restore()

def s_end(ctx, W_, H_, t, sc, T):
    ctx.rectangle(0, 0, W / 2, H); ctx.set_source_rgba(*hexc('8ecae6')); ctx.fill()
    ctx.rectangle(W / 2, 0, W / 2, H); ctx.set_source_rgba(*hexc('1d1b3a')); ctx.fill()
    sun(ctx, W * 0.25, 520, 100, T)
    circle(ctx, W * 0.75, 520, 95, hexc('fff3c4')); circle(ctx, W * 0.75 + 40, 490, 85, hexc('1d1b3a'), False)
    for i in range(10): circle(ctx, W / 2 + 40 + (i * 97) % 480, 200 + (i * 151) % 800, 5, hexc('ffffff', 0.8), False)
    k = appear(t, 0.2, 0.6)
    ctx.save(); ctx.translate(W / 2, 250); ctx.scale(k, k)
    text(ctx, "Day, night,", 0, -50, 100, hexc('ffffff'))
    text(ctx, "Earth spins round!", 0, 60, 80, hexc('ffd23f')); ctx.restore()
    hills(ctx, W, H, H * 0.74, ('74c69d', '52b788'))
    squirrel(ctx, W / 2, H * 0.8, 380, T, talk=talk_level(sc, t))

V = 'en'
scenes = [
    Scene(s_q, [("Why do we have day, and night?", V, None)], pad=0.8),
    Scene(s_ball, [("Our Earth is like a giant ball, and it is always spinning!", V, "Earth is a giant ball that is always spinning!")], pad=0.6),
    Scene(s_light, [("The Sun shines on the Earth, but it can only light up one half at a time.", V, "The Sun can only light up one half at a time.")], pad=0.5),
    Scene(s_dn, [("The side facing the Sun has daytime. The side turned away has night time.", V, "Facing the Sun = DAY. Turned away = NIGHT.")], pad=0.6),
    Scene(s_spin, [("Earth spins all the way around once every day. That's about twenty four hours!", V, "Earth spins around once a day, about 24 hours!")], pad=1.4),
    Scene(s_other, [("So when it is night time for you, children on the other side of the world are having their day!", V, "When it's night for you, it's day on the other side of the world!")], pad=0.6),
    Scene(s_end, [("Day and night, day and night. Our Earth keeps on spinning!", V, None)], pad=1.6),
]

if __name__ == '__main__':
    scenes, track, total = build(scenes)
    print("total", round(total, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        st = [scenes[i].t0 + min(2.6, scenes[i].dur - 0.3) for i in range(len(scenes))] + [scenes[4].t0 + scenes[4].dur * 0.5]
        print(still(scenes, W, H, st, ST, vertical=True))
    else:
        render(scenes, track, total, W, H, os.path.join(OUTDIR, 'WonderTales_Why_Do_We_Have_Day_and_Night_Short_EN.mp4'), bpm=100, seed=33, key=55, mood='calm', vertical=True)
