"""EP09: em que ordem as falas são gravadas. Cada bloco é falado de uma vez só, como quem conta uma história, e depois é cortado fala por fala (assim uma frase emenda na outra e nada fica travado).
(nome, jeitos de falar para experimentar, códigos das falas)"""
ABRE = dict(pudesse="E se você pudesse respirar debaixo d'água?", prende="Você prende a respiração... e não aguenta mais!", mar="E, de repente, o mar inteiro é seu!", peixe_="Ei! Você não é peixe!",
            problema="Só que tem um problema.", fundo="Lá no fundo, alguém já estava te esperando.", alguem="Tem alguém aí?", eagora="E agora, o que você faz?")
BLOCOS = [
    ("o1", "canal2 alegria engracado", "pudesse prende mar peixe_"), ("o2", "suspense normal canal2", "problema fundo alguem eagora"),
    ("a1", "engracado dia canal2", "filme tonico noventa"), ("a2", "engracado dia normal", "flora unico chuveiro"), ("a3", "dia normal engracado", "nilo apetite doido"), ("a4", "alegria engracado suspense", "vara cuidado"),
    ("a5", "acao suspense engracado", "puxa lembra naosabe"), ("a6", "suspense normal engracado", "folego desce"),
    ("b1", "engracado alegria dia", "respira sopa careca beto"), ("b2", "acao engracado alegria", "prova prova1 prova2 outra"), ("b3", "engracado alegria canal2", "prova3 qualera memoria passou peixe"),
    ("b4", "engracado alegria dia", "devagar cidade onibus passinho"), ("b5", "engracado dia acao", "barbeiro pontinhas taxi siga metro"), ("b6", "alegria engracado acao", "elevador andar voador"),
    ("c1", "suspense normal triste", "puxaar desaprendeu"), ("c2", "triste carinho suspense", "mao tchau embora"), ("c3", "suspense normal triste", "perdeu tudoperde elequem ninguem"), ("c4", "suspense normal engracado", "sol piscina vai"),
    ("d1", "suspense normal engracado", "lanterna pilha navio corre"),
    ("e1", "dia canal2 engracado", "proximo balcao bemvindo"), ("e2", "engracado dia alegria", "senha cinquenta guarda"), ("e3", "engracado dia normal", "chinelo umpe vim"), ("e4", "engracado alegria dia", "achei comprovante quecomp"),
    ("e5", "suspense engracado normal", "sinal nome objeto"), ("e6", "engracado acao alegria", "estante placa"), ("e7", "dia normal engracado", "paes ceu todos dezoito"), ("e8", "triste carinho normal", "chapeu esse espera faz50 continua"),
    ("f1", "alegria suspense normal", "levar nunca tres"), ("f2", "engracado dia alegria", "lista naorespiro astronauta"), ("f3", "acao alegria engracado", "fiscal quarenta"),
    ("h1", "alegria engracado dia", "doispes feliz nomar experimenta"), ("h2", "alegria engracado canal2", "sorri maca"), ("h3", "acao suspense engracado", "bola vaza deixa"), ("h4", "suspense normal engracado", "letra esua"), ("h5", "engracado alegria acao", "ovo"),
    ("h6", "suspense triste normal", "encosta naoachou emponto"), ("h7", "carinho triste suspense", "apetite2 liga"), ("h8", "triste carinho suspense", "escrevi cabia javolto"), ("h9", "carinho triste normal", "faltou guardou ainda cresceu1"),
    ("i1", "suspense acao normal", "quebra diz pular pulou"), ("i2", "alegria acao engracado", "tartaruga achedono quem evoce2"), ("i3", "carinho triste normal", "carta1 carta2 carta3 pramim"), ("i4", "carinho normal triste", "vezes perdida"),
    ("i5", "engracado dia alegria", "fundomar sobe"), ("i6", "triste carinho normal", "vcresceu encolheu demora pontinha"), ("i7", "carinho engracado dia", "guardei porquenao semcomp"), ("i8", "carinho dia normal", "poe"),
    ("j1", "alegria dia engracado", "agora outro placa2"), ("j2", "alegria carinho canal2", "nadar"), ("j3", "carinho dia normal", "saudade pao"), ("j4", "canal2 alegria dia", "evoce like2"), ("j5", "engracado dia suspense", "copo carteirinha entalei")]
BLOCOS = [(n, j.split(), c.split()) for n, j, c in BLOCOS]
from ep9_falas import TEXTO, COMO
TX = {**ABRE, **TEXTO}
_u = [c for _, _, q in BLOCOS for c in q]; _f = [c for c in TEXTO if isinstance(COMO[c], str)] + list(ABRE)
assert len(_u) == len(set(_u)) and set(_u) == set(_f), (set(_u) ^ set(_f))
texto = lambda q: " ".join(TX[c] for c in q)
if __name__ == "__main__":
    import json, sys
    ks = [int(x) for x in sys.argv[2].split(",")]; J = [[n, texto(q), j[k % 3], 2.0, 10, k + 1] for k in ks for n, j, q in BLOCOS]; J.sort(key=lambda q: (q[5], len(q[1]))); json.dump(J, open(sys.argv[1], "w"), ensure_ascii=False); print(len(BLOCOS), "blocos,", len(J), "gravações,", sum(len(q[1].split()) for q in J), "palavras; maior bloco", max(len(q[1].split()) for q in J), "palavras")
