"""Música do EP09, "respirar debaixo d'água": uma barcarola em seis (o balanço do mar), só com instrumentos gravados de verdade e bem baixinha.

Harpa nas ondas, piano no tema (sol, si, ré), pizzicato para a graça e violoncelos no fundo escuro. As notas soltas são as de src/trilha3d.py (CC0).
"""
import numpy as np
import trilha3d as M


def previa9(S, D, total, estoura, abre):
    """S = começo de cada plano, D = duração; estoura = hora em que ele solta o ar; abre = hora em que o olho abre"""
    P = []; T = lambda c, d=0.0: S[c] + d
    def harpa(t0, notas, passo, g=0.46): P.extend((t0 + k * passo + 0.005 * (k % 3), "harpa", m, 1.4, g * (1.15 if k % 6 == 0 else 0.9) * (0.70 if m < 58 else 1), 0.28) for k, m in enumerate(notas) if m)
    def piano(*ns): P.extend((t, "piano", m, d, g, -0.15 + (m - 64) * 0.006) for t, m, d, g in ns)
    def cama(t, d, notas, g=0.30): P.extend((t, "cello" if m < 55 else "viola", m, d, g, 0.22 if m < 55 else -0.30) for m in notas)
    def pizz(*ns): P.extend((t, "belisca", m, 0.4, g, 0.12) for t, m, g in ns)
    # 1. o píer: uma onda por compasso
    c = D["pier"] / 12; harpa(T("pier"), [43, 50, 59, 62, 67, 71, 48, 55, 60, 64, 67, 72], c); cama(0.0, D["pier"] - 0.2, (43, 59, 62), 0.24); piano((3 * c, 74, 0.9, 0.46), (5 * c, 79, 0.9, 0.52), (6 * c, 76, 1.0, 0.50), (9 * c, 74, 0.8, 0.46))
    # 2. o puxão: pizzicato subindo até cair na água
    pizz((T("puxa", 0.10), 43, 0.62), (T("puxa", 0.40), 46, 0.40)); P.extend((T("puxa", 0.70 + 0.075 * k), "belisca", m, 0.25, 0.34 + 0.05 * k, 0.1) for k, m in enumerate((50, 53, 57, 60, 57, 53)))
    # 3. segurando o ar: violoncelos cada vez mais rápidos
    t, a, k = T("prende", 0.75), 0.44, 0
    while t < estoura - 0.05:
        u = (t - T("prende")) / (estoura - T("prende")); P.append((t, "salta", (38, 38, 41, 38, 44, 41, 45, 47, 50, 50, 53, 53, 56, 56, 57, 57)[min(15, k)], 0.16, 0.22 + 0.44 * u, 0.12)); a = max(0.105, a * 0.895); t += a; k += 1
    P.append((T("prende", 1.2), "treme", 50, estoura - T("prende", 1.25), 0.20, 0.2)); P.append((T("prende", 2.2), "treme", 56, estoura - T("prende", 2.25), 0.24, -0.2))
    # 4. "ué?": uma pergunta sozinha
    pizz((T("ue", 1.00), 55, 0.34)); P.append((T("ue", 1.09), "belisca", 59.5, 0.35, 0.32, 0.1))
    # 5. conseguiu: a harpa sobe correndo e a barcarola volta, alegre
    for k, m in enumerate((55, 57, 59, 62, 64, 67, 69, 71, 74)):
        P.append((T("consegui", 0.02 + 0.052 * k), "harpa", m, 1.3, 0.34 + 0.02 * k, 0.28))
    c = 0.155; harpa(T("consegui", 0.60), [43, 55, 62, 67, 71, 74, 48, 60], c, 0.42); cama(T("consegui", 0.55), 1.3, (43, 59, 67), 0.30); piano((T("consegui", 0.62), 79, 0.6, 0.52), (T("consegui", 0.62), 67, 0.6, 0.34), (T("consegui", 1.09), 83, 0.6, 0.54), (T("consegui", 1.09), 71, 0.6, 0.34), (T("consegui", 1.55), 81, 0.5, 0.48))
    # 6. o mar inteiro: tema cheio
    n = 0.1625; harpa(T("nada"), [48, 60, 64, 67, 72, 64, 50, 57, 62, 66, 69, 62, 43, 55, 59, 62], n, 0.46); cama(T("nada"), 1.0, (48, 60, 67), 0.36); cama(T("nada", 6 * n), 1.0, (50, 57, 66), 0.36); cama(T("nada", 12 * n), 0.7, (43, 55, 62), 0.36)
    piano((T("nada"), 84, 0.7, 0.56), (T("nada"), 72, 0.7, 0.36), (T("nada", 3 * n), 83, 0.5, 0.48), (T("nada", 4 * n), 81, 0.5, 0.48), (T("nada", 6 * n), 81, 0.8, 0.54), (T("nada", 6 * n), 69, 0.8, 0.34), (T("nada", 9 * n), 78, 0.5, 0.48), (T("nada", 12 * n), 79, 0.7, 0.56), (T("nada", 12 * n), 67, 0.7, 0.36))
    # 7. o baiacu: pizzicato desconfiado e um susto quando ele estufa
    pizz((T("baiacu", 0.08), 43, 0.50), (T("baiacu", 0.40), 46, 0.42), (T("baiacu", 0.72), 45, 0.42), (T("baiacu", 1.02), 49, 0.38)); P.extend((T("baiacu", 1.26), "salta", m, 0.3, 0.60, 0.1) for m in (38, 45, 51))
    # 8. o mar fica escuro
    P.extend([(T("foge", 0.25), "treme", 47, D["foge"] - 0.1, 0.34, 0.2), (T("foge", 0.55), "treme", 53, D["foge"] - 0.4, 0.30, -0.2), (T("foge", 0.55), "cello", 36, 1.6, 0.40, 0.1)])
    # 9 e 10. lá no fundo: quase nada, só o frio
    cama(T("fundo"), D["fundo"] + 0.3, (38, 45), 0.42); P.append((T("fundo", 0.5), "viola", 65, 2.4, 0.20, -0.3)); piano((T("fundo", 0.35), 62, 1.8, 0.38), (T("fundo", 1.35), 61, 1.8, 0.36), (T("fundo", 2.35), 57, 1.6, 0.36)); P.append((T("alguem", 0.05), "treme", 59, 1.3, 0.16, -0.2)); P.append((T("alguem"), "cello", 36, 1.5, 0.30, 0.1))
    # 11. o olho abre
    P.extend([(abre, "salta", 36, 0.4, 0.70, 0.1), (abre, "belisca", 36, 0.8, 0.60, -0.1), (abre, "cello", 36, D["olho"] - 0.45, 0.50, 0.15), (abre + 0.02, "treme", 47, D["olho"] - 0.45, 0.44, 0.2), (abre + 0.02, "treme", 53, D["olho"] - 0.45, 0.42, -0.2), (abre + 0.9, "viola", 64, 1.2, 0.26, -0.3)]); piano((abre, 42, 2.0, 0.60), (abre, 48, 2.0, 0.42))
    o = M.toca(P, total, corta=((T("puxa", 1.14), T("prende", 0.72)), (estoura - 0.04, T("ue", 0.98)))); t = np.arange(len(o)) / M.SR
    return o * np.interp(t, [0, 0.15, T("prende", 0.9), estoura, T("consegui"), T("nada"), T("baiacu"), T("fundo"), total - 0.22, total - 0.02], [0, 1, 0.75, 1.25, 1.0, 1.25, 1.0, 0.9, 1.0, 0])[:, None]
