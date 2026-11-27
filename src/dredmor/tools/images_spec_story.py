# 難易度の巻物と、物語の絵（オープニング・エンディング）の文字（images_spec.py から読む）
from images_spec_base import add, addm

# ---- 難易度 ----
DIFF = [
    dict(ja='エルフはただ楽しみたいだけ', box=(138, 86, 392, 112), wipebox=True, rowfill=True, rowlim=(132, 400), color=(85, 75, 60), size=19, center_box=True),
    dict(ja='ドワーフ的ほどほど', box=(140, 150, 380, 172), wipebox=True, rowfill=True, rowlim=(132, 400), color=(25, 20, 15), wght=900, size=19, center_box=True),
    dict(ja='実用的なダンジョン探索法', box=(166, 172, 362, 184), wipebox=True, rowfill=True, rowlim=(132, 400), color=(60, 50, 40), size=11, center_box=True),
    dict(ja='ならず者モード。', box=(136, 214, 346, 247), wipebox=True, rowfill=True, rowlim=(132, 400), color=(160, 10, 15), wght=900, size=24, center_box=True),
    dict(ja='負けるのも楽しいから', box=(190, 248, 376, 264), wipebox=True, rowfill=True, rowlim=(132, 400), color=(25, 20, 15), size=13, center_box=True),
    dict(ja='パーマデス？', box=(186, 312, 322, 332), wipebox=True, rowfill=True, rowlim=(130, 330), color=(110, 80, 70), wght=900, size=17, center_box=True),
    dict(ja='死んだらやり直しできない', box=(176, 333, 334, 348), wipebox=True, rowfill=True, rowlim=(130, 330), color=(85, 75, 60), size=12, center_box=True),
]
GRIND = [
    dict(ja='稼ぐ暇がない？', box=(158, 400, 346, 424), wipebox=True, rowfill=True, rowlim=(124, 400), color=(85, 60, 50), wght=900, size=17, center_box=True),
    dict(ja='狭い階で、同じ経験値', box=(140, 428, 364, 445), wipebox=True, rowfill=True, rowlim=(124, 400), color=(85, 75, 60), size=12, center_box=True),
]
def shift(items, offs):
    res = []
    for it, (dx, dy) in zip(items, offs):
        x0, y0, x1, y1 = it['box']; a, b = it['rowlim']
        res.append(dict(it, box=(x0 + dx, y0 + dy, x1 + dx, y1 + dy), rowlim=(a + dx, b + dx)))
    return res
addm('ui/menus/panel_choosedifficulty.png', shift(DIFF, [(30, 10), (30, 19), (30, 19), (30, 26), (30, 26), (32, 30), (32, 30)]))
addm('ui/menus/panel_choosedifficulty107.png', DIFF + GRIND)
addm('expansion/ui/menus/panel_choosedifficulty_expansion.png', [
    dict(ja='ディグル神の領域', box=(106, 494, 400, 522), wipebox=True, rowfill=True, rowlim=(96, 410), color=(240, 190, 120), wght=900, size=17, center_box=True),
    dict(ja='もっと深く、もっと貪欲に：ダンジョン 15 階', box=(116, 524, 396, 542), wipebox=True, rowfill=True, rowlim=(96, 410), color=(220, 190, 160), size=12, center_box=True),
])

# ---- オープニング ----
P = dict(wipebox=True, rowfill=True, color=(30, 25, 20), align='l', lh=1.6, blur=9)
add('ui/dredmor_intro1.png', **dict(P, lh=1.5, fill=1.0), rowlim=(20, 285), box=(32, 50, 285, 545), size=18,
    ja='遥かな昔、偉大な英雄たちが\n闇の王ドレッドモアを\n大地の深みに封じ込め、\nその悪が二度と地上を\n乱さぬようにした。\nだが邪悪なリッチ、\nドレッドモアは狡猾で\n辛抱強かった。\n奴は魔法の縛めを\n少しずつ緩め、\nじわじわと自由を取り戻し、\nふたたび光の世界に\n悪を広げようとしている。\n\n奴を止めねばならない。\n　　　……またしても！')
for f in ('ui/dredmor_intro2.png', 'ui/dredmor_intro2_fem.png'):
    addm(f, [
        dict(P, rowlim=(20, 322), box=(26, 58, 316, 212), size=19, lh=1.5,
             ja='ふたたび冒険の時、\n栄光の時がやってきた。\n今こそ英雄の時だ。\nあいにく、その英雄とは\nあなたのことだ。'),
        dict(P, rowlim=(40, 760), box=(50, 432, 752, 492), size=17, lh=1.5, fill=1.0,
             ja='あなたは王に呼び出された。その力を示し、国と民を救い、伝説の英雄たちに続いて\n勝利をつかむために。挑むは'),
    ])
add('ui/dredmor_outro.png', **dict(P, lh=1.5), rowlim=(104, 700), box=(112, 100, 698, 422), size=20,
    ja='最後の一撃で、ドレッドモア卿は崩れ落ちた。\nしなびた骨と布の山となり、その悪は封じられた……\n今のところは。\n\n勝ち誇って地上へ戻ったあなたは、民の感謝を待つ。\n悪のいない国で、互いに意地悪し合って暮らせるのだから。\n\n　　　　だが、悪が本当に滅びることはない。\n\n英雄よ、休むがいい。仕事は終わった。悪はしばし眠る。\nだがすぐに、ほんとうにすぐに、そっくり同じ英雄が\n呼び出されて、また挑むことになるのだ。')
