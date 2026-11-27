import sys, pefile, capstone, struct
EXE=r"L:\SteamLibrary\steamapps\common\Dungeons of Dredmor\Dungeons of Dredmor.exe"
pe=pefile.PE(EXE); IB=pe.OPTIONAL_HEADER.ImageBase
data=pe.get_memory_mapped_image()
md=capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32); md.detail=False
TEXT=(0x401000, 0x401000+0x1a7caa)
def dis(va, n=60):
    off=va-IB; out=[]
    for i in md.disasm(data[off:off+n*8], va):
        out.append(i); 
        if len(out)>=n: break
    return out
def find_bytes(b):
    res=[]; s=0x1000
    while True:
        k=data.find(b,s)
        if k<0 or k>0x1a9000: break
        res.append(IB+k); s=k+1
    return res
def calls_to_iat(iat):
    return find_bytes(b'\xff\x15'+struct.pack('<I',iat))
def refs(va):
    return [x for x in find_bytes(struct.pack('<I',va))]
def funcstart(va):
    # scan back for CC/90 padding before push ebp or sub esp
    off=va-IB
    while off>0x1000:
        if data[off-1] in (0xcc,0xc3) and data[off-2] in (0xcc,0xc3,0x90,0x00) : return IB+off
        off-=1
def p(va,n=60):
    for i in dis(va,n): print(hex(i.address), i.mnemonic, i.op_str)
import re as _re
def callers(t):
    res=[]
    for m in _re.finditer(b'\xe8',data[0x1000:0x1a9000]):
        o=m.start()+0x1000; tgt=IB+o+5+struct.unpack('<i',data[o+1:o+5])[0]
        if tgt==t: res.append(IB+o)
    return res

if __name__=="__main__":
    exec(sys.argv[1])
