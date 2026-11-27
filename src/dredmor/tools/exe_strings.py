# exe の .rdata / .data から文字列を拾う → work/exe_strings.json [[va, 文字列], ...]
import re, json, pefile
EXE = r'L:\SteamLibrary\steamapps\common\Dungeons of Dredmor\Dungeons of Dredmor.exe'
pe = pefile.PE(EXE); IB = pe.OPTIONAL_HEADER.ImageBase
out = []
for sec in pe.sections:
    if sec.Name.rstrip(b'\0') not in (b'.rdata', b'.data'): continue
    d = sec.get_data(); base = IB + sec.VirtualAddress
    for m in re.finditer(rb'(?<![\x20-\x7e\t\n\r])[\x20-\x7e\t\n\r]{2,}\x00', d):
        s = m.group()[:-1]
        if not re.search(rb'[A-Za-z]', s): continue
        out.append([base + m.start(), s.decode('latin-1')])
json.dump(out, open('work/exe_strings.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out))
