# 翻訳担当の出力（trans/ja/*.json）をまとめて、訳表の JSON を作る
#   trans/names.json  表示時に訳す名前（n* チャンク）
#   trans/xml.json    XML の属性の訳。キーはファイルの中の書き方のまま（x* チャンク）
#   trans/disp.json   exe の文字列（穴なし）（e* チャンク）＋ trans/manual/disp.json
#   trans/tmpl.json   exe の文字列（{0} などの穴あり）＋ trans/manual/tmpl.json
# 問題（穴の数の違い、改行の数の違い、訳の抜け）は work/merge_problems.txt に書く
import json, os, re, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
T = os.path.join(ROOT, 'trans')
sys.stdout.reconfigure(encoding='utf-8')

def clean(ja):
    # 日本語の文字の隣の半角スペースは画面に出ないので、訳表からは取り除いておく
    ja = re.sub(r'(?<=[^\x00-\x7f]) +| +(?=[^\x00-\x7f])', '', ja)
    return ja

def load_chunks(prefix):
    res = []
    for p in sorted(glob.glob(os.path.join(T, 'chunks', prefix + '*.json'))):
        nm = os.path.splitext(os.path.basename(p))[0]
        units = json.load(open(p, encoding='utf-8'))['units']
        jp = os.path.join(T, 'ja', nm + '.json')
        ja = json.load(open(jp, encoding='utf-8')) if os.path.exists(jp) else {}
        for u in units:
            res.append((nm, u, ja.get(str(u['id']))))
    return res

problems = []
def check(nm, u, ja):
    en = u['en']
    if ja is None or not str(ja).strip():
        problems.append(f'{nm} {u["id"]} 訳なし: {en[:60]}'); return False
    if sorted(re.findall(r'\{\d\}', en)) != sorted(re.findall(r'\{\d\}', ja)):
        problems.append(f'{nm} {u["id"]} 穴が違う: {en[:60]} => {ja[:60]}'); return False
    if en.count('\n') != ja.count('\n'):
        problems.append(f'{nm} {u["id"]} 改行の数が違う({en.count(chr(10))}/{ja.count(chr(10))}): {en[:40]}')
    return True

def manual(name):
    p = os.path.join(T, 'manual', name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}

# 自動生成の名前の部品（w_*, encrustwith）は words に分ける（文の中の普通の英単語を訳してしまわないように）
cats = {n['en']: n['cat'] for n in json.load(open(os.path.join(ROOT, 'work', 'units_names.json'), encoding='utf-8'))}
names = {}; words = {}
for nm, u, ja in load_chunks('n'):
    if check(nm, u, ja) and ja != u["en"]:
        c = cats.get(u['en'], '')
        (words if c.startswith('w_') or c == 'encrustwith' else names)[u["en"]] = clean(ja)
names.update(manual('names.json')); words.update(manual('words.json'))

xml = {}
xmap = json.load(open(os.path.join(ROOT, 'work', 'xml_chunk_map.json'), encoding='utf-8')) if os.path.exists(os.path.join(ROOT, 'work', 'xml_chunk_map.json')) else {}
for nm, u, ja in load_chunks('x'):
    if check(nm, u, ja) and ja != u['en']:
        for raw in xmap.get(f'{nm}:{u["id"]}', []):
            xml[raw] = clean(ja)
xml.update(manual('xml.json'))

disp = {}; tmpl = {}
for nm, u, ja in load_chunks('e'):
    if check(nm, u, ja) and ja != u['en']:
        (tmpl if re.search(r'\{\d\}', u['en']) else disp)[u['en']] = clean(ja)
disp.update(manual('disp.json')); tmpl.update(manual('tmpl.json')); tmpl.update(manual('tmpl_combat.json'))

for n, d in (('names', names), ('words', words), ('xml', xml), ('disp', disp), ('tmpl', tmpl)):
    json.dump(d, open(os.path.join(T, n + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(ROOT, 'work', 'merge_problems.txt'), 'w', encoding='utf-8').write('\n'.join(problems))
print(f'names {len(names)} words {len(words)} xml {len(xml)} disp {len(disp)} tmpl {len(tmpl)} problems {len(problems)}')
