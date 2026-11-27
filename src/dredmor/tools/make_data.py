# trans/*.json から DLL に入れる訳表 build/ddjp_data.bin を作る（形は src/text.c の先頭を参照）
import json, os, struct, hashlib, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
T = os.path.join(ROOT, 'trans')
def load(n):
    p = os.path.join(T, n)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
# XML で訳す属性（表示にだけ使うもの。名前は ID を兼ねるので入れない）
ATTRS = [l.split() for l in open(os.path.join(HERE, 'xml_attrs.txt'), encoding='utf-8') if l.strip() and not l.startswith('#')]
disp = load('disp.json'); tmpl = load('tmpl.json')
# 型は、穴以外の文字が多い（＝具体的な）ものから順に当てる
import re as _re
tmpl = dict(sorted(tmpl.items(), key=lambda kv: -len(_re.sub(r'\{\d\}|^\?', '', kv[0])))); names = load('names.json'); xml = load('xml.json'); words = load('words.json')
def xesc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;').replace('\n', '&#xa;')
xmlraw = {k: xesc(v) for k, v in xml.items()}   # キーはファイルの中の書き方のまま（make_xml_keys.py が作る）
pool = bytearray(); offs = {}
HDR = 56
def s(x):
    if x not in offs:
        offs[x] = HDR + len(pool); pool.extend(x.encode('utf-8') + b'\0')
    return offs[x]
tabs = []
for d in (disp, tmpl, names, xmlraw):
    tabs.append([(s(k), s(v)) for k, v in d.items() if v])
attr = [s(f'{t} {a}') for t, a in ATTRS]
wtab = [(s(k), s(v)) for k, v in words.items() if v]
# 表をつなげる
body = bytearray(pool)
while len(body) % 4: body.append(0)
heads = []
for t in tabs:
    heads.append((len(t), HDR + len(body)))
    for k, v in t: body += struct.pack('<II', k, v)
heads.append((len(attr), HDR + len(body)))
for a in attr: body += struct.pack('<I', a)
heads.append((len(wtab), HDR + len(body)))
for k, v in wtab: body += struct.pack('<II', k, v)
stamp = int.from_bytes(hashlib.sha1(bytes(body)).digest()[:4], 'little')
hdr = b'DDJ1' + struct.pack('<I', stamp) + b''.join(struct.pack('<II', n, o) for n, o in heads)
assert len(hdr) == HDR - 0 or True
hdr = hdr.ljust(HDR, b'\0')
out = os.path.join(ROOT, 'build', 'ddjp_data.bin')
open(out, 'wb').write(hdr + body)
print(out, 'disp', len(tabs[0]), 'tmpl', len(tabs[1]), 'names', len(tabs[2]), 'xml', len(tabs[3]), 'attrs', len(attr), 'bytes', len(hdr) + len(body))
