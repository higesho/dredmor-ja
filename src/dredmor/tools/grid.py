# 画像を拡大して座標の目盛りをつける（文字の位置を調べる用）: python tools/grid.py <相対パス> [倍率] [x0 y0 x1 y1]
import sys, os
from PIL import Image, ImageDraw
GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
im = Image.open(os.path.join(GAME, p)).convert('RGBA')
if len(sys.argv) > 6: im = im.crop(tuple(int(v) for v in sys.argv[3:7])); off = tuple(int(v) for v in sys.argv[3:5])
else: off = (0, 0)
bg = Image.new('RGBA', im.size, (0, 120, 0, 255)); bg.alpha_composite(im)
im = bg.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)
d = ImageDraw.Draw(im)
step = 20 if k >= 2 else 50
for x in range(0, im.size[0], step * k // (k if k > 2 else 1) if False else step * k):
    d.line([(x, 0), (x, im.size[1])], fill=(255, 0, 255, 120)); d.text((x + 1, 1), str(x // k + off[0]), fill=(255, 255, 0))
for y in range(0, im.size[1], step * k):
    d.line([(0, y), (im.size[0], y)], fill=(255, 0, 255, 120)); d.text((1, y + 1), str(y // k + off[1]), fill=(255, 255, 0))
im.save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'grid.png'))
print(im.size)
