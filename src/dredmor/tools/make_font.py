# Noto Serif JP（OFL, Windows の Fonts フォルダ）を太さ 600 に固定し、訳で使う文字だけにして build/ddjp_font.ttf を作る
import sys, os, json, glob
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = r'C:\Windows\Fonts\NotoSerifJP-VF.ttf'
chars = set(chr(c) for c in range(0x20, 0x7f))
chars |= set('、。，．・：；？！ー―…‥「」『』（）【】〔〕〈〉《》“”‘’＋－×÷＝％＃＆＊＠☆★○●◎◇◆□■△▲▽▼※→←↑↓〜～　')
chars |= set(chr(c) for c in range(0x3041, 0x3097)) | set(chr(c) for c in range(0x30a1, 0x30fb)) | {'ー', 'ヴ', 'ヵ', 'ヶ'}
chars |= set(chr(c) for c in range(0xff10, 0xff1a)) | set(chr(c) for c in range(0xff21, 0xff3b)) | set(chr(c) for c in range(0xff41, 0xff5b))
for f in glob.glob(os.path.join(ROOT, 'trans', '*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for v in (d.values() if isinstance(d, dict) else d):
        if isinstance(v, str): chars |= set(v)
chars |= set(chr(c) for c in range(0xa0, 0x100))
f = TTFont(SRC)
f = instancer.instantiateVariableFont(f, {'wght': 600})
opt = subset.Options(); opt.layout_features = ['kern', 'palt'] if False else []; opt.name_IDs = ['*']; opt.notdef_outline = True
opt.hinting = True
s = subset.Subsetter(opt); s.populate(text=''.join(sorted(chars))); s.subset(f)
for rec in f['name'].names:
    if rec.nameID in (1, 4, 16): rec.string = 'DDJP Serif'
    if rec.nameID == 6: rec.string = 'DDJPSerif'
out = os.path.join(ROOT, 'build', 'ddjp_font.ttf'); f.save(out)
print(out, len(chars), os.path.getsize(out))
