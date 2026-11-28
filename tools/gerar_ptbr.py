import os
import re
import sys

import openpyxl

PH = re.compile(r"#[\w.]+#|%[a-z]*")
BS = chr(92)
PLANILHA = sys.argv[1] if len(sys.argv) > 1 else "hylics2_textos.xlsx"
SAIDA = sys.argv[2] if len(sys.argv) > 2 else "traducao"
ws = openpyxl.load_workbook(PLANILHA)["textos"]


def esc(s):
    return s.replace("\r", "").replace("\n", BS + "n").replace("\t", BS + "t")


lines, seen = [], set()
for x in ws.iter_rows(min_row=2, values_only=True):
    o, p = x[7], x[8]
    if not p or p == o or o in seen:
        continue
    seen.add(o)
    if not PH.search(o):
        lines.append(f"{esc(o)}\t{esc(p)}")
        continue
    pat, pos, grp = "", 0, {}
    for n, m in enumerate(PH.finditer(o), 1):
        pat += re.escape(o[pos:m.start()]) + "(.*?)"
        grp.setdefault(m.group(), n)
        pos = m.end()
    pat += re.escape(o[pos:])
    pat = pat.replace(BS + "\n", BS + "n").replace("\n", BS + "n")
    rep = PH.sub(lambda m: f"${grp[m.group()]}", p)
    lines.append(f"r:^{pat}$\t{esc(rep)}")

lines += [
    r"r:^(\s*)POWER(\s+)(\S+)$" + "\t$1PODER$2$3",
    r"r:^(\s*)SPEED(\s+)(\S+)$" + "\t$1VELOCIDADE$2$3",
    r"r:^(\d+) Bones$" + "\t$1 Ossos",
    r"r:^You have(\s+)(\d+)\n\nYou have (\d+) (.+)\.$" + "\tVocê tem$1$2" + r"\n\n" + "Você tem $3 $4.",
    "Loading\tCarregando",
    "NEW\tNOVO",
    "LOAD\tCARREGAR",
    "INPUT\tCONTROLES",
    "EXIT\tSAIR",
]

TEXTCODE = re.compile(r"#[\w.]+#")
with open(os.path.join(SAIDA, "modelos.txt"), "w", encoding="utf-8") as f:
    for o in seen:
        if TEXTCODE.search(o):
            f.write(esc(o) + "\n")

out = os.path.join(SAIDA, "ptbr.txt")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(len(lines))
