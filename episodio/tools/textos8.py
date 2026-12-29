"""Roteiro e legendas do EP08, tirados da linha do tempo de verdade.  python3 tools/textos8.py  -> roteiro_ep08.md e entrega/ep08/*.srt"""
import os, sys, json, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src")); os.environ.setdefault("VOZ_DIR", os.path.join(R, "build", "voz_ep08_abre")); os.chdir(R)
import ep8_falas as F, ep8_linha as L, ep8_tempos as AB
from voices import Line
PL, FA = L.linha(); T = {f[0]: f for f in F.FALAS}; Q = {p["id"]: p["q0"] / 30 for p in PL}
NOME = dict(narr="NARRADOR", voce="VOCÊ", mae="MÃE", estrela="ESTRELA", avo="VÓ", amigo="AMIGO", zeca="SEU ZECA", menina="MENINA", prof="PROFESSORA", colega="COLEGA", sorveteiro="SORVETEIRO", vizinha="VIZINHA", vizinho="VIZINHO")
CAP = [("fica", "ABERTURA · Fica até o fim"), ("volta", "CAPÍTULO 1 · O dia do macarrão · CANTINA DA ESCOLA"), ("deita", "CAPÍTULO 1 · O pedido · QUARTO, À NOITE"), ("antes", "BONEQUINHO · Soco no LIKE e no INSCREVER-SE"), ("hoje", "CAPÍTULO 2 · Ninguém te conhece · RUA E ESCOLA"),
       ("chamada", "CAPÍTULO 2 · A prova com pipoca · SALA DE AULA"), ("melhor", "CAPÍTULO 2 · O rei do mundo · PRACINHA"), ("amigo", "CAPÍTULO 3 · O toque secreto · PRACINHA"), ("cachorro", "CAPÍTULO 3 · O cachorro · PRACINHA"), ("escurece", "CAPÍTULO 4 · Sumindo · RUA, À NOITE"), ("demora", "CAPÍTULO 4 · A estrela · RUA, NA CHUVA"),
       ("alguemai", "CAPÍTULO 4 · As portas · RUA, NA CHUVA"), ("beijo", "CAPÍTULO 5 · A casa da vó"), ("meiahora", "CAPÍTULO 6 · Meia hora pra meia-noite · RUA, NA CHUVA"), ("portao", "CAPÍTULO 6 · O bom dia do seu Zeca · PORTÃO DA ESCOLA"), ("janela", "CAPÍTULO 6 · O amigo · RUA, NA CHUVA"), ("minuto", "CAPÍTULO 6 · Falta um minuto"),
       ("vocedenovo", "CAPÍTULO 7 · Mãe... sou eu · PORTA DE CASA"), ("cancelado", "CAPÍTULO 7 · Pedido cancelado"), ("outrodia", "FINAL · No outro dia · ESCOLA"), ("tomboesquecido", "FINAL · Ser lembrado · PRACINHA"), ("evoce2", "RECADO FINAL · Soco no LIKE e no INSCREVER-SE"), ("viuoculos", "CENA EXTRA · Os óculos da vó")]
hora = lambda t: f"{int(t // 60)}min{int(t % 60):02d}"
ab = [(AB.INICIO[c] + d, Line(q, t).dur, q, t) for c, d, q, t in AB.FALAS]; cp = dict(CAP)
o = ["# EP08 · E se você acordasse... e ninguém lembrasse de você?", "", "**Ideia:** depois de pagar mico na escola, você pede para uma estrela que todo mundo te esqueça. No outro dia, ninguém te conhece... e você começa a sumir.  ", "**Ensinamento:** é melhor ser lembrado por um tombo do que ser esquecido por todo mundo. Quem ama guarda no coração.  ",
     f"**Bonequinho (o personagem principal) dando soco no like e no inscrever-se:** aos {hora(Q['k1'])} e aos {hora(Q['k3'])}.  ", "**Jeito de contar:** o narrador fala com \"você\". Todos os personagens usam a mesma voz; só muda o jeito de falar.", "", "## ABERTURA · Quem é você?", ""]
quem = {"mae_voce": "MÃE"}
o += [f"**{quem.get(q, NOME.get(q, str(q).upper()))}:** {t}  " for _, _, q, t in ab]
for c, (a, b) in FA.items():
    if c in cp:
        o += ["", f"## {cp[c]}  ({hora(a)})", ""]
    o.append(f"**{NOME[T[c][1]]}:** {T[c][2]}  ")
open("roteiro_ep08.md", "w").write("\n".join(o) + "\n")
# legendas: frases curtas, cada uma no tempo em que é falada
S = [(a, a + d, t) for a, d, _, t in ab]
for c, (a, b) in FA.items():
    fr = re.findall(r"[^.!?]+(?:\.\.\.|[.!?])+|[^.!?]+$", T[c][2]); fr = [x.strip() for x in fr if x.strip()]; g = []
    for x in fr:                                                   # junta o que é curtinho
        if g and len(g[-1]) + len(x) < 62:
            g[-1] += " " + x
        else:
            g.append(x)
    q = []
    for x in g:                                                   # e parte o que é comprido, na vírgula
        if len(x) > 78 and "," in x[20:-20]:
            k = min((m.start() for m in re.finditer(",", x) if 20 < m.start() < len(x) - 15), key=lambda i: abs(i - len(x) / 2), default=None); q += [x[:k + 1], x[k + 1:].strip()] if k else [x]
        else:
            q.append(x)
    if len(q) == 1:
        S.append((a, b, q[0])); continue
    te, pal, k = [a], L.palavras(c), 0
    for x, y in zip(q, q[1:]):                                    # começo de cada pedaço = hora da primeira palavra dele
        k += len(x.split()); te.append(a + pal[k][0] if len(pal) == len(T[c][2].split()) else a + (b - a) * (T[c][2].index(y) / len(T[c][2])))
    S += [(u, (te[i + 1] - 0.04) if i + 1 < len(q) else b, x) for i, (u, x) in enumerate(zip(te, q))]
S.sort(); f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000); os.makedirs("entrega/ep08", exist_ok=True); z = []
for i, (a, b, t) in enumerate(S):
    fim = min(b + 0.25, S[i + 1][0] - 0.04) if i + 1 < len(S) else b + 0.25; assert fim > a + 0.2, (i, a, b, t)
    if len(t) > 42:                                               # duas linhas parelhas
        k = min((m.start() for m in re.finditer(" ", t)), key=lambda j: abs(j - len(t) / 2)); t = t[:k] + "\n" + t[k + 1:]
    z.append(f"{i + 1}\n{f(a)} --> {f(fim)}\n{t}\n")
n = "entrega/ep08/ep08_e_se_ninguem_lembrasse_de_voce.srt"; open(n, "w").write("\n".join(z)); print(n, len(z), "legendas; mais comprida:", max(len(x.split("\n", 2)[2].replace("\n", " ")) for x in z), "letras; menor tempo: %.2f s" % min((min(b + .25, S[i + 1][0] - .04) if i + 1 < len(S) else b + .25) - a for i, (a, b, t) in enumerate(S)))
