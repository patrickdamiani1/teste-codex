"""Prévia do EP09, "E se você pudesse respirar debaixo d'água?": falas, planos e tempos (uma fonte só para a imagem e para o som)."""
FPS = 30
# código: (quem fala, texto, segundos da gravação pronta) — todas as falas são com a voz do dono do canal, sem mudar o tom
FALAS = dict(
    pudesse=("narr", "E se você pudesse respirar debaixo d'água?", 2.75), eita=("voce", "Eita!", 0.69), prende=("narr", "Você prende a respiração... e não aguenta mais!", 3.44),
    ue=("voce", "Ué?", 0.54), consegui=("voce", "Nossa! Eu consegui!", 1.60), mar=("narr", "E, de repente, o mar inteiro é seu!", 2.42), peixe=("baiacu", "Ei! Você não é peixe!", 1.71),
    problema=("narr", "Só que tem um problema.", 1.08), fundo=("narr", "Lá no fundo, alguém já estava te esperando.", 2.96), alguem=("voce", "Tem alguém aí?", 1.06), eagora=("narr", "E agora, o que você faz?", 1.37))
# plano: (nome, cenário, quadros, fala, quando a fala começa dentro do plano)
ROTEIRO = [
    ("pier", "mar_pier", 96, "pudesse", 0.30), ("puxa", "mar_pier", 48, "eita", 0.40), ("prende", "mar_recife", 116, "prende", 0.22), ("ue", "mar_recife", 35, "ue", 0.45), ("consegui", "mar_recife", 56, "consegui", 0.08),
    ("nada", "mar_recife", 78, "mar", 0.12), ("baiacu", "mar_recife", 63, "peixe", 0.25), ("foge", "mar_recife", 45, "problema", 0.30), ("fundo", "mar_fundo", 94, "fundo", 0.10), ("alguem", "mar_fundo", 41, "alguem", 0.16), ("olho", "mar_fundo", 75, "eagora", 0.80)]
PLANOS, FALA, _q = [], {}, 0
for _n, _c, _d, _f, _t in ROTEIRO:
    PLANOS.append(dict(id=_n, cen=_c, q0=_q, q1=_q + _d)); FALA[_f] = (_q / FPS + _t, _q / FPS + _t + FALAS[_f][2]); _q += _d
QUADROS = _q; TOTAL = _q / FPS
INICIO = {p["id"]: p["q0"] / FPS for p in PLANOS}; PLANO_ = {p["id"]: p["q1"] - p["q0"] for p in PLANOS}          # começo em segundos; tamanho em quadros

if __name__ == "__main__":
    print("%d quadros, %.2f s" % (QUADROS, TOTAL)); [print("%-9s %6.2f a %6.2f" % (p["id"], p["q0"] / FPS, p["q1"] / FPS)) for p in PLANOS]
