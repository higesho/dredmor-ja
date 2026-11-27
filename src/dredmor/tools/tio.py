# 試験版 DLL（DDJP_TEST）を動かす: 起動・撮影・入力。ウインドウは "DDJP TEST" という名前で探す
import ctypes, ctypes.wintypes as W, sys, time, struct, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wshot
GAME = r'L:\SteamLibrary\steamapps\common\Dungeons of Dredmor'
TITLE = 'DDJP TEST'
k32 = ctypes.windll.kernel32
k32.OpenFileMappingA.restype = W.HANDLE; k32.MapViewOfFile.restype = ctypes.c_void_p
SZ = 4 * 7 + 256 * 24
def shm():
    h = k32.OpenFileMappingA(0xF001F, False, b'DDJP_TESTIO')
    if not h: raise SystemExit('no shm')
    p = k32.MapViewOfFile(h, 0xF001F, 0, 0, SZ)
    return (ctypes.c_char * SZ).from_address(p)
def push(evs):
    m = shm()
    wr = struct.unpack_from('<I', m, 4)[0]
    now = k32.GetTickCount(); t = now
    for e in evs:
        t += e.get('delay', 30)
        struct.pack_into('<IBBBBiiii', m, 28 + (wr & 255) * 24, t & 0xffffffff, e['type'], e.get('a', 0), 0, 0, e.get('x', 0), e.get('y', 0), e.get('key', 0), e.get('mod', 0))
        wr += 1
    struct.pack_into('<I', m, 4, wr)
    time.sleep((t - now) / 1000 + 0.1)
KEYS = {'enter': 13, 'esc': 27, 'space': 32, 'tab': 9, 'backspace': 8, 'up': 273, 'down': 274, 'right': 275, 'left': 276,
        'f1': 282, 'f2': 283, 'f3': 284, 'f4': 285, 'f5': 286, 'f6': 287, 'f7': 288, 'f8': 289, 'f9': 290, 'f10': 291}
def key(name, mod=0):
    k = KEYS.get(name.lower(), ord(name[0].lower()) if len(name) == 1 else None)
    u = ord(name) if len(name) == 1 else (k if k < 128 else 0)
    push([{'type': 2, 'key': k, 'y': u, 'mod': mod}, {'type': 3, 'key': k, 'mod': mod, 'delay': 60}])
def click(x, y, b=1):
    push([{'type': 4, 'x': x, 'y': y}, {'type': 5, 'a': b, 'x': x, 'y': y, 'delay': 80}, {'type': 6, 'a': b, 'x': x, 'y': y, 'delay': 80}])
def move(x, y): push([{'type': 4, 'x': x, 'y': y}])
def start(args=()):
    env = dict(os.environ)
    subprocess.Popen([os.path.join(GAME, 'Dungeons of Dredmor.exe')] + list(args), cwd=GAME, env=env)
    for i in range(60):
        time.sleep(1)
        if wshot.find(TITLE): break
    print('started', bool(wshot.find(TITLE)))
def stop():
    h = wshot.find(TITLE)
    if h:
        pid = W.DWORD(); ctypes.windll.user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
        os.system(f'taskkill /F /PID {pid.value} >nul 2>&1')
if __name__ == '__main__':
    a = sys.argv[1:]
    while a:
        c = a.pop(0)
        if c == 'start': start([x for x in a.pop(0).split(',') if x] if a else [])
        elif c == 'shot': wshot.shot(TITLE, a.pop(0))
        elif c == 'click': click(int(a.pop(0)), int(a.pop(0)))
        elif c == 'rclick': click(int(a.pop(0)), int(a.pop(0)), 3)
        elif c == 'move': move(int(a.pop(0)), int(a.pop(0)))
        elif c == 'key': key(a.pop(0))
        elif c == 'skey': key(a.pop(0), 1)
        elif c == 'type':
            for ch in a.pop(0): key(ch)
        elif c == 'wait': time.sleep(float(a.pop(0)))
        elif c == 'stop': stop()
