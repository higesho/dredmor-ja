# 文字列の部品が使われている場所の前後で、ほかの文字列の参照を順に並べる（型を作る手がかり）
import sys, json, struct, re
sys.path.insert(0, 'tools')
from ddis import *
S = {int(v, 16) if isinstance(v, str) else v: s for v, s in json.load(open('work/exe_strings.json', encoding='utf-8'))}
def strs_in(lo, hi):
    out = []
    for i in md.disasm(data[lo - IB:hi - IB], lo):
        for m in re.finditer(r'0x([0-9a-f]{6})\b', i.op_str):
            a = int(m.group(1), 16)
            if a in S: out.append((i.address, S[a]))
        if i.mnemonic == 'call':
            out.append((i.address, '<call %s>' % i.op_str))
    return out
for pat in sys.argv[1:]:
    for va, s in S.items():
        if s == pat:
            for r in refs(va):
                f = funcstart(r) or r - 0x100
                print('==', repr(pat), hex(r), 'func', hex(f))
                for a, t in strs_in(max(f, r - 0x180), r + 0x180):
                    if not t.startswith('<call'): print('   ', hex(a), repr(t))
