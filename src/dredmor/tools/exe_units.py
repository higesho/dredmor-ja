# exe の文字列から、画面に出そうなものを選ぶ → work/units_exe.json [{va, en, key, ctx}]
#   key: 訳表のキー（前後の空白を除き、%s %d などを {0} {1} にしたもの）
#   部品（前後が空白で、小文字で始まる文の切れ端）は除く（型として別に作る）
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
L = json.load(open(os.path.join(ROOT, 'work', 'exe_strings.json'), encoding='utf-8'))
names = set(n['en'] for n in json.load(open(os.path.join(ROOT, 'work', 'units_names.json'), encoding='utf-8')))
xmls = set(u['en'] for u in json.load(open(os.path.join(ROOT, 'work', 'units_xml.json'), encoding='utf-8')))
GAME = r'L:\SteamLibrary\steamapps\common\Dungeons of Dredmor'
tweaks = set(re.findall(r'<tweak name="([^"]+)"', open(os.path.join(GAME, 'game', 'tweakDB.xml'), encoding='utf-8').read()))
bad = re.compile(r'(\.(png|spr|xml|wav|ogg|it|pal|ttf|txt|dat|dll|exe|cpp|h|zip|bmp|jpg|mod|s3m|xm|dredmorsave|dmp)\b)'
                 r'|%p|0x|\\\\|::|\(\)|roomScript|DREDMOR ERROR|XML error|SDL_|GL_|AL_|LogLoad|Keybinding|argv|=|ACHIEVEMENT_'
                 r'|[a-z][A-Z][a-z]|^[a-z_0-9]+$|^[A-Z_0-9]+$|^-|https?:|\w/\w|^[^ ]*_[^ ]*$|vector<|deque<|map/set|locale|'
                 r'Couldn\'t load|couldn\'t|loading|deleting|attempting|Runtime|runtime|Complete Object|Class Hierarchy|Base Class|Type Descriptor')
fmt = re.compile(r'%(\d+\$)?[-+ #0]*\d*(\.\d+)?(ll|l|h)?[sdifcuxX]')
out = []; seen = set()
for i, (va, s) in enumerate(L):
    if va < 0x5a9000: continue
    t = s.strip(' ')
    if len(t) < 2 or not re.search(r'[A-Za-z]{3,}|^(OK|No|Up|Go|HP|MP)$', t): continue
    if bad.search(s) or s.endswith('\n'): continue
    if t in tweaks or t in names or t in xmls: continue
    if not re.search(r'[aeiouyAEIOUY]', t): continue
    # 文の切れ端（前後に空白があり、小文字・記号で始まる、または前置詞で終わる）は型で扱う
    if (s != t) and (re.match(r'[a-z,(]', t) or re.search(r'\b(of|the|a|an|and|with|to|by|in|on|from|is|has)$', t)):
        continue
    if re.match(r'(by |when |on Level)', t):   # 死因の切れ端（"Killed by ..."）は型で扱う
        pass
    n = [0]
    def rep(m):
        k = '{%d}' % n[0]; n[0] += 1; return k
    key = fmt.sub(rep, t)
    if key in seen: continue
    seen.add(key)
    ctx = ' / '.join(x[1].strip()[:40] for x in L[max(0, i - 2):i] + L[i + 1:i + 3] if re.search('[a-z]{3}', x[1]))
    out.append({'va': '%x' % va, 'en': key, 'raw': s, 'ctx': ctx})
json.dump(out, open(os.path.join(ROOT, 'work', 'units_exe.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), sum(len(u['en'].split()) for u in out))
