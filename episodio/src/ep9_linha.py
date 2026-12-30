"""Linha do tempo do EP09: os planos, na ordem, com as falas e as pausas. A imagem (blender/filma9.py) e o som (tools/som9.py) usam a mesma conta.

  P(nome, cenário)                      -> começa um plano novo aqui
  P(nome, cenário, (fala, palavra, n))  -> começa no meio de uma fala, na n-ésima vez que a palavra aparece
  "código"                              -> fala (src/ep9_falas.py)
  0.4                                   -> pausa em segundos
"""
import json, os, re, unicodedata, wave
FPS = 30
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VOZ = os.path.join(RAIZ, "build", "voz_ep09")
ABERTURA = 24.9                                                          # a prévia aprovada abre o episódio
N = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()).strip()


def P(nome, cen, onde=None):
    return dict(id=nome, cen=cen, onde=onde)


SEQ = [
    # ---------------- gancho e título
    P("g1", "mar_fundo"), 0.30, "chama", 0.45,
    P("g2", "mar_fundo"), 0.20, "fica", 0.45,
    P("tit", "mar_recife"), 3.0,
    # ---------------- capítulo 1: hoje de manhã
    P("a1", "volta"), 0.20, "calma", 0.25, "filme",
    P("a2", "vila", ("filme", "hoje", 0)), 0.40,
    P("a3", "vila"), 0.10, "igual", 0.20, "bomdia",
    P("a4", "vila", ("bomdia", "a", 0)),
    P("a5", "vila", ("bomdia", "ate", 0)), 0.55,
    P("a6", "vila"), 0.15, "tonico", 0.35,
    P("a7", "mar_pier"), 0.20, "noventa", 1.25,
    P("a8", "vila"), 0.15, "flora", 0.55,
    P("a9", "mar_pier"), 0.20, "unico", 0.25,
    P("a10", "mar_pier"), 0.10, "chuveiro", 0.75,
    P("a11", "mar_pier_tarde"), 0.25, "nilo", 0.25,
    P("a12", "mar_pier_tarde"), 0.10, "apetite", 0.85,
    P("a13", "mar_pier_tarde"), 0.10, "doido", 0.40,
    P("a14", "mar_pier"), 0.20, "vara", 0.30,
    P("a15", "mar_pier"), 0.10, "cuidado", 0.45,
    P("a16", "mar_pier"), 0.30, "puxa", 0.30,
    P("a17", "mar_pier"), 0.10, "lembra", 0.30, "naosabe", 0.95,
    P("a18", "mar_recife"), 0.20, "folego", 0.45,
    P("a19", "mar_recife"), 0.10, "desce", 0.80,
    # ---------------- capítulo 2: o lado bom
    P("b1", "mar_recife"), 0.35, "respira", 0.30, "sopa", 0.35,
    P("b2", "mar_recife"), 0.55, "careca", 0.25,
    P("b3", "mar_recife"), 0.10, "beto", 0.30,
    P("b4", "mar_recife"), 0.10, "prova", 0.30,
    P("b5", "mar_recife"), 0.10, "prova1", 1.55,
    P("b6", "mar_recife"), 0.10, "prova2", 0.45, "outra", 0.75,
    P("b7", "mar_recife"), 0.10, "prova3", 0.75, "qualera", 0.30,
    P("b8", "mar_recife"), 0.05, "memoria", 0.35, "passou", 0.35,
    P("b9", "mar_recife"), 0.10, "peixe", 0.45,
    P("b10", "mar_recife"), 0.30, "devagar", 0.55, "like1", 0.75,
    P("b11", "mar_cidade"), 0.45, "cidade", 0.55,
    P("b12", "mar_cidade"), 0.20, "onibus", 0.25,
    P("b13", "mar_cidade"), 0.05, "passinho", 0.70,
    P("b14", "mar_cidade"), 0.15, "barbeiro", 0.35, "pontinhas", 1.05,
    P("b15", "mar_cidade"), 0.15, "taxi", 0.25, "siga", 0.60,
    P("b16", "mar_cidade"), 0.25, "metro", 0.75,
    P("b17", "mar_azul"), 0.25, "elevador", 0.35, "andar", 0.70,
    P("b18", "mar_pier"), 0.55, "voador", 0.80,
    # ---------------- capítulo 3: a virada
    P("c1", "mar_pier"), 0.45, "puxaar", 0.75,
    P("c2", "mar_pier"), 0.10, "desaprendeu", 0.45,
    P("c3", "mar_pier"), 0.20, "cade", 0.15, "mao", 0.15,
    P("c4", "mar_pier"), 0.05, "tchau", 0.35, "embora", 0.75,
    P("c5", "mar_recife"), 0.25, "perdeu", 0.40, "tudoperde", 0.30,
    P("c6", "mar_recife"), 0.05, "elequem", 0.45, "ninguem", 0.70,
    P("c7", "mar_recife"), 0.10, "sol", 0.45,
    P("c8", "mar_pier"), 0.15, "piscina", 0.70,
    P("c9", "mar_recife"), 0.15, "vai", 0.75,
    # ---------------- capítulo 4: lá no fundo
    P("d1", "mar_azul"), 0.20, "dez", 0.40,
    P("d2", "mar_azul"), 0.10, "frio", 0.65,
    P("d3", "mar_fundo"), 0.20, "lanterna", 0.40, "pilha", 1.35,
    P("d4", "mar_fundo"), 0.25, "chao", 0.45,
    P("d5", "mar_fundo"), 0.25, "navio", 0.75,
    P("d6", "mar_fundo"), 0.65, "corre", 1.10,
    P("d7", "escritorio"), 0.35, "porta", 0.75,
    P("d8", "escritorio"), 0.20, "toc", 1.05,
    P("d9", "escritorio"), 0.10, "proximo", 0.35,
    # ---------------- capítulo 5: os Achados e Perdidos do Mar
    P("e1", "escritorio"), 0.35, "balcao", 0.45,
    P("e2", "escritorio"), 0.15, "bemvindo", 0.45,
    P("e3", "escritorio"), 0.35, "senha", 0.35,
    P("e4", "escritorio"), 0.15, "cinquenta", 0.55,
    P("e5", "escritorio"), 0.10, "guarda", 0.25, "conta", 0.50,
    P("e6", "escritorio"), 0.15, "chinelo", 0.30, "umpe", 0.45,
    P("e7", "escritorio"), 0.10, "vim", 0.35,
    P("e8", "escritorio"), 0.10, "achei", 0.40,
    P("e9", "escritorio"), 0.10, "comprovante", 0.35, "quecomp", 0.45,
    P("e10", "escritorio"), 0.20, "sinal", 0.40, "nome", 0.35, "naosei", 0.50,
    P("e11", "escritorio"), 0.10, "objeto", 0.70,
    P("e11b", "escritorio"), 0.10, "estante", 0.45,
    P("e12", "escritorio"), 0.10, "placa", 0.45,
    P("e13", "escritorio"), 0.15, "paes", 0.35, "ceu", 0.35,
    P("e14", "escritorio"), 0.05, "todos", 0.40,
    P("e15", "escritorio"), 0.10, "dezoito", 0.65,
    P("e16", "escritorio"), 0.20, "chapeu", 0.45, "esse", 0.60,
    P("e17", "escritorio"), 0.30, "espera", 0.70, "faz50", 0.70,
    P("e18", "escritorio"), 0.20, "continua", 1.10,
    # ---------------- capítulo 6: o trato
    P("f1", "escritorio"), 0.10, "levar", 0.50, "nunca", 0.45,
    P("f2", "escritorio"), 0.10, "tres", 0.45,
    P("f3", "escritorio"), 0.10, "lista", 0.40,
    P("f4", "escritorio"), 0.05, "naorespiro", 0.35, "astronauta", 0.60,
    P("f5", "escritorio"), 0.25, "fiscal", 0.80,
    # ---------------- capítulo 7: a corrida
    P("h1", "vila_tarde"), 0.20, "quarenta", 0.15, "corre3", 0.35,
    P("h2", "vila_tarde"), 0.10, "emeu", 0.30, "doispes", 0.45,
    P("h3", "vila_tarde"), 0.10, "feliz", 0.20, "nomar", 0.95,
    P("h4", "vila_tarde"), 0.10, "experimenta", 0.95,
    P("h5", "vila_tarde"), 0.10, "sorri", 0.30, "maca", 0.75,
    P("h6", "vila_tarde"), 0.10, "bola", 0.30, "vaza", 0.30,
    P("h7", "vila_tarde"), 0.05, "deixa", 0.65,
    P("h8", "vila_tarde"), 0.10, "letra", 0.40,
    P("h9", "vila_tarde"), 0.10, "esua", 0.12, "nao", 0.30, "ovo", 0.60,
    P("h10", "mar_pier_tarde"), 0.20, "encosta", 0.60, "naoachou", 0.65,
    P("h11", "mar_pier_tarde"), 0.20, "emponto", 0.30, "apetite2", 0.60,
    P("h12", "mar_pier_tarde"), 0.05, "oque", 0.30, "liga", 0.60,
    P("h13", "mar_pier_tarde"), 0.20, "escrevi", 0.60,
    P("h14", "mar_pier"), 0.20, "cabia", 0.45,
    P("h15", "mar_fundo"), 0.10, "javolto",
    P("h15b", "mar_pier", ("javolto", "nunca", 0)), 0.60,
    P("h16", "mar_pier"), 0.15, "ontem", 0.25, "festas", 0.40,
    P("h17", "mar_pier_tarde"), 0.10, "faltou", 0.60,
    P("h18", "mar_pier_tarde"), 0.10, "guardou", 0.50, "ainda", 0.40, "cresceu1", 0.45,
    # ---------------- capítulo 8: o pulo e o final
    P("i1", "mar_pier_tarde"), 0.20, "quebra", 0.85,
    P("i2", "mar_pier_tarde"), 0.15, "diz", 0.40,
    P("i3", "mar_pier_tarde"), 0.05, "pular", 0.30,
    P("i3b", "mar_pier_tarde"), 0.10, "pulou", 1.70,
    P("i4", "mar_azul"), 0.25, "tartaruga", 0.55,
    P("i5", "escritorio"), 0.25, "achedono", 0.35, "quem", 0.35, "evoce2", 0.70,
    P("i6", "escritorio"), 0.35, "carta1", 0.55,
    P("i7", "mar_pier_tarde"), 0.10, "carta2", 0.35,
    P("i8", "escritorio"), 0.10, "carta3", 0.70, "pramim", 0.80,
    P("i9", "escritorio"), 0.15, "vezes", 0.90,
    P("i10", "escritorio"), 0.15, "perdida", 0.55,
    P("i11", "escritorio"), 0.10, "fundomar", 0.75,
    P("i12", "escritorio"), 0.15, "muitos",
    P("i13", "mar_azul"), 0.05, "sobe", 1.60,
    P("i14", "mar_pier_tarde"), 0.70, "vcresceu", 0.45, "encolheu", 0.60,
    P("i15", "mar_pier_tarde"), 0.20, "demora", 0.70,
    P("i16", "mar_pier_tarde"), 0.10, "pontinha", 0.90,
    P("i17", "mar_pier_tarde"), 0.10, "guardei", 0.30, "porquenao", 0.35, "semcomp", 0.90,
    P("i18", "mar_pier_tarde"), 0.20, "poe", 1.30,
    # ---------------- epílogo e recado
    P("j1", "mar_pier_festa"), 0.25, "agora", 0.45,
    P("j2", "mar_pier_festa"), 0.10, "outro", 0.45,
    P("j3", "mar_pier_festa"), 0.05, "placa2", 0.50,
    P("j4", "mar_pier_festa"), 0.10, "nadar", 0.90,
    P("j5", "mar_pier_tarde"), 0.35, "saudade", 0.45, "pao", 1.10,
    P("k1", "mar_pier_festa"), 0.25, "evoce", 0.35, "quero", 0.35,
    P("k2", "mar_pier_festa"), 0.20, "like2", 0.75,
    P("k3", "mar_pier_festa"), 0.10, "ate", 1.10,
    # ---------------- cena extra
    P("x1", "cozinha"), 0.60, "copo", 0.45,
    P("x2", "cozinha"), 0.35, "carteirinha", 0.65, "entalei", 1.70,
]


def dur(c):
    p = os.path.join(VOZ, c + ".wav")
    if not os.path.exists(p):                                    # ainda sem a fala final: conta pelas palavras
        from ep9_falas import TEXTO
        return 0.35 + len(TEXTO[c].split()) / 2.75
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


_W = {}


def palavras(c):
    """[(começo, fim, palavra)] de uma fala, medidas no arquivo final (tools/fala9.py palavras)"""
    if not _W:
        f = os.path.join(VOZ, "palavras.json"); _W.update(json.load(open(f)) if os.path.exists(f) else {"_": []})
    return _W.get(c, [])


def palavra(c, w, n=0):
    """hora em que a palavra w começa dentro da fala c"""
    q = [a for a, b, x in palavras(c) if N(x).startswith(N(w))] if len(N(w)) > 1 else [a for a, b, x in palavras(c) if N(x) == N(w)]
    if len(q) > n:
        return q[n]
    from ep9_falas import TEXTO                                  # sem a medida: conta pela posição no texto
    L = N(TEXTO[c]).split(); k = [i for i, x in enumerate(L) if (x.startswith(N(w)) if len(N(w)) > 1 else x == N(w))]; i = k[min(n, len(k) - 1)] if k else 0; return dur(c) * sum(len(x) + 1 for x in L[:i]) / max(1, sum(len(x) + 1 for x in L))


def linha():
    """(planos, falas): planos = [dict(id, cen, q0, q1)] em quadros; falas = {código: (começo, fim)} em segundos do vídeo"""
    t = ABERTURA; PL, F = [], {}
    for x in SEQ:
        if isinstance(x, dict):
            a = t if x["onde"] is None else F[x["onde"][0]][0] + palavra(*x["onde"]) - 0.05; q = int(round(a * FPS))
            if PL:
                PL[-1]["q1"] = q
            PL.append(dict(id=x["id"], cen=x["cen"], q0=q))
        elif isinstance(x, str):
            d = dur(x); F[x] = (t, t + d); t += d
        else:
            t += x
    PL[-1]["q1"] = int(round(t * FPS)); return PL, F


if __name__ == "__main__":
    import collections
    from ep9_falas import TEXTO
    PL, F = linha(); C = collections.Counter(); falta = [c for c in TEXTO if c not in F]; assert not falta, falta
    for p in PL:
        C[p["cen"]] += p["q1"] - p["q0"]; fs = [c for c, (a, b) in F.items() if a < p["q1"] / FPS and b > p["q0"] / FPS]; print("%-4s %-15s %7.2f %5.2f s  %s" % (p["id"], p["cen"], p["q0"] / FPS, (p["q1"] - p["q0"]) / FPS, " ".join(fs)))
    print("total %.1f s = %d:%05.2f, %d planos, %d quadros novos" % (PL[-1]["q1"] / FPS, PL[-1]["q1"] / FPS // 60, PL[-1]["q1"] / FPS % 60, len(PL), PL[-1]["q1"] - PL[0]["q0"]), dict(C)); print("falas prontas:", sum(os.path.exists(os.path.join(VOZ, c + ".wav")) for c in TEXTO), "de", len(TEXTO))
