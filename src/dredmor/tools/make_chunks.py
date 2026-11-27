# 文章のチャンクを作る（x*: XML の文、e*: exe の文字列）と、担当ごとの jobs（用語集つき）
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
T = os.path.join(ROOT, 'trans'); W = os.path.join(ROOT, 'work')
sys.stdout.reconfigure(encoding='utf-8')
KIND = {'description.text': 'desc', 'skill.description': 'desc', 'power.description': 'desc', 'digglegod.description': 'desc',
        'customblocker.description': 'object_desc', 'customengraving.description': 'object_desc', 'custombreakable.description': 'object_desc',
        'blocker.description': 'object_desc', 'info.text': 'info', 'info.latin': 'latin', 'info.description': 'tutorial',
        'script.text': 'tutorial', 'insult.text': 'insult', 'speech.text': 'speech', 'tooltip.text': 'help', 'questionblock.text': 'help',
        'random.text': 'message', 'action.text': 'message', 'fountain.text': 'message', 'pedestal.text': 'message', 'blocker.text': 'message',
        'description.monsterText': 'monster_msg', 'wizardspiel.text': 'wizardspiel', 'wizardtag.text': 'wizardspiel',
        'firstname.text': 'gen_name', 'wizardname.text': 'gen_name', 'startPhoneme.text': 'gen_name', 'phoneme.text': 'gen_name',
        'wizardtitle.text': 'gen_title', 'page.title': 'ui'}
names_src = {n['en']: n['cat'] for n in json.load(open(os.path.join(W, 'units_names.json'), encoding='utf-8'))}
names = json.load(open(os.path.join(T, 'names.json'), encoding='utf-8'))
GLOSS_CATS = {'item', 'itemclass', 'monster', 'skill', 'ability', 'spell', 'power', 'trap', 'object', 'fountain', 'branch', 'god',
              'encrust', 'ui', 'tutorial', 'place', 'tag', 'taxa'}
gloss_terms = [(en, ja) for en, ja in names.items() if names_src.get(en) in GLOSS_CATS and (' ' in en or len(en) >= 5) and en[:1].isupper()]
gloss_re = [(en, ja, re.compile(r'(?<![A-Za-z])' + re.escape(en) + r"(?![a-z])")) for en, ja in gloss_terms]

def write_chunks(prefix, units, max_words, max_units):
    chunks = []; cur = []; w = 0
    for u in units:
        uw = len(u['en'].split())
        if cur and (w + uw > max_words or len(cur) >= max_units):
            chunks.append(cur); cur = []; w = 0
        cur.append(u); w += uw
    if cur: chunks.append(cur)
    out = []
    for k, c in enumerate(chunks):
        nm = f'{prefix}{k + 1:02d}'
        json.dump({'units': c}, open(os.path.join(T, 'chunks', nm + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        text = '\n'.join(u['en'] + ' ' + u.get('ctx', '') for u in c)
        g = {en: ja for en, ja, rx in gloss_re if en in text and rx.search(text)}
        json.dump({'chunks': [nm], 'glossary': g}, open(os.path.join(T, 'jobs', nm + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        out.append(nm)
        print(nm, len(c), sum(len(u['en'].split()) for u in c), 'gloss', len(g))
    return out

# XML の文
xu = json.load(open(os.path.join(W, 'units_xml.json'), encoding='utf-8'))
byen = {}
for u in xu:
    byen.setdefault(u['en'], []).append(u)
units = []; cmap = {}
for i, (en, us) in enumerate(byen.items()):
    k = KIND.get(us[0]['where'].split()[0], 'desc')
    u = {'id': i, 'kind': k, 'en': en}
    owner = us[0].get('owner')
    if owner: u['ctx'] = owner + ('（' + names[owner] + '）' if owner in names else '')
    units.append(u); cmap[i] = [x['raw'] for x in us]
xn = write_chunks('x', units, 1500, 130)
# id → raw の対応（チャンク名つき）
m = {}
for nm in xn:
    for u in json.load(open(os.path.join(T, 'chunks', nm + '.json'), encoding='utf-8'))['units']:
        m[f'{nm}:{u["id"]}'] = cmap[u['id']]
json.dump(m, open(os.path.join(W, 'xml_chunk_map.json'), 'w', encoding='utf-8'), ensure_ascii=False)
# exe の文字列
eu = json.load(open(os.path.join(W, 'units_exe.json'), encoding='utf-8'))
units = [{'id': i, 'kind': 'exe', 'en': u['en'], 'ctx': u['ctx']} for i, u in enumerate(eu)]
en_ = write_chunks('e', units, 1000, 160)
json.dump({'x': xn, 'e': en_}, open(os.path.join(W, 'sentence_chunks.json'), 'w'), indent=0)
