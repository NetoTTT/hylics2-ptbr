import json
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

BASE = sys.argv[1] if len(sys.argv) > 1 else "imagens"
ORIG = os.path.join(BASE, "original")
OUT = os.path.join(BASE, "glifos")

TEXTOS = {
    "ControlMessages_Default": ["Default Controls..."],
    "ControlMessages_Jump": ["Jump>Spacebar"],
    "ControlMessages_Menu": ["Menu>Q"],
    "ControlMessages_Arrows": ["Move", "v", "Arrows"],
    "ControlMessages_Accept": ["Accept>Enter"],
    "ControlMessages_Customize": ["View&", "Customize", "Controlsvia", "theOptionsmenu."],
    "MouseInputNotSupported_Text": ["(MouseInputisnotsupported!)"],
    "Instructions_AirDash": ["Airdash", "grants", "invincibility"],
    "Instructions_ChargeShot": ["Holdslapbutton", "tochargeshot"],
    "Instructions_Difficulty": ["AccessDifficulty", "SettingsinMenu."],
    "Instructions_DoubleJump": ["DoubleJumpresets", "afterabriefdelay"],
}


def componentes(mask):
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    comps = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n = len(comps) + 1
        q = deque([(y0, x0)])
        lab[y0, x0] = n
        pts = []
        while q:
            y, x = q.popleft()
            pts.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n
                        q.append((yy, xx))
        ys, xs = zip(*pts)
        comps.append(dict(id=n, x0=int(min(xs)), x1=int(max(xs)), y0=int(min(ys)), y1=int(max(ys)), n=len(pts)))
    return lab, comps


def main():
    os.makedirs(OUT, exist_ok=True)
    rel = {}
    for nome, linhas in TEXTOS.items():
        im = Image.open(os.path.join(ORIG, nome + ".png")).convert("RGBA")
        a = np.array(im)
        mask = a[..., 3] > 40
        lab, comps = componentes(mask)
        comps = [c for c in comps if c["n"] >= 6]
        comps.sort(key=lambda c: (c["y0"] + c["y1"]) / 2)
        grupos = []
        for c in comps:
            cy = (c["y0"] + c["y1"]) / 2
            for g in grupos:
                gy0 = min(k["y0"] for k in g)
                gy1 = max(k["y1"] for k in g)
                if gy0 - 4 <= cy <= gy1 + 4:
                    g.append(c)
                    break
            else:
                grupos.append([c])
        grupos.sort(key=lambda g: min(k["y0"] for k in g))
        rel[nome] = dict(linhas_esperadas=len(linhas), linhas=[])
        for g in grupos:
            g.sort(key=lambda c: c["x0"])
            letras = []
            for c in g:
                if letras:
                    L = letras[-1]
                    ov = min(L["x1"], c["x1"]) - max(L["x0"], c["x0"])
                    menor = min(L["x1"] - L["x0"], c["x1"] - c["x0"]) + 1
                    if ov > 0.5 * menor:
                        L["ids"].append(c["id"])
                        for k in ("x0", "y0"):
                            L[k] = min(L[k], c[k])
                        for k in ("x1", "y1"):
                            L[k] = max(L[k], c[k])
                        continue
                letras.append(dict(ids=[c["id"]], x0=c["x0"], x1=c["x1"], y0=c["y0"], y1=c["y1"]))
            rel[nome]["linhas"].append(letras)
        bg = Image.new("RGBA", im.size, (40, 40, 60, 255))
        bg.alpha_composite(im)
        d = ImageDraw.Draw(bg)
        for li, letras in enumerate(rel[nome]["linhas"]):
            for i, L in enumerate(letras):
                d.rectangle([L["x0"], L["y0"], L["x1"], L["y1"]], outline=(0, 255, 0))
                d.text((L["x0"], L["y1"] + 1), f"{li}.{i}", fill=(255, 255, 0))
        bg.convert("RGB").save(os.path.join(OUT, "_anot_" + nome + ".png"))
        np.save(os.path.join(OUT, "_lab_" + nome + ".npy"), lab)
        cont = [len(l) for l in rel[nome]["linhas"]]
        esp = [len(s) for s in linhas]
        print(nome, "OK" if cont == esp else "DIFERE", "achado", cont, "esperado", esp)
    json.dump(rel, open(os.path.join(OUT, "_segmentos.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
