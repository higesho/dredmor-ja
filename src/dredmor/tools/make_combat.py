# 戦闘メッセージの型を作る → trans/manual/tmpl_combat.json
#   exe は "You " + 動詞 + " the " + 名前 + "!" / 名前 + " " + 動詞(三単現) + " you!" のように組み立てる
#   （動詞は exe の 0x5fb078 の表。ダメージの種類ごとに 16 個）
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = [  # 原形, 三単現, した, された
    ('crush', 'crushes', '叩き潰した', '叩き潰された'),
    ('slash', 'slashes', '斬りつけた', '斬りつけられた'),
    ('blast', 'blasts', '吹き飛ばした', '吹き飛ばされた'),
    ('pierce', 'pierces', '突き刺した', '突き刺された'),
    ('ignite', 'ignites', '燃やした', '燃やされた'),
    ('freeze', 'freezes', '凍らせた', '凍らされた'),
    ('shock', 'shocks', '感電させた', '感電させられた'),
    ('poison', 'poisons', '毒を浴びせた', '毒を浴びせられた'),
    ('bless', 'blesses', '祝福した', '祝福された'),
    ('curse', 'curses', '呪った', '呪われた'),
    ('dissolve', 'dissolves', '溶かした', '溶かされた'),
    ('putrefy', 'putrefies', '腐らせた', '腐らされた'),
    ('change', 'changes', '変成させた', '変成させられた'),
    ('mystify', 'mystifies', '惑わせた', '惑わされた'),
    ('choke', 'chokes', '窒息させた', '窒息させられた'),
    ('philosophize', 'philosophizes', '哲学で責めた', '哲学で責められた'),
]
t = {}
for v, vs, did, done in V:
    t[f'You {v} {{0}}!'] = f'{{0}}を{did}！'
    t[f'{{0}} {vs} you!'] = f'{{0}}に{done}！'
    t[f'{{0}} {vs} {{1}}!'] = f'{{0}}が{{1}}を{did}！'
t['You shoot {0}!'] = '{0}を撃った！'
t['{0} shoots you!'] = '{0}に撃たれた！'
t['{0} shoots {1}!'] = '{0}が{1}を撃った！'
t['?the {0}'] = '{0}'
t['?the {0} of {1}'] = '{1}の{0}'
# 自動生成の名前（部屋・群れ）
t["?{0}'s {1}"] = '{0}の{1}'
t["?{0}' {1}"] = '{0}の{1}'
t['?The {0} of the {1}'] = '{1}の{0}'
json.dump(t, open(os.path.join(ROOT, 'trans', 'manual', 'tmpl_combat.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(t))
