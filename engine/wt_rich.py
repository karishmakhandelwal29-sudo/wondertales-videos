"""WonderTales 'rich style' layer (test 2026-12-27): soft-lit backgrounds, depth haze,
contact shadows, rim-lit shaded characters with bigger expressive eyes. Builds on wt.py."""
import math, random
import cairocffi as cairo
from wt import hexc, mixc, OUT, ellipse, circle, rrect, text, caption

# ---------------------------------------------------------------- helpers
def grad_fill(ctx, h, cx, cy, r, light=(-0.35, -0.5), k_hi=0.42, k_lo=0.28, lw=None, outline=True, rim=None):
    """shade the current path: highlight up-left, deeper bottom-right, optional warm rim light."""
    g = cairo.RadialGradient(cx + light[0] * r, cy + light[1] * r, r * 0.05, cx, cy, r * 1.2)
    g.add_color_stop_rgb(0, *mixc(h, 'ffffff', k_hi)[:3])
    g.add_color_stop_rgb(0.5, *hexc(h)[:3])
    g.add_color_stop_rgb(1, *mixc(h, '3a2850', k_lo)[:3])
    ctx.set_source(g); ctx.fill_preserve()
    if rim:
        rg = cairo.LinearGradient(cx + r, cy - r, cx + r * 0.4, cy - r * 0.2)
        rg.add_color_stop_rgba(0, *hexc(rim)[:3], 0.55); rg.add_color_stop_rgba(1, *hexc(rim)[:3], 0)
        ctx.set_source(rg); ctx.fill_preserve()
    if outline:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(lw or max(2.5, r * 0.055))
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    else:
        ctx.new_path()

def g_ellipse(ctx, x, y, rx, ry, h, rot=0, **kw):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    kw.setdefault('lw', max(2.5, min(rx, ry) * 0.075))
    grad_fill(ctx, h, x, y, max(rx, ry), **kw)

def soft_shadow(ctx, x, y, rx, ry, a=0.28):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0.22, 0.16, 0.3, a); g.add_color_stop_rgba(1, 0.22, 0.16, 0.3, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()

def big_eye(ctx, x, y, s, iris='6b4226', look=(0.0, 0.0), blink=False, wide=1.0):
    """large cartoon eye: white, coloured iris, pupil, two sparkles, upper lid line."""
    if blink:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.022); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.arc(x, y, s * 0.06, 0.25, math.pi - 0.25); ctx.stroke(); return
    ew, eh = s * 0.075, s * 0.095 * wide
    ellipse(ctx, x, y, ew, eh, hexc('ffffff'), lw=s * 0.014)
    ix, iy = x + look[0] * ew * 0.35, y + look[1] * eh * 0.3 + eh * 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(ew, eh); ctx.arc(0, 0, 0.97, 0, 2 * math.pi); ctx.restore(); ctx.clip()
    g = cairo.RadialGradient(ix, iy - eh * 0.2, 0, ix, iy, ew * 0.78)
    g.add_color_stop_rgb(0, *mixc(iris, 'ffffff', 0.35)[:3]); g.add_color_stop_rgb(1, *mixc(iris, '1a1020', 0.35)[:3])
    ctx.set_source(g); ctx.arc(ix, iy, ew * 0.78, 0, 2 * math.pi); ctx.fill()
    circle(ctx, ix, iy, ew * 0.42, hexc('1a1020'), False)
    circle(ctx, ix + ew * 0.28, iy - ew * 0.32, ew * 0.24, hexc('ffffff'), False)
    circle(ctx, ix - ew * 0.25, iy + ew * 0.28, ew * 0.1, hexc('ffffff', 0.85), False)
    ctx.reset_clip()


def blush(ctx, x, y, r, a=0.5):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 0.45, 0.6, a); g.add_color_stop_rgba(1, 1, 0.45, 0.6, 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def open_mouth(ctx, x, y, s, open_=0.6, smile=True):
    w, h = s * 0.07, s * 0.03 + s * 0.06 * open_
    ctx.new_path(); ctx.move_to(x - w, y)
    ctx.curve_to(x - w * 0.6, y + (h * 1.6 if smile else h), x + w * 0.6, y + (h * 1.6 if smile else h), x + w, y)
    ctx.curve_to(x + w * 0.4, y - h * 0.15, x - w * 0.4, y - h * 0.15, x - w, y); ctx.close_path()
    ctx.set_source_rgba(*hexc('8c1c3b')); ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve(); ellipse(ctx, x, y + h * 1.1, w * 0.6, h * 0.55, hexc('ff7aa2'), False); ctx.restore()
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.018); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

# ---------------------------------------------------------------- backgrounds
def rich_sky(ctx, W, H, top='5fb4f0', mid='a6dcff', low='ffe3c2', sunx=0.78, suny=0.16):
    g = cairo.LinearGradient(0, 0, 0, H * 0.75)
    g.add_color_stop_rgb(0, *hexc(top)[:3]); g.add_color_stop_rgb(0.55, *hexc(mid)[:3]); g.add_color_stop_rgb(1, *hexc(low)[:3])
    ctx.set_source(g); ctx.paint()
    sx, sy = W * sunx, H * suny
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, W * 0.45)
    glow.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.85); glow.add_color_stop_rgba(0.25, 1, 0.92, 0.7, 0.35); glow.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    ctx.set_source(glow); ctx.paint()
    ctx.save(); ctx.translate(sx, sy)  # soft light rays
    for i in range(12):
        ctx.rotate(math.pi / 6); ctx.new_path(); ctx.move_to(0, 0)
        ctx.line_to(W, -W * 0.06); ctx.line_to(W, W * 0.06); ctx.close_path()
        rg = cairo.RadialGradient(0, 0, 0, 0, 0, W * 0.6); rg.add_color_stop_rgba(0, 1, 1, 0.9, 0.16); rg.add_color_stop_rgba(1, 1, 1, 0.9, 0)
        ctx.set_source(rg); ctx.fill()
    ctx.restore()
    circle(ctx, sx, sy, H * 0.07, hexc('fff6cf'), False)

def soft_cloud(ctx, x, y, s, a=0.95):
    for dx, dy, r in ((0, 0, 0.5), (0.45, 0.08, 0.38), (-0.45, 0.1, 0.36), (0.18, -0.25, 0.4), (-0.2, -0.18, 0.33)):
        g = cairo.RadialGradient(x + dx * s, y + (dy - 0.15) * s, 0, x + dx * s, y + dy * s, r * s)
        g.add_color_stop_rgba(0, 1, 1, 1, a); g.add_color_stop_rgba(0.8, 0.96, 0.95, 1, a); g.add_color_stop_rgba(1, 0.9, 0.9, 1, a * 0.7)
        ctx.set_source(g); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.75, 0.78, 0.92, a * 0.45); ctx.save(); ctx.translate(x, y + s * 0.28); ctx.scale(s * 0.9, s * 0.12)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def hill_layer(ctx, W, H, base, amp, col_top, col_bot, seed, haze=0.0, outline=False):
    rnd = random.Random(seed); pts = []
    n = 7; ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for i in range(0, 121):
        u = i / 120; x = u * W
        y = base - amp * (0.55 * math.sin(u * 3.1 + ph[0]) + 0.3 * math.sin(u * 7.3 + ph[1]) + 0.15 * math.sin(u * 13 + ph[2]))
        pts.append((x, y))
    ctx.new_path(); ctx.move_to(0, H)
    for p in pts: ctx.line_to(*p)
    ctx.line_to(W, H); ctx.close_path()
    g = cairo.LinearGradient(0, base - amp, 0, base + amp * 2.5)
    g.add_color_stop_rgb(0, *mixc(col_top, 'cfe6ff', haze)[:3]); g.add_color_stop_rgb(1, *mixc(col_bot, 'cfe6ff', haze)[:3])
    ctx.set_source(g); ctx.fill_preserve()
    if outline:
        ctx.set_source_rgba(*mixc('3b2a4a', 'cfe6ff', haze, 0.6)); ctx.set_line_width(3); ctx.stroke()
    ctx.new_path(); return pts

def round_tree(ctx, x, y, s, leaf='5aa845', haze=0.0, apples=0):
    lc = lambda h: mixc(h, 'cfe6ff', haze)[:3]
    ctx.new_path(); ctx.move_to(x - s * 0.07, y); ctx.curve_to(x - s * 0.05, y - s * 0.3, x - s * 0.06, y - s * 0.45, x - s * 0.03, y - s * 0.6)
    ctx.line_to(x + s * 0.04, y - s * 0.6); ctx.curve_to(x + s * 0.06, y - s * 0.4, x + s * 0.05, y - s * 0.25, x + s * 0.09, y); ctx.close_path()
    g = cairo.LinearGradient(x - s * 0.07, 0, x + s * 0.09, 0); g.add_color_stop_rgb(0, *lc('a8744f')); g.add_color_stop_rgb(1, *lc('6e4630'))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*mixc('3b2a4a', 'cfe6ff', haze)); ctx.set_line_width(max(2, s * 0.012)); ctx.stroke()
    for dx, dy, r in ((-0.2, -0.62, 0.22), (0.2, -0.64, 0.22), (0, -0.82, 0.27), (-0.12, -0.95, 0.18), (0.14, -0.93, 0.18)):
        ctx.new_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
        grad_fill(ctx, '%02x%02x%02x' % tuple(int(c * 255) for c in lc(leaf)), x + dx * s, y + dy * s, r * s, lw=max(2, s * 0.012),
                  rim='fff1b8')
    rnd = random.Random(int(x))
    for i in range(apples):
        ax, ay = x + rnd.uniform(-0.3, 0.3) * s, y + rnd.uniform(-1.0, -0.6) * s
        ctx.new_path(); ctx.arc(ax, ay, s * 0.035, 0, 2 * math.pi); grad_fill(ctx, 'e63946', ax, ay, s * 0.035, lw=2)

def grass_field(ctx, W, y0, H, seed=3, col='7cc95a', dark='4f9a3a', n=900):
    rnd = random.Random(seed)
    g = cairo.LinearGradient(0, y0, 0, H); g.add_color_stop_rgb(0, *hexc(col)[:3]); g.add_color_stop_rgb(1, *hexc(dark)[:3])
    ctx.rectangle(0, y0, W, H - y0); ctx.set_source(g); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        x = rnd.uniform(0, W); depth = rnd.random() ** 1.6; y = y0 + 10 + depth * (H - y0)
        L = 8 + depth * 34; lean = rnd.uniform(-0.4, 0.4)
        c = mixc(dark if rnd.random() < 0.5 else col, 'ffffff' if rnd.random() < 0.3 else '2b4a20', rnd.uniform(0.05, 0.25), 0.8)
        ctx.set_source_rgba(*c); ctx.set_line_width(1.5 + depth * 3)
        ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x + lean * L * 0.3, y - L * 0.5, x + lean * L, y - L * 0.8, x + lean * L * 1.2, y - L); ctx.stroke()

def daisy(ctx, x, y, s, petal='ffffff', centre='ffc93c'):
    ctx.set_source_rgba(*hexc('4f9a3a')); ctx.set_line_width(s * 0.08); ctx.new_path(); ctx.move_to(x, y + s * 1.6); ctx.curve_to(x - s * 0.2, y + s, x + s * 0.1, y + s * 0.5, x, y); ctx.stroke()
    for i in range(8):
        a = i * math.pi / 4
        g_ellipse(ctx, x + math.cos(a) * s * 0.45, y + math.sin(a) * s * 0.45, s * 0.38, s * 0.17, petal, rot=a, lw=max(1.5, s * 0.04))
    ctx.new_path(); ctx.arc(x, y, s * 0.26, 0, 2 * math.pi); grad_fill(ctx, centre, x, y, s * 0.26, lw=max(1.5, s * 0.04))

def fg_leaves(ctx, x, y, s, flip=1, col='3f8a3a'):
    """big dark foreground leaves to frame the shot (depth)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(flip, 1)
    for i, (a, L) in enumerate(((-1.1, 1.0), (-0.6, 1.15), (-0.15, 0.9), (0.3, 0.75))):
        ctx.save(); ctx.rotate(a); ctx.new_path(); ctx.move_to(0, 0)
        ctx.curve_to(s * 0.25, -s * L * 0.3, s * 0.2, -s * L * 0.8, 0, -s * L); ctx.curve_to(-s * 0.2, -s * L * 0.8, -s * 0.25, -s * L * 0.3, 0, 0)
        grad_fill(ctx, mixc(col, '1e3d1c', i * 0.08) and '%02x%02x%02x' % tuple(int(c * 255) for c in mixc(col, '1e3d1c', i * 0.1)[:3]),
                  0, -s * L * 0.5, s * L * 0.5, lw=3)
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(3); ctx.new_path(); ctx.move_to(0, -s * 0.05); ctx.line_to(0, -s * L * 0.9); ctx.stroke()
        ctx.restore()
    ctx.restore()

def picnic_blanket(ctx, cx, cy, w, h):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1, h / w)
    rrect(ctx, -w / 2, -w / 2, w, w, w * 0.06); ctx.restore()
    ctx.save(); ctx.clip_preserve(); ctx.set_source_rgb(*hexc('fff4e6')[:3]); ctx.fill_preserve()
    n = 8; ctx.set_source_rgba(*hexc('ff6b8b', 0.55))
    for i in range(n):
        x = cx - w / 2 + (i + 0.25) * w / n; ctx.rectangle(x, cy - h, w / n * 0.5, h * 2); ctx.fill()
        y = cy - h / 2 + (i + 0.25) * h / n; ctx.rectangle(cx - w, y, w * 2, h / n * 0.5); ctx.fill()
    ctx.restore(); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()

# ---------------------------------------------------------------- characters
def bunny_r(ctx, x, y, s, t, face=1, look=(0.3, -0.2), mouth=0.6, surprise=False, ear_wiggle=0.0, arms_up=0.0, blink=False):
    """richer Bunny: shaded fur, rim light, big eyes, inner-ear gradient, little paws. x,y = feet."""
    soft_shadow(ctx, x, y + s * 0.01, s * 0.38, s * 0.07)
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    fur, belly, ear_in = 'fbf6f1', 'fff3f5', 'ffaec6'
    ctx.new_path(); ctx.arc(-s * 0.3, -s * 0.3, s * 0.11, 0, 2 * math.pi); grad_fill(ctx, fur, -s * 0.3, -s * 0.3, s * 0.11)
    for sgn in (-1, 1):
        g_ellipse(ctx, sgn * s * 0.15, -s * 0.045, s * 0.15, s * 0.06, fur)
        g_ellipse(ctx, sgn * s * 0.2, -s * 0.05, s * 0.05, s * 0.025, 'ffc9d6', outline=False)
    g_ellipse(ctx, 0, -s * 0.3, s * 0.27, s * 0.29, fur, rim='ffe2a8')
    g_ellipse(ctx, 0, -s * 0.25, s * 0.15, s * 0.17, belly, outline=False)
    for sgn in (-1, 1):  # paws
        ang = sgn * (0.35 + arms_up * 2.2)
        ctx.save(); ctx.translate(sgn * s * 0.21, -s * 0.44); ctx.rotate(ang)
        g_ellipse(ctx, 0, s * 0.09, s * 0.055, s * 0.11, fur); ctx.restore()
    for sgn in (-1, 1):
        wig = math.sin(t * 4 + sgn) * 0.07 * (1 + ear_wiggle * 3)
        ctx.save(); ctx.translate(sgn * s * 0.11, -s * 0.84); ctx.rotate(sgn * (0.12 if surprise else 0.2) + wig)
        g_ellipse(ctx, 0, -s * 0.22, s * 0.095, s * 0.26, fur, rim='ffe2a8')
        ctx.save(); ctx.translate(0, -s * 0.2); ctx.scale(s * 0.05, s * 0.18); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        g = cairo.LinearGradient(0, -s * 0.38, 0, -s * 0.02); g.add_color_stop_rgb(0, *hexc('ffd1de')[:3]); g.add_color_stop_rgb(1, *hexc(ear_in)[:3])
        ctx.set_source(g); ctx.fill(); ctx.restore()
    hx, hy = 0, -s * 0.7
    g_ellipse(ctx, hx, hy, s * 0.26, s * 0.235, fur, rim='ffe2a8')
    for sgn in (-1, 1):  # fluffy cheek tufts
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.012); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(sgn * s * 0.255, hy + s * 0.04); ctx.line_to(sgn * s * 0.29, hy + s * 0.06); ctx.stroke()
    blush(ctx, hx - s * 0.16, hy + s * 0.07, s * 0.065); blush(ctx, hx + s * 0.16, hy + s * 0.07, s * 0.065)
    for sgn in (-1, 1):
        big_eye(ctx, hx + sgn * s * 0.105, hy - s * 0.035, s, iris='7a4a2a', look=look, blink=blink, wide=1.25 if surprise else 1.0)
        if surprise:  # raised brows
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.018); ctx.new_path()
            ctx.arc(hx + sgn * s * 0.105, hy - s * 0.12, s * 0.05, math.pi * 1.2, math.pi * 1.8); ctx.stroke()
    ctx.new_path(); ctx.move_to(hx - s * 0.03, hy + s * 0.045); ctx.curve_to(hx - s * 0.03, hy + s * 0.075, hx + s * 0.03, hy + s * 0.075, hx + s * 0.03, hy + s * 0.045); ctx.close_path()
    grad_fill(ctx, 'ff6f96', hx, hy + s * 0.055, s * 0.03, lw=s * 0.01)
    open_mouth(ctx, hx, hy + s * 0.1, s, mouth, smile=True)
    ctx.restore()

def squirrel_r(ctx, x, y, s, t, face=1, look=(-0.3, 0), mouth=0.0, proud=False, blink=False, arms_up=False):
    soft_shadow(ctx, x, y + s * 0.01, s * 0.35, s * 0.065)
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    br, lt, dk = 'd08450', 'f6dcc0', 'a9603a'
    sw = math.sin(t * 2.2) * s * 0.03
    ctx.new_path(); ctx.move_to(-s * 0.15, -s * 0.1)
    ctx.curve_to(-s * 0.72 + sw, -s * 0.1, -s * 0.8 + sw, -s * 0.95, -s * 0.36 + sw, -s * 1.05)
    ctx.curve_to(-s * 0.02 + sw, -s * 1.1, -s * 0.08, -s * 0.78, -s * 0.3, -s * 0.74)
    ctx.curve_to(-s * 0.46, -s * 0.6, -s * 0.36, -s * 0.3, -s * 0.05, -s * 0.3); ctx.close_path()
    grad_fill(ctx, dk, -s * 0.4, -s * 0.6, s * 0.45, rim='ffd08a', lw=s * 0.02)
    ctx.set_source_rgba(*hexc('f3c79a', 0.55)); ctx.set_line_width(s * 0.03); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(-s * 0.2, -s * 0.25); ctx.curve_to(-s * 0.6 + sw, -s * 0.3, -s * 0.62 + sw, -s * 0.85, -s * 0.38 + sw, -s * 0.95); ctx.stroke()
    for sgn in (-1, 1): g_ellipse(ctx, sgn * s * 0.12, -s * 0.04, s * 0.13, s * 0.05, br)
    g_ellipse(ctx, 0, -s * 0.28, s * 0.2, s * 0.26, br, rim='ffd08a')
    g_ellipse(ctx, s * 0.02, -s * 0.25, s * 0.11, s * 0.17, lt, outline=False)
    hx, hy = 0, -s * 0.63
    for sgn in (-1, 1):
        g_ellipse(ctx, hx + sgn * s * 0.12, hy - s * 0.18, s * 0.06, s * 0.095, br, rot=sgn * 0.3)
        g_ellipse(ctx, hx + sgn * s * 0.12, hy - s * 0.17, s * 0.03, s * 0.055, 'f2b08e', rot=sgn * 0.3, outline=False)
    g_ellipse(ctx, hx, hy, s * 0.2, s * 0.19, br, rim='ffd08a')
    g_ellipse(ctx, hx + s * 0.01, hy + s * 0.07, s * 0.12, s * 0.085, lt, outline=False)
    blush(ctx, hx - s * 0.12, hy + s * 0.05, s * 0.05); blush(ctx, hx + s * 0.13, hy + s * 0.05, s * 0.05)
    for sgn in (-1, 1):
        if proud:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.02); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path()
            ctx.arc(hx + sgn * s * 0.08, hy - s * 0.01, s * 0.04, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        else:
            big_eye(ctx, hx + sgn * s * 0.08, hy - s * 0.03, s * 0.8, iris='3b2a1a', look=look, blink=blink)
    ctx.new_path(); ctx.arc(hx + s * 0.01, hy + s * 0.04, s * 0.025, 0, 2 * math.pi); grad_fill(ctx, '4a3040', hx, hy + s * 0.04, s * 0.025, lw=1)
    if arms_up:  # arms reach up past the head to hold something overhead
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(sgn * s * 0.15, -s * 0.4)
            ctx.curve_to(sgn * s * 0.3, -s * 0.55, sgn * s * 0.3, -s * 0.85, sgn * s * 0.16, -s * 1.0)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.1); ctx.stroke_preserve()
            ctx.set_source_rgba(*hexc(br)); ctx.set_line_width(s * 0.07); ctx.stroke()
            ctx.new_path(); ctx.arc(sgn * s * 0.16, -s * 1.0, s * 0.05, 0, 2 * math.pi); grad_fill(ctx, br, sgn * s * 0.16, -s * 1.0, s * 0.05, lw=s * 0.015)
    if mouth > 0.05: open_mouth(ctx, hx + s * 0.01, hy + s * 0.08, s * 0.8, mouth)
    else:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.018); ctx.new_path(); ctx.arc(hx + s * 0.01, hy + s * 0.06, s * 0.05, 0.4, math.pi - 0.4); ctx.stroke()
    ctx.restore()

def acorn(ctx, x, y, s, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    soft = None
    ctx.new_path(); ctx.move_to(-s * 0.42, -s * 0.05); ctx.curve_to(-s * 0.45, s * 0.45, -s * 0.15, s * 0.75, 0, s * 0.85)
    ctx.curve_to(s * 0.15, s * 0.75, s * 0.45, s * 0.45, s * 0.42, -s * 0.05); ctx.close_path()
    grad_fill(ctx, 'd9934a', 0, s * 0.3, s * 0.55, rim='ffe0a0')
    ctx.new_path(); ctx.save(); ctx.translate(0, -s * 0.08); ctx.scale(s * 0.52, s * 0.3); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore(); ctx.close_path()
    grad_fill(ctx, '8a5a36', 0, -s * 0.2, s * 0.5)
    ctx.set_source_rgba(0.35, 0.22, 0.15, 0.5); ctx.set_line_width(max(1.5, s * 0.03))
    for i in range(-3, 4):
        ctx.new_path(); ctx.move_to(i * s * 0.12, -s * 0.33); ctx.line_to(i * s * 0.12 + s * 0.08, -s * 0.1); ctx.stroke()
    ctx.set_source_rgba(*OUT); ctx.set_line_width(max(3, s * 0.07)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(0, -s * 0.36); ctx.curve_to(s * 0.04, -s * 0.5, s * 0.12, -s * 0.52, s * 0.16, -s * 0.5); ctx.stroke()
    ctx.restore()

def speech_bubble(ctx, x, y, w, h, tail_to, msg, size=46):
    rrect(ctx, x - w / 2, y - h / 2, w, h, h * 0.45)
    ctx.move_to(x - w * 0.12, y + h / 2 - 4); ctx.line_to(*tail_to); ctx.line_to(x + w * 0.05, y + h / 2 - 4)
    ctx.set_source_rgba(1, 1, 1, 0.97); ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(4); ctx.stroke()
    text(ctx, msg, x, y, size, hexc('3b2a4a'), outline=None)

def motion_lines(ctx, x, y, s, n=3):
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(s * 0.05); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) * 0.45
        ctx.new_path(); ctx.move_to(x + math.cos(a) * s * 0.6, y + math.sin(a) * s * 0.6); ctx.line_to(x + math.cos(a) * s, y + math.sin(a) * s); ctx.stroke()
