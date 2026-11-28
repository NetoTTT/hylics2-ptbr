import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

BASE = sys.argv[1] if len(sys.argv) > 1 else "imagens"
ORIG = os.path.join(BASE, "original")
SEG = os.path.join(BASE, "glifos")
OUT = os.path.join(BASE, "ptbr")

ROTULOS = {
    "ControlMessages_Default": ["DefaultControls..."],
    "ControlMessages_Jump": ["Ju___Spacebar"],
    "ControlMessages_Menu": ["Me_u>Q"],
    "ControlMessages_Arrows": ["Move", "↓", "Arrows"],
    "ControlMessages_Accept": ["Accept>En_r"],
    "ControlMessages_Customize": ["View&", "_", "_", "Customize", "Controlsvi_", "_", "the__________", "_"],
    "MouseInputNotSupported_Text": ["(MouseInput" + "_" * 15 + "!_)"],
    "Instructions_AirDash": ["Aird_sh", "_", "gr_nts", "_" * 12, "_" * 5, "_"],
    "Instructions_ChargeShot": ["Holdslapbutto_", "tocharg_shot"],
    "Instructions_DoubleJump": ["DoubleJumpres__", "afterabriefd_ay"],
}
XH_CHARS = set("acemnorsuvwxz")
DESCE = set("gjpqy")
ROSA = (247, 140, 140)
BRANCO = (255, 255, 255)


def carregar_glifos():
    seg = json.load(open(os.path.join(SEG, "_segmentos.json")))
    lib = {}
    for nome, linhas in ROTULOS.items():
        img = np.array(Image.open(os.path.join(ORIG, nome + ".png")).convert("RGBA"))
        lab = np.load(os.path.join(SEG, "_lab_" + nome + ".npy"))
        ids_all = np.unique(lab)[1:]
        bbox = {}
        for i in ids_all:
            ys, xs = np.nonzero(lab == i)
            bbox[i] = (xs.min(), xs.max(), ys.min(), ys.max(), len(xs))
        for li, rot in enumerate(linhas):
            letras = seg[nome]["linhas"][li]
            assert len(rot) == len(letras), (nome, li, len(rot), len(letras))
            boas = [(c, L) for c, L in zip(rot, letras) if c != "_"]
            if not boas:
                continue
            ref = [L for c, L in boas if c in XH_CHARS] or [L for c, L in boas]
            base = float(np.median([L["y1"] for L in ref]))
            xh = float(np.median([L["y1"] - L["y0"] + 1 for L in ref]))
            for c, L in boas:
                ids = list(L["ids"])
                if c in "ij!":
                    for i, (x0, x1, y0, y1, n) in bbox.items():
                        cx = (x0 + x1) / 2
                        if i not in ids and n < 200 and L["x0"] - 6 <= cx <= L["x1"] + 6 and L["y0"] - xh * 1.2 <= y1 <= L["y0"] + 2:
                            ids.append(int(i))
                m = np.isin(lab, ids)
                ys, xs = np.nonzero(m)
                x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
                alpha = np.where(m[y0:y1 + 1, x0:x1 + 1], img[y0:y1 + 1, x0:x1 + 1, 3], 0).astype(np.uint8)
                lib.setdefault(c, []).append(dict(alpha=alpha, top=(y0 - base) / xh, xh=xh, fonte=nome))
    return lib


def espessura(lib):
    runs = []
    for gs in lib.values():
        for g in gs:
            for row in g["alpha"] > 100:
                r = 0
                for v in row:
                    if v:
                        r += 1
                    elif r:
                        runs.append(r / g["xh"])
                        r = 0
    return float(np.median(runs))


ACENTOS = {"ã": ("a", "til"), "õ": ("o", "til"), "é": ("e", "agudo"), "ó": ("o", "agudo"), "á": ("a", "agudo"),
           "ç": ("c", "cedilha"), "ê": ("e", "circ"), "í": ("i", "agudo")}


def escolher(lib, c, rnd):
    if c in lib:
        return rnd.choice(lib[c]), None
    if c in ACENTOS:
        b, ac = ACENTOS[c]
        g, _ = escolher(lib, b, rnd)
        return g, ac
    for alt in (c.lower(), c.upper()):
        if alt in lib:
            return rnd.choice(lib[alt]), None
    raise KeyError(c)


def acento(draw, tipo, x0, x1, ytop, xh, w, cor):
    cx, s = (x0 + x1) / 2, xh * 0.35
    y = ytop - xh * 0.25
    if tipo == "agudo":
        draw.line([(cx - s * 0.3, y), (cx + s * 0.4, y - s * 0.8)], fill=cor, width=w)
    elif tipo == "circ":
        draw.line([(cx - s * 0.5, y), (cx, y - s * 0.6), (cx + s * 0.5, y)], fill=cor, width=w, joint="curve")
    elif tipo == "til":
        pts = [(cx - s * 0.7 + t * s * 1.4, y - s * 0.3 - math.sin(t * math.pi * 2) * s * 0.25) for t in np.linspace(0, 1, 12)]
        draw.line(pts, fill=cor, width=w, joint="curve")
    elif tipo == "cedilha":
        yb = ytop + xh
        pts = [(cx, yb), (cx + s * 0.1, yb + s * 0.4), (cx + s * 0.45, yb + s * 0.6), (cx, yb + s * 1.0), (cx - s * 0.35, yb + s * 0.9)]
        draw.line(pts, fill=cor, width=w, joint="curve")


def compor_linha(lib, partes, xh, esp, seed):
    rnd = random.Random(seed)
    W, H = int(xh * 40), int(xh * 4)
    base_y = int(xh * 2.2)
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(cam)
    x = xh * 0.3
    w = max(2, int(round(esp * xh)))
    for texto, cor in partes:
        for c in texto:
            if c == " ":
                x += xh * rnd.uniform(0.55, 0.75)
                continue
            g, ac = escolher(lib, c, rnd)
            b = ACENTOS[c][0] if c in ACENTOS else c
            alvo = xh if b in XH_CHARS else None
            k = (alvo / g["alpha"].shape[0] if alvo else xh / g["xh"]) * rnd.uniform(0.94, 1.06)
            a = Image.fromarray(g["alpha"])
            a = a.resize((max(1, int(a.width * k)), max(1, int(a.height * k))), Image.LANCZOS)
            a = a.rotate(rnd.uniform(-3, 3), resample=Image.BICUBIC, expand=True)
            if c.isupper() and c not in lib and c.lower() in lib:
                a = a.resize((int(a.width * 1.3), int(a.height * 1.3)), Image.LANCZOS)
            if b in DESCE:
                y = base_y - xh
            elif b in "()":
                y = base_y - a.height * 0.8
            elif b == ">":
                y = base_y - xh * 0.5 - a.height / 2
            else:
                y = base_y - a.height
            y += rnd.uniform(-0.05, 0.05) * xh
            cor_img = Image.new("RGBA", a.size, cor + (255,))
            cor_img.putalpha(a)
            cam.alpha_composite(cor_img, (int(x), int(y)))
            if ac:
                acento(dr, ac, x, x + a.width, y if ac != "cedilha" else base_y - xh, xh, w, cor + (255,))
            x += a.width + xh * rnd.uniform(0.08, 0.18)
    bb = cam.getbbox()
    return cam.crop(bb)


def compor(lib, nome, linhas, esp, alinhar="esq", seed=1):
    W, H = Image.open(os.path.join(ORIG, nome + ".png")).size
    xh = 60
    camadas = [compor_linha(lib, partes, xh, esp, seed + i) for i, partes in enumerate(linhas)]
    gap = xh * 0.35
    tw = max(c.width for c in camadas)
    th = sum(c.height for c in camadas) + gap * (len(camadas) - 1)
    larg = 0.6 if alinhar == "canto" else 0.94
    k = min((W * larg) / tw, (H * 0.9) / th)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = (H - th * k) / 2
    for c in camadas:
        c2 = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
        x = (W - c2.width) / 2 if alinhar == "centro" else W * 0.03 if alinhar == "canto" else (W - tw * k) / 2
        out.alpha_composite(c2, (int(x), int(y)))
        y += c2.height + gap * k
    return out


B, R = BRANCO, ROSA
ALVOS = {
    "ControlMessages_Default": ([[("Controles padrão...", B)]], "esq"),
    "ControlMessages_Jump": ([[("pular >", B), (" Espaço", R)]], "esq"),
    "ControlMessages_Arrows": ([[("Mover", B)], [("↓", B)], [("Setas", R)]], "centro"),
    "ControlMessages_Accept": ([[("Confirmar >", B), (" Enter", R)]], "esq"),
    "ControlMessages_Customize": ([[("personalize", B)], [("os controles", B)], [("no menu", B)], [("de Opções.", B)]], "canto"),
    "MouseInputNotSupported_Text": ([[("(Entrada de mouse não suportada!)", R)]], "esq"),
    "Instructions_AirDash": ([[("O dash aéreo", B)], [("concede", B)], [("invencibilidade", B)]], "centro"),
    "Instructions_ChargeShot": ([[("Segure o botão de tapa", B)], [("para carregar o tiro", B)]], "centro"),
    "Instructions_Difficulty": ([[("Opções de dificuldade", B)], [("no Menu.", B)]], "centro"),
    "Instructions_DoubleJump": ([[("O pulo duplo reinicia", B)], [("após um breve intervalo", B)]], "centro"),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    lib = carregar_glifos()
    esp = espessura(lib)
    print("glifos:", "".join(sorted(lib)), "| espessura/xh:", round(esp, 3))
    for nome, (linhas, al) in ALVOS.items():
        compor(lib, nome, linhas, esp, al).save(os.path.join(OUT, nome + ".png"))
    print("ok", len(ALVOS))


if __name__ == "__main__":
    main()
