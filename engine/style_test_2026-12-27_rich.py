import sys; sys.path.insert(0, '/home/claude/wondertales-videos/engine')
import cairocffi as cairo
from wt import caption, hexc
from wt_rich import *
W, H = 1920, 1080
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf); t = 1.0
rich_sky(ctx, W, H, sunx=0.84, suny=0.14)
soft_cloud(ctx, 330, 170, 140); soft_cloud(ctx, 1130, 120, 95, 0.85); soft_cloud(ctx, 1620, 300, 70, 0.7)
hill_layer(ctx, W, H, 520, 70, 'a6c8e8', '9bbfd9', 11, haze=0.45)
for x, s in ((250, 150), (420, 120), (1450, 135)): round_tree(ctx, x, 560, s, '6fae6a', haze=0.45)
hill_layer(ctx, W, H, 610, 55, '9fd77e', '78bf5e', 5, haze=0.15, outline=True)
round_tree(ctx, 1660, 690, 420, '5aa845', apples=6); round_tree(ctx, 180, 700, 330, '62b04c', apples=3)
grass_field(ctx, W, 660, H, seed=4)
picnic_blanket(ctx, 960, 860, 900, 230)
for x, y, s in ((330, 820, 34), (450, 760, 26), (1500, 800, 34), (1420, 740, 24), (600, 710, 18), (1360, 705, 18), (1000, 700, 16)): daisy(ctx, x, y, s)
# basket
ctx.new_path(); rrect(ctx, 1210, 760, 170, 110, 22); grad_fill(ctx, 'c98a4b', 1295, 815, 100)
ctx.set_source_rgba(0.5, 0.3, 0.15, 0.5); ctx.set_line_width(4)
for i in range(1, 6): ctx.new_path(); ctx.move_to(1210 + i * 28, 765); ctx.line_to(1210 + i * 28, 866); ctx.stroke()
ctx.set_source_rgba(*hexc('3b2a4a')); ctx.set_line_width(10); ctx.new_path(); ctx.arc(1295, 765, 70, math.pi, 2 * math.pi); ctx.stroke()
bunny_r(ctx, 720, 930, 470, t, face=1, look=(0.7, -0.1), mouth=0.9, surprise=True, arms_up=0.35)
acorn(ctx, 1110, 470, 120, rot=0.05); motion_lines(ctx, 1110, 455, 190)
squirrel_r(ctx, 1110, 925, 380, t, face=-1, look=(-0.6, 0), proud=True, mouth=0.0, arms_up=True)
speech_bubble(ctx, 470, 230, 640, 120, (640, 370), "WOW! A GIANT acorn?!", 50)
fg_leaves(ctx, 40, H + 40, 520, 1); fg_leaves(ctx, W - 40, H + 40, 480, -1, '367a33')
caption(ctx, W, H, "Squirrel found the biggest acorn in the whole meadow!")
surf.write_to_png(sys.argv[1])
