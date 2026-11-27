# 試験版でダンジョンをでたらめに歩き回る（未訳の文字列を集める用）: python tools/explore.py 回数 [撮影の間隔]
import sys, random, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tio, wshot
n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
every = int(sys.argv[2]) if len(sys.argv) > 2 else 0
random.seed(time.time())
for i in range(n):
    r = random.random()
    if r < 0.8:
        x = random.randint(120, 1160); y = random.randint(60, 580)
        tio.click(x, y)
        time.sleep(1.5)              # 遠くまで歩く
    elif r < 0.9:
        tio.key(random.choice('wasd'))
    else:
        tio.click(639, 472)          # 会話の枠の OK
    time.sleep(0.35)
    if every and i % every == 0:
        wshot.shot(tio.TITLE, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', f'x{i:04d}.png'))
    if not wshot.find(tio.TITLE):
        print('window gone at', i); break
print('done')
