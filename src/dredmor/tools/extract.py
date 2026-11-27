# XML から訳す単位を抜き出す
#   work/units_xml.json   読み込み時に訳す文（属性の値）: [{raw, en, where, owner}]
#   work/units_names.json 表示時に訳す名前・単語: [{en, cat, ctx}]
import glob, os, re, json, html, collections
from xml.etree import ElementTree as ET
GAME = r'L:\SteamLibrary\steamapps\common\Dungeons of Dredmor'
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ATTRS = set(tuple(l.split()) for l in open(os.path.join(HERE, 'xml_attrs.txt'), encoding='utf-8') if l.strip() and not l.startswith('#'))
NAMES = {  # (タグ, 属性): 種類
 ('item','name'):'item', ('item','overrideClassName'):'itemclass', ('monster','name'):'monster', ('monster','displayName'):'monster',
 ('skill','name'):'skill', ('ability','name'):'ability', ('spell','name'):'spell', ('power','name'):'power',
 ('trap','name'):'trap', ('customblocker','name'):'object', ('customengraving','name'):'object', ('custombreakable','name'):'object',
 ('blocker','name'):'object', ('breakable','name'):'object', ('pedestal','name'):'object', ('fountain','name'):'fountain',
 ('branch','name'):'branch', ('digglegod','name'):'god', ('encrust','name'):'encrust', ('encrustwith','name'):'encrustwith',
 ('tooltip','name'):'ui', ('questionblock','name'):'ui', ('info','name'):'tutorial', ('room','usefixedname'):'place',
 ('unstableEffect','name'):'encrust', ('tag','name'):'tag', ('monster','taxa'):'taxa', ('scroll','name'):'item', ('polymorph','name'):'monster',
 ('horde','name'):'monster',
 ('adjective','text'):'w_adjective', ('architecture','text'):'w_architecture', ('architecture','plural'):'w_architecture_pl',
 ('noun','text'):'w_noun', ('noun','plural'):'w_noun_pl', ('quality','text'):'w_quality', ('material','text'):'w_material',
 ('decor','text'):'w_decor', ('ichor','text'):'w_ichor', ('title','text'):'w_title', ('verb','text'):'w_verb',
 ('verb','past'):'w_verb_past', ('verb','continuous'):'w_verb_ing',
}
files = sorted(glob.glob(os.path.join(GAME, 'game', '*.xml')) + glob.glob(os.path.join(GAME, 'expansion*', 'game', '*.xml')))
xml_units = {}; names = {}
attr_re = re.compile(r'([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*("([^"]*)"|\'([^\']*)\')')
OWNER_TAGS = {'item', 'monster', 'spell', 'ability', 'skill', 'customblocker', 'customengraving', 'custombreakable', 'blocker',
              'pedestal', 'fountain', 'digglegod', 'power', 'info', 'tooltip', 'questionblock', 'encrust', 'trap', 'tutorial', 'profile'}
for f in files:
    rel = os.path.relpath(f, GAME).replace('\\', '/')
    src = open(f, 'rb').read().decode('utf-8')
    nocomment = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group()), src, flags=re.S)
    owner = ''
    for m in re.finditer(r'<([A-Za-z_][-A-Za-z0-9_]*)(\s[^<>]*?)?/?>', nocomment):
        tag = m.group(1); body = m.group(2) or ''
        attrs = {}
        for a in attr_re.finditer(body):
            attrs[a.group(1)] = a.group(3) if a.group(3) is not None else a.group(4)
        if tag in OWNER_TAGS and 'name' in attrs: owner = html.unescape(attrs['name'])
        ctxtext = html.unescape(attrs.get('description', attrs.get('text', '')))[:160]
        for k, raw in attrs.items():
            en = html.unescape(raw)
            if not re.search(r'[A-Za-z]', en): continue
            if (tag, k) in ATTRS:
                xml_units.setdefault(raw, {'raw': raw, 'en': en, 'where': f'{tag}.{k} {rel}', 'owner': owner if owner != en else ''})
            elif (tag, k) in NAMES:
                e = names.setdefault(en, {'en': en, 'cat': NAMES[(tag, k)], 'ctx': ''})
                if not e['ctx'] and ctxtext and ctxtext != en: e['ctx'] = ctxtext
# 名前の文脈: item/spell/ability の説明は子要素 <description text=...> にある
for f in files:
    for el in ET.parse(f).iter():
        n = el.attrib.get('name')
        if n in names and not names[n]['ctx']:
            d = el.find('description'); i = el.find('info')
            if d is not None and d.attrib.get('text'): names[n]['ctx'] = d.attrib['text'][:160]
            elif i is not None and i.attrib.get('text'): names[n]['ctx'] = i.attrib['text'][:160]
            elif el.tag == 'monster': names[n]['ctx'] = '(monster)'
json.dump(list(xml_units.values()), open(os.path.join(ROOT, 'work', 'units_xml.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(list(names.values()), open(os.path.join(ROOT, 'work', 'units_names.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('xml', len(xml_units), sum(len(u['en'].split()) for u in xml_units.values()))
print('names', len(names), collections.Counter(n['cat'] for n in names.values()))
