import sys

import openpyxl

T = {
    "Done": "Concluído",
    "Restore Defaults": "Restaurar Padrões",
    "Calibrate": "Calibrar",
    "Assign Controller": "Atribuir Controle",
    "Assigned Controllers:": "Controles Atribuídos:",
    "Actions": "Ações",
    "Keyboard": "Teclado",
    "Controller": "Controle",
    "Mouse": "Mouse",
    "Vertical Joystick Axis": "Eixo Vertical do Analógico",
    "Horizontal Joystick Axis": "Eixo Horizontal do Analógico",
    "Jump": "Pular",
    "Accept": "Confirmar",
    "Cancel": "Cancelar",
    "Dodge": "Esquivar",
    "Run": "Correr",
    "Slap": "Tapa",
    "Up Arrow": "Seta p/ Cima",
    "Down Arrow": "Seta p/ Baixo",
    "Left Arrow": "Seta Esquerda",
    "Right Arrow": "Seta Direita",
    "Space": "Espaço",
    "Return": "Enter",
    "D-Pad Up": "D-Pad Cima",
    "D-Pad Down": "D-Pad Baixo",
    "D-Pad Left": "D-Pad Esquerda",
    "D-Pad Right": "D-Pad Direita",
    "Right Shoulder": "Ombro Direito",
    "Left Shoulder": "Ombro Esquerdo",
    "Right Trigger": "Gatilho Direito",
    "Left Trigger": "Gatilho Esquerdo",
    "Left Stick X": "Analógico Esq. X",
    "Left Stick Y": "Analógico Esq. Y",
    "Right Stick X": "Analógico Dir. X",
    "Right Stick Y": "Analógico Dir. Y",
    "Left Stick Button": "Botão Analógico Esq.",
    "Right Stick Button": "Botão Analógico Dir.",
    "Back": "Voltar",
    "Remove": "Remover",
    "Replace": "Substituir",
    "Add": "Adicionar",
    "Swap": "Trocar",
    "Yes": "Sim",
    "No": "Não",
    "Left Mouse Button": "Botão Esquerdo do Mouse",
    "Right Mouse Button": "Botão Direito do Mouse",
    "Mouse Wheel": "Roda do Mouse",
}

p = sys.argv[1] if len(sys.argv) > 1 else "hylics2_textos.xlsx"
wb = openpyxl.load_workbook(p)
ws = wb["textos"]
found = set()
for row in ws.iter_rows(min_row=2):
    o = row[7].value
    if o in T:
        row[1].value, row[2].value, row[8].value = "sim", "tela de controles", T[o]
        found.add(o)
nid = ws.max_row
for o, t in T.items():
    if o not in found:
        nid += 1
        ws.append([nid, "sim", "tela de controles", "rewired", "manual", "", 1, o, t, ""])
wb.save(p)
print(len(found), "atualizadas,", len(T) - len(found), "novas")
