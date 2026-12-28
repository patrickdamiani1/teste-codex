"""Tempos da prévia do novo estilo (segundos), usados pelo 3D (blender/previa_ep08.py) e pela montagem (tools/previa_ep08.py)."""
FPS = 30
DUR = dict(dorme=1.5, senta=1.5, foto=2.7, reage=1.2, entra=2.9, quem=2.3, susto=0.9, corre=1.4, espelho=1.8, rosto=2.6, dedo=3.2)
CENAS = list(DUR)
INICIO = {c: round(sum(DUR[k] for k in CENAS[:i]), 3) for i, c in enumerate(CENAS)}
TOTAL = round(sum(DUR.values()), 3)

# cena, segundo dentro da cena, quem fala, fala
FALAS = [
    ("dorme", 0.20, "narr", "E se você acordasse... e ninguém lembrasse de você?"),
    ("foto", 0.55, "narr", "Até das fotos... você sumiu."),
    ("reage", 0.25, "narr", "Aí sua mãe abre a porta."),
    ("entra", 0.82, "mae_voce", "Bom dia, meu amor!"),
    ("quem", 0.34, "mae_voce", "Ué? Mas... quem é você?"),
    ("corre", 0.00, "narr", "Você corre pro espelho... e nem você se reconhece."),
    ("dedo", 0.10, "narr", "E agora... quem é você?"),
]
