"""WonderTales Kids video engine: cairo drawing + piper narration + synth music + ffmpeg."""
import math, os, io, wave, subprocess, random
import numpy as np
import cairocffi as cairo

VOICE_DIR = "/home/claude/voices"
SR = 22050
FPS = 30
FONT = "Poppins"

# ---------------------------------------------------------------- easing / util
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):  x = clamp(x); return x * x * (3 - 2 * x)
def ease_out_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def appear(t, start, dur=0.5): return max(0.001, ease_out_back((t - start) / dur)) if t > start else 0.001

# ---------------------------------------------------------------- primitives
def fill(ctx, color, stroke=None, lw=0):
    ctx.set_source_rgba(*color)
    if stroke:
        ctx.fill_preserve(); ctx.set_source_rgba(*stroke); ctx.set_line_width(lw); ctx.stroke()
    else:
        ctx.fill()

OUT = hexc('3b2a4a')  # soft outline colour

def circle(ctx, x, y, r, color, outline=True, lw=None):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    fill(ctx, color, OUT if outline else None, lw or max(2, r * 0.06))

def ellipse(ctx, x, y, rx, ry, color, outline=True, rot=0, lw=None):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    fill(ctx, color, OUT if outline else None, lw or max(2, min(rx, ry) * 0.08))

def rrect(ctx, x, y, w, h, r):
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def text(ctx, s, x, y, size, color=hexc('ffffff'), align='c', outline=hexc('3b2a4a'), ow=None, weight=cairo.FONT_WEIGHT_BOLD):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    xb, yb, w, h, xa, ya = ctx.text_extents(s)
    px = x - (w / 2 + xb if align == 'c' else (w + xb if align == 'r' else xb))
    py = y + size * 0.35
    ctx.new_path(); ctx.move_to(px, py); ctx.text_path(s)
    if outline:
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*outline); ctx.set_line_width(ow or size * 0.16); ctx.stroke_preserve()
    ctx.set_source_rgba(*color); ctx.fill()
    return w

def wrap(ctx, s, size, maxw):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if ctx.text_extents(t)[2] > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines

def caption(ctx, W, H, s, alpha=1.0, vertical=False):
    if not s or alpha <= 0: return
    size = 54 if vertical else 50
    maxw = W * (0.82 if vertical else 0.78)
    lines = wrap(ctx, s, size, maxw)
    lh = size * 1.3
    bh = lh * len(lines) + size * 0.8
    by = H - bh - (H * 0.17 if vertical else 40)
    bw = maxw + size * 1.2
    rrect(ctx, (W - bw) / 2, by, bw, bh, 34)
    ctx.set_source_rgba(1, 1, 1, 0.88 * alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('3b2a4a', 0.9 * alpha)); ctx.set_line_width(5); ctx.stroke()
    for i, ln in enumerate(lines):
        text(ctx, ln, W / 2, by + size * 0.4 + lh * (i + 0.5), size, hexc('3b2a4a', alpha), outline=None)

# ---------------------------------------------------------------- scenery
def sky(ctx, W, H, top='7ec8f2', bottom='d6f1ff'):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc(top)[:3]); g.add_color_stop_rgb(1, *hexc(bottom)[:3])
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def hills(ctx, W, H, y, colors=('8fd16a', '6fbf4a')):
    for i, c in enumerate(colors):
        yy = y + i * H * 0.06
        ctx.new_path(); ctx.move_to(0, yy)
        ctx.curve_to(W * 0.25, yy - H * 0.08 * (1 if i == 0 else -0.5), W * 0.6, yy + H * 0.06, W, yy - H * 0.04)
        ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
        fill(ctx, hexc(c), OUT, 4)

def sun(ctx, x, y, r, t, face=True):
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.3)
    for i in range(12):
        ctx.save(); ctx.rotate(i * math.pi / 6)
        ctx.new_path(); ctx.move_to(r * 1.15, -r * 0.12); ctx.line_to(r * 1.55, 0); ctx.line_to(r * 1.15, r * 0.12); ctx.close_path()
        fill(ctx, hexc('ffb703'), OUT, 3); ctx.restore()
    ctx.restore()
    circle(ctx, x, y, r, hexc('ffd23f'))
    if face:
        circle(ctx, x - r * 0.33, y - r * 0.1, r * 0.09, hexc('3b2a4a'), False)
        circle(ctx, x + r * 0.33, y - r * 0.1, r * 0.09, hexc('3b2a4a'), False)
        circle(ctx, x - r * 0.55, y + r * 0.2, r * 0.13, hexc('ff8fab', 0.7), False)
        circle(ctx, x + r * 0.55, y + r * 0.2, r * 0.13, hexc('ff8fab', 0.7), False)
        ctx.new_path(); ctx.arc(x, y + r * 0.1, r * 0.3, 0.2, math.pi - 0.2)
        ctx.set_source_rgba(*OUT); ctx.set_line_width(r * 0.07); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()

def cloud(ctx, x, y, s, alpha=1.0):
    c = (1, 1, 1, alpha)
    ctx.new_path()
    for dx, dy, r in [(-0.9, 0.15, 0.55), (-0.35, -0.2, 0.7), (0.35, -0.1, 0.65), (0.9, 0.18, 0.5), (0, 0.25, 0.6)]:
        ctx.new_sub_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    ctx.set_source_rgba(*hexc('3b2a4a', 0.5 * alpha)); ctx.set_line_width(s * 0.12); ctx.stroke_preserve()
    ctx.set_source_rgba(*c); ctx.fill()

def tree(ctx, x, y, s, fruit=False):
    ctx.new_path(); ctx.move_to(x - s * 0.18, y); ctx.curve_to(x - s * 0.12, y - s * 0.6, x - s * 0.12, y - s, x - s * 0.08, y - s * 1.2)
    ctx.line_to(x + s * 0.08, y - s * 1.2); ctx.curve_to(x + s * 0.12, y - s, x + s * 0.12, y - s * 0.6, x + s * 0.18, y); ctx.close_path()
    fill(ctx, hexc('9c6644'), OUT, 4)
    ctx.new_path()
    for dx, dy, r in [(-0.5, -1.3, 0.5), (0.5, -1.3, 0.5), (0, -1.75, 0.6), (-0.3, -1.1, 0.45), (0.3, -1.1, 0.45)]:
        ctx.new_sub_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(8); ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc('52b043')); ctx.fill()
    for dx, dy in [(-0.35, -1.55), (0.25, -1.85), (0.45, -1.3)]:
        circle(ctx, x + dx * s, y + dy * s, s * 0.13, hexc('7bd36a', 0.8), False)
    if fruit:
        for dx, dy in [(-0.5, -1.2), (0.1, -1.6), (0.55, -1.45)]:
            apple(ctx, x + dx * s, y + dy * s, s * 0.1)

def flower(ctx, x, y, s, petal='ff8fab', t=0):
    ctx.set_source_rgba(*hexc('4caf50')); ctx.set_line_width(s * 0.12)
    ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x, y - s * 1.4); ctx.stroke()
    cy = y - s * 1.4; sway = math.sin(t * 2 + x) * s * 0.05
    for i in range(5):
        a = i * 2 * math.pi / 5
        circle(ctx, x + sway + math.cos(a) * s * 0.42, cy + math.sin(a) * s * 0.42, s * 0.33, hexc(petal), lw=3)
    circle(ctx, x + sway, cy, s * 0.28, hexc('ffd23f'), lw=3)

def sparkle(ctx, x, y, s, a=1.0):
    ctx.new_path(); ctx.move_to(x, y - s)
    for i in range(4):
        ang = i * math.pi / 2
        ctx.curve_to(x, y, x, y, x + math.cos(ang + math.pi / 2) * s * (1 if i % 2 else 1), y + math.sin(ang + math.pi / 2) * s)
    ctx.set_source_rgba(1, 1, 0.75, a); ctx.fill()

def star(ctx, x, y, r, color='ffd23f', rot=0):
    ctx.new_path()
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45; a = rot - math.pi / 2 + i * math.pi / 5
        ctx.line_to(x + math.cos(a) * rr, y + math.sin(a) * rr)
    ctx.close_path(); fill(ctx, hexc(color), OUT, max(2, r * 0.08))

# ---------------------------------------------------------------- food & props
def apple(ctx, x, y, r, half=0):
    """half: 0 whole, -1 left half, 1 right half"""
    if half == 0:
        ctx.new_path(); ctx.move_to(x, y - r * 0.7)
        ctx.curve_to(x + r * 0.9, y - r * 1.25, x + r * 1.35, y + r * 0.2, x + r * 0.5, y + r * 0.95)
        ctx.curve_to(x + r * 0.25, y + r * 1.1, x - r * 0.25, y + r * 1.1, x - r * 0.5, y + r * 0.95)
        ctx.curve_to(x - r * 1.35, y + r * 0.2, x - r * 0.9, y - r * 1.25, x, y - r * 0.7); ctx.close_path()
        fill(ctx, hexc('e63946'), OUT, max(2, r * 0.08))
        ellipse(ctx, x - r * 0.45, y - r * 0.2, r * 0.15, r * 0.28, hexc('ffffff', 0.5), False, rot=0.4)
    else:
        sgn = half
        ctx.new_path(); ctx.move_to(x, y - r * 0.7)
        ctx.curve_to(x + sgn * r * 0.9, y - r * 1.25, x + sgn * r * 1.35, y + r * 0.2, x + sgn * r * 0.5, y + r * 0.95)
        ctx.curve_to(x + sgn * r * 0.25, y + r * 1.1, x, y + r * 1.0, x, y + r)
        ctx.close_path(); fill(ctx, hexc('e63946'), OUT, max(2, r * 0.08))
        ctx.new_path(); ctx.move_to(x, y - r * 0.6)
        ctx.curve_to(x + sgn * r * 0.7, y - r * 0.9, x + sgn * r * 1.05, y + r * 0.2, x + sgn * r * 0.4, y + r * 0.8)
        ctx.line_to(x, y + r * 0.85); ctx.close_path(); fill(ctx, hexc('fff3c4'))
        ellipse(ctx, x + sgn * r * 0.25, y, r * 0.07, r * 0.12, hexc('5a3a22'), False)
    ctx.set_source_rgba(*hexc('6b4226')); ctx.set_line_width(max(2, r * 0.12)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x, y - r * 0.65); ctx.line_to(x + r * 0.08, y - r * 1.1); ctx.stroke()
    ellipse(ctx, x + r * 0.35, y - r * 1.0, r * 0.3, r * 0.14, hexc('52b043'), rot=-0.4)

def banana(ctx, x, y, r, rot=0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); ctx.move_to(-r, -r * 0.4)
    ctx.curve_to(-r * 0.6, r * 0.7, r * 0.6, r * 0.7, r, -r * 0.4)
    ctx.curve_to(r * 0.45, -r * 0.05, -r * 0.45, -r * 0.05, -r, -r * 0.4); ctx.close_path()
    fill(ctx, hexc('ffd23f'), OUT, max(2, r * 0.07))
    circle(ctx, -r, -r * 0.4, r * 0.08, hexc('6b4226'), False); ctx.restore()

def orange(ctx, x, y, r):
    circle(ctx, x, y, r, hexc('fb8500'))
    circle(ctx, x - r * 0.35, y - r * 0.35, r * 0.18, hexc('ffffff', 0.45), False)
    ellipse(ctx, x + r * 0.25, y - r * 0.95, r * 0.28, r * 0.13, hexc('52b043'), rot=-0.3)

def strawberry(ctx, x, y, r):
    ctx.new_path(); ctx.move_to(x - r, y - r * 0.5)
    ctx.curve_to(x - r, y + r * 0.4, x - r * 0.2, y + r * 1.1, x, y + r * 1.2)
    ctx.curve_to(x + r * 0.2, y + r * 1.1, x + r, y + r * 0.4, x + r, y - r * 0.5)
    ctx.curve_to(x + r * 0.5, y - r * 0.9, x - r * 0.5, y - r * 0.9, x - r, y - r * 0.5); ctx.close_path()
    fill(ctx, hexc('e63946'), OUT, max(2, r * 0.08))
    for dx, dy in [(-0.5, -0.1), (0, 0), (0.5, -0.1), (-0.25, 0.45), (0.25, 0.45), (0, 0.85)]:
        ellipse(ctx, x + dx * r, y + dy * r, r * 0.06, r * 0.1, hexc('ffe8a3'), False)
    for i in range(5):
        a = math.pi + i * math.pi / 4
        ellipse(ctx, x + math.cos(a) * r * 0.4, y - r * 0.7 + math.sin(a) * r * 0.1, r * 0.3, r * 0.1, hexc('52b043'), rot=a)

def grapes(ctx, x, y, r):
    for row, n in enumerate([3, 3, 2, 1]):
        for i in range(n):
            gx = x + (i - (n - 1) / 2) * r * 0.62; gy = y + row * r * 0.55 - r * 0.6
            circle(ctx, gx, gy, r * 0.34, hexc('8e44ad'))
            circle(ctx, gx - r * 0.1, gy - r * 0.1, r * 0.08, hexc('ffffff', 0.5), False)
    ellipse(ctx, x + r * 0.3, y - r * 1.05, r * 0.3, r * 0.13, hexc('52b043'), rot=-0.3)

def nut(ctx, x, y, r):
    ellipse(ctx, x, y + r * 0.15, r * 0.7, r * 0.85, hexc('c68b59'))
    ctx.new_path(); ctx.arc(x, y - r * 0.35, r * 0.8, math.pi, 2 * math.pi); ctx.close_path()
    fill(ctx, hexc('7f5539'), OUT, max(2, r * 0.08))

def butterfly(ctx, x, y, s, t, c1='ff8fab', c2='9d4edd'):
    flap = 0.35 + 0.65 * abs(math.sin(t * 9))
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(x, y); ctx.scale(sgn * flap, 1)
        ellipse(ctx, s * 0.55, -s * 0.35, s * 0.55, s * 0.45, hexc(c1), rot=-0.5)
        ellipse(ctx, s * 0.45, s * 0.35, s * 0.38, s * 0.32, hexc(c2), rot=0.5)
        circle(ctx, s * 0.6, -s * 0.4, s * 0.14, hexc('ffffff', 0.8), False)
        ctx.restore()
    ellipse(ctx, x, y, s * 0.1, s * 0.5, hexc('3b2a4a'), False)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.05)
    for sgn in (-1, 1):
        ctx.new_path(); ctx.move_to(x, y - s * 0.45); ctx.curve_to(x + sgn * s * 0.1, y - s * 0.8, x + sgn * s * 0.3, y - s * 0.85, x + sgn * s * 0.35, y - s * 0.8); ctx.stroke()

# ---------------------------------------------------------------- characters
def _eyes(ctx, x, y, s, blink, mood, look=0):
    for sgn in (-1, 1):
        ex = x + sgn * s * 0.2
        if blink:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.04); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.arc(ex, y, s * 0.07, 0.2, math.pi - 0.2); ctx.stroke()
        else:
            ellipse(ctx, ex, y, s * 0.075, s * 0.095, hexc('2b2033'), False)
            circle(ctx, ex + s * 0.025 + look * s * 0.02, y - s * 0.035, s * 0.028, hexc('ffffff'), False)
        if mood == 'sad':
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.03)
            ctx.new_path(); ctx.move_to(ex - sgn * s * 0.1, y - s * 0.21); ctx.line_to(ex + sgn * s * 0.06, y - s * 0.15); ctx.stroke()

def _mouth(ctx, x, y, s, mood, talk=0):
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.035); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.05:
        ellipse(ctx, x, y + s * 0.02, s * 0.06, s * 0.03 + s * 0.05 * talk, hexc('c9184a'), lw=s * 0.025)
    elif mood == 'sad':
        ctx.new_path(); ctx.arc(x, y + s * 0.1, s * 0.08, math.pi + 0.5, 2 * math.pi - 0.5); ctx.stroke()
    elif mood == 'think':
        ctx.new_path(); ctx.move_to(x - s * 0.05, y + s * 0.02); ctx.line_to(x + s * 0.06, y + s * 0.01); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, y - s * 0.02, s * 0.09, 0.3, math.pi - 0.3); ctx.stroke()

def bunny(ctx, x, y, s, t, mood='happy', talk=0, blink_off=0.0, face=1):
    """x,y = feet centre; s = overall height scale (~ height)."""
    blink = (t + blink_off) % 3.3 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1); x0, y0 = 0, 0
    white, pink = hexc('fbf7f4'), hexc('ffb3c6')
    circle(ctx, x0 - s * 0.3, y0 - s * 0.3, s * 0.12, white)  # tail
    ellipse(ctx, x0 - s * 0.14, y0 - s * 0.04, s * 0.14, s * 0.06, white)
    ellipse(ctx, x0 + s * 0.14, y0 - s * 0.04, s * 0.14, s * 0.06, white)
    ellipse(ctx, x0, y0 - s * 0.3, s * 0.27, s * 0.28, white)  # body
    ellipse(ctx, x0, y0 - s * 0.26, s * 0.16, s * 0.18, hexc('fff0f3'), False)
    droop = 0.5 if mood == 'sad' else 0.0
    wig = math.sin(t * 3) * 0.06
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(x0 + sgn * s * 0.12, y0 - s * 0.78); ctx.rotate(sgn * (0.18 + droop) + wig * sgn)
        ellipse(ctx, 0, -s * 0.2, s * 0.09, s * 0.24, white)
        ellipse(ctx, 0, -s * 0.2, s * 0.045, s * 0.17, pink, False)
        ctx.restore()
    hx, hy = x0, y0 - s * 0.68
    circle(ctx, hx, hy, s * 0.24, white)
    circle(ctx, hx - s * 0.15, hy + s * 0.07, s * 0.05, hexc('ff8fab', 0.55), False)
    circle(ctx, hx + s * 0.15, hy + s * 0.07, s * 0.05, hexc('ff8fab', 0.55), False)
    _eyes(ctx, hx, hy - s * 0.03, s, blink, mood)
    ellipse(ctx, hx, hy + s * 0.05, s * 0.035, s * 0.025, hexc('ff5d8f'), False)
    _mouth(ctx, hx, hy + s * 0.1, s, mood, talk)
    ctx.restore()

def squirrel(ctx, x, y, s, t, mood='happy', talk=0, face=1):
    blink = (t + 1.3) % 3.7 < 0.12
    brown, light = hexc('c97c48'), hexc('f3d2b3')
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    sw = math.sin(t * 2.2) * s * 0.03
    ctx.new_path(); ctx.move_to(-s * 0.15, -s * 0.1)
    ctx.curve_to(-s * 0.7 + sw, -s * 0.1, -s * 0.75 + sw, -s * 0.9, -s * 0.35 + sw, -s * 1.0)
    ctx.curve_to(-s * 0.05 + sw, -s * 1.05, -s * 0.1, -s * 0.75, -s * 0.3, -s * 0.72)
    ctx.curve_to(-s * 0.45, -s * 0.6, -s * 0.35, -s * 0.3, -s * 0.05, -s * 0.3); ctx.close_path()
    fill(ctx, hexc('a8613a'), OUT, s * 0.02)
    ellipse(ctx, -s * 0.1, -s * 0.04, s * 0.13, s * 0.05, brown)
    ellipse(ctx, s * 0.12, -s * 0.04, s * 0.13, s * 0.05, brown)
    ellipse(ctx, 0, -s * 0.28, s * 0.2, s * 0.26, brown)
    ellipse(ctx, s * 0.02, -s * 0.25, s * 0.11, s * 0.17, light, False)
    hx, hy = 0, -s * 0.62
    for sgn in (-1, 1):
        ellipse(ctx, hx + sgn * s * 0.12, hy - s * 0.17, s * 0.06, s * 0.09, brown, rot=sgn * 0.3)
    circle(ctx, hx, hy, s * 0.19, brown)
    ellipse(ctx, hx, hy + s * 0.07, s * 0.11, s * 0.08, light, False)
    _eyes(ctx, hx, hy - s * 0.04, s * 0.85, blink, mood)
    circle(ctx, hx, hy + s * 0.04, s * 0.025, hexc('3b2a4a'), False)
    _mouth(ctx, hx, hy + s * 0.08, s * 0.85, mood, talk)
    ctx.restore()

def think_dots(ctx, x, y, s, t):
    for i in range(3):
        a = clamp(math.sin(t * 4 - i * 0.8) * 0.5 + 0.5)
        circle(ctx, x + i * s * 0.6, y - i * s * 0.5, s * (0.18 + i * 0.08), hexc('ffffff', 0.6 + 0.4 * a))

def heart(ctx, x, y, s, color='ff5d8f', a=1.0):
    ctx.new_path(); ctx.move_to(x, y + s * 0.35)
    ctx.curve_to(x - s * 1.0, y - s * 0.3, x - s * 0.45, y - s * 0.95, x, y - s * 0.4)
    ctx.curve_to(x + s * 0.45, y - s * 0.95, x + s * 1.0, y - s * 0.3, x, y + s * 0.35); ctx.close_path()
    fill(ctx, hexc(color, a), hexc('3b2a4a', a), max(2, s * 0.08))

# ---------------------------------------------------------------- audio
_voices = {}
def voice(name):
    if name not in _voices:
        from piper import PiperVoice
        path = os.path.join(VOICE_DIR, name + ".onnx")
        if not os.path.exists(path):  # fetch a missing piper voice (e.g. en_US-hfc_female-medium)
            import urllib.request
            lang_full, spk, q = name.split('-')
            base = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang_full.split('_')[0]}/{lang_full}/{spk}/{q}/{name}"
            os.makedirs(VOICE_DIR, exist_ok=True)
            for ext in ('.onnx', '.onnx.json'):
                urllib.request.urlretrieve(base + ext, path[:-5] + ext)
        _voices[name] = PiperVoice.load(os.path.join(VOICE_DIR, name + ".onnx"))
    return _voices[name]

VOICES = {'en': 'en_US-hfc_female-medium', 'en_m': 'en_US-ryan-medium', 'hi': 'hi_IN-priyamvada-medium', 'hi_m': 'hi_IN-pratham-medium'}

def tts(txt, lang='en', speed=1.12):
    from piper import SynthesisConfig
    v = voice(VOICES[lang]); buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        v.synthesize_wav(txt, wf, syn_config=SynthesisConfig(length_scale=speed, noise_scale=0.6, noise_w_scale=0.7))
    buf.seek(0)
    with wave.open(buf, 'rb') as wf:
        sr = wf.getframerate(); a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if sr != SR:
        a = np.interp(np.linspace(0, len(a), int(len(a) * SR / sr), endpoint=False), np.arange(len(a)), a)
    # trim silence
    idx = np.where(np.abs(a) > 0.01)[0]
    if len(idx): a = a[max(0, idx[0] - 300): idx[-1] + 1200]
    return a.astype(np.float32)

def envelope(a, frame_len=None):
    """per-video-frame loudness 0..1 for mouth animation"""
    n = int(len(a) / SR * FPS) + 1; hop = SR / FPS
    e = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a) else 0 for i in range(n)])
    return np.clip(e / (e.max() + 1e-6) * 1.4, 0, 1)

NOTE = lambda m: 440.0 * 2 ** ((m - 69) / 12)

def music(dur, bpm=100, seed=1, key=60, mood='happy', vol=0.11):
    rng = random.Random(seed)
    n = int(dur * SR); out = np.zeros(n + SR * 2, dtype=np.float32)
    beat = 60 / bpm
    prog = {'happy': [(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)],
            'calm': [(0, 4, 7), (5, 9, 12), (9, 12, 16), (7, 11, 14)],
            'march': [(0, 4, 7), (5, 9, 12), (2, 5, 9), (7, 11, 14)],
            'dreamy': [(0, 4, 7, 11), (2, 5, 9), (5, 9, 12, 16), (4, 7, 11)],
            'bounce': [(0, 4, 7), (9, 12, 16), (2, 5, 9), (7, 11, 14)]}[mood]
    scale = [0, 2, 4, 7, 9, 12, 14, 16]
    def pluck(f, length, amp, bright=3):
        tt = np.arange(int(length * SR)) / SR
        w = sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.6 for k in range(1, bright + 1))
        return (w * np.exp(-tt * 4.5) * amp * np.minimum(1, tt * 200)).astype(np.float32)
    def add(sig, t0):
        i = int(t0 * SR); j = min(len(out), i + len(sig))
        if j > i: out[i:j] += sig[:j - i]
    t, bar = 0.0, 0
    while t < dur:
        ch = prog[bar % 4]
        add(pluck(NOTE(key - 24 + ch[0]), beat * 2, 0.5, 2), t)
        add(pluck(NOTE(key - 24 + ch[0]), beat * 2, 0.4, 2), t + beat * 2)
        for b in range(4):
            for k, iv in enumerate(ch):
                add(pluck(NOTE(key - 12 + iv), beat * 1.2, 0.12, 2), t + b * beat + k * 0.01)
        for e in range(8):
            if rng.random() < 0.55:
                add(pluck(NOTE(key + rng.choice(scale) + (0 if rng.random() < 0.7 else 12)), beat, 0.18, 4), t + e * beat / 2)
        # soft shaker
        for e in range(8):
            noise = np.array([rng.uniform(-1, 1) for _ in range(int(0.05 * SR))], dtype=np.float32)
            add(noise * np.exp(-np.arange(len(noise)) / SR * 70) * 0.03, t + e * beat / 2)
        t += beat * 4; bar += 1
    out = out[:n]; out /= (np.abs(out).max() + 1e-6)
    fade = int(SR * 1.5); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return out * vol

def chime(length=0.8, f=1320):
    tt = np.arange(int(length * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) * 0.5 + np.sin(2 * np.pi * f * 1.5 * tt) * 0.3) * np.exp(-tt * 5) * 0.25

# ---------------------------------------------------------------- timeline + render
class Scene:
    def __init__(self, draw, lines=None, pad=0.6, min_dur=0.0, cap=None, sfx=None):
        """lines: list of (text_for_tts, lang, caption_text_or_None)"""
        self.draw, self.lines, self.pad, self.min_dur, self.cap, self.sfx = draw, lines or [], pad, min_dur, cap, sfx

def build(scenes, lead=0.5, gap=0.35, grid=None):
    """synthesize narration and lay out timeline. returns (scenes with .t0/.dur/.caps, voice track)
    grid: if set (seconds, e.g. one bar), every line starts on the next grid point (for rhymes to a beat)."""
    t = 0.0; clips = []
    for sc in scenes:
        sc.t0 = t; cur = lead if sc is scenes[0] else 0.25; sc.caps = []; sc.env = []
        for (txt, lang, cap) in sc.lines:
            a = tts(txt, lang)
            d = len(a) / SR
            if grid:
                cur = math.ceil((t + cur - 1e-6) / grid) * grid - t
            clips.append((t + cur, a)); sc.caps.append((cur, cur + d, cap)); sc.env.append((cur, envelope(a)))
            cur += d + gap
        sc.dur = max(cur - gap + sc.pad, sc.min_dur)
        t += sc.dur
    total = t
    track = np.zeros(int((total + 1) * SR), dtype=np.float32)
    for t0, a in clips:
        i = int(t0 * SR); track[i:i + len(a)] += a
    for sc in scenes:
        if sc.sfx:
            for (st, sig) in sc.sfx:
                i = int((sc.t0 + st) * SR); track[i:i + len(sig)] += sig[:max(0, len(track) - i)]
    return scenes, track[:int(total * SR)], total

def talk_level(sc, lt):
    for (st, env) in sc.env:
        k = int((lt - st) * FPS)
        if 0 <= k < len(env): return env[k]
    return 0.0

def cap_at(sc, lt):
    for (a, b, c) in sc.caps:
        if a - 0.15 <= lt <= b + 0.25 and c: return c
    return None

def render(scenes, track, total, W, H, out, bpm=100, mood='happy', seed=1, key=60, vertical=False):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmpv = out.replace('.mp4', '.video.tmp.mp4'); tmpa = out.replace('.mp4', '.audio.wav')
    mus = music(total, bpm=bpm, seed=seed, key=key, mood=mood)
    mix = track[:len(mus)] * 0.95 + mus[:len(track)]
    mix = np.clip(mix / max(1.0, np.abs(mix).max() / 0.95), -1, 1)
    with wave.open(tmpa, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmpv], stdin=subprocess.PIPE)
    nframes = int(total * FPS)
    si = 0
    for f in range(nframes):
        T = f / FPS
        while si < len(scenes) - 1 and T >= scenes[si].t0 + scenes[si].dur: si += 1
        sc = scenes[si]; lt = T - sc.t0
        ctx.save(); sc.draw(ctx, W, H, lt, sc, T); ctx.restore()
        c = cap_at(sc, lt)
        if c: caption(ctx, W, H, c, 1.0, vertical)
        # fade between scenes
        fin = clamp(lt / 0.3); fout = clamp((sc.dur - lt) / 0.3) if si < len(scenes) - 1 else clamp((sc.dur - lt) / 0.8)
        k = min(fin if si > 0 else clamp(lt / 0.6), fout)
        if k < 1:
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(1, 1, 1, 1 - k); ctx.fill()
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    tmpo = out.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmpv, '-i', tmpa, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100',
                    '-shortest', '-movflags', '+faststart', tmpo], check=True)
    os.replace(tmpo, out); os.remove(tmpv); os.remove(tmpa)
    return out

def still(scenes, W, H, times, path_prefix, vertical=False):
    """render stills at global times for checking"""
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    paths = []
    for T in times:
        si = 0
        while si < len(scenes) - 1 and T >= scenes[si].t0 + scenes[si].dur: si += 1
        sc = scenes[si]; lt = T - sc.t0
        ctx.save(); sc.draw(ctx, W, H, lt, sc, T); ctx.restore()
        c = cap_at(sc, lt)
        if c: caption(ctx, W, H, c, 1.0, vertical)
        pth = f"{path_prefix}_{T:05.1f}.png"; surf.write_to_png(pth); paths.append(pth)
    return paths

# ================================================================ additions 2026-12-21
def tortoise(ctx, x, y, s, t, mood='happy', talk=0, face=1, walk=0.0):
    """x,y = feet centre; s ~ shell width. walk: phase for leg motion (0 = still)."""
    blink = (t + 0.7) % 3.9 < 0.12
    green, shell, shell2 = hexc('8bc34a'), hexc('d4a373'), hexc('a47148')
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    lg = math.sin(walk * 6) * s * 0.04
    for i, lx in enumerate((-0.3, -0.12, 0.12, 0.3)):
        d = lg if i % 2 == 0 else -lg
        rrect(ctx, lx * s - s * 0.07 + d, -s * 0.16, s * 0.14, s * 0.18, s * 0.05); fill(ctx, green, OUT, s * 0.015)
    ctx.new_path(); ctx.move_to(-s * 0.5, -s * 0.13); ctx.line_to(-s * 0.64, -s * 0.08); ctx.line_to(-s * 0.48, -s * 0.2); ctx.close_path()
    fill(ctx, green, OUT, s * 0.015)  # tail
    # neck + head
    bob = math.sin(walk * 6) * s * 0.015
    ellipse(ctx, s * 0.5, -s * 0.28 + bob, s * 0.11, s * 0.09, green, rot=-0.5)
    hx, hy = s * 0.62, -s * 0.42 + bob
    ellipse(ctx, hx, hy, s * 0.17, s * 0.15, green)
    circle(ctx, hx + s * 0.08, hy + s * 0.05, s * 0.035, hexc('ff8fab', 0.6), False)
    ctx.save(); ctx.translate(hx - s * 0.02, hy); _eyes(ctx, 0, -s * 0.02, s * 0.42, blink, mood); ctx.restore()
    _mouth(ctx, hx + s * 0.03, hy + s * 0.06, s * 0.42, mood, talk)
    # shell
    ctx.new_path(); ctx.move_to(-s * 0.52, -s * 0.12)
    ctx.curve_to(-s * 0.5, -s * 0.7, s * 0.5, -s * 0.7, s * 0.52, -s * 0.12); ctx.close_path()
    fill(ctx, shell, OUT, s * 0.02)
    for (px, py, r) in [(0, -0.36, 0.12), (-0.28, -0.24, 0.09), (0.28, -0.24, 0.09)]:
        ctx.new_path()
        for i in range(6):
            a = i * math.pi / 3
            ctx.line_to(px * s + math.cos(a) * r * s, py * s + math.sin(a) * r * s)
        ctx.close_path(); fill(ctx, shell2, OUT, s * 0.012)
    rrect(ctx, -s * 0.55, -s * 0.17, s * 1.1, s * 0.07, s * 0.035); fill(ctx, hexc('e9c46a'), OUT, s * 0.012)
    ctx.restore()

def penguin(ctx, x, y, s, t, talk=0, face=1, waddle=0.0, scarf='e63946', flap=0.0):
    """x,y feet; s ~ height."""
    blink = (t + 2.1) % 3.5 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.sin(waddle * 7) * 0.08); ctx.scale(face, 1)
    black, white, orng = hexc('2b2d42'), hexc('fbfbff'), hexc('fb8500')
    for sgn in (-1, 1):
        ellipse(ctx, sgn * s * 0.12, -s * 0.02, s * 0.1, s * 0.04, orng)
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(sgn * s * 0.24, -s * 0.5); ctx.rotate(sgn * (0.25 + flap * 0.9))
        ellipse(ctx, 0, s * 0.14, s * 0.07, s * 0.2, black); ctx.restore()
    ellipse(ctx, 0, -s * 0.42, s * 0.27, s * 0.4, black)
    ellipse(ctx, 0, -s * 0.36, s * 0.2, s * 0.32, white, False)
    hy = -s * 0.8
    circle(ctx, 0, hy, s * 0.2, black)
    ellipse(ctx, 0, hy + s * 0.03, s * 0.15, s * 0.13, white, False)
    _eyes(ctx, 0, hy - s * 0.01, s * 0.55, blink, 'happy')
    circle(ctx, -s * 0.1, hy + s * 0.07, s * 0.025, hexc('ff8fab', 0.7), False)
    circle(ctx, s * 0.1, hy + s * 0.07, s * 0.025, hexc('ff8fab', 0.7), False)
    op = talk * s * 0.04
    ctx.new_path(); ctx.move_to(-s * 0.05, hy + s * 0.05); ctx.line_to(s * 0.05, hy + s * 0.05); ctx.line_to(0, hy + s * 0.1); ctx.close_path()
    fill(ctx, orng, OUT, s * 0.01)
    if op > 1:
        ctx.new_path(); ctx.move_to(-s * 0.04, hy + s * 0.06 + op); ctx.line_to(s * 0.04, hy + s * 0.06 + op); ctx.line_to(0, hy + s * 0.11 + op); ctx.close_path()
        fill(ctx, orng, OUT, s * 0.01)
    rrect(ctx, -s * 0.2, hy + s * 0.15, s * 0.4, s * 0.07, s * 0.035); fill(ctx, hexc(scarf), OUT, s * 0.012)
    rrect(ctx, s * 0.06, hy + s * 0.17, s * 0.07, s * 0.18, s * 0.03); fill(ctx, hexc(scarf), OUT, s * 0.012)
    ctx.restore()

def owl(ctx, x, y, s, t, talk=0, face=1):
    """x,y = feet; s ~ height. Wise owl teacher with round glasses."""
    blink = (t + 0.4) % 4.1 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    brown, cream = hexc('9c6644'), hexc('f6e7c1')
    for sgn in (-1, 1):
        ellipse(ctx, sgn * s * 0.1, -s * 0.02, s * 0.07, s * 0.03, hexc('fb8500'))
    ellipse(ctx, 0, -s * 0.4, s * 0.32, s * 0.4, brown)
    ellipse(ctx, 0, -s * 0.33, s * 0.21, s * 0.28, cream, False)
    for i in range(3):
        for j in range(2):
            ctx.new_path(); ctx.arc(-s * 0.06 + j * s * 0.12 - (i % 2) * s * 0.06 + s * 0.03, -s * 0.42 + i * s * 0.09, s * 0.035, 0.2, math.pi - 0.2)
            ctx.set_source_rgba(*hexc('c9a66b')); ctx.set_line_width(s * 0.012); ctx.stroke()
    wf = math.sin(t * 2) * 0.08
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(sgn * s * 0.3, -s * 0.48); ctx.rotate(sgn * (0.15 + wf))
        ellipse(ctx, 0, s * 0.12, s * 0.08, s * 0.2, hexc('7f5539')); ctx.restore()
    for sgn in (-1, 1):
        ctx.new_path(); ctx.move_to(sgn * s * 0.12, -s * 0.74); ctx.line_to(sgn * s * 0.26, -s * 0.9); ctx.line_to(sgn * s * 0.26, -s * 0.7); ctx.close_path()
        fill(ctx, brown, OUT, s * 0.012)
    for sgn in (-1, 1):
        circle(ctx, sgn * s * 0.13, -s * 0.6, s * 0.12, hexc('ffffff'))
        if blink:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.02)
            ctx.new_path(); ctx.arc(sgn * s * 0.13, -s * 0.6, s * 0.05, 0.2, math.pi - 0.2); ctx.stroke()
        else:
            circle(ctx, sgn * s * 0.13, -s * 0.6, s * 0.055, hexc('2b2033'), False)
            circle(ctx, sgn * s * 0.13 + s * 0.02, -s * 0.62, s * 0.018, hexc('ffffff'), False)
        ctx.new_path(); ctx.arc(sgn * s * 0.13, -s * 0.6, s * 0.12, 0, 2 * math.pi)
        ctx.set_source_rgba(*hexc('6d597a')); ctx.set_line_width(s * 0.02); ctx.stroke()
    op = talk * s * 0.04
    ctx.new_path(); ctx.move_to(-s * 0.04, -s * 0.5); ctx.line_to(s * 0.04, -s * 0.5); ctx.line_to(0, -s * 0.43 + op); ctx.close_path()
    fill(ctx, hexc('fb8500'), OUT, s * 0.01)
    ctx.restore()

def earth(ctx, x, y, r, spin=0.0):
    """Simple cartoon globe; spin shifts the land blobs."""
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r); ctx.set_source_rgba(*hexc('3a86ff')); ctx.fill()
    blobs = [(0.0, -0.3, 0.32, 0.22), (0.9, 0.25, 0.28, 0.35), (1.9, -0.1, 0.38, 0.25), (2.9, 0.35, 0.22, 0.18), (4.0, -0.35, 0.3, 0.2), (5.0, 0.15, 0.3, 0.3)]
    for (lon, lat, rx, ry) in blobs:
        a = lon + spin
        cx = math.sin(a)
        if math.cos(a) > -0.2:
            ellipse(ctx, x + cx * r * 0.85, y + lat * r * 1.6, rx * r * max(0.25, math.cos(a)), ry * r, hexc('52b043'), False)
    ellipse(ctx, x, y - r * 0.95, r * 0.55, r * 0.14, hexc('ffffff'), False)
    ellipse(ctx, x, y + r * 0.97, r * 0.5, r * 0.12, hexc('ffffff'), False)
    ctx.restore()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*OUT); ctx.set_line_width(max(3, r * 0.04)); ctx.stroke()

def snowflake(ctx, x, y, s, rot=0.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(max(2, s * 0.14)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        ctx.save(); ctx.rotate(i * math.pi / 3)
        ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(0, -s); ctx.stroke()
        ctx.new_path(); ctx.move_to(0, -s * 0.55); ctx.line_to(-s * 0.25, -s * 0.8); ctx.move_to(0, -s * 0.55); ctx.line_to(s * 0.25, -s * 0.8); ctx.stroke()
        ctx.restore()
    ctx.restore()

def snow_ground(ctx, W, H, y):
    ctx.new_path(); ctx.move_to(0, y)
    ctx.curve_to(W * 0.3, y - H * 0.06, W * 0.6, y + H * 0.05, W, y - H * 0.03)
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); fill(ctx, hexc('f1f7ff'), OUT, 4)
    ctx.new_path(); ctx.move_to(0, y + H * 0.08)
    ctx.curve_to(W * 0.4, y + H * 0.02, W * 0.7, y + H * 0.12, W, y + H * 0.06)
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); fill(ctx, hexc('dbe9fb'), OUT, 3)

def pine(ctx, x, y, s, snow=True):
    rrect(ctx, x - s * 0.08, y - s * 0.25, s * 0.16, s * 0.25, s * 0.03); fill(ctx, hexc('7f5539'), OUT, 3)
    for i, (w, yy) in enumerate([(0.55, 0.2), (0.45, 0.5), (0.33, 0.78)]):
        ctx.new_path(); ctx.move_to(x - w * s, y - yy * s); ctx.line_to(x + w * s, y - yy * s); ctx.line_to(x, y - (yy + 0.42) * s); ctx.close_path()
        fill(ctx, hexc('2d6a4f'), OUT, 3)
        if snow:
            ctx.new_path(); ctx.move_to(x - w * s * 0.35, y - (yy + 0.27) * s); ctx.line_to(x + w * s * 0.35, y - (yy + 0.27) * s); ctx.line_to(x, y - (yy + 0.42) * s); ctx.close_path()
            fill(ctx, hexc('ffffff'))

def shape(ctx, kind, x, y, s, color, rot=0.0, lw=None):
    """kind: circle, square, triangle, rectangle, star, heart, oval"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    lw = lw or max(3, s * 0.06)
    if kind == 'circle':
        ctx.new_path(); ctx.arc(0, 0, s, 0, 2 * math.pi); fill(ctx, hexc(color), OUT, lw)
    elif kind == 'square':
        rrect(ctx, -s, -s, 2 * s, 2 * s, s * 0.08); fill(ctx, hexc(color), OUT, lw)
    elif kind == 'rectangle':
        rrect(ctx, -s * 0.65, -s * 1.1, s * 1.3, s * 2.2, s * 0.08); fill(ctx, hexc(color), OUT, lw)
    elif kind == 'triangle':
        ctx.new_path(); ctx.move_to(0, -s * 1.05); ctx.line_to(s * 1.15, s * 0.85); ctx.line_to(-s * 1.15, s * 0.85); ctx.close_path()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); fill(ctx, hexc(color), OUT, lw)
    elif kind == 'star':
        ctx.restore(); star(ctx, x, y, s * 1.1, color, rot); return
    elif kind == 'heart':
        ctx.restore(); heart(ctx, x, y + s * 0.2, s * 1.3, color); return
    elif kind == 'oval':
        ctx.restore(); ellipse(ctx, x, y, s * 1.3, s * 0.8, hexc(color), rot=rot, lw=lw); return
    ctx.restore()

def finish_flags(ctx, x, y, h, t):
    for sgn in (-1, 1):
        rrect(ctx, x + sgn * h * 0.5 - h * 0.02, y - h, h * 0.04, h, h * 0.02); fill(ctx, hexc('8d6e63'), OUT, 3)
    ctx.set_source_rgba(*hexc('e63946')); ctx.set_line_width(h * 0.04)
    ctx.new_path(); ctx.move_to(x - h * 0.5, y - h * 0.92)
    ctx.curve_to(x - h * 0.2, y - h * 0.82 + math.sin(t * 3) * 6, x + h * 0.2, y - h * 0.82, x + h * 0.5, y - h * 0.92); ctx.stroke()
    for i in range(7):
        px = x - h * 0.45 + i * h * 0.15
        ctx.new_path(); ctx.move_to(px - h * 0.05, y - h * 0.9); ctx.line_to(px + h * 0.05, y - h * 0.9); ctx.line_to(px, y - h * 0.78 + math.sin(t * 4 + i) * 3); ctx.close_path()
        fill(ctx, hexc(['ffd23f', '3a86ff', '52b043'][i % 3]), OUT, 2)

def bush(ctx, x, y, s, berries=False):
    ctx.new_path()
    for dx, dy, r in [(-0.5, -0.3, 0.45), (0, -0.5, 0.55), (0.5, -0.3, 0.45)]:
        ctx.new_sub_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(5); ctx.stroke_preserve(); ctx.set_source_rgba(*hexc('40916c')); ctx.fill()
    if berries:
        for dx, dy in [(-0.5, -0.4), (0.1, -0.7), (0.45, -0.35), (-0.1, -0.25)]:
            circle(ctx, x + dx * s, y + dy * s, s * 0.07, hexc('e63946'), lw=2)

def path_road(ctx, W, H, y0):
    ctx.new_path(); ctx.move_to(0, y0); ctx.curve_to(W * 0.3, y0 - 20, W * 0.7, y0 + 20, W, y0 - 10)
    ctx.line_to(W, y0 + H * 0.12); ctx.curve_to(W * 0.7, y0 + H * 0.13, W * 0.3, y0 + H * 0.1, 0, y0 + H * 0.12); ctx.close_path()
    fill(ctx, hexc('e9c46a'), OUT, 4)

# ================================================================ additions 2026-12-22
def chameleon(ctx, x, y, s, t, color='52b043', talk=0, face=1, walk=0.0):
    """Mo the chameleon. x,y = feet; s ~ body length. color = hex body colour."""
    blink = (t + 1.1) % 3.6 < 0.12
    body = hexc(color)
    r, g, b, _ = body
    dark = (r * 0.7, g * 0.7, b * 0.7, 1)
    light = (min(1, r * 0.6 + 0.4), min(1, g * 0.6 + 0.4), min(1, b * 0.6 + 0.4), 1)
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    # curly tail
    ctx.new_path(); ctx.move_to(-s * 0.38, -s * 0.3)
    ctx.curve_to(-s * 0.7, -s * 0.28, -s * 0.78, -s * 0.02, -s * 0.6, s * 0.0)
    ctx.curve_to(-s * 0.45, s * 0.02, -s * 0.45, -s * 0.15, -s * 0.56, -s * 0.14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.1); ctx.stroke_preserve()
    ctx.set_source_rgba(*body); ctx.set_line_width(s * 0.075); ctx.stroke()
    # legs
    lg = math.sin(walk * 6) * s * 0.03
    for i, lx in enumerate((-0.22, 0.2)):
        d = lg if i == 0 else -lg
        ctx.new_path(); ctx.move_to(lx * s, -s * 0.25); ctx.line_to(lx * s + d - s * 0.04, -s * 0.12); ctx.line_to(lx * s + d, 0)
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.075); ctx.stroke_preserve()
        ctx.set_source_rgba(*dark); ctx.set_line_width(s * 0.05); ctx.stroke()
        ellipse(ctx, lx * s + d, 0, s * 0.05, s * 0.025, dark, lw=s * 0.01)
    # body
    ctx.new_path(); ctx.move_to(-s * 0.42, -s * 0.28)
    ctx.curve_to(-s * 0.35, -s * 0.6, s * 0.25, -s * 0.62, s * 0.36, -s * 0.36)
    ctx.curve_to(s * 0.3, -s * 0.16, -s * 0.3, -s * 0.12, -s * 0.42, -s * 0.28); ctx.close_path()
    fill(ctx, body, OUT, s * 0.018)
    ellipse(ctx, 0, -s * 0.24, s * 0.26, s * 0.06, light, False)
    for i in range(4):
        circle(ctx, -s * 0.2 + i * s * 0.13, -s * 0.42 - math.sin(i) * s * 0.02, s * 0.03, dark, False)
    # crest spikes
    for i in range(5):
        px = -s * 0.25 + i * s * 0.11
        py = -s * 0.53 + abs(i - 2) * s * 0.015
        ctx.new_path(); ctx.move_to(px - s * 0.04, py + s * 0.02); ctx.line_to(px, py - s * 0.05); ctx.line_to(px + s * 0.04, py + s * 0.02); ctx.close_path()
        fill(ctx, dark, OUT, s * 0.008)
    # head
    hx, hy = s * 0.42, -s * 0.42
    ctx.new_path(); ctx.move_to(s * 0.25, -s * 0.5)
    ctx.curve_to(s * 0.35, -s * 0.66, s * 0.62, -s * 0.56, s * 0.64, -s * 0.38)
    ctx.curve_to(s * 0.62, -s * 0.26, s * 0.38, -s * 0.24, s * 0.28, -s * 0.3); ctx.close_path()
    fill(ctx, body, OUT, s * 0.018)
    # big eye turret
    circle(ctx, hx, hy - s * 0.06, s * 0.1, light, lw=s * 0.015)
    if blink:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.015)
        ctx.new_path(); ctx.arc(hx, hy - s * 0.06, s * 0.05, 0.2, math.pi - 0.2); ctx.stroke()
    else:
        circle(ctx, hx + s * 0.02 + math.sin(t * 0.9) * s * 0.015, hy - s * 0.06, s * 0.045, hexc('2b2033'), False)
        circle(ctx, hx + s * 0.035, hy - s * 0.08, s * 0.015, hexc('ffffff'), False)
    circle(ctx, s * 0.55, -s * 0.36, s * 0.025, hexc('ff8fab', 0.7), False)
    # mouth
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.014); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.05:
        ellipse(ctx, s * 0.56, -s * 0.3, s * 0.035, s * 0.012 + s * 0.025 * talk, hexc('c9184a'), lw=s * 0.01)
    else:
        ctx.new_path(); ctx.move_to(s * 0.47, -s * 0.31); ctx.curve_to(s * 0.52, -s * 0.28, s * 0.58, -s * 0.28, s * 0.62, -s * 0.32); ctx.stroke()
    ctx.restore()

def bee(ctx, x, y, s, t, talk=0, face=1, wing=True):
    """Friendly bee. x,y = body centre; s ~ body length."""
    blink = (t + 0.5) % 3.2 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    fl = 0.4 + 0.6 * abs(math.sin(t * 30)) if wing else 0.8
    for dx in (-0.08, 0.1):
        ctx.save(); ctx.translate(dx * s, -s * 0.3); ctx.scale(1, fl)
        ellipse(ctx, 0, -s * 0.18, s * 0.17, s * 0.24, hexc('e0f7ff', 0.85), lw=s * 0.02); ctx.restore()
    # stinger-free round body with stripes
    ctx.save(); ctx.new_path(); ctx.scale(1, 1)
    ellipse(ctx, 0, 0, s * 0.45, s * 0.33, hexc('ffd23f'), lw=s * 0.03)
    ctx.new_path(); ctx.save(); ctx.scale(s * 0.45, s * 0.33); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.clip()
    for sx in (-0.22, 0.02):
        ctx.rectangle(sx * s, -s, s * 0.12, 2 * s); ctx.set_source_rgba(*hexc('3b2a4a')); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.save(); ctx.scale(s * 0.45, s * 0.33); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.03); ctx.stroke()
    # head
    hx = s * 0.42
    circle(ctx, hx, -s * 0.05, s * 0.22, hexc('ffd23f'), lw=s * 0.025)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.025); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for d in (-0.07, 0.07):
        ctx.new_path(); ctx.move_to(hx + d * s, -s * 0.24); ctx.curve_to(hx + d * s * 1.5, -s * 0.4, hx + d * s * 2.5, -s * 0.42, hx + d * s * 2.6, -s * 0.45); ctx.stroke()
        circle(ctx, hx + d * s * 2.6, -s * 0.46, s * 0.035, hexc('3b2a4a'), False)
    _eyes(ctx, hx + s * 0.03, -s * 0.08, s * 0.7, blink, 'happy')
    circle(ctx, hx + s * 0.16, -s * 0.0, s * 0.03, hexc('ff8fab', 0.7), False)
    _mouth(ctx, hx + s * 0.03, -s * 0.0, s * 0.7, 'happy', talk)
    ctx.restore()

def honeycomb(ctx, x, y, r, cols, rows, fill_fn=None):
    """grid of hexagons; fill_fn(i,j) -> (hexcolor, alpha) or None"""
    w = r * math.sqrt(3)
    for j in range(rows):
        for i in range(cols):
            cx = x + i * w + (w / 2 if j % 2 else 0); cy = y + j * r * 1.5
            ctx.new_path()
            for k in range(6):
                a = math.pi / 6 + k * math.pi / 3
                ctx.line_to(cx + math.cos(a) * r, cy + math.sin(a) * r)
            ctx.close_path()
            c = fill_fn(i, j) if fill_fn else ('f6d365', 1.0)
            fill(ctx, hexc(c[0], c[1]), hexc('b5838d'), max(2, r * 0.1))

def hive(ctx, x, y, s):
    """garden beehive box (keeper's hive) on legs. x,y = ground centre."""
    for dx in (-0.3, 0.3):
        rrect(ctx, x + dx * s - s * 0.04, y - s * 0.25, s * 0.08, s * 0.25, s * 0.02); fill(ctx, hexc('8d6e63'), OUT, 3)
    for k, c in enumerate(['f4a261', 'e9c46a', 'f4a261']):
        rrect(ctx, x - s * 0.45, y - s * 0.25 - (k + 1) * s * 0.28, s * 0.9, s * 0.28, s * 0.03); fill(ctx, hexc(c), OUT, 4)
    ctx.new_path(); ctx.move_to(x - s * 0.55, y - s * 1.09); ctx.line_to(x + s * 0.55, y - s * 1.09); ctx.line_to(x, y - s * 1.35); ctx.close_path()
    fill(ctx, hexc('e76f51'), OUT, 4)
    rrect(ctx, x - s * 0.14, y - s * 0.37, s * 0.28, s * 0.08, s * 0.04); fill(ctx, hexc('3b2a4a'))

def frog(ctx, x, y, s, t, talk=0, face=1, hop=0.0, color='6cc551'):
    """Freddie the frog. x,y = feet (sitting); s ~ width. hop 0..1 stretches legs."""
    blink = (t + 0.9) % 3.4 < 0.12
    g = hexc(color); belly = hexc('d8f3b8')
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    # back legs
    for sgn in (-1, 1):
        if hop > 0.05:
            ellipse(ctx, sgn * s * 0.32, s * 0.05 * hop, s * 0.1, s * 0.22 * (0.6 + hop), g, rot=sgn * 0.5)
            ellipse(ctx, sgn * s * 0.38, s * 0.22 * hop + s * 0.02, s * 0.14, s * 0.05, g)
        else:
            ellipse(ctx, sgn * s * 0.33, -s * 0.12, s * 0.2, s * 0.14, g)
            ellipse(ctx, sgn * s * 0.42, -s * 0.01, s * 0.16, s * 0.05, g)
    ellipse(ctx, 0, -s * 0.25, s * 0.38, s * 0.27, g, lw=s * 0.02)
    ellipse(ctx, 0, -s * 0.19, s * 0.24, s * 0.17, belly, False)
    for sgn in (-1, 1):
        ellipse(ctx, sgn * s * 0.15, -s * 0.03, s * 0.08, s * 0.04, g)
    # eyes on top
    for sgn in (-1, 1):
        ex, ey = sgn * s * 0.18, -s * 0.5
        circle(ctx, ex, ey, s * 0.12, g, lw=s * 0.02)
        circle(ctx, ex, ey, s * 0.085, hexc('ffffff'), False)
        if blink:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.02)
            ctx.new_path(); ctx.arc(ex, ey, s * 0.05, 0.2, math.pi - 0.2); ctx.stroke()
        else:
            circle(ctx, ex + s * 0.01, ey + s * 0.01, s * 0.05, hexc('2b2033'), False)
            circle(ctx, ex + s * 0.025, ey - s * 0.01, s * 0.017, hexc('ffffff'), False)
    for sgn in (-1, 1):
        circle(ctx, sgn * s * 0.24, -s * 0.3, s * 0.04, hexc('ff8fab', 0.6), False)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.02); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.05:
        ellipse(ctx, 0, -s * 0.3, s * 0.1, s * 0.02 + s * 0.05 * talk, hexc('c9184a'), lw=s * 0.015)
    else:
        ctx.new_path(); ctx.arc(0, -s * 0.42, s * 0.16, 0.6, math.pi - 0.6); ctx.stroke()
    ctx.restore()

def lily_pad(ctx, x, y, s, flower_col=None):
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.scale(s, s * 0.35)
    ctx.arc(0, 0, 1, 0.25, 2 * math.pi - 0.05); ctx.line_to(0, 0); ctx.close_path(); ctx.restore()
    fill(ctx, hexc('40916c'), OUT, 3)
    ctx.set_source_rgba(*hexc('2d6a4f')); ctx.set_line_width(2)
    for a in (2.0, 3.0, 4.2, 5.2):
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + math.cos(a) * s * 0.8, y + math.sin(a) * s * 0.28); ctx.stroke()
    if flower_col:
        for i in range(6):
            a = i * math.pi / 3
            ellipse(ctx, x - s * 0.4 + math.cos(a) * s * 0.12, y - s * 0.12 + math.sin(a) * s * 0.06, s * 0.1, s * 0.05, hexc(flower_col), rot=a, lw=2)
        circle(ctx, x - s * 0.4, y - s * 0.12, s * 0.05, hexc('ffd23f'), lw=2)

def sunflower(ctx, x, y, s, grow=1.0, t=0):
    """grow 0..1: 0 = seed in soil, 0.15 sprout, 0.5 tall stem with bud, 1 full flower. s ~ full height."""
    if grow <= 0.02:
        ellipse(ctx, x, y - s * 0.02, s * 0.03, s * 0.02, hexc('6b4226')); return
    h = s * clamp(grow / 0.8) * 0.9
    sway = math.sin(t * 1.5) * s * 0.01
    ctx.set_source_rgba(*OUT); ctx.set_line_width(max(4, s * 0.035)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x, y - h * 0.5, x + sway, y - h * 0.7, x + sway, y - h); ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc('4caf50')); ctx.set_line_width(max(2, s * 0.022)); ctx.stroke()
    nleaf = 1 if grow < 0.3 else (2 if grow < 0.55 else 4)
    for k in range(nleaf):
        sgn = -1 if k % 2 == 0 else 1
        ly = y - h * (0.85 if nleaf == 1 else 0.25 + k * 0.17)
        ls = s * (0.06 if grow < 0.3 else 0.1)
        ellipse(ctx, x + sgn * ls * 0.9, ly, ls, ls * 0.45, hexc('52b043'), rot=sgn * -0.5, lw=3)
    if grow > 0.45:
        bloom = clamp((grow - 0.6) / 0.4)
        cx, cy = x + sway, y - h
        if bloom <= 0.01:
            ellipse(ctx, cx, cy, s * 0.05, s * 0.07, hexc('52b043'), lw=3)
        else:
            pr = s * (0.06 + 0.09 * bloom)
            for i in range(14):
                a = i * 2 * math.pi / 14 + t * 0.1
                ellipse(ctx, cx + math.cos(a) * pr * 1.25, cy + math.sin(a) * pr * 1.25, pr * 0.6, pr * 0.24, hexc('ffd23f'), rot=a, lw=2)
            circle(ctx, cx, cy, pr * 0.85, hexc('7f5539'), lw=3)
            for i in range(8):
                a = i * 2.4
                circle(ctx, cx + math.cos(a) * pr * 0.45 * (i / 8), cy + math.sin(a) * pr * 0.45 * (i / 8), pr * 0.07, hexc('5a3a22'), False)
            if bloom > 0.8:
                for sgn in (-1, 1):
                    circle(ctx, cx + sgn * pr * 0.3, cy - pr * 0.1, pr * 0.08, hexc('2b2033'), False)
                ctx.set_source_rgba(*hexc('2b2033')); ctx.set_line_width(max(2, pr * 0.06))
                ctx.new_path(); ctx.arc(cx, cy + pr * 0.05, pr * 0.3, 0.4, math.pi - 0.4); ctx.stroke()

def soil_mound(ctx, x, y, w):
    ctx.new_path(); ctx.move_to(x - w / 2, y); ctx.curve_to(x - w * 0.3, y - w * 0.18, x + w * 0.3, y - w * 0.18, x + w / 2, y); ctx.close_path()
    fill(ctx, hexc('8d5a3b'), OUT, 4)
    for i in range(5):
        circle(ctx, x - w * 0.3 + i * w * 0.15, y - w * 0.05 - (i % 2) * w * 0.03, w * 0.012, hexc('5a3a22'), False)

def watering_can(ctx, x, y, s, tilt=0.0, pour=False, t=0):
    """x,y = bottom centre of can; tilt in radians (positive tips spout right/down)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt)
    rrect(ctx, -s * 0.35, -s * 0.55, s * 0.7, s * 0.55, s * 0.08); fill(ctx, hexc('4cc9f0'), OUT, 4)
    ctx.new_path(); ctx.move_to(s * 0.3, -s * 0.18); ctx.line_to(s * 0.75, -s * 0.62); ctx.line_to(s * 0.8, -s * 0.55); ctx.line_to(s * 0.34, -s * 0.06); ctx.close_path()
    fill(ctx, hexc('4cc9f0'), OUT, 4)
    ellipse(ctx, s * 0.8, -s * 0.6, s * 0.06, s * 0.1, hexc('3a86ff'), rot=-0.8, lw=3)
    ctx.new_path(); ctx.arc(-s * 0.05, -s * 0.55, s * 0.25, math.pi, 2 * math.pi)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.08); ctx.stroke_preserve(); ctx.set_source_rgba(*hexc('3a86ff')); ctx.set_line_width(s * 0.05); ctx.stroke()
    if pour:
        for i in range(6):
            ph = (t * 2.5 + i / 6) % 1
            dx = s * 0.85 + ph * s * 0.15; dy = -s * 0.55 + ph * s * 0.9
            ctx.save(); ctx.translate(dx, dy); ctx.rotate(-tilt)
            raindrop(ctx, 0, 0, s * 0.05); ctx.restore()
    ctx.restore()

def raindrop(ctx, x, y, s, a=1.0):
    ctx.new_path(); ctx.move_to(x, y - s * 1.4)
    ctx.curve_to(x + s * 0.2, y - s * 0.8, x + s, y - s * 0.2, x + s * 0.8, y + s * 0.4)
    ctx.curve_to(x + s * 0.5, y + s * 1.1, x - s * 0.5, y + s * 1.1, x - s * 0.8, y + s * 0.4)
    ctx.curve_to(x - s, y - s * 0.2, x - s * 0.2, y - s * 0.8, x, y - s * 1.4); ctx.close_path()
    fill(ctx, hexc('4cc9f0', a), hexc('3b2a4a', 0.6 * a), max(1.5, s * 0.12))

def rain_cloud(ctx, x, y, s, t, rain=True, drops_h=300):
    if rain:
        for i in range(9):
            ph = (t * 1.6 + i * 0.37) % 1
            raindrop(ctx, x + (i - 4) * s * 0.22, y + s * 0.4 + ph * drops_h, s * 0.06, 1 - ph * 0.5)
    ctx.new_path()
    for dx, dy, r in [(-0.9, 0.15, 0.55), (-0.35, -0.2, 0.7), (0.35, -0.1, 0.65), (0.9, 0.18, 0.5), (0, 0.25, 0.6)]:
        ctx.new_sub_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    ctx.set_source_rgba(*hexc('3b2a4a', 0.6)); ctx.set_line_width(s * 0.1); ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc('b8c4d6')); ctx.fill()
    for sgn in (-1, 1):
        circle(ctx, x + sgn * s * 0.25, y + s * 0.05, s * 0.06, hexc('2b2033'), False)
    ctx.set_source_rgba(*hexc('2b2033')); ctx.set_line_width(s * 0.05); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y + s * 0.12, s * 0.15, 0.4, math.pi - 0.4); ctx.stroke()

def rainbow(ctx, cx, cy, r, w, cols=('e63946', 'fb8500', 'ffd23f', '52b043', '3a86ff', '9d4edd'), upto=6, a=1.0):
    for i, c in enumerate(cols[:upto]):
        ctx.new_path(); ctx.arc(cx, cy, r - i * w, math.pi, 2 * math.pi)
        ctx.set_source_rgba(*hexc(c, a)); ctx.set_line_width(w); ctx.stroke()

# ================================================================ additions 2026-12-26 (richer look: soft shading)
def mixc(h, other='ffffff', k=0.3, a=1.0):
    c1, c2 = hexc(h), hexc(other)
    return tuple(c1[i] * (1 - k) + c2[i] * k for i in range(3)) + (a,)

def shade(ctx, h, cx, cy, r, lw=None, outline=True):
    """fill the CURRENT path with a soft radial shade (light top-left, darker bottom-right), then outline."""
    g = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.45, r * 0.05, cx, cy, r * 1.25)
    g.add_color_stop_rgb(0, *mixc(h, 'ffffff', 0.38)[:3]); g.add_color_stop_rgb(0.55, *hexc(h)[:3]); g.add_color_stop_rgb(1, *mixc(h, '2b2033', 0.22)[:3])
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve(); ctx.set_source_rgba(*OUT); ctx.set_line_width(lw or max(2, r * 0.05)); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    else:
        ctx.fill()

def sh_ellipse(ctx, x, y, rx, ry, h, rot=0, lw=None, outline=True):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    shade(ctx, h, x, y, max(rx, ry), lw or max(2, min(rx, ry) * 0.07), outline)

def sh_rrect(ctx, x, y, w, h_, r, h, lw=None):
    rrect(ctx, x, y, w, h_, r); shade(ctx, h, x + w / 2, y + h_ / 2, max(w, h_) / 2, lw)

def _bez(p0, p1, p2, p3, u):
    a, b, c, d = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])

def _side_eye(ctx, x, y, s, blink, happy=False):
    if blink or happy:
        ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.018); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path()
        if happy: ctx.arc(x, y + s * 0.012, s * 0.035, math.pi + 0.3, 2 * math.pi - 0.3)
        else: ctx.arc(x, y - s * 0.01, s * 0.035, 0.3, math.pi - 0.3)
        ctx.stroke(); return
    ellipse(ctx, x, y, s * 0.036, s * 0.048, hexc('2b2033'), False)
    circle(ctx, x + s * 0.012, y - s * 0.018, s * 0.014, hexc('ffffff'), False)
    circle(ctx, x - s * 0.01, y + s * 0.016, s * 0.006, hexc('ffffff', 0.8), False)

def elephant(ctx, x, y, s, t, talk=0, face=1, walk=0.0, trunk=0.0, mud=0.0, dust=0.0, happy=False, flower='ff8fab', col='9fb3c8'):
    """Ellie the Elephant. x,y = feet centre; s ~ height. trunk 0 = hanging down, 1 = raised high.
    walk = leg phase (0 still). mud/dust 0..1 = how muddy/dusty. Returns world (x, y) of trunk tip and its direction."""
    blink = (t + 0.4) % 3.6 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    S = s
    def leg(lx, ph, h):
        lift = max(0, math.sin(ph)) * S * 0.05 if walk else 0
        sh_rrect(ctx, lx * S - S * 0.075, -S * 0.36 - lift, S * 0.15, S * 0.36, S * 0.06, h, lw=S * 0.012)
        if mud > 0.3:
            rrect(ctx, lx * S - S * 0.068, -S * 0.17 - lift, S * 0.136, S * 0.16, S * 0.05)
            ctx.set_source_rgba(*hexc('8b5a2b', min(0.85, (mud - 0.3) * 2))); ctx.fill()
            circle(ctx, lx * S - S * 0.03, -S * 0.19 - lift, S * 0.025, hexc('8b5a2b', min(0.85, (mud - 0.3) * 2)), False)
        for k in (-1, 0, 1):
            ellipse(ctx, lx * S + k * S * 0.035, -S * 0.02 - lift, S * 0.017, S * 0.013, hexc('fff8f0'), lw=S * 0.006)
    darker = '%02x%02x%02x' % tuple(int(c * 255) for c in mixc(col, '2b2033', 0.12)[:3])
    leg(-0.30, walk * 5, darker); leg(0.08, walk * 5 + math.pi, darker)
    # tail
    tw = math.sin(t * 3) * 0.06
    ctx.set_source_rgba(*OUT); ctx.set_line_width(S * 0.025); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(-S * 0.45, -S * 0.5); ctx.curve_to(-S * 0.55, -S * 0.45, -S * (0.55 + tw), -S * 0.35, -S * (0.57 + tw), -S * 0.3); ctx.stroke()
    ellipse(ctx, -S * (0.57 + tw), -S * 0.28, S * 0.025, S * 0.04, hexc('5c4b63'), False)
    sh_ellipse(ctx, -S * 0.08, -S * 0.47, S * 0.42, S * 0.29, col, lw=S * 0.014)          # body
    leg(-0.20, walk * 5 + math.pi / 2, col); leg(0.18, walk * 5 + 3 * math.pi / 2, col)
    hx, hy = S * 0.34, -S * 0.68
    # head
    ctx.new_path(); ctx.arc(hx, hy, S * 0.24, 0, 2 * math.pi); shade(ctx, col, hx, hy, S * 0.24, S * 0.014)
    # ear
    fl = 0.86 + 0.14 * math.sin(t * 3.2)
    sh_ellipse(ctx, S * 0.2, -S * 0.66, S * 0.17 * fl, S * 0.22, col, rot=-0.15, lw=S * 0.013)
    ellipse(ctx, S * 0.21, -S * 0.65, S * 0.11 * fl, S * 0.15, hexc('f6c1cf'), False, rot=-0.15)
    # face
    circle(ctx, S * 0.4, -S * 0.63, S * 0.04, hexc('ff8fab', 0.5), False)
    _side_eye(ctx, S * 0.42, -S * 0.73, S, blink, happy)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(S * 0.012); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(S * 0.42, -S * 0.79, S * 0.04, math.pi * 1.2, math.pi * 1.75); ctx.stroke()  # brow
    if talk > 0.05:
        ellipse(ctx, S * 0.4, -S * 0.52, S * 0.035, S * 0.015 + S * 0.03 * talk, hexc('c9184a'), lw=S * 0.01)
    else:
        ctx.new_path(); ctx.arc(S * 0.39, -S * 0.55, S * 0.04, 0.4, math.pi - 0.6); ctx.stroke()
    # trunk (in front of the face)
    up = ease(trunk) if trunk >= 0 else trunk   # negative = dip below the feet line (drinking)
    base = (S * 0.5, -S * 0.64)
    c1 = (lerp(0.64, 0.66, up) * S, lerp(-0.56, -0.76, up) * S)
    c2 = (lerp(0.64, 0.78, up) * S, lerp(-0.34, -0.92, up) * S)
    sw = math.sin(t * 2.2) * 0.02 * S
    tip = (lerp(0.72, 0.68, up) * S + sw, lerp(-0.26, -1.04, up) * S)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw_, c in ((S * 0.135, OUT), (S * 0.105, hexc(col))):
        ctx.new_path(); ctx.move_to(*base); ctx.curve_to(*c1, *c2, *tip); ctx.set_source_rgba(*c); ctx.set_line_width(lw_); ctx.stroke()
    circle(ctx, base[0] - S * 0.01, base[1], S * 0.05, hexc(col), False)   # smooth trunk root
    ctx.set_source_rgba(*hexc('2b2033', 0.25)); ctx.set_line_width(S * 0.008)
    for u in (0.45, 0.58, 0.71, 0.84):
        px, py = _bez(base, c1, c2, tip, u)
        ctx.new_path(); ctx.arc(px, py, S * 0.04, math.pi * 0.15 if up < 0.5 else math.pi * 1.15, math.pi * 0.85 if up < 0.5 else math.pi * 1.85); ctx.stroke()
    pd = _bez(base, c1, c2, tip, 0.93); dirx, diry = tip[0] - pd[0], tip[1] - pd[1]; dl = math.hypot(dirx, diry) + 1e-6
    ellipse(ctx, tip[0], tip[1], S * 0.062, S * 0.062, hexc(col), lw=S * 0.012)
    circle(ctx, tip[0] + dirx / dl * S * 0.02, tip[1] + diry / dl * S * 0.02, S * 0.018, hexc('5c4b63'), False)
    # head flower
    fx, fy = S * 0.25, -S * 0.9
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3
        circle(ctx, fx + math.cos(a) * S * 0.035, fy + math.sin(a) * S * 0.035, S * 0.03, hexc(flower), lw=S * 0.007)
    circle(ctx, fx, fy, S * 0.024, hexc('ffd23f'), lw=S * 0.007)
    # dust / mud spots
    spots = [(-0.25, -0.55, 0.08), (0.0, -0.62, 0.07), (-0.05, -0.38, 0.09), (-0.35, -0.42, 0.06), (0.15, -0.45, 0.06),
             (0.33, -0.78, 0.05), (0.38, -0.62, 0.04), (-0.18, -0.25, 0.05), (0.2, -0.2, 0.04), (-0.32, -0.15, 0.04), (0.1, -0.7, 0.05)]
    for amt, c in ((dust, 'd9b38c'), (mud, '8b5a2b')):
        if amt > 0.01:
            n = len(spots) if c == 'd9b38c' else len(spots)
            for i, (sx, sy, r) in enumerate(spots[:n]):
                k = clamp(amt * len(spots) - i)
                if k > 0:
                    rr = r * S * (1.15 if c == '8b5a2b' else 0.8) * k
                    ellipse(ctx, sx * S, sy * S, rr, rr * 0.8, hexc(c, 0.85 if c == '8b5a2b' else 0.7), False, rot=i)
                    if c == '8b5a2b':
                        for j in range(3):
                            circle(ctx, sx * S + math.cos(i + j * 2.1) * rr * 1.5, sy * S + math.sin(i * 3 + j * 2.1) * rr * 1.3, rr * 0.25, hexc(c, 0.85), False)
    ctx.restore()
    return (x + face * tip[0], y + tip[1]), (face * dirx / dl, diry / dl)

def hippo(ctx, x, y, s, t, talk=0, face=1, happy=False, col='b9a6d8'):
    """Hippo floating: x,y = water line under the snout; s ~ head size. Caller draws water in front."""
    blink = (t + 1.7) % 4.1 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    sh_ellipse(ctx, -s * 0.75, s * 0.05, s * 0.75, s * 0.32, col, lw=s * 0.025)                  # back
    for sgn in (-1, 1):                                                                         # ears
        ellipse(ctx, -s * 0.08 + sgn * s * 0.12, -s * 0.52, s * 0.06, s * 0.08, hexc(col), lw=s * 0.02, rot=sgn * 0.3)
        ellipse(ctx, -s * 0.08 + sgn * s * 0.12, -s * 0.51, s * 0.03, s * 0.045, hexc('f6c1cf'), False, rot=sgn * 0.3)
    sh_ellipse(ctx, 0, -s * 0.2, s * 0.42, s * 0.32, col, lw=s * 0.025)                          # head
    sh_ellipse(ctx, s * 0.32, -s * 0.05, s * 0.36, s * 0.26, '%02x%02x%02x' % tuple(int(c * 255) for c in mixc(col, 'ffffff', 0.25)[:3]), lw=s * 0.025)  # snout
    for dx in (0.25, 0.45):
        ellipse(ctx, s * dx, -s * 0.18, s * 0.035, s * 0.025, hexc('5c4b63'), False)
    for dx in (-0.2, 0.05):                                                                    # eyes on bumps
        circle(ctx, s * dx, -s * 0.44, s * 0.1, hexc(col), lw=s * 0.02)
        circle(ctx, s * dx, -s * 0.44, s * 0.07, hexc('ffffff'), False)
        if blink or happy:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.025); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.arc(s * dx, -s * 0.43, s * 0.045, math.pi + 0.3 if happy else 0.3, 2 * math.pi - 0.3 if happy else math.pi - 0.3); ctx.stroke()
        else:
            circle(ctx, s * dx + s * 0.015, -s * 0.43, s * 0.04, hexc('2b2033'), False)
            circle(ctx, s * dx + s * 0.03, -s * 0.45, s * 0.014, hexc('ffffff'), False)
    circle(ctx, s * 0.12, -s * 0.12, s * 0.06, hexc('ff8fab', 0.5), False)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(s * 0.025); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.05:
        ellipse(ctx, s * 0.36, s * 0.06, s * 0.12, s * 0.03 + s * 0.08 * talk, hexc('c9184a'), lw=s * 0.02)
    else:
        ctx.new_path(); ctx.arc(s * 0.33, -s * 0.02, s * 0.16, 0.5, math.pi - 0.5); ctx.stroke()
    ctx.restore()

def birdie(ctx, x, y, s, t, talk=0, face=1, flap=0.0, col='ffd23f', perched=False):
    """Little round bird. x,y = centre of body; s ~ body diameter."""
    blink = (t + 2.2) % 3.0 < 0.1
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1)
    if perched:
        ctx.set_source_rgba(*hexc('f4a261')); ctx.set_line_width(s * 0.05); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx in (-0.1, 0.1):
            ctx.new_path(); ctx.move_to(s * dx, s * 0.4); ctx.line_to(s * dx, s * 0.55); ctx.stroke()
    for k, a in enumerate((-0.5, -0.2, 0.1)):                                                    # tail
        ellipse(ctx, -s * 0.5, -s * 0.05 + k * s * 0.06, s * 0.2, s * 0.07, hexc('fb8500'), rot=a + math.pi + 0.3, lw=s * 0.025)
    sh_ellipse(ctx, 0, 0, s * 0.5, s * 0.46, col, lw=s * 0.03)
    ellipse(ctx, s * 0.12, s * 0.14, s * 0.26, s * 0.22, hexc('fff3c4'), False)
    for k in range(3):                                                                          # head tuft
        ellipse(ctx, s * (0.02 + k * 0.08), -s * 0.5, s * 0.04, s * 0.11, hexc('fb8500'), rot=-0.4 + k * 0.4, lw=s * 0.02)
    wa = -0.2 - math.sin(flap * math.pi) * 1.0 if flap else -0.2
    ctx.save(); ctx.translate(-s * 0.08, s * 0.02); ctx.rotate(wa)
    sh_ellipse(ctx, -s * 0.12, 0, s * 0.26, s * 0.15, 'fbc531', lw=s * 0.025); ctx.restore()
    _side_eye(ctx, s * 0.22, -s * 0.12, s * 2.6, blink)
    circle(ctx, s * 0.3, s * 0.05, s * 0.06, hexc('ff8fab', 0.6), False)
    op = talk * 0.12 * s
    ctx.new_path(); ctx.move_to(s * 0.4, -s * 0.06 - op * 0.3); ctx.line_to(s * 0.66, -s * 0.0); ctx.line_to(s * 0.4, s * 0.06); ctx.close_path(); fill(ctx, hexc('f77f00'), OUT, s * 0.025)
    if op > 0.01:
        ctx.new_path(); ctx.move_to(s * 0.4, s * 0.06); ctx.line_to(s * 0.6, s * 0.06 + op); ctx.line_to(s * 0.4, s * 0.12 + op * 0.5); ctx.close_path(); fill(ctx, hexc('f77f00'), OUT, s * 0.025)
    ctx.restore()

def acacia(ctx, x, y, s, top='6a994e'):
    """flat-topped savanna tree. x,y = trunk base; s ~ height."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw_, c in ((s * 0.075, OUT), (s * 0.055, hexc('8d5a3b'))):
        ctx.set_source_rgba(*c); ctx.set_line_width(lw_)
        ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x + s * 0.05, y - s * 0.4, x - s * 0.05, y - s * 0.6, x, y - s * 0.75); ctx.stroke()
        ctx.set_line_width(lw_ * 0.6)
        for bx in (-0.4, -0.15, 0.2, 0.42):
            ctx.new_path(); ctx.move_to(x, y - s * 0.55); ctx.curve_to(x + bx * s * 0.4, y - s * 0.7, x + bx * s * 0.8, y - s * 0.8, x + bx * s, y - s * 0.88); ctx.stroke()
    for dx, dy, rx in [(-0.38, -0.9, 0.26), (0.35, -0.9, 0.28), (-0.05, -0.97, 0.36), (0.12, -0.88, 0.3), (-0.22, -0.86, 0.25)]:
        sh_ellipse(ctx, x + dx * s, y + dy * s, rx * s, rx * s * 0.32, top, lw=max(2, s * 0.012))

def grass_tuft(ctx, x, y, s, col='a3b18a', T=0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(5):
        a = -0.6 + k * 0.3 + math.sin(T * 1.3 + x * 0.01) * 0.05
        ex, ey = x + math.sin(a) * s, y - math.cos(a) * s * (0.8 + 0.2 * (k % 2))
        ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x, y - s * 0.4, ex, ey + s * 0.3, ex, ey)
        ctx.set_source_rgba(*OUT); ctx.set_line_width(max(3, s * 0.12)); ctx.stroke_preserve()
        ctx.set_source_rgba(*hexc(col)); ctx.set_line_width(max(1.5, s * 0.07)); ctx.stroke()

def pop_word(ctx, s, x, y, t, start, size=110, color='ffd23f', life=1.6, rot=-0.08):
    """bouncy sound word ("SPLASH!") that pops in at `start` and fades after `life` seconds."""
    if t < start or t > start + life: return
    k = appear(t, start, 0.35); a = clamp((start + life - t) / 0.3)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot + math.sin((t - start) * 9) * 0.04); ctx.scale(k, k)
    text(ctx, s, 0, 0, size, hexc(color, a), outline=hexc('3b2a4a', a)); ctx.restore()

def water_drop(ctx, x, y, s, a=1.0):
    ctx.new_path(); ctx.move_to(x, y - s); ctx.curve_to(x + s * 0.7, y - s * 0.1, x + s * 0.6, y + s * 0.6, x, y + s * 0.6)
    ctx.curve_to(x - s * 0.6, y + s * 0.6, x - s * 0.7, y - s * 0.1, x, y - s); ctx.close_path()
    fill(ctx, hexc('8ed8f8', a), hexc('3b2a4a', 0.6 * a), max(1.5, s * 0.15))
    circle(ctx, x - s * 0.2, y + s * 0.1, s * 0.15, hexc('ffffff', 0.8 * a), False)

def camera(ctx, W, H, zoom=1.0, cx=None, cy=None):
    """zoom around world point (cx, cy) which lands at screen centre."""
    cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    ctx.translate(W / 2, H / 2); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy)

# ================================================================ additions 2026-12-27 (mama & baby animals, shaded)
def hx_(c): return '%02x%02x%02x' % tuple(int(v * 255) for v in c[:3])

def fluff(ctx, blobs, h, lw, cx, cy, r):
    """union of circles (x, y, rad) filled with soft shade and ONE outer outline (stroke first, fill over)."""
    ctx.new_path()
    for (bx, by, br) in blobs:
        ctx.new_sub_path(); ctx.arc(bx, by, br, 0, 2 * math.pi)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(lw * 2); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    g = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.45, r * 0.05, cx, cy, r * 1.25)
    g.add_color_stop_rgb(0, *mixc(h, 'ffffff', 0.45)[:3]); g.add_color_stop_rgb(0.6, *hexc(h)[:3]); g.add_color_stop_rgb(1, *mixc(h, '2b2033', 0.18)[:3])
    ctx.set_source(g); ctx.fill()

def leafy_bush(ctx, x, y, s, t=0.0, rustle=0.0, col='52a35a'):
    """round shaded bush; x,y = base centre; s ~ width. rustle 0..1 shakes it."""
    w = math.sin(t * 28) * rustle * s * 0.025
    blobs = [(x - s * 0.33 + w, y - s * 0.2, s * 0.24), (x + w * 1.4, y - s * 0.36, s * 0.3), (x + s * 0.33 + w, y - s * 0.2, s * 0.24),
             (x - s * 0.15 + w, y - s * 0.12, s * 0.22), (x + s * 0.16 + w, y - s * 0.13, s * 0.22)]
    fluff(ctx, blobs, col, max(3, s * 0.012), x, y - s * 0.28, s * 0.45)
    for i, (dx, dy) in enumerate([(-0.3, -0.27), (0.05, -0.5), (0.28, -0.3), (-0.05, -0.22), (0.2, -0.45)]):
        ctx.new_path(); ctx.arc(x + dx * s + w, y + dy * s, s * 0.05, math.pi * 1.1, math.pi * 1.9)
        ctx.set_source_rgba(*mixc(col, 'ffffff', 0.4, 0.9)); ctx.set_line_width(max(2, s * 0.012)); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for dx, dy, c in [(-0.36, -0.08, 'ff8fab'), (0.12, -0.6, 'ffffff'), (0.38, -0.1, 'ffd23f')]:
        for k in range(5):
            a = k * 2 * math.pi / 5
            circle(ctx, x + dx * s + w + math.cos(a) * s * 0.022, y + dy * s + math.sin(a) * s * 0.022, s * 0.02, hexc(c), lw=1.5)
        circle(ctx, x + dx * s + w, y + dy * s, s * 0.015, hexc('fb8500'), False)

def _legs(ctx, xs, top, bot, w, col):
    for lx in xs:
        rrect(ctx, lx - w / 2, top, w, bot - top, w * 0.45); shade(ctx, col, lx, (top + bot) / 2, (bot - top) / 2, max(2, w * 0.12))

def sheep(ctx, x, y, s, t, talk=0, face=1, baby=False, happy=False, hop=0.0, wool='fbf3e4', skin='f2d0bb'):
    """fluffy sheep / lamb. x,y = feet; s ~ height."""
    blink = (t + (0.9 if baby else 0.2)) % 3.4 < 0.12
    ctx.save(); ctx.translate(x, y - hop); ctx.scale(face, 1); S = s
    hr = 0.17 if not baby else 0.21
    _legs(ctx, [-0.25 * S, -0.08 * S, 0.12 * S, 0.27 * S], -0.3 * S, 0, 0.075 * S, '5c4b63')
    bl = []
    for i in range(9):
        a = i * 2 * math.pi / 9
        bl.append((-0.02 * S + math.cos(a) * 0.3 * S, -0.47 * S + math.sin(a) * 0.17 * S, 0.12 * S))
    bl.append((-0.02 * S, -0.47 * S, 0.24 * S))
    circle(ctx, -0.36 * S, -0.55 * S, 0.06 * S, hexc(wool), lw=S * 0.01)             # tail
    fluff(ctx, bl, wool, S * 0.009, -0.02 * S, -0.52 * S, 0.4 * S)
    hx, hy = 0.32 * S, -0.68 * S
    ellipse(ctx, hx - 0.12 * S, hy - 0.02 * S, 0.1 * S, 0.04 * S, hexc(skin), rot=0.5 + math.sin(t * 3) * 0.08, lw=S * 0.01)   # ear
    ellipse(ctx, hx - 0.12 * S, hy - 0.02 * S, 0.06 * S, 0.018 * S, hexc('ffb3c6'), False, rot=0.5 + math.sin(t * 3) * 0.08)
    sh_ellipse(ctx, hx, hy, hr * 0.85 * S, hr * S, skin, rot=-0.25, lw=S * 0.01)
    fluff(ctx, [(hx - 0.06 * S, hy - hr * 0.85 * S, 0.06 * S), (hx + 0.02 * S, hy - hr * 0.95 * S, 0.065 * S), (hx + 0.08 * S, hy - hr * 0.8 * S, 0.05 * S)],
          wool, S * 0.008, hx, hy - hr * S, 0.1 * S)
    _side_eye(ctx, hx + 0.05 * S, hy - 0.03 * S, S * (1.25 if baby else 1.0), blink, happy)
    circle(ctx, hx + 0.03 * S, hy + 0.06 * S, 0.03 * S, hexc('ff8fab', 0.55), False)
    ellipse(ctx, hx + 0.12 * S, hy + 0.05 * S, 0.018 * S, 0.012 * S, hexc('5c4b63'), False)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(S * 0.011); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.05: ellipse(ctx, hx + 0.09 * S, hy + 0.11 * S, 0.03 * S, 0.01 * S + 0.03 * S * talk, hexc('c9184a'), lw=S * 0.008)
    else: ctx.new_path(); ctx.arc(hx + 0.08 * S, hy + 0.08 * S, 0.035 * S, 0.4, math.pi - 0.6); ctx.stroke()
    ctx.restore()

def hen(ctx, x, y, s, t, talk=0, face=1, happy=False, peck=0.0, col='d96c3f'):
    blink = (t + 1.1) % 3.2 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1); S = s
    ctx.set_source_rgba(*hexc('f4a261')); ctx.set_line_width(S * 0.03); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lx in (-0.06, 0.08):                                                              # legs + toes
        ctx.new_path(); ctx.move_to(lx * S, -0.25 * S); ctx.line_to(lx * S, 0); ctx.stroke()
        for d in (-0.05, 0, 0.06):
            ctx.new_path(); ctx.move_to(lx * S, 0); ctx.line_to((lx + d) * S, -0.005 * S + (0.0 if d else 0)); ctx.stroke()
    for k, a in enumerate((-1.2, -0.85, -0.5)):                                           # tail feathers
        ctx.save(); ctx.translate(-0.3 * S, -0.5 * S); ctx.rotate(a + math.sin(t * 2) * 0.04)
        sh_ellipse(ctx, 0.14 * S, 0, 0.16 * S, 0.06 * S, ['7a3e2b', 'b5532f', 'e9c46a'][k], lw=S * 0.01); ctx.restore()
    sh_ellipse(ctx, -0.02 * S, -0.42 * S, 0.33 * S, 0.22 * S, col, rot=-0.1, lw=S * 0.012)  # body
    sh_ellipse(ctx, -0.06 * S, -0.43 * S, 0.17 * S, 0.1 * S, hx_(mixc(col, '2b2033', 0.15)), rot=-0.25 + math.sin(t * 2.5) * 0.05, lw=S * 0.01)  # wing
    ctx.save(); ctx.translate(0.24 * S, -0.55 * S); ctx.rotate(peck * 0.6)
    hx, hy = 0.02 * S, -0.12 * S
    for i, dx in enumerate((-0.06, 0.0, 0.06)):                                            # comb
        circle(ctx, hx + dx * S, hy - 0.13 * S - (0.015 * S if i == 1 else 0), 0.045 * S, hexc('e63946'), lw=S * 0.008)
    ctx.new_path(); ctx.arc(hx, hy, 0.13 * S, 0, 2 * math.pi); shade(ctx, col, hx, hy, 0.13 * S, S * 0.011)
    ellipse(ctx, hx + 0.1 * S, hy + 0.1 * S, 0.03 * S, 0.05 * S, hexc('e63946'), lw=S * 0.008)   # wattle
    op = talk * 0.04 * S
    ctx.new_path(); ctx.move_to(hx + 0.11 * S, hy - 0.02 * S); ctx.line_to(hx + 0.22 * S, hy + 0.01 * S); ctx.line_to(hx + 0.11 * S, hy + 0.04 * S); ctx.close_path(); fill(ctx, hexc('ffb703'), OUT, S * 0.008)
    if op > 0.005:
        ctx.new_path(); ctx.move_to(hx + 0.11 * S, hy + 0.04 * S); ctx.line_to(hx + 0.19 * S, hy + 0.04 * S + op); ctx.line_to(hx + 0.11 * S, hy + 0.06 * S + op * 0.5); ctx.close_path(); fill(ctx, hexc('ffb703'), OUT, S * 0.008)
    _side_eye(ctx, hx + 0.04 * S, hy - 0.03 * S, S * 0.9, blink, happy)
    circle(ctx, hx + 0.0 * S, hy + 0.05 * S, 0.025 * S, hexc('ff8fab', 0.6), False)
    ctx.restore(); ctx.restore()

def chick(ctx, x, y, s, t, talk=0, face=1, happy=False, flap=0.0, col='ffd23f'):
    """fluffy yellow chick; x,y = feet; s ~ height."""
    blink = (t + 0.5) % 2.9 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1); S = s
    ctx.set_source_rgba(*hexc('f77f00')); ctx.set_line_width(S * 0.045); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lx in (-0.08, 0.1):
        ctx.new_path(); ctx.move_to(lx * S, -0.15 * S); ctx.line_to(lx * S, 0); ctx.line_to((lx + 0.07) * S, 0); ctx.stroke()
    fluff(ctx, [(0, -0.38 * S, 0.3 * S), (0.12 * S, -0.72 * S, 0.22 * S), (-0.22 * S, -0.4 * S, 0.12 * S)], col, S * 0.012, 0, -0.5 * S, 0.45 * S)
    for k in range(3):
        ellipse(ctx, (0.08 + k * 0.05) * S, -0.95 * S, 0.02 * S, 0.06 * S, hexc(col), rot=-0.4 + k * 0.4, lw=S * 0.01)
    wa = -0.3 - math.sin(flap * math.pi) * 0.9 if flap else -0.3
    ctx.save(); ctx.translate(-0.08 * S, -0.4 * S); ctx.rotate(wa); sh_ellipse(ctx, -0.08 * S, 0, 0.15 * S, 0.08 * S, 'fbc531', lw=S * 0.012); ctx.restore()
    hx, hy = 0.12 * S, -0.72 * S
    op = talk * 0.05 * S
    ctx.new_path(); ctx.move_to(hx + 0.17 * S, hy - 0.03 * S); ctx.line_to(hx + 0.3 * S, hy + 0.0 * S); ctx.line_to(hx + 0.17 * S, hy + 0.03 * S); ctx.close_path(); fill(ctx, hexc('f77f00'), OUT, S * 0.01)
    if op > 0.005:
        ctx.new_path(); ctx.move_to(hx + 0.17 * S, hy + 0.03 * S); ctx.line_to(hx + 0.27 * S, hy + 0.04 * S + op); ctx.line_to(hx + 0.17 * S, hy + 0.06 * S + op * 0.4); ctx.close_path(); fill(ctx, hexc('f77f00'), OUT, S * 0.01)
    _side_eye(ctx, hx + 0.07 * S, hy - 0.05 * S, S * 1.7, blink, happy)
    circle(ctx, hx + 0.05 * S, hy + 0.08 * S, 0.045 * S, hexc('ff8fab', 0.6), False)
    ctx.restore()

def cat(ctx, x, y, s, t, talk=0, face=1, happy=False, baby=False, col='f4a261', look=0):
    """sitting front-view cat / kitten. x,y = base; s ~ height."""
    blink = (t + (1.6 if baby else 0.3)) % 3.5 < 0.12
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1); S = s
    dark = hx_(mixc(col, '2b2033', 0.3)); light = 'fff3e6'
    tw = math.sin(t * 2.4) * 0.12
    for lw_, c in ((S * 0.11, OUT), (S * 0.08, hexc(col))):                               # tail
        ctx.new_path(); ctx.move_to(0.18 * S, -0.08 * S); ctx.curve_to(0.5 * S, -0.05 * S, (0.5 + tw) * S, -0.4 * S, (0.36 + tw) * S, -0.55 * S)
        ctx.set_source_rgba(*c); ctx.set_line_width(lw_); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    circle(ctx, (0.36 + tw) * S, -0.55 * S, 0.04 * S, hexc(dark), False)
    br = 0.27 if not baby else 0.24
    ctx.new_path(); ctx.move_to(-br * S, 0); ctx.curve_to(-br * S, -0.35 * S, -0.16 * S, -0.55 * S, 0, -0.55 * S)
    ctx.curve_to(0.16 * S, -0.55 * S, br * S, -0.35 * S, br * S, 0); ctx.close_path(); shade(ctx, col, 0, -0.3 * S, 0.35 * S, S * 0.012)
    ellipse(ctx, 0, -0.22 * S, 0.12 * S, 0.18 * S, hexc(light), False)
    for sgn in (-1, 1): ellipse(ctx, sgn * 0.1 * S, -0.03 * S, 0.08 * S, 0.045 * S, hexc(light), lw=S * 0.01)   # paws
    hr = 0.24 if not baby else 0.27; hy = -0.62 * S - hr * 0.6 * S
    for sgn in (-1, 1):                                                                   # ears
        ctx.new_path(); ctx.move_to(sgn * hr * 0.35 * S, hy - hr * 0.75 * S); ctx.line_to(sgn * hr * 0.95 * S, hy - hr * 1.25 * S); ctx.line_to(sgn * hr * 0.95 * S, hy - hr * 0.3 * S); ctx.close_path()
        shade(ctx, col, sgn * hr * 0.8 * S, hy - hr * 0.8 * S, hr * 0.5 * S, S * 0.012)
        ctx.new_path(); ctx.move_to(sgn * hr * 0.5 * S, hy - hr * 0.75 * S); ctx.line_to(sgn * hr * 0.85 * S, hy - hr * 1.05 * S); ctx.line_to(sgn * hr * 0.85 * S, hy - hr * 0.5 * S); ctx.close_path(); fill(ctx, hexc('ffb3c6'))
    sh_ellipse(ctx, 0, hy, hr * 1.05 * S, hr * 0.9 * S, col, lw=S * 0.012)
    for k in (-1, 0, 1):                                                                  # forehead stripes
        ctx.new_path(); ctx.move_to(k * 0.05 * S, hy - hr * 0.88 * S); ctx.line_to(k * 0.045 * S, hy - hr * 0.55 * S)
        ctx.set_source_rgba(*hexc(dark)); ctx.set_line_width(S * 0.018); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ellipse(ctx, 0, hy + hr * 0.38 * S, hr * 0.42 * S, hr * 0.3 * S, hexc(light), False)
    es = S * (0.6 if not baby else 0.7)
    for sgn in (-1, 1):
        ex = sgn * hr * 0.42 * S; ey = hy - hr * 0.05 * S
        if blink or happy:
            ctx.set_source_rgba(*OUT); ctx.set_line_width(es * 0.03); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path()
            if happy: ctx.arc(ex, ey + es * 0.02, es * 0.06, math.pi + 0.3, 2 * math.pi - 0.3)
            else: ctx.arc(ex, ey, es * 0.06, 0.3, math.pi - 0.3)
            ctx.stroke()
        else:
            ellipse(ctx, ex, ey, es * 0.07, es * 0.09, hexc('2b2033'), False)
            circle(ctx, ex + es * 0.02 + look * es * 0.02, ey - es * 0.035, es * 0.028, hexc('ffffff'), False)
            circle(ctx, ex - es * 0.02, ey + es * 0.03, es * 0.012, hexc('ffffff', 0.8), False)
        circle(ctx, sgn * hr * 0.62 * S, hy + hr * 0.3 * S, es * 0.05, hexc('ff8fab', 0.55), False)
    ny = hy + hr * 0.22 * S
    ctx.new_path(); ctx.move_to(-0.025 * S, ny); ctx.line_to(0.025 * S, ny); ctx.line_to(0, ny + 0.022 * S); ctx.close_path(); fill(ctx, hexc('ff5d8f'), OUT, S * 0.006)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(S * 0.01); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.05:
        ellipse(ctx, 0, ny + 0.06 * S, 0.03 * S, 0.012 * S + 0.03 * S * talk, hexc('c9184a'), lw=S * 0.008)
    else:
        for sgn in (-1, 1):
            ctx.new_path(); ctx.arc(sgn * 0.022 * S, ny + 0.025 * S, 0.022 * S, 0.2, math.pi - 0.2); ctx.stroke()
    ctx.set_source_rgba(*hexc('3b2a4a', 0.7)); ctx.set_line_width(S * 0.006)
    for sgn in (-1, 1):
        for k in (-1, 0, 1):
            ctx.new_path(); ctx.move_to(sgn * hr * 0.35 * S, ny + 0.02 * S + k * 0.015 * S); ctx.line_to(sgn * hr * 1.2 * S, ny + k * 0.04 * S); ctx.stroke()
    ctx.restore()

def kangaroo(ctx, x, y, s, t, talk=0, face=1, happy=False, joey=0.0, hop=0.0, col='c98b5a'):
    """side-view kangaroo. x,y = feet; s ~ height. joey 0..1 = how far the baby peeks out of the pouch.
    Returns world (x, y) of the pouch top."""
    blink = (t + 2.0) % 3.8 < 0.12
    ctx.save(); ctx.translate(x, y - hop); ctx.scale(face, 1); S = s
    light = 'f1d3b3'; dark = hx_(mixc(col, '2b2033', 0.2))
    for lw_, c in ((S * 0.12, OUT), (S * 0.095, hexc(dark))):                             # tail
        ctx.new_path(); ctx.move_to(-0.12 * S, -0.3 * S); ctx.curve_to(-0.3 * S, -0.15 * S, -0.45 * S, -0.03 * S, -0.62 * S, -0.02 * S)
        ctx.set_source_rgba(*c); ctx.set_line_width(lw_); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    sh_ellipse(ctx, 0.1 * S, -0.03 * S, 0.17 * S, 0.04 * S, dark, lw=S * 0.01)            # foot
    sh_ellipse(ctx, -0.02 * S, -0.2 * S, 0.12 * S, 0.17 * S, dark, rot=-0.5, lw=S * 0.01)  # haunch back
    sh_ellipse(ctx, 0.02 * S, -0.48 * S, 0.21 * S, 0.33 * S, col, rot=0.18, lw=S * 0.012) # body
    ellipse(ctx, 0.1 * S, -0.42 * S, 0.11 * S, 0.22 * S, hexc(light), False, rot=0.18)
    px, py = 0.12 * S, -0.36 * S                                                           # pouch top
    if joey > 0.01:                                                                        # joey peeking
        jy = py + 0.06 * S - joey * 0.13 * S
        ctx.save(); ctx.rectangle(-S, -2 * S, 2 * S, py + 2 * S + 0.03 * S); ctx.clip()
        for sgn in (-1, 1):
            ellipse(ctx, px + sgn * 0.035 * S, jy - 0.1 * S, 0.02 * S, 0.055 * S, hexc(col), rot=sgn * 0.3, lw=S * 0.006)
        ctx.new_path(); ctx.arc(px + 0.01 * S, jy, 0.075 * S, 0, 2 * math.pi); shade(ctx, col, px, jy, 0.075 * S, S * 0.008)
        ellipse(ctx, px + 0.06 * S, jy + 0.02 * S, 0.04 * S, 0.03 * S, hexc(light), lw=S * 0.006)
        circle(ctx, px + 0.09 * S, jy + 0.012 * S, 0.012 * S, hexc('3b2a4a'), False)
        _side_eye(ctx, px + 0.035 * S, jy - 0.02 * S, S * 0.55, blink, happy)
        ctx.restore()
    ctx.new_path(); ctx.move_to(px - 0.11 * S, py); ctx.curve_to(px - 0.1 * S, py + 0.14 * S, px + 0.1 * S, py + 0.15 * S, px + 0.14 * S, py - 0.01 * S)
    ctx.curve_to(px + 0.05 * S, py + 0.03 * S, px - 0.05 * S, py + 0.03 * S, px - 0.11 * S, py); ctx.close_path()
    shade(ctx, light, px, py + 0.06 * S, 0.12 * S, S * 0.01)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(S * 0.012)                              # pouch rim
    ctx.new_path(); ctx.move_to(px - 0.11 * S, py); ctx.curve_to(px - 0.05 * S, py + 0.03 * S, px + 0.05 * S, py + 0.03 * S, px + 0.14 * S, py - 0.01 * S); ctx.stroke()
    sh_ellipse(ctx, 0.2 * S, -0.58 * S, 0.035 * S, 0.1 * S, col, rot=-0.6, lw=S * 0.008)   # arm
    hx, hy = 0.13 * S, -0.86 * S
    for k, dx in enumerate((-0.07, -0.01)):                                               # ears
        sh_ellipse(ctx, hx + dx * S, hy - 0.13 * S, 0.035 * S, 0.1 * S, col, rot=-0.25 + k * 0.2 + math.sin(t * 3 + k) * 0.05, lw=S * 0.008)
        ellipse(ctx, hx + dx * S, hy - 0.13 * S, 0.016 * S, 0.065 * S, hexc('f6c1cf'), False, rot=-0.25 + k * 0.2)
    sh_ellipse(ctx, hx, hy, 0.1 * S, 0.085 * S, col, lw=S * 0.01)
    sh_ellipse(ctx, hx + 0.1 * S, hy + 0.025 * S, 0.075 * S, 0.05 * S, col, rot=0.15, lw=S * 0.01)   # snout
    circle(ctx, hx + 0.165 * S, hy + 0.01 * S, 0.018 * S, hexc('3b2a4a'), False)
    _side_eye(ctx, hx + 0.04 * S, hy - 0.025 * S, S * 0.8, blink, happy)
    circle(ctx, hx + 0.04 * S, hy + 0.04 * S, 0.02 * S, hexc('ff8fab', 0.55), False)
    ctx.set_source_rgba(*OUT); ctx.set_line_width(S * 0.008); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.05: ellipse(ctx, hx + 0.12 * S, hy + 0.065 * S, 0.022 * S, 0.008 * S + 0.02 * S * talk, hexc('c9184a'), lw=S * 0.006)
    else: ctx.new_path(); ctx.arc(hx + 0.11 * S, hy + 0.045 * S, 0.025 * S, 0.4, math.pi - 0.6); ctx.stroke()
    ctx.restore()
    return (x + face * px, y - hop + py)
