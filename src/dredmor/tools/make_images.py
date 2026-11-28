# 文字の入った UI 画像を日本語にする → build/images/<ゲームの中の場所>.png と build/ddjp_images.zip
#   書き方は tools/images_spec.py。元の英字は inpaint で消し（透明な背景のものは消すだけ）、Noto Serif JP で書く。
#   python tools/make_images.py [名前の一部 ...]   一部だけ作って work/img_preview.png に並べる
import os, sys, re, glob, zipfile, importlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GAME = os.path.dirname(ROOT)
sys.path.insert(0, HERE)
import images_spec

SERIF = r'C:\Windows\Fonts\NotoSerifJP-VF.ttf'
SANS = r'C:\Windows\Fonts\NotoSansJP-VF.ttf'
OUT = os.path.join(ROOT, 'build', 'images')
_fc = {}
def font(size, wght=700, sans=False):
    k = (size, wght, sans)
    if k not in _fc:
        f = ImageFont.truetype(SANS if sans else SERIF, size)
        try: f.set_variation_by_axes([wght])
        except Exception: pass
        _fc[k] = f
    return _fc[k]

def text_mask(rgb, alpha, box, pol):
    """box の中の文字の画素（True）。pol: 'dark' / 'light' / None（自動）"""
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.int16)
    h = y1 - y0
    k = max(7, (h // 2) | 1)
    bg = cv2.medianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), min(k, 31)).astype(np.int16)
    d = g - bg
    m = np.zeros(g.shape, bool)
    sub = d[y0:y1, x0:x1]
    if pol is None:
        pol = 'dark' if (sub < -25).sum() >= (sub > 25).sum() else 'light'
    t = sub < -22 if pol == 'dark' else sub > 22
    m[y0:y1, x0:x1] = t & (alpha[y0:y1, x0:x1] > 0)
    return m, pol

def grow(m, r):
    return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0

def bbox(m):
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def measure(txt, f):
    l, t, r, b = f.getbbox(txt)
    return r - l, b - t, l, t

def draw_text(im, item, box, color, tb):
    """im（RGBA）の box の中に item['ja'] を書く。tb: 元の文字の外枠（大きさの目安）"""
    x0, y0, x1, y1 = box
    lines = item['ja'].split('\n')
    sans = item.get('sans', False); wght = item.get('wght', 700)
    bw = (x1 - x0) * item.get('fill', 0.94); bh = (y1 - y0)
    # 大きさ: 元の文字の高さに合わせ、入らなければ縮める
    if item.get('size'): size = item['size']
    else:
        th = (tb[3] - tb[1]) if tb else bh * 0.6
        size = int(round(th * item.get('scale', 1.05) / len(lines)))
    size = max(size, 8)
    while size > 8:
        f = font(size, wght, sans)
        ws = [measure(l, f)[0] for l in lines]
        lh = int(size * item.get('lh', 1.15))
        if max(ws) <= bw and lh * len(lines) <= bh * 1.02 + 2: break
        size -= 1
    f = font(size, wght, sans)
    lh = int(size * item.get('lh', 1.15))
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cy = (y0 + y1) / 2 + item.get('dy', 0)
    if tb and not item.get('center_box') and ('box' not in item or item.get('center_tb')): cy = (tb[1] + tb[3]) / 2 + item.get('dy', 0)
    top = cy - lh * len(lines) / 2
    stroke = item.get('stroke'); sw = item.get('sw', 2 if stroke else 0)
    for i, l in enumerate(lines):
        w, h, ox, oy = measure(l, f)
        al = item.get('align', 'c')
        if al == 'l': x = x0 + 2
        elif al == 'r': x = x1 - 2 - w
        else: x = (x0 + x1) / 2 - w / 2
        x += item.get('dx', 0)
        # 行の真ん中に字の真ん中（「国」の外枠で決める）を合わせる
        rt, rb = f.getbbox('国')[1], f.getbbox('国')[3]
        ly = top + i * lh + lh / 2 - (rt + rb) / 2
        # 影
        if item.get('shadow'):
            sc, (sx, sy) = item['shadow'][0], item['shadow'][1]
            d.text((x - ox + sx, ly + sy), l, font=f, fill=tuple(sc), stroke_width=sw, stroke_fill=tuple(sc))
        if item.get('hot'):
            # 最初の 1 文字（ホットキーの英字）だけ色を変える
            hc = tuple(item['hotcolor'])
            d.text((x - ox, ly), l[0], font=f, fill=hc, stroke_width=sw, stroke_fill=tuple(stroke) if stroke else None)
            x2 = x - ox + f.getlength(l[0])
            d.text((x2, ly), l[1:], font=f, fill=tuple(color), stroke_width=sw, stroke_fill=tuple(stroke) if stroke else None)
        elif item.get('grad'):
            # 上下の色のグラデーション（派手な文字）
            mk = Image.new('L', im.size, 0); md = ImageDraw.Draw(mk)
            md.text((x - ox, ly), l, font=f, fill=255)
            if stroke:
                d.text((x - ox, ly), l, font=f, fill=tuple(stroke), stroke_width=sw, stroke_fill=tuple(stroke))
            c1, c2 = np.array(item['grad'][0], float), np.array(item['grad'][1], float)
            gy0, gy1 = ly + size * 0.1, ly + size * 1.0
            arr = np.zeros((im.size[1], im.size[0], 4), np.uint8)
            for yy in range(im.size[1]):
                t = min(1, max(0, (yy - gy0) / max(1, gy1 - gy0)))
                arr[yy, :, :3] = (c1 * (1 - t) + c2 * t).astype(np.uint8)
            arr[:, :, 3] = np.array(mk)
            layer = Image.alpha_composite(layer, Image.fromarray(arr, 'RGBA'))
            d = ImageDraw.Draw(layer)
        else:
            d.text((x - ox, ly), l, font=f, fill=tuple(color), stroke_width=sw, stroke_fill=tuple(stroke) if stroke else None)
    return Image.alpha_composite(im, layer)

def process(path, items):
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    rgb = np.ascontiguousarray(a[:, :, :3]); alpha = a[:, :, 3]
    H, W = alpha.shape
    jobs = []
    for it in items:
        box = it.get('box')
        if box is None:
            mx, my = it.get('margin', (0.1, 0.18))
            box = (int(W * mx), int(H * my), W - int(W * mx), H - int(H * my))
        box = tuple(int(v) for v in box)
        mode = it.get('mode', 'inpaint')
        if mode == 'clear':
            # 透明な背景の上の文字: 消して書くだけ
            m = alpha > 0
            m2 = np.zeros_like(m); x0, y0, x1, y1 = box; m2[y0:y1, x0:x1] = m[y0:y1, x0:x1]
            tb = bbox(m2)
            if it.get('grad') == 'auto' and tb:
                # 元の文字の色: 上と下の明るい色でグラデーション、いちばん暗い色で縁どり
                bx0, by0, bx1, by1 = tb
                op = alpha[by0:by1, bx0:bx1] > 128
                px = rgb[by0:by1, bx0:bx1]
                lum = px.mean(axis=2)
                hh = by1 - by0
                def bright(sl):
                    sel = op[sl] & (lum[sl] >= np.percentile(lum[sl][op[sl]], 60))
                    return tuple(int(v) for v in np.median(px[sl][sel], axis=0))
                it = dict(it)
                it['grad'] = (bright(slice(0, max(1, hh // 3))), bright(slice(hh * 2 // 3, hh)))
                dk = op & (lum <= np.percentile(lum[op], 12))
                it.setdefault('stroke', tuple(int(v) for v in np.median(px[dk], axis=0)))
            a[y0:y1, x0:x1, 3] = 0
            jobs.append((it, box, it.get('color', (255, 255, 255)), tb))
            continue
        if mode == 'fill':
            # 平らな色で塗りつぶす
            x0, y0, x1, y1 = box
            m, pol = text_mask(rgb, alpha, box, it.get('pol'))
            tb = bbox(m)
            bgc = it['bg'] if 'bg' in it else np.median(rgb[y0:y1, x0:x1][~grow(m, 2)[y0:y1, x0:x1]], axis=0)
            if 'color' in it: col = it['color']
            else:
                px = rgb[m]; lum = px.mean(axis=1)
                sel = px[lum <= np.percentile(lum, 30)] if pol == 'dark' else px[lum >= np.percentile(lum, 60)]
                col = tuple(int(v) for v in np.median(sel, axis=0))
            a[y0:y1, x0:x1, :3] = np.array(bgc, np.uint8)
            rgb = np.ascontiguousarray(a[:, :, :3])
            jobs.append((it, box, col, tb))
            continue
        m, pol = text_mask(rgb, alpha, box, it.get('pol'))
        tb = bbox(m)
        if 'color' in it: col = it['color']
        elif m.sum():
            px = rgb[m]; lum = px.mean(axis=1)
            sel = px[lum <= np.percentile(lum, 30)] if pol == 'dark' else px[lum >= np.percentile(lum, 70)]
            col = tuple(int(v) for v in np.median(sel, axis=0))
        else: col = (0, 0, 0) if pol == 'dark' else (255, 255, 255)
        mm = grow(m, it.get('grow', 2))
        if it.get('wipebox'):     # 範囲をまるごと消す（背景が明るく文字が拾いにくいもの）
            x0, y0, x1, y1 = box; mm[y0:y1, x0:x1] = True
        if it.get('wipe'):        # 文字の外枠ごと消す（影・縁どりがあるもの）
            x0, y0, x1, y1 = tb if tb else box; r = it['wipe']
            mm[max(0, y0 - r):y1 + r, max(0, x0 - r):x1 + r] = True
            bx = np.zeros_like(mm); bx[box[1]:box[3], box[0]:box[2]] = True; mm &= bx
        if it.get('src') or it.get('rowfill', not it.get('inpaint')):
            # 同じ行の文字のない画素からでたらめに選んで埋める（布や石のざらつきを残す。インペイントのにじみを避ける）
            rng = np.random.default_rng(1)
            rgb = rgb.copy()
            x0, y0, x1, y1 = box
            for y in range(y0, y1):
                xs = np.nonzero(mm[y, x0:x1])[0] + x0
                if not len(xs): continue
                cl = None
                for r in range(0, 6):
                    ya, yb = max(0, y - r), min(H, y + r + 1)
                    if it.get('src'):     # 文字のない列（src=(sx0, sx1)）から選ぶ
                        sx0, sx1 = it['src']; sub = rgb[ya:yb, sx0:sx1].reshape(-1, 3)
                    else:
                        # 同じ行の、消す所でなく透明でもない画素（範囲の左右 40 画素まで見る）
                        xa, xb = max(0, x0 - 40), min(W, x1 + 40)
                        ok = ~mm[ya:yb, xa:xb] & (alpha[ya:yb, xa:xb] > 200)
                        if it.get('rowlim'): ok[:, :max(0, it['rowlim'][0] - xa)] = False; ok[:, max(0, it['rowlim'][1] - xa):] = False
                        sub = rgb[ya:yb, xa:xb][ok]
                    if len(sub) >= 12: cl = sub; break
                if cl is None: continue
                lum = cl.mean(axis=1); lo, hi = np.percentile(lum, 15), np.percentile(lum, 85)
                cl2 = cl[(lum >= lo) & (lum <= hi)]
                if len(cl2) >= 4: cl = cl2
                rgb[y, xs] = cl[rng.integers(len(cl), size=len(xs))]
            k = it.get('blur', 3)
            bl = cv2.GaussianBlur(rgb, (k, k), 0)
            rgb[mm] = bl[mm]
        else:
            rgb = cv2.inpaint(rgb, mm.astype(np.uint8) * 255, it.get('ir', 4), cv2.INPAINT_TELEA)
        a[:, :, :3] = rgb
        jobs.append((it, box, col, tb))
    out = Image.fromarray(a, 'RGBA')
    for it, box, col, tb in jobs:
        if it.get('ja'): out = draw_text(out, it, box, col, tb)
    # 元の画像の透明な所は透明のまま（文字が背景の外にはみ出したところだけ残る）
    return out

def expand(spec):
    """(パターン, 項目) → [(相対パス, 項目)]"""
    res = []
    for pat, items in spec:
        if isinstance(items, dict): items = [items]
        fs = sorted(glob.glob(os.path.join(GAME, pat.replace('/', os.sep))))
        if not fs: print('!! no file', pat)
        for f in fs:
            res.append((os.path.relpath(f, GAME).replace('\\', '/'), items))
    return res

def main():
    want = sys.argv[1:]
    todo = expand(images_spec.SPEC)
    if want == ['--pack']:   # 作り直さずに zip だけ作る
        return pack(todo)
    done = []
    for rel, items in todo:
        if want and not any(w in rel for w in want): continue
        out = process(os.path.join(GAME, rel), items)
        dst = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        out.save(dst, optimize=True)
        done.append(rel)
    print(len(done), 'images')
    if want:
        preview(done)
    else:
        pack(todo)

# zip は本編用（ddjp_images.zip）と拡張ごと（ddjp_images_expansion*.zip）に分ける。
# ゲームは expansion*/ があるかどうかで拡張の有無を決めるので、拡張の画像は
# その拡張のフォルダがあるときだけ DLL が mount する（DLC がない環境で拡張ありと思わせない）
def pack(todo):
    groups = {}
    names = set()
    for rel, _ in todo:
        m = re.match(r'(expansion\d?)/', rel)
        groups.setdefault(m.group(1) if m else '', []).append((rel, rel)); names.add(rel)
    # expansion*/ui はゲームの中で ui/ にも重ねて読まれる（例: ui/dialog_crust.png）。
    # 元の ui/ に同じ名前のものがなければ、ui/ の名前でも同じ拡張の zip に入れる
    for rel, _ in todo:
        m = re.match(r'(expansion\d?)/(ui/.*)', rel)
        if m and m.group(2) not in names and not os.path.exists(os.path.join(GAME, m.group(2))):
            groups[m.group(1)].append((rel, m.group(2))); names.add(m.group(2))
    for g in ('', 'expansion', 'expansion2', 'expansion3'):
        z = os.path.join(ROOT, 'build', 'ddjp_images%s.zip' % ('_' + g if g else ''))
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as zf:   # PNG は圧縮済み
            for src, arc in groups.get(g, []):
                zf.write(os.path.join(OUT, src), arc)
        print(z, len(groups.get(g, [])), os.path.getsize(z))

def preview(rels, name='img_preview.png'):
    tiles = []
    for rel in rels:
        a = Image.open(os.path.join(GAME, rel)).convert('RGBA'); b = Image.open(os.path.join(OUT, rel)).convert('RGBA')
        s = 2 if a.size[0] < 200 else 1
        a = a.resize((a.size[0] * s, a.size[1] * s), Image.NEAREST); b = b.resize(a.size, Image.NEAREST)
        t = Image.new('RGBA', (a.size[0] * 2 + 12, a.size[1] + 4), (60, 90, 60, 255))
        t.alpha_composite(a, (2, 2)); t.alpha_composite(b, (a.size[0] + 10, 2))
        tiles.append(t)
    W = 1400; x = y = rowh = 0; pos = []
    for t in tiles:
        if x + t.size[0] > W: x = 0; y += rowh + 4; rowh = 0
        if y // 1000 != (y + t.size[1]) // 1000: y = (y + t.size[1]) // 1000 * 1000; x = 0; rowh = 0
        pos.append((x, y)); x += t.size[0] + 4; rowh = max(rowh, t.size[1])
    total = y + rowh + 4; PH = 1000
    for k in range((total + PH - 1) // PH):
        sheet = Image.new('RGBA', (W, PH), (255, 0, 255, 255))
        for t, p in zip(tiles, pos):
            if k * PH <= p[1] < (k + 1) * PH: sheet.alpha_composite(t, (p[0], p[1] - k * PH)) if p[1] - k * PH + t.size[1] <= PH else None
        nm = name.replace('.png', f'_{k}.png')
        sheet.save(os.path.join(ROOT, 'work', nm)); print('work/' + nm)

if __name__ == '__main__':
    main()
