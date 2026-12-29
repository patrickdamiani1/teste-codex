"""EP07 · todas as falas, por cena, na ordem. As cenas pedem a próxima fala; o roteiro .md e a legenda saem daqui."""
Q = {"N": "narr", "T": "tiao", "B": "bia", "C": "cida", "D": "davi", "L": "lara", "S": "nilo", "M": "monstro", "p": "pedrinha"}
CENAS = [
 ("voo", "ABERTURA · A CIDADE", """
N E se você fosse um super-herói?
N Com capa, com máscara e com superforça de verdade?
N Foi isso que aconteceu com o Tião. E tudo começou com uma aranha bem pequenininha.
"""),
 ("bola", "CAPÍTULO 1 · A bola na árvore · PARQUINHO", """
D Tião, a minha bola ficou presa lá em cima!
T Deixa comigo, Davi! Eu pego!
T Só mais um pouquinho. Quase. Quase.
L Tião, você não alcança nem o galho mais baixo.
T É que a árvore cresceu hoje.
D Eu queria que existisse um super-herói aqui.
T Eu também, Davi. Eu também.
N Foi aí que alguém bem pequenininho ouviu o pedido.
"""),
 ("picada", "CAPÍTULO 1 · A picada · PARQUINHO", """
T Ai! Essa aranha me mordeu!
D Está doendo?
T Não. Está fazendo cócega. Cócega no corpo inteiro!
L Tião, o seu dedo está brilhando.
T Deve ser o suco de uva.
N Não era o suco de uva.
"""),
 ("teto", "CAPÍTULO 2 · Acordou no teto · QUARTO DO TIÃO", """
N No outro dia de manhã, o Tião acordou num lugar diferente.
B Tião! Levanta! Você vai se atrasar! Ué, cadê você?
T Aqui em cima.
B Por que você está dormindo no teto?
T Eu não sei! Eu acordei assim!
B Desce daí agora!
T Eu estou tentando! O meu pé está grudado!
B Então faz força!
T Consegui. Ai.
B Tião, você caiu do teto e não se machucou.
T E olha isso, Bia. Eu fiquei muito forte!
B Me põe no chão, Tião! Me põe no chão!
"""),
 ("sofa", "CAPÍTULO 2 · O sofá voador · SALA DA DONA CIDA", """
C Bom dia, meus amores! O café está na mesa.
T Bom dia, tia! Deixa que eu ajudo!
C Cuidado com a minha xícara.
T Ops.
C Tião! É a terceira xícara desse mês!
B Tia, senta aí no sofá que o Tião vai limpar tudo.
C Que menino bonzinho. Ué. Por que a sala está descendo?
T Não é a sala, tia. É a senhora que está subindo.
C Minha nossa! Põe esse sofá no chão agora!
C Quem foi que fez isso?
B Foi o vento, tia!
C Vento? Dentro de casa?
B Quintal, Tião. Agora.
"""),
 ("teste", "CAPÍTULO 3 · O teste dos poderes · QUINTAL", """
B Vamos testar. Primeira prova: a força. Levanta essa pedra.
T Qual pedra? Essa aqui?
B Com um dedo só?
T É que o outro está coçando.
B Segunda prova: o pulo. Pula o mais alto que você conseguir!
T Um, dois, três, e já!
B Tião? Tião! Cadê você?
T Aqui em cima! Bia, eu acho que eu estou voando!
B Voando? E você sabe descer?
T Não!
T Descer, eu aprendi. Só não aprendi a parar.
B Tião, o que é isso saindo da sua mão?
T É teia! Eu solto teia!
B Cuidado pra onde você aponta!
T Desculpa, Bia. Já te solto.
B Tião, você tem poderes! Você é um super-herói!
T Um super-herói? Eu?
B Você! Só falta uma coisa.
T A coragem?
B Não. A roupa.
"""),
 ("roupa", "CAPÍTULO 3 · O desfile · QUARTO DA BIA", """
N E começou o desfile mais importante do mundo.
T Que tal essa?
B Você está parecendo a sopa da tia.
T E essa aqui?
B Tião, isso é o seu pijama.
T É um pijama corajoso.
B Tem que ser vermelho! Com uma aranha bem no meio!
T E a máscara?
B A do carnaval do ano passado!
T E a capa?
B Deixa a capa comigo. Só não conta pra tia.
N Um pano aqui, uma costura ali, e pronto.
T Eu sou o Super Tião!
B Agora sim! Faz uma pose de herói!
B Essa aí é pose de quem quer ir no banheiro.
"""),
 ("ajuda", "CAPÍTULO 4 · O primeiro dia de herói · PARQUINHO", """
N E o Super Tião foi trabalhar.
D Olha, Lara! Um super-herói!
T Boa tarde, cidadãos. Alguém perdeu uma bola? Teia!
D A minha bola! Muito obrigado, moço!
L Engraçado. Esse super-herói tem a voz do Tião.
T Tião? Que Tião? Eu nem conheço esse menino bonito.
L E tem o cabelo do Tião também.
T É coincidência. Tchau!
T Eu estou bem!
"""),
 ("gata", "CAPÍTULO 4 · A cidade inteira · CIDADE", """
S Sardinha! Desce daí, minha filha!
T Pode deixar, seu Nilo! Quer dizer, senhor desconhecido!
S Muito obrigado, rapaz! Ela sobe e nunca desce.
N Depois, ele parou um carro sem freio com uma teia só.
T Calma, calma. Pronto. Parou.
N Numa tarde, a cidade inteira só falava dele.
N Mas, lá longe, embaixo da montanha, alguma coisa acordou.
"""),
 ("cortina", "CAPÍTULO 5 · O barulho · SALA DA DONA CIDA", """
C Vocês viram na televisão? Tem um menino de capa voando por aí!
T Eu vi. Quer dizer, eu não vi. Quem?
C A capa dele é tão bonita. Engraçado, igualzinha à minha cortina.
B Que cortina, tia?
C A cortina que sumiu.
T Que barulho foi esse?
C Deve ser o caminhão do gás.
B Tia, caminhão do gás não dá passo.
T Eu preciso ir no banheiro!
C Agora, menino?
T É urgente! É superurgente!
"""),
 ("fome", "CAPÍTULO 5 · O monstro de pedra · CIDADE", """
N Ele era do tamanho de um prédio. E era feito de pedra, da cabeça até o pé.
M Fome! Eu estou com muita fome!
S Corre, gente! Corre que é um monstro!
N Todo mundo saiu correndo. E o monstro começou o almoço.
M Hum! Um prédio de morango!
M Crocante!
M Agora, um de menta.
M E, de sobremesa, o de banana!
N Prédio por prédio, a cidade estava virando migalha.
"""),
 ("pessoas", "CAPÍTULO 6 · Primeiro, as pessoas · CIDADE", """
B Tião! Um monstro de pedra!
T Deixa comigo!
B Espera! E as pessoas? Tem gente lá em cima!
T Você tem razão. Herói de verdade salva primeiro e briga depois.
"""),
 ("queda", "CAPÍTULO 6 · Um em cada braço · CÉU DA CIDADE", """
D Socorro! A gente está caindo!
L Super-herói! Aqui!
T Teia! Peguei vocês dois!
L Você é forte mesmo!
T Fecha os olhos e segura firme!
D Eu vi tudo! Vamos de novo?
"""),
 ("segura", "CAPÍTULO 6 · O prédio do seu Nilo · CIDADE", """
S O meu prédio está caindo! E a Sardinha está lá dentro!
T Eu seguro! Corre, seu Nilo!
S Vem, Sardinha! Vem, minha filha!
T Seu Nilo, está pesado!
S Só mais um minutinho! Ela está se espreguiçando!
T Anda logo, Sardinha!
S Pronto! Obrigado, super-herói!
N Não ficou ninguém pra trás. Agora, era só ele e o monstro.
"""),
 ("peteleco", "CAPÍTULO 7 · O peteleco · CIDADE", """
T Ei, seu pedregulho! Larga esse prédio!
M Quem falou isso? Uma formiguinha?
T Eu não sou formiga! Eu sou o Super Tião!
M Uma formiga de capa. Que fofinho.
T Toma essa!
T Ai, ai, ai! A minha mão!
M Isso fez cócega. Agora é a minha vez.
N E, com um peteleco só, o Super Tião sumiu no céu.
"""),
 ("terraco", "CAPÍTULO 7 · Só um menino · TERRAÇO", """
B Tião! Achei você! Você está bem?
T Eu não sou herói nenhum, Bia. Eu sou só um menino com a cortina da tia.
B Sabe por que eu gosto do Super Tião?
T Por causa dos poderes?
B Não. Porque, sem poder nenhum, você já tentava pegar a bola do Davi.
T E eu nem alcançava.
B Mas você tentava. Isso é que é ser herói.
T Só que ele é de pedra, Bia. Sozinho, eu não consigo.
B E quem falou que você está sozinho? Olha lá embaixo.
D Vai, Super Tião!
L A gente acredita em você!
B E tem mais gente. Tem todo mundo que está assistindo agora.
T Todo mundo que está assistindo? Então eu já sei o que fazer!
"""),
 ("socos", "CAPÍTULO 8 · A cada soco · CIDADE", """
M Voltou, formiguinha?
T Voltei! E, dessa vez, eu não vim sozinho!
T A cada soco que eu dou nele, você se inscreve!
T Toma!
T Mais um!
T E mais um!
M Ai! Para com isso!
T Está funcionando! Se inscreve aí, gente!
M De onde vem tanta força?
T Vem dos meus amigos! E agora, teia nele!
M Ei! O que é isso? Está tudo grudando!
C Vai, Tião! Quer dizer, vai, super-herói!
T Agora só falta você!
"""),
 ("golpe", "CAPÍTULO 8 · O super soco · CÉU DA CIDADE", """
T Esse aqui é por todo mundo!
T Super soco do Tião!
M Essa não.
N E o monstro de pedra se desmontou inteirinho.
"""),
 ("bebe", "CAPÍTULO 9 · O que sobrou do monstro · CIDADE", """
D Você conseguiu! Você derrotou o monstro!
T Espera. Tem alguém chorando.
p Desculpa. Eu só estava com fome.
B Ele é só um bebê!
p Eu dormi mil anos. E acordei sem café da manhã.
T Mil anos sem café? Eu também ia ficar bravo.
C Perto de mim, ninguém passa fome. Toma, meu filho. Pão de queijo!
p Hum! É muito melhor que prédio!
T Mas agora você vai ajudar a arrumar tudo, combinado?
p Combinado! Eu sou muito bom com pedra.
"""),
 ("obra", "CAPÍTULO 9 · Tijolo por tijolo · CIDADE", """
N E ele era bom mesmo. Em uma semana, a cidade ficou novinha.
S Olha só! Ficou mais bonita do que antes!
p Super Tião, posso comer só uma janelinha?
T Não!
p Só uma portinha?
T Não!
p Eu estou brincando.
"""),
 ("meia", "CAPÍTULO 9 · A cortina voltou · SALA DA DONA CIDA", """
C O super-herói salvou a cidade e ainda devolveu a minha cortina.
T Devolveu? Que sujeito educado.
C Lavada e dobrada. Só tem um probleminha.
B Qual, tia?
C Tinha uma meia do Tião dentro dela.
T Eu posso explicar!
C Não precisa, meu herói. Eu já sabia desde o dia do sofá.
T A senhora não está brava?
C Eu estou é muito orgulhosa. Mas a xícara, você vai pagar.
"""),
 ("recado", "FINAL · O RECADO · CIDADE", """
N Nem todo herói sabe voar. Nem todo herói tem uma capa.
N Herói é quem ajuda, mesmo quando está com medo.
T E você? Que poder você ia querer ter? Escreve aqui nos comentários!
D Eu ia querer voar!
B Eu ia querer ler pensamento!
p Eu ia querer mais pão de queijo!
T Se inscreve no canal, deixa o seu like, e até a próxima aventura!
"""),
 ("creditos", "CENA EXTRA · SALA DA DONA CIDA", """
C Ai! Essa aranha me mordeu!
T Tia? Está tudo bem?
C Está. Só não entendi uma coisa. Por que a sala está descendo de novo?
"""),
]
FALAS = {i: [(Q[l[0]], l[2:]) for l in f.strip().split("\n")] for i, _, f in CENAS}

if __name__ == "__main__":
    import json, sys
    v = []
    for f in FALAS.values():
        for x in f:
            if x not in v: v.append(x)
    prontas = set(json.load(open(sys.argv[2] + "/manifest.json"))) if len(sys.argv) > 2 else set()
    v = [x for x in v if "|".join(x) not in prontas]
    if len(sys.argv) > 1: json.dump(v, open(sys.argv[1], "w"), ensure_ascii=False)
    print(len(v), "falas a gravar;", sum(len(f) for f in FALAS.values()), "no total;", sum(len(x[1]) for f in FALAS.values() for x in f), "letras")
