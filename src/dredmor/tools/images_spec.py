# 日本語にする画像と、その書き方（tools/make_images.py が読む）
#   (ゲームフォルダからのパターン, 項目 or [項目...])
#   項目: ja=書く文字, box=(x0,y0,x1,y1)（省略時は margin の分だけ周りを除いた範囲）, mode='inpaint'|'clear'|'fill',
#         color, stroke, sw, shadow=((r,g,b,a),(dx,dy)), grad=((上),(下)) or 'auto', size, scale, wght, sans, align, dx, dy,
#         pol='dark'|'light', hot=True（最初の英字をホットキーとして hotcolor で書く）, wipe=n（文字の外枠+n を消す）,
#         wipebox=True（範囲をまるごと消す）, center_box=True（範囲の真ん中に書く）
from images_spec_base import SPEC, add, addm

# ---- 会話の枠のボタン（羊皮紙） ----
for f, ja in [('accept', '受け入れる'), ('ascend', '上る'), ('awesome', 'すごい！'), ('buy', '買う'), ('decline', '断る'),
              ('descend', '下りる'), ('dontbuy', '買わない'), ('dontquit', 'やめない'), ('dontsell', '売らない'), ('nay', 'いや'),
              ('pickup', '拾う'), ('quit', 'やめる'), ('sell', '売る'), ('shucks', 'ちぇっ！'), ('stay', 'とどまる'),
              ('yea', 'うむ')]:
    add(f'ui/dialog_but_{f}[0-9].png', ja=ja, margin=(0.08, 0.18))
for f, ja in [('accept', '受け入れる'), ('decline', '断る')]:
    add(f'ui/dialog_gbut_{f}[0-9].png', ja=ja, margin=(0.08, 0.15))
for f, ja in [('drink', '飲む'), ('dontdrink', '飲まない')]:
    add(f'ui/fountain_{f}[0-9].png', ja=ja, margin=(0.06, 0.12))
add('ui/achievements_but_next[0-9].png', ja='次へ', box=(10, 6, 100, 42))
add('ui/achievements_but_prev[0-9].png', ja='前へ', box=(28, 6, 118, 42))
add('ui/skillselect_back[0-9].png', ja='戻る', box=(22, 8, 118, 56), wght=900)
add('ui/skillselect_done[0-9].png', ja='決定', box=(10, 8, 106, 56), wght=900)

# ---- 下の段のボタン（ホットキーの英字を残す） ----
for d in ('ui/gameplay', 'ui/minimal'):
    for f, ja in [('character', 'Cキャラ'), ('crafting', 'R製作'), ('inventory', 'I持ち物'), ('menu', 'Mメニュー'),
                  ('quests', 'Qクエスト'), ('skills', 'Kスキル')]:
        add(f'{d}/game_button_{f}[0-9].png', ja=ja, box=(4, 5, 52, 20), wipebox=True, hot=True, hotcolor=(235, 190, 80),
            color=(228, 228, 222), size=11, wght=700, center_box=True)
add('ui/minimal/game_button_wait[0-9].png', ja='待機', box=(4, 3, 40, 12), wipebox=True, color=(250, 250, 250), size=10, center_box=True)
add('ui/gameplay/autoloot_o*.png', ja='自動拾い', box=(5, 4, 52, 15), wipebox=True, color=(35, 22, 12), size=11, center_box=True)
add('ui/gameplay/bottombar_autorest[0-9].png', ja='自動休息', box=(5, 4, 52, 15), wipebox=True, color=(35, 22, 12), size=11, center_box=True)
add('ui/gameplay/bottom_craft[0-9].png', ja='製作', box=(6, 6, 69, 18), wipebox=True, color=(35, 22, 12), size=12, center_box=True)
add('ui/gameplay/digest[0-9].png', ja='消化', box=(5, 4, 52, 15), wipebox=True, color=(50, 30, 18), size=12, center_box=True)
add('ui/gameplay/digest_inactive.png', ja='消化', box=(5, 4, 52, 15), wipebox=True, color=(75, 75, 75), size=12, center_box=True)
add('ui/gameplay/inventory_sort[0-9].png', ja='整頓！', margin=(0.08, 0.15))
add('ui/gameplay/2x_inventory_sort[0-9].png', ja='整頓！', margin=(0.08, 0.15))
add('ui/gameplay/panel_quest_completed[0-9].png', ja='完了', margin=(0.08, 0.15))
add('ui/gameplay/panel_quest_inprogress[0-9].png', ja='進行中', margin=(0.08, 0.15))

# ---- メニュー（設定） ----
for f, ja in [('justquit', 'ただ終了'), ('quit', '終了'), ('refresh', '更新'), ('return', 'ゲームに戻る'),
              ('saveandquit', 'セーブして終了'), ('savegame', 'セーブ')]:
    add(f'ui/gameplay/settings_button_{f}[0-9].png', ja=ja, margin=(0.06, 0.15))
for f, ja in [('config_keys', 'キー設定'), ('config_pickup', '自動拾いの設定'), ('save_continue', 'セーブして続ける'),
              ('save_quit', 'セーブして終了'), ('tutorial_exit', 'チュートリアルを出る')]:
    add(f'ui/gameplay/settings_{f}[0-9].png', ja=ja, margin=(0.02, 0.15))

# ---- タイトル画面 ----
for f, ja in [('achievements', '実績'), ('credits', 'クレジット'), ('highscores', 'ハイスコア'), ('loadgame', 'ロード'),
              ('newgame', 'ニューゲーム'), ('quit', '終了'), ('tutorial', 'チュートリアル')]:
    add(f'ui/menus/main_{f}[0-9].png', ja=ja, margin=(0.05, 0.12), wght=900)
add('expansion3/menus/main_collections[0-9].png', ja='実績＋', margin=(0.05, 0.12), wght=900)
for f, ja in [('achievements', '怪しげな実績'), ('choosedifficulty', '難易度を選べ'), ('choosename', '名前を決めよ'),
              ('chooseskills', 'スキルを選べ'), ('credits', 'クレジット'), ('loadgame', 'ゲームをロード'),
              ('manual', '知識の手引き'), ('tutorial', '教訓的チュートリアル'), ('tutorials', 'チュートリアル')]:
    add(f'ui/menus/title_{f}.png', ja=ja, margin=(0.04, 0.12))
add('expansion3/ui/menus/title_menagerie.png', ja='怪物図鑑', margin=(0.04, 0.12))
add('expansion3/ui/menus/title_trophies.png', ja='戦利品と宝物', margin=(0.04, 0.12))
for f, ja in [('achievements', '実績'), ('menagerie', '怪物図鑑'), ('trophies', '戦利品')]:
    add(f'expansion3/ui/menus/label_{f}.png', ja=ja, margin=(0.04, 0.1))
add('ui/menus/random_name[0-9].png', ja='ランダムな名前', margin=(0.06, 0.15))
add('ui/menus/loadgame_delete[0-9].png', ja='セーブを消す', margin=(0.06, 0.15))

# ---- 製作 ----
for f, ja in [('alchemy', '調合'), ('distilling', '蒸留'), ('grinder', '粉砕'), ('smelt', '精錬'), ('smith', '鍛冶'),
              ('tinker', '工作'), ('generic', '製作')]:
    add(f'ui/crafting/{f}_but_craft[0-9].png', ja=ja, margin=(0.06, 0.15), wght=900)
add('ui/crafting/lutefisk_cube_craft[0-9].png', ja='乾杯！', margin=(0.06, 0.15), wght=900)
add('ui/crafting/but_recipe_craft[0-9].png', ja='製作', box=(4, 3, 45, 12), wipebox=True, color=(30, 22, 10), size=10, center_box=True)
add('ui/crafting/crafting_autofill[0-9].png', ja='自動で入れる', box=(5, 5, 75, 15), wipebox=True, color=(30, 22, 10), size=10, center_box=True)
add('ui/crafting/filter_ingredients[0-9].png', ja='材料あり', margin=(0.05, 0.12))
add('ui/crafting/filter_secret[0-9].png', ja='秘密のレシピ', margin=(0.05, 0.12))
add('ui/crafting/filter_skill[0-9].png', ja='スキルあり', margin=(0.05, 0.12))
add('ui/crafting/findrecipe_but[0-9].png', ja='よし。', margin=(0.1, 0.2))
add('ui/crafting/toggle_list-grid[0-9].png', ja='一覧／格子', margin=(0.04, 0.1))
for f, ja in [('bot', '末尾'), ('pagedown', '次頁'), ('pageup', '前頁'), ('top', '先頭')]:
    add(f'ui/crafting/uber_{f}[0-9].png', ja=ja, box=(24, 4, 62, 28))
add('ui/crafting/craft_button[0-9].png', ja='製作', box=(103, 39, 148, 51), pol='dark', size=11, center_box=True)
add('ui/crafting/craft_button_grid[0-9].png', ja='製作', box=(104, 39, 150, 51), pol='dark', size=11, center_box=True)
add('expansion3/ui/crafting/craft[0-9].png', ja='製作', margin=(0.05, 0.1))
add('expansion3/ui/crafting/encrust[0-9].png', ja='外殻', margin=(0.05, 0.1))
add('expansion3/ui/crafting/encrust_button[0-9].png', ja='外殻づけ', box=(99, 39, 160, 51), pol='dark', size=11, center_box=True)
add('expansion3/ui/gameplay/magicbox_tileset_makeitso[0-9].png', ja='そう\nせよ', margin=(0.08, 0.1), wght=900)
add('expansion3/ui/gameplay/slipgate_engage[0-9].png', ja='起動', margin=(0.06, 0.12))
add('expansion3/ui/gameplay/dialog_arcane_address_confirm[0-9].png', ja='わかった。', margin=(0.06, 0.12))

# ---- 起動画面・チュートリアル・MOD ----
for f, ja in [('basic', '基本設定'), ('mods', 'MOD'), ('quit', 'ランチャー終了'), ('start', 'ゲーム開始')]:
    add(f'ui/startup/startup_but_{f}[0-9].png', ja=ja, margin=(0.04, 0.12))
for f, ja in [('back_to_menu', 'メニューへ戻る'), ('next_tutorial', '次のチュートリアル'), ('retry', 'もう一度お願い')]:
    add(f'ui/tutorial/{f}[0-9].png', ja=ja, margin=(0.04, 0.12))
for f, ja in [('exit', '終了'), ('new', '新しいMODを公開'), ('update', '選んだMODを更新'), ('workshop', 'ワークショップで見る')]:
    add(f'ui/publisher/publisher_but_{f}[0-9].png', ja=ja, margin=(0.04, 0.12))

# ---- 戦闘などの飛び出す文字（透明な背景） ----
for f, ja in [('block', 'ブロック'), ('caketown', 'ケーキタウン'), ('corruption', '腐敗'), ('counter', '反撃'),
              ('crit', '会心'), ('dodge', '回避'), ('haywire', '暴走'), ('heroic_vandalism', '英雄的\n破壊'),
              ('lockpicked', '解錠！'), ('no_crossbow', 'クロスボウ\nがない！'), ('outofammo', '弾切れ！'),
              ('reflected', '反射'), ('resist', '抵抗'), ('theft', '盗み！')]:
    add(f'ui/{f}.png', ja=ja, mode='clear', margin=(0, 0), grad='auto', sw=2, wght=900, scale=1.0, lh=1.05)
add('ui/gameplay/skilltome_learn*.png', ja='習得！', mode='clear', margin=(0, 0.2), color=(70, 50, 30), stroke=(255, 250, 225),
    sw=3, wght=900, size=17)
add('ui/monsterzoo.png', ja='モンスター動物園！', mode='clear', margin=(0, 0), grad='auto', sw=2, wght=900, scale=0.9)

# ---- キャラクター画面 ----
SH = ((0, 0, 0, 220), (1, 1))
addm('ui/gameplay/panel_char_bg.png', [
    dict(ja='耐性', box=(52, 37, 106, 47), size=11, center_box=True, pol='light'),
    dict(ja='近接攻撃', box=(12, 231, 84, 243), wipebox=True, size=12, align='l', shadow=SH, pol='light', color=(225, 225, 225)),
    dict(ja='遠隔攻撃', box=(12, 249, 84, 261), wipebox=True, size=12, align='l', shadow=SH, pol='light', color=(225, 225, 225)),
    dict(ja='戦士', box=(70, 270, 123, 287), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='魔法使い', box=(70, 287, 123, 304), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='盗賊', box=(70, 304, 123, 321), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='レベル', box=(18, 282, 62, 301), size=12, center_box=True, pol='light'),
    dict(ja='腕っぷし', box=(37, 329, 99, 347), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='聡明さ', box=(23, 347, 99, 365), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='身のこなし', box=(23, 365, 99, 383), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='小ずるさ', box=(23, 383, 99, 401), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='抜け目なさ', box=(23, 401, 99, 419), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='頑固さ', box=(23, 419, 99, 437), align='r', size=14, shadow=SH, pol='light', mode='fill'),
    dict(ja='ライフ', box=(51, 444, 82, 464), align='r', size=13, shadow=SH, pol='light', mode='fill'),
    dict(ja='マナ', box=(154, 444, 194, 464), align='r', size=13, shadow=SH, pol='light', mode='fill'),
])

# ---- 見出しつきの画面 ----
addm('ui/gameplay/skilltome_bg.png', [dict(ja='スキルの書', box=(280, 8, 525, 44), wght=900, scale=0.95, wipe=2),
                                       dict(ja='残りスキルポイント：', box=(282, 558, 482, 592), size=17)])
add('ui/gameplay/panel_quest_bg.png', ja='汝のクエスト', box=(50, 13, 284, 54), wght=900, scale=0.9)
addm('ui/gameplay/settings_bg.png', [
    dict(ja='クリック動作の入れ替え', box=(14, 16, 144, 33), align='r', size=13),
    dict(ja='移動で攻撃・使用', box=(14, 36, 144, 53), align='r', size=13),
    dict(ja='自動拾いを使う', box=(14, 56, 144, 73), align='r', size=13),
    dict(ja='クリック移動を切る', box=(234, 56, 373, 73), align='r', size=13),
    dict(ja='音楽の音量', box=(54, 82, 215, 106), align='r', size=18),
    dict(ja='効果音の音量', box=(54, 113, 204, 137), align='r', size=18),
])
addm('ui/gameplay/settings_tutorial_bg.png', [
    dict(ja='設定', box=(222, 13, 405, 62), wght=900, scale=0.75, wipe=2),
    dict(ja='音楽の音量', box=(70, 74, 224, 97), align='r', size=18),
    dict(ja='効果音の音量', box=(70, 104, 214, 127), align='r', size=18),
])
addm('ui/gameplay/config_keys_bg.png', [dict(ja='キー割り当ての設定', box=(46, 14, 340, 46), scale=0.85),
    dict(ja='動作', box=(120, 57, 200, 74), size=13), dict(ja='キー', box=(325, 57, 372, 74), size=13)])
add('ui/gameplay/config_autopickup_bg.png', ja='自動拾いの設定', box=(112, 12, 350, 42), scale=0.85)
add('ui/gameplay/dialog_gain.png', ja='アイテムを手に入れた', box=(36, 34, 294, 64), size=19)
addm('ui/gameplay/dialog_steal.png', [dict(ja='アイテムを盗んだ', box=(36, 34, 294, 64), size=19),
    dict(ja='いただき！', box=(124, 152, 178, 172), size=11)])
add('ui/menus/skillchoose_skillsremaining_bg.png', ja='残り\nスキルポイント', box=(100, 6, 238, 62), size=15, lh=1.2, center_box=True)
# Level Up! と KRONG は絵の一部なので英語のまま
addm('ui/gameplay/krong_pleased.png', [
    dict(ja='讃えよ', box=(50, 12, 305, 48), scale=0.85, wght=900, wipebox=True, src=(307, 318)),
    dict(ja='彼はあなたに満足している。', box=(74, 117, 298, 152), size=15, rowfill=True),
])
addm('ui/gameplay/krong_displeased.png', [
    dict(ja='讃えよ', box=(50, 12, 305, 48), scale=0.85, wght=900, wipebox=True, src=(307, 318)),
    dict(ja='彼はあなたに不満だ。', box=(74, 117, 302, 152), size=15, rowfill=True),
])
add('ui/gameplay/lutefisk_god_bg.png', ja='ルートフィスク神にルートフィスクを', box=(55, 8, 465, 46), size=19, src=(468, 486), wipebox=True)
add('ui/gameplay/lutefisk_god_bg_slot.png', ja='神はぬめぬめの褒美を吐き出した', box=(38, 8, 482, 46), size=19, src=(484, 497), wipebox=True)
addm('ui/gameplay/questoffer_bg.png', [
    dict(ja='汝のクエスト', box=(92, 38, 325, 86), wipebox=True, src=(327, 341), color=(250, 160, 30), stroke=(60, 25, 5), sw=2, wght=900, scale=0.8),
    dict(ja='引き受けるならば', box=(55, 108, 357, 140), size=20, rowfill=True),
])
addm('ui/gameplay/questcomplete_bg.png', [
    dict(ja='クエスト達成！', box=(76, 34, 392, 90), wipebox=True, src=(394, 404), color=(250, 160, 30), stroke=(60, 25, 5), sw=2, wght=900, scale=0.75),
    dict(ja='報酬', box=(145, 108, 318, 140), size=20, rowfill=True),
])
for f in ('monster_zoo_cleared', 'monster_zoo_cleared_fem'):
    addm(f'ui/gameplay/{f}.png', [
        dict(ja='モンスター動物園', box=(40, 6, 536, 80), mode='clear', grad='auto', sw=2, wght=900, scale=0.75),
        dict(ja='制圧！', box=(38, 96, 322, 150), wipebox=True, src=(31, 37), color=(250, 250, 250), stroke=(70, 60, 50), sw=2, wght=900, scale=0.75),
        dict(ja='血まみれの報酬', box=(88, 312, 345, 348), size=20, rowfill=True),
    ])

# ---- 製作の道具の画面 ----
REC = dict(ja='レシピ', size=13, wipebox=True, rowfill=True, color=(30, 25, 20), center_box=True)
add('ui/crafting/alchemy_kit_bg.png', **REC, box=(186, 9, 258, 24), rowlim=(180, 264))
add('ui/crafting/distilling_bg.png', **REC, box=(122, 7, 200, 24), rowlim=(116, 206))
add('ui/crafting/grinder_bg.png', **REC, box=(122, 7, 196, 24), rowlim=(116, 202))
add('ui/crafting/ingot_press_bg.png', **REC, box=(194, 9, 254, 22), rowlim=(190, 258))
add('ui/crafting/tinkerers_kit_bg.png', **REC, box=(186, 7, 258, 24), rowlim=(182, 264))
add('ui/crafting/travel_anvil_bg.png', **REC, box=(194, 9, 254, 22), rowlim=(190, 258))
addm('ui/crafting/generic_bg.png', [dict(REC, box=(192, 9, 252, 26), rowlim=(186, 258)),
            dict(ja='汎用\n製作', box=(12, 18, 180, 96), wipebox=True, rowfill=True, rowlim=(4, 186), color=(25, 20, 15), wght=900, size=30, lh=1.1, center_box=True)])
addm('ui/crafting/recipes_bg.png', [dict(ja='製作レシピ', box=(10, 8, 205, 40), pol='dark', wght=900, size=22),
                                    dict(ja='表示：', box=(400, 14, 484, 33), pol='dark', size=12),
                                    dict(ja='道具の種類', box=(672, 4, 766, 26), pol='dark', size=14)])
add('ui/gameplay/inventory_quicksell0.png', ja='Shift で即売りモード', box=(58, 4, 262, 34), pol='dark', size=14, center_box=True)
add('ui/gameplay/inventory_quicksell1.png', ja='即売りモード！', box=(80, 4, 240, 34), pol='dark', size=16, center_box=True)
add('ui/menus/panel_choosehero.png', ja='主人公も選べ', box=(76, 22, 400, 54), pol='dark', size=24)
add('ui/fountain_bg_drink.png', ja='泉の水を飲みますか？', box=(52, 280, 364, 322), pol='dark', size=20)
addm('expansion3/ui/gameplay/dialog_arcane_address.png', [
    dict(ja='秘術の番地を見つけた。', box=(40, 36, 342, 74), pol='dark', size=19),
    dict(ja='どこかで役に立つかもしれない。', box=(40, 200, 342, 230), pol='dark', size=16),
    dict(ja='（親切な助言だ。書き留めておくといいぜ）', box=(40, 230, 342, 252), pol='dark', size=11),
])
addm('ui/tutorial/tutorial_complete_bg.png', [
    dict(ja='チュートリアル\n完了', box=(160, 92, 440, 222), wipebox=True, grad=((255, 160, 0), (255, 245, 120)), stroke=(70, 35, 0), sw=2,
         wght=900, size=40, lh=1.2, center_box=True, rowfill=True, rowlim=(146, 456), blur=9),
    dict(ja='金の星をもらえるよ', box=(148, 258, 452, 296), wipebox=True, rowfill=True, rowlim=(140, 460), color=(250, 245, 225), stroke=(90, 80, 60), sw=1, size=22, center_box=True),
])
add('ui/tutorial/tutorial_incomplete_bg.png', ja='チュートリアル\n失敗', box=(160, 92, 440, 222), wipebox=True, grad=((255, 160, 0), (255, 245, 120)),
    stroke=(70, 35, 0), sw=2, wght=900, size=40, lh=1.2, center_box=True, rowfill=True, rowlim=(146, 456), blur=9)
add('ui/gameover.png', ja='おめでとう！\nあなたは死んだ。', mode='clear', margin=(0, 0), grad='auto', sw=2, wght=900, size=64, lh=1.25)

import images_spec_story   # 難易度・物語の絵
addm('ui/menus/selected_skills_panel.png', [dict(ja='ランダム', box=(636, 3, 704, 16), wipebox=True, color=(225, 220, 200), size=10, center_box=True),
                                           dict(ja='前回', box=(728, 3, 768, 16), wipebox=True, color=(225, 220, 200), size=10, center_box=True)])

# ---- 起動画面（ランチャー）の項目名 ----
for f in ('ui/startup/startup_bg.png', 'expansion/ui/startup/startup_bg.png', 'expansion3/ui/startup/startup_bg.png'):
    addm(f, [
        dict(ja='フルスクリーン', box=(60, 306, 193, 322), align='r', size=12, rowlim=(20, 195)),
        dict(ja='なめらかに拡大', box=(60, 327, 193, 343), align='r', size=12, rowlim=(20, 195)),
        dict(ja='色覚サポート', box=(60, 347, 193, 363), align='r', size=12, rowlim=(20, 195)),
        dict(ja='画面の解像度', box=(240, 322, 400, 348), size=17, rowlim=(220, 405)),
        dict(ja='音楽の音量', box=(96, 374, 230, 396), align='r', size=16, rowlim=(80, 244)),
        dict(ja='効果音の音量', box=(96, 397, 220, 419), align='r', size=16, rowlim=(80, 244)),
        dict(ja='消音', box=(563, 372, 610, 396), size=15, rowlim=(560, 615)),
        dict(ja='消音', box=(563, 396, 610, 420), size=15, rowlim=(560, 615)),
    ])
