"""Linha do tempo do EP08: os planos, na ordem, com as falas e as pausas. A imagem (blender/filma8.py) e o som (tools/som8.py) usam a mesma conta.

  P(nome, cenário)                      -> começa um plano novo aqui
  P(nome, cenário, (fala, palavra, n))  -> começa no meio de uma fala, na n-ésima vez que a palavra aparece
  "código"                              -> fala (src/ep8_falas.py)
  0.4                                   -> pausa em segundos
"""
import json, os, re, unicodedata, wave
FPS = 30
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VOZ = os.path.join(RAIZ, "build", "voz_ep08")
ABERTURA = 22.0
N = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()).strip()


def P(nome, cen, onde=None):
    return dict(id=nome, cen=cen, onde=onde)


SEQ = [
    # ---------------- gancho e título
    P("g1", "rua_dia"), 0.35, "fica", 0.30,
    P("tit", "rua_dia"), 3.0,
    # ---------------- capítulo 1
    P("a1", "refeitorio"), 0.35, "volta", 0.35,
    P("a2", "refeitorio"), 0.15, "igual", 0.35,
    P("a3", "refeitorio"), 0.10, "almoco", 0.35,
    P("a4", "refeitorio"), 0.10, "lugar", 0.25,
    P("a5", "refeitorio"), 0.10, "nem", 0.35,
    P("a6", "refeitorio"), 0.10, "passos", 0.20,
    P("a7", "refeitorio"), 0.10, "mudou", 0.55,
    P("a8", "refeitorio"), 0.05, "voa", P("a9", "refeitorio", ("voa", "macarrao", 0)), P("a10", "refeitorio", ("voa", "ate", 0)), 0.35,
    P("a11", "refeitorio"), 0.10, "adivinha", 1.0,
    P("a12", "refeitorio"), 0.45, "cabelo", 0.70,
    P("a13", "refeitorio"), 0.15, "gente", 0.15,
    P("a14", "refeitorio"), 0.30, "risada", 1.60,
    P("a15", "refeitorio"), 0.10, "cantina", 0.70,
    P("a16", "refeitorio"), 0.20, "figurinha", 0.40,
    P("a17", "refeitorio"), 0.15, "demais", 0.35,
    P("a18", "refeitorio"), 0.35, "buraco", 0.80,
    P("n1", "quarto_noite"), 0.60, "deita", 0.60,
    P("n2", "quarto_noite"), 0.35, "cadente", 0.45,
    P("n3", "quarto_noite"), 0.45, "pedido", 0.70,
    P("n4", "quarto_noite"), 0.35, "anota", 0.45,
    P("n5", "quarto_noite"), 0.20, "deixa", 0.80, "cuidado", 1.10,
    P("k1", "estudio"), 0.25, "antes", 0.25, "like1", 0.75,
    # ---------------- capítulo 2
    P("b1", "quarto_noite"), 0.40, "hoje", 0.45,
    P("b2", "rua_dia"), 0.15, "socorro", 0.35, "ajuda", 0.35,
    P("b3", "rua_dia"), 0.10, "sorriso", 0.45,
    P("b4", "rua_dia"), 0.10, "brigar", 0.30,
    P("b5", "rua_dia"), 0.05, "dever", 0.40,
    P("b6", "escola_dia"), 0.15, "zeca", 0.75,
    P("b7", "sala"), 0.20, "chamada", 0.65,
    P("b8", "sala"), 0.10, "prova", 0.45,
    P("b9", "sala"), 0.15, "entrou", 0.35,
    P("b10", "sala"), 0.15, "queroVer", 0.25,
    P("b11", "sala"), 0.10, "pipoca", 0.60,
    P("b12", "sala"), 0.20, "psiu", 0.30, "sete", 0.25,
    P("b13", "sala"), 0.35, "naosei", 0.25, "estudo", 0.80,
    P("b14", "escola_dia"), 0.15, "melhor", 1.0,
    P("b15", "pracinha"), 0.25, "danca", 0.35,
    P("b16", "pracinha"), 0.05, "vergonha", 0.45,
    P("b17", "pracinha"), 0.10, "rei", 0.60,
    P("b18", "pracinha"), 0.10, "problema", 0.35,
    P("b19", "pracinha"), 0.05, "sorvete", 0.30,
    P("b20", "pracinha"), 0.10, "fiado", 0.40,
    P("b21", "pracinha"), 0.35, "falha", 0.70,
    # ---------------- capítulo 3
    P("c1", "pracinha"), 0.20, "amigo", 0.35,
    P("c2", "pracinha"), 0.15, "toque", 0.35,
    P("c3", "pracinha"), 0.15, "mao", 1.20,
    P("c4", "pracinha"), 0.35, "conheco", 0.45,
    P("c5", "pracinha"), 0.25, "palavras", 0.45,
    P("c6", "pracinha"), 0.15, "doi", 0.80,
    P("c7", "pracinha"), 0.20, "olhapratras", 0.60,
    P("c8", "pracinha"), 0.45, "balanco", 0.90,
    P("c9", "pracinha"), 0.15, "cachorro", 0.35,
    P("c10", "pracinha"), 0.95, "esquecesim", 0.50,
    P("c11", "pracinha"), 0.20, "rabinho", 0.50,
    P("c12", "pracinha"), 0.10, "guarda", 0.80,
    # ---------------- capítulo 4
    P("d1", "rua_noite"), 0.60, "escurece", 0.50,
    P("d2", "cozinha"), 0.30, "desenhos", 0.80,
    P("d3", "cozinha"), 0.20, "cadeira", 0.70,
    P("d4", "rua_noite"), 0.20, "voltar", P("d5", "cozinha", ("voltar", "ficar", 0)), 0.80,
    P("d6", "rua_noite"), 0.60, "chuva", 0.45,
    P("d7", "rua_noite"), 0.30, "tombo", 0.80,
    P("d8", "rua_noite"), 0.20, "atraves", 0.55,
    P("d9", "rua_noite"), 0.10, "verdade", 0.35,
    P("d10", "rua_noite"), 0.75, "demora", 0.30,
    P("d11", "rua_noite"), 0.15, "quase", 0.25,
    P("d12", "rua_noite"), 0.10, "somedevez", 0.35,
    P("d13", "rua_noite"), 0.10, "oque", 0.25,
    P("d14", "rua_noite"), 0.35, "contrato", 0.35,
    P("d15", "rua_noite"), 0.05, "cancelar", 0.25,
    P("d16", "rua_noite"), 0.20, "lembrarem", 0.20, "pedacinho", 0.40,
    P("d17", "rua_noite"), 0.15, "nunca", 0.75,
    P("d18", "rua_noite"), 0.70, "alguemai", 0.35, "quem", 0.45,
    P("d19", "rua_noite"), 0.40, "comprar", 0.65,
    P("d20", "rua_noite"), 0.15, "gato", 0.70,
    P("d21", "rua_noite"), 0.40, "sobra", 0.50,
    P("d22", "casa_avo"), 0.20, "beijo", 0.50,
    P("d23", "casa_avo"), 0.15, "esquecetudo", 0.20, "oculos", 0.45,
    P("d24", "casa_avo"), 0.10, "banana", P("d25", "casa_avo", ("banana", "tenta", 0)), 0.55,
    P("d26", "rua_noite"), 0.20, "imagina", 0.90,
    P("d27", "rua_noite"), 0.60, "oivo", 0.50,
    P("d28", "rua_noite"), 0.15, "devagar", 0.80,
    P("d29", "rua_noite"), 0.10, "neto", 0.45,
    P("e1", "casa_avo"), 0.35, "lembrademim", 0.35,
    P("e2", "casa_avo"), 0.15, "porque", 0.30,
    P("e3", "casa_avo"), 0.15, "todomundo", 0.45,
    P("e4", "casa_avo"), 0.15, "cabeca", 0.40,
    P("e5", "casa_avo"), 0.15, "guardoaqui", 0.55,
    P("e6", "casa_avo"), 0.20, "maovolta", 0.60,
    P("e7", "casa_avo"), 0.10, "consegui", 0.40,
    P("e8", "casa_avo"), 0.15, "entende", 0.25,
    P("e9", "pracinha"), 0.05, "sinais", P("e10", "pracinha", ("sinais", "cachorro", 0)), P("e11", "cozinha", ("sinais", "sua", 0)), 0.40,
    P("e12", "casa_avo"), 0.10, "coracao", 0.35,
    P("e13", "casa_avo"), 0.10, "vaila", 0.55,
    P("e14", "casa_avo"), 0.10, "fogao", 0.90,
    # ---------------- capítulo 5
    P("f1", "rua_noite"), 0.20, "meiahora", 0.25,
    P("f2", "rua_noite"), 0.05, "corre", 0.10,
    P("f3", "rua_noite"), 0.05, "cerca", P("f4", "rua_noite", ("cerca", "desvia", 0)), P("f5", "rua_noite", ("cerca", "passa", 0)), P("f6", "rua_noite", ("cerca", "quase", 0)), 0.45,
    P("f7", "rua_noite"), 0.10, "assobio", 1.10,
    P("f8", "rua_noite"), 0.40, "elelembrou", 0.75,
    P("f9", "rua_noite"), 0.05, "denovo", 0.20,
    P("f10", "escola_noite"), 0.20, "portao", 0.30,
    P("f11", "escola_dia"), 0.15, "todosdias", 0.40,
    P("f12", "escola_noite"), 0.20, "bomdia", 0.30,
    P("f13", "escola_noite"), 0.15, "quasemeia", 0.55, "soummenino", 0.30,
    P("f14", "escola_noite"), 0.15, "senti", 0.35,
    P("f15", "escola_noite"), 0.10, "perna", 0.60,
    P("f16", "rua_noite"), 0.15, "janela", 0.35,
    P("f17", "rua_noite"), 0.20, "maodevagar", 0.55,
    P("f18", "rua_noite"), 0.05, "barrigada", 0.95,
    P("f19", "rua_noite"), 0.10, "acredito", 0.25, "evoce", 0.35,
    P("f20", "rua_noite"), 0.10, "nuncafoi", 0.40,
    P("f21", "rua_noite"), 0.15, "sembraco", 0.70, "historia", 0.35,
    P("f22", "rua_noite"), 0.20, "minuto", 0.35,
    P("f23", "rua_noite"), 0.15, "faltaela", 0.40,
    P("f24", "rua_noite"), 0.10, "junta", P("f25", "rua_noite", ("junta", "escorrega", 0)), P("f26", "rua_noite", ("junta", "cai", 0)), 0.80,
    # ---------------- capítulo 6
    P("h1", "rua_noite"), 0.70, "vocedenovo", 0.40,
    P("h2", "rua_noite"), 0.40, "lagrima", 0.35, "maesoueu", 0.45,
    P("h3", "rua_noite"), 0.35, "desculpa", 0.65,
    P("h4", "rua_noite"), 0.30, "semtoque", 0.55,
    P("h5", "rua_noite"), 0.30, "aindaestou", 0.55,
    P("h6", "rua_noite"), 0.10, "cinco", 0.30,
    P("h7", "rua_noite"), 0.10, "abraca", 0.70,
    P("h8", "rua_noite"), 0.45, "parou", 0.90,
    P("h9", "rua_noite"), 0.25, "musica", 3.20,
    P("h10", "rua_noite"), 0.40, "esseabraco", 0.60,
    P("h11", "rua_noite"), 0.10, "meufilho", 0.85,
    P("h12", "rua_noite"), 0.50, "meianoite", 1.10,
    P("h13", "rua_noite"), 0.20, "perdoa", 0.45,
    P("h14", "rua_noite"), 0.15, "lembrou", 0.80,
    P("h15", "rua_noite"), 0.30, "cancelado", 0.20, "nao", 0.55,
    P("h16", "cozinha"), 0.15, "voltam", P("h17", "quarto_noite", ("voltam", "ate", 0)), 0.40,
    P("h18", "quarto_noite"), 0.15, "arrumar", 0.70,
    # ---------------- capítulo 7
    P("i1", "refeitorio"), 0.35, "outrodia", 0.50,
    P("i2", "refeitorio"), 0.10, "olhala", 0.40,
    P("i3", "refeitorio"), 0.25, "coca", 0.60,
    P("i4", "refeitorio"), 0.10, "rijunto", 1.40,
    P("i5", "refeitorio"), 0.10, "pracima", 0.35,
    P("i6", "refeitorio"), 0.10, "ritanto", 0.55,
    P("i7", "sala"), 0.25, "mocinho", 0.40,
    P("i8", "sala"), 0.20, "queria", 0.10,
    P("i9", "sala"), 0.25, "ouvi", 0.25,
    P("i10", "sala"), 0.05, "nadanao", 0.85,
    P("j1", "pracinha"), 0.45, "tomboesquecido", 0.55,
    P("j2", "pracinha"), 0.25, "quemama", 1.10,
    # ---------------- final
    P("k2", "estudio"), 0.35, "evoce2", 0.35, "oquefaria", 0.35,
    P("k3", "estudio"), 0.10, "like2", 0.45,
    P("k4", "estudio"), 0.10, "valeu", 0.90,
    # ---------------- cena extra
    P("x1", "casa_avo"), 0.50, "viuoculos", 0.40, "natesta", 0.30,
    P("x2", "casa_avo"), 0.15, "seunome", 0.60, "tambemnao", 1.60,
]


def dur(c):
    p = os.path.join(VOZ, c + ".wav")
    if not os.path.exists(p):                                           # máquina nova, sem as vozes do EP08: tempo aproximado (o EP09 só usa este arquivo para carregar o diretor)
        from ep8_falas import TEXTO
        return 0.35 + len(TEXTO[c].split()) / 2.75
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


_W = {}


def palavras(c):
    """[(começo, fim, palavra)] de uma fala, medidas no arquivo final (tools/som8.py palavras)"""
    if not _W:
        f = os.path.join(VOZ, "palavras.json"); _W.update(json.load(open(f)) if os.path.exists(f) else {"_": []})
    return _W.get(c, [])


def palavra(c, w, n=0):
    """hora em que a palavra w começa dentro da fala c"""
    q = [a for a, b, x in palavras(c) if N(x).startswith(N(w))]
    if len(q) > n:
        return q[n]
    from ep8_falas import TEXTO                                  # sem a medida: conta pela posição no texto
    L = N(TEXTO[c]).split(); k = [i for i, x in enumerate(L) if x.startswith(N(w))]; i = k[min(n, len(k) - 1)] if k else 0; return dur(c) * sum(len(x) + 1 for x in L[:i]) / max(1, sum(len(x) + 1 for x in L))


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
    PL, F = linha(); import collections; C = collections.Counter()
    for p in PL:
        C[p["cen"]] += p["q1"] - p["q0"]; fs = [c for c, (a, b) in F.items() if a < p["q1"] / FPS and b > p["q0"] / FPS]; print("%-4s %-13s %7.2f %5.2f s  %s" % (p["id"], p["cen"], p["q0"] / FPS, (p["q1"] - p["q0"]) / FPS, " ".join(fs)))
    print("total %.1f s = %d:%05.2f, %d planos, %d quadros novos" % (PL[-1]["q1"] / FPS, PL[-1]["q1"] / FPS // 60, PL[-1]["q1"] / FPS % 60, len(PL), PL[-1]["q1"] - PL[0]["q0"]), dict(C))
