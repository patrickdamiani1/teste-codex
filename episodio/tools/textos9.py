"""Textos do EP09, tirados dos dados e da linha do tempo de verdade (python3 do sistema, a partir de episodio/).

  python3 tools/textos9.py roteiro      -> roteiro_ep09.md
  python3 tools/textos9.py legendas     -> entrega/ep09/*.srt e a lista de capítulos conferida
"""
import os, re, sys, wave
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(R, "src"), os.path.join(R, "tools")]; os.chdir(R)
import ep9_linha as L, ep9_previa as PV
from ep9_falas import TEXTO, QUEM
import som9 as S9
PL, FA = L.linha(); INI = {p["id"]: p["q0"] / 30 for p in PL}; FIM = PL[-1]["q1"] / 30
CAPITULOS = [(0.0, "E se você pudesse respirar debaixo d'água?"), ("a1", "Hoje de manhã"), ("a11", "O pão com queijo das cinco"), ("a16", "Alguma coisa puxa a linha"), ("b1", "Respirando... água!"), ("b4", "A prova de peixe"), ("b11", "A cidade dos peixes"), ("c1", "O ar não vem"), ("d1", "Descendo pro fundo"),
             ("e1", "Os Achados e Perdidos do Mar"), ("e11", "Objeto três milhões e um"), ("f1", "Três coisas até o pôr do sol"), ("h1", "Corre!"), ("h8", "A garrafa sem nome"), ("h11", "Cinco da tarde em ponto"), ("i1", "O aquário quebra"), ("i6", "A carta"), ("i13", "O Otávio sobe"), ("j1", "A fila no píer"), ("k1", "E você?"), ("x1", "O copo d'água")]
tempo = lambda t: "%02d:%02d" % (int(t) // 60, int(t) % 60)
CAP = [(q if isinstance(q, float) else INI[q], n) for q, n in CAPITULOS]
NOME = {"narr": "NARRADOR", "voce": "VOCÊ", "beto": "BETO", "otavio": "OTÁVIO", "nilo": "SEU NILO", "tonico": "SEU TONICO", "flora": "DONA FLORA", "padeiro": "PADEIRO", "amigo": "AMIGO",
        "sardinha": "SARDINHA", "caranguejo": "CARANGUEJO", "baleia": "BALEIA", "baiacu": "BETO"}
LUGAR = {"mar_pier": "PÍER, DE DIA", "mar_pier_tarde": "PÍER, PÔR DO SOL", "mar_pier_festa": "PÍER EM FESTA", "mar_recife": "RECIFE DE CORAIS", "mar_cidade": "CIDADE DOS PEIXES", "mar_azul": "MAR ABERTO",
         "mar_fundo": "FUNDO DO MAR, NAVIO AFUNDADO", "escritorio": "ACHADOS E PERDIDOS DO MAR", "vila": "VILA, DE DIA", "vila_tarde": "VILA, FIM DE TARDE", "cozinha": "COZINHA, DE NOITE", "volta": "TELA DE VOLTAR A FITA"}
PARTE = {"g1": "GANCHO · Fica até o fim", "tit": "TÍTULO", "a1": "CAPÍTULO 1 · Hoje de manhã", "b1": "CAPÍTULO 2 · O lado bom", "c1": "CAPÍTULO 3 · A virada", "d1": "CAPÍTULO 4 · Lá no fundo",
       "e1": "CAPÍTULO 5 · Os Achados e Perdidos do Mar", "f1": "CAPÍTULO 6 · O trato", "h1": "CAPÍTULO 7 · A corrida", "i1": "CAPÍTULO 8 · O pulo e o final", "j1": "EPÍLOGO", "k1": "RECADO", "x1": "CENA EXTRA"}


def roteiro():
    o = ["# EP09 · E se você pudesse respirar debaixo d'água?", "",
         "**Ideia:** você é o único da vila que não sabe nadar. Um dia cai do píer, prende a respiração até não aguentar mais... e descobre que respira debaixo d'água. Só que, sem perceber, você perdeu uma coisa lá fora.  ",
         "**Ensinamento:** se você sente saudade de alguém, não espera o mar trazer. Vai lá.  ",
         "**Personagem principal dando soco no like e no inscrever-se:** perto dos 2 minutos e no final.  ",
         "**Jeito de contar:** o narrador fala com \"você\", no presente. Todos os personagens usam a mesma voz (a do dono do canal); só muda o jeito de falar.  ",
         "**Beto** é o baiacu fiscal. **Otávio** é o polvo que cuida dos Achados e Perdidos do Mar. **Seu Nilo** é o capitão velhinho que joga um pão com queijo no mar todo dia, às cinco.", "",
         "## ABERTURA · A prévia aprovada · PÍER, RECIFE DE CORAIS E NAVIO AFUNDADO", ""]
    o += [f"**{NOME.get(q, q.upper())}:** {t}  " for q, t, *_ in PV.FALAS.values()]; lugar = None
    for x in L.SEQ:
        if isinstance(x, dict):
            novo = LUGAR.get(x["cen"], x["cen"])
            if x["id"] in PARTE:
                o += ["", f"## {PARTE[x['id']]} · {novo}", ""]; lugar = novo
            elif novo != lugar and x["cen"] != "volta":
                o += ["", f"*{novo}*", ""]; lugar = novo
        elif isinstance(x, str):
            o.append(f"**{NOME[QUEM[x]]}:** {TEXTO[x]}  ")
    open(os.path.join(R, "roteiro_ep09.md"), "w").write("\n".join(o) + "\n"); print("roteiro_ep09.md", len(o), "linhas")


def dur(f):
    with wave.open(f) as w:
        return w.getnframes() / w.getframerate()


def pedacos():
    """(começo, fim, texto) de cada legenda, em ordem"""
    S = []
    for c, a in S9.ABERTURA:
        n = c.rstrip("_"); f = f"build/ep9/voz/{c}.wav" if c in S9.CORTE else f"{L.VOZ}/{c}.wav"; S.append((a, a + dur(f), PV.FALAS[n][1]))
    for c, (a, b) in FA.items():
        fr = [x.strip() for x in re.findall(r"[^.!?]+(?:\.\.\.|[.!?])+|[^.!?]+$", TEXTO[c]) if x.strip()]; g = []
        for x in fr:                                               # junta o que é curtinho
            if g and len(g[-1]) + len(x) < 62:
                g[-1] += " " + x
            else:
                g.append(x)
        q = []
        for x in g:                                               # e parte o que é comprido, na vírgula
            k = None
            if len(x) > 78 and "," in x[20:-15]:
                k = min((m.start() for m in re.finditer(",", x) if 20 < m.start() < len(x) - 15), key=lambda i: abs(i - len(x) / 2), default=None)
            q += [x[:k + 1], x[k + 1:].strip()] if k else [x]
        if len(q) == 1:
            S.append((a, b, q[0])); continue
        te, pal, k = [a], L.palavras(c), 0
        for x, y in zip(q, q[1:]):                                # começo de cada pedaço = hora da primeira palavra dele
            k += len(x.split()); te.append(a + pal[k][0] if len(pal) == len(TEXTO[c].split()) else a + (b - a) * (TEXTO[c].index(y) / len(TEXTO[c])))
        S += [(u, (te[i + 1] - 0.04) if i + 1 < len(q) else b, x) for i, (u, x) in enumerate(zip(te, q))]
    return sorted(S)


def legendas():
    S = pedacos(); f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, min(999, round(t % 1 * 1000))); os.makedirs("entrega/ep09", exist_ok=True); z = []; mn = 9
    for i, (a, b, t) in enumerate(S):
        fim = min(b + 0.25, S[i + 1][0] - 0.04) if i + 1 < len(S) else min(b + 0.25, FIM); assert fim > a + 0.2, (i, a, b, t); mn = min(mn, fim - a)
        if len(t) > 42:                                           # duas linhas parelhas
            k = min((m.start() for m in re.finditer(" ", t)), key=lambda j: abs(j - len(t) / 2)); t = t[:k] + "\n" + t[k + 1:]
        z.append(f"{i + 1}\n{f(a)} --> {f(fim)}\n{t}\n")
    n = "entrega/ep09/ep09_e_se_voce_pudesse_respirar_debaixo_dagua.srt"; open(n, "w").write("\n".join(z)); print(n, len(z), "legendas; mais comprida:", max(len(x.split("\n", 2)[2].replace("\n", " ")) for x in z), "letras; menor tempo: %.2f s; última termina em %.1f de %.1f" % (mn, min(S[-1][1] + .25, FIM), FIM))
    d = [b[0] - a[0] for a, b in zip(CAP, CAP[1:])]; print(len(CAP), "capítulos; o mais curto tem %.1f s" % min(d)); print("\n".join(f"{tempo(t)} {n_}" for t, n_ in CAP))


if __name__ == "__main__":
    {"roteiro": roteiro, "legendas": legendas}[sys.argv[1]]()
