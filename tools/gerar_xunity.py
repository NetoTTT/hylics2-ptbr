import os
import re
import sys

import openpyxl

PH = re.compile(r"#[\w.]+#|%[a-z]*")

PLANILHA = sys.argv[1] if len(sys.argv) > 1 else "hylics2_textos.xlsx"
SAIDA = sys.argv[2] if len(sys.argv) > 2 else "."
ws = openpyxl.load_workbook(PLANILHA)["textos"]
BS = chr(92)


def esc(s):
    return s.replace(BS, BS * 2).replace("\r", "").replace("\n", BS + "n").replace("=", BS + "=")


lines, seen = [], set()
for x in ws.iter_rows(min_row=2, values_only=True):
    o, p = x[7], x[8]
    if not p or p == o or o in seen:
        continue
    seen.add(o)
    toks = PH.findall(o)
    if not toks:
        lines.append(f"{esc(o)}={esc(p)}")
        continue
    pat, pos, grp = "", 0, {}
    for n, m in enumerate(PH.finditer(o), 1):
        pat += re.escape(o[pos:m.start()]) + "(.+?)"
        grp.setdefault(m.group(), n)
        pos = m.end()
    pat += re.escape(o[pos:])
    rep = PH.sub(lambda m: f"${grp[m.group()]}" if m.group() in grp else m.group(), p)
    pat = pat.replace(BS + "\n", BS + "n").replace("\n", BS + "n")
    lines.append(f'r:"^{pat}$"={esc(rep)}')
out = os.path.join(SAIDA, "hylics2_ptbr.txt")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(len(lines))
