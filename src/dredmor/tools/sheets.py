# UI 画像の一覧（番号つきの縮小画像を並べたもの）を作る → work/sheets/sheetNN.png, work/sheets/index.txt
import os, glob
from PIL import Image, ImageDraw
GAME = r'L:\SteamLibrary\steamapps\common\Dungeons of Dredmor'
dirs = ['ui', 'ui/menus', 'ui/gameplay', 'ui/crafting', 'ui/minimal', 'ui/startup', 'ui/tutorial', 'ui/publisher',
        'expansion/ui', 'expansion/ui/menus', 'expansion/ui/startup', 'expansion3/ui', 'expansion3/ui/crafting', 'expansion3/ui/encrusting',
        'expansion3/ui/gameplay', 'expansion3/ui/menus', 'expansion3/ui/startup', 'expansion3/menus']
files = []
for d in dirs:
    files += sorted(glob.glob(os.path.join(GAME, d, '*.png')))
C, CW, CH = 8, 150, 120
idx = []
for s in range(0, len(files), C * C):
    sheet = Image.new('RGB', (C * CW, C * CH), (255, 0, 255))
    dr = ImageDraw.Draw(sheet)
    for k, f in enumerate(files[s:s + C * C]):
        n = s + k
        im = Image.open(f).convert('RGBA')
        im.thumbnail((CW - 4, CH - 16))
        bg = Image.new('RGBA', im.size, (40, 90, 40, 255)); bg.alpha_composite(im)
        x, y = (k % C) * CW, (k // C) * CH
        sheet.paste(bg.convert('RGB'), (x + 2, y + 14))
        dr.text((x + 2, y + 1), str(n), fill=(255, 255, 0))
        idx.append(f'{n}\t{os.path.relpath(f, GAME)}\t{Image.open(f).size}')
    sheet.save(f'work/sheets/sheet{s // (C * C):02d}.png')
open('work/sheets/index.txt', 'w').write('\n'.join(idx))
print(len(files))
