"""Escreve o roteiro completo do EP09 a partir dos dados do episódio (python3 do sistema, a partir de episodio/).

  python3 tools/textos9.py roteiro      -> roteiro_ep09.md
"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [os.path.join(ROOT, "src")]
import ep9_falas as F, ep9_linha as L, ep9_previa as P

NOME = {"narr": "NARRADOR", "voce": "VOCÊ", "beto": "BETO", "otavio": "OTÁVIO", "nilo": "SEU NILO", "tonico": "SEU TONICO", "flora": "DONA FLORA", "padeiro": "PADEIRO", "amigo": "AMIGO",
        "sardinha": "SARDINHA", "caranguejo": "CARANGUEJO", "baleia": "BALEIA", "baiacu": "BETO"}
LUGAR = {"mar_pier": "PÍER, DE DIA", "mar_pier_tarde": "PÍER, PÔR DO SOL", "mar_pier_festa": "PÍER EM FESTA", "mar_recife": "RECIFE DE CORAIS", "mar_cidade": "CIDADE DOS PEIXES", "mar_azul": "MAR ABERTO",
         "mar_fundo": "FUNDO DO MAR, NAVIO AFUNDADO", "escritorio": "ACHADOS E PERDIDOS DO MAR", "vila": "VILA, DE DIA", "vila_tarde": "VILA, FIM DE TARDE", "cozinha": "COZINHA, DE NOITE", "volta": "TELA DE VOLTAR A FITA"}
CAP = {"g1": "GANCHO · Fica até o fim", "tit": "TÍTULO", "a1": "CAPÍTULO 1 · Hoje de manhã", "b1": "CAPÍTULO 2 · O lado bom", "c1": "CAPÍTULO 3 · A virada", "d1": "CAPÍTULO 4 · Lá no fundo",
       "e1": "CAPÍTULO 5 · Os Achados e Perdidos do Mar", "f1": "CAPÍTULO 6 · O trato", "h1": "CAPÍTULO 7 · A corrida", "i1": "CAPÍTULO 8 · O pulo e o final", "j1": "EPÍLOGO", "k1": "RECADO", "x1": "CENA EXTRA"}


def roteiro():
    o = ["# EP09 · E se você pudesse respirar debaixo d'água?", "",
         "**Ideia:** você é o único da vila que não sabe nadar. Um dia cai do píer, prende a respiração até não aguentar mais... e descobre que respira debaixo d'água. Só que, sem perceber, você perdeu uma coisa lá fora.  ",
         "**Ensinamento:** se você sente saudade de alguém, não espera o mar trazer. Vai lá.  ",
         "**Personagem principal dando soco no like e no inscrever-se:** perto dos 2 minutos e no final.  ",
         "**Jeito de contar:** o narrador fala com \"você\", no presente. Todos os personagens usam a mesma voz (a do dono do canal); só muda o jeito de falar.  ",
         "**Beto** é o baiacu fiscal. **Otávio** é o polvo que cuida dos Achados e Perdidos do Mar. **Seu Nilo** é o capitão velhinho que joga um pão com queijo no mar todo dia, às cinco.", "",
         "## ABERTURA · A prévia aprovada · PÍER, RECIFE DE CORAIS E NAVIO AFUNDADO", ""]
    o += [f"**{NOME.get(q, q.upper())}:** {t}  " for q, t, *_ in P.FALAS.values()]; lugar = None
    for x in L.SEQ:
        if isinstance(x, dict):
            novo = LUGAR.get(x["cen"], x["cen"])
            if x["id"] in CAP:
                o += ["", f"## {CAP[x['id']]} · {novo}", ""]; lugar = novo
            elif novo != lugar and x["cen"] != "volta":
                o += ["", f"*{novo}*", ""]; lugar = novo
        elif isinstance(x, str):
            o.append(f"**{NOME[F.QUEM[x]]}:** {F.TEXTO[x]}  ")
    open(os.path.join(ROOT, "roteiro_ep09.md"), "w").write("\n".join(o) + "\n"); print("roteiro_ep09.md", len(o), "linhas")


if __name__ == "__main__":
    {"roteiro": roteiro}[sys.argv[1]]()
