"""EP05 · todas as falas, por cena, na ordem. As cenas pedem a próxima fala; o roteiro .md e a legenda saem daqui."""
Q = {"N": "narrador", "T": "tiao", "t": "tiaozinho", "V": "vo", "M": "mae", "B": "bia", "A": "lara", "D": "davi"}
CENAS = [
 ("nasceu", "ABERTURA · MATERNIDADE", """
N E se a sua avó estivesse te treinando há dez anos, sem você saber?
M Olha, mãe. Esse é o Tião.
V Oi, meu amor. Vem aqui com a sua vó.
N No dia em que o Tião nasceu, a Vó Zefa segurou ele no colo, e não quis mais devolver.
M Mãe, você está chorando?
V Eu? Não. É só um cisco no olho.
"""),
 ("carinho", "ABERTURA · CASA DA VÓ ZEFA", """
V Nossa! Que mãozinha forte!
N No começo, era só carinho.
N Colo, chupeta, e um soninho bem gostoso.
V Dorme, meu campeão. Dorme, que a vó está aqui.
N Mas a Vó Zefa tinha um segredo. E um caderninho.
"""),
 ("um_ano", "CAPÍTULO 1 · Pega, Tião! · RINGUE DA VÓ", """
N Mas quando ele fez um ano, o treino começou.
V Pega, Tião!
V Isso, meu filho!
N A primeira bolinha bateu na testa. A segunda, quase. A terceira, ele pegou.
V Uma em três. Pra quem nasceu ontem, está ótimo!
N E ela anotou tudo. Ano um: reflexo.
"""),
 ("mae_desconfia", "CAPÍTULO 1 · A mãe desconfia · CASA DA VÓ ZEFA", """
M Mãe, por que tem um ringue de boxe na sua casa?
V Ringue? Que ringue? Isso aí é um cercadinho.
M E essas luvas na parede?
V É pra tirar o bolo do forno.
M E esse saco de pancada?
V É uma almofada. Das grandes.
N A mãe do Tião achou estranho. Mas o Tião vivia rindo. Então, tudo bem.
"""),
 ("reflexo", "CAPÍTULO 2 · Três anos · RINGUE DA VÓ", """
N Com três anos, o Tião já falava. E já pegava quase tudo.
V Pega, Tião!
t Peguei, vó!
V E agora, sem olhar!
t Vó, por que você joga tanta bolinha em mim?
V Porque eu tenho muita bolinha, meu filho.
t Ah, então tá bom!
N Criança de três anos acredita em tudo. Ainda bem.
"""),
 ("esconde", "CAPÍTULO 2 · Quatro anos · CASA DA VÓ ZEFA", """
N Com quatro anos, eles brincavam de esconde-esconde. E a Vó Zefa era impossível de achar.
t Vó? Cadê você?
V Fecha o olho, Tião. Fecha o olho e escuta!
t Atrás da cortina!
B Oi, Tião. Sou eu, a Bia.
V Errou! Escuta melhor!
t Ouvi um joelho estalando! Achei! Atrás da poltrona!
V Esse joelho me entrega toda vez.
N Ano quatro: ouvido. Ela anotou tudo, com o joelho doendo.
"""),
 ("equilibrio", "CAPÍTULO 2 · Cinco anos · CASA DA VÓ ZEFA", """
N Com cinco anos, veio o equilíbrio.
V Tião, leva esses livros pra estante. Na cabeça.
t Na cabeça? Por que não na mão?
V Porque a mão está de folga hoje.
t Vó, isso é muito alto!
V Não olha pro chão. Olha pra frente. Devagar.
N Ele deixou cair onze vezes. Na décima segunda, chegou.
t Consegui! Vó, eu consegui!
V Conseguiu mesmo. Agora volta, que eu errei a estante.
B Vó, isso aí é treino?
V Treino? Que treino? Isso é arrumação!
N Essa é a Bia, a irmã do Tião. Ela era pequena, mas não era boba.
"""),
 ("corrida", "CAPÍTULO 3 · Seis anos · PISTA DA VÓ", """
N Com seis anos, a velocidade.
V Tião, busca o meu óculos lá na varanda!
T Vó, o óculos está na sua cara!
V Então busca o meu chinelo! Já estou contando!
V Mais rápido, Tião!
T Trouxe! Quanto tempo deu?
V Doze segundos. O chinelo até esfriou.
T Mas chinelo não esfria, vó.
V Esse aqui esfria. Vai de novo!
N Ele buscou chinelo, pão, jornal, e até o carteiro.
N E todo dia, um segundo mais rápido.
"""),
 ("almofada", "CAPÍTULO 3 · Sete anos · RINGUE DA VÓ", """
N Com sete anos, veio a coordenação.
V Tião, essa almofada está cheia de poeira. Bate nela pra mim?
T Com essas luvas?
V É pra não sujar a mão.
T Assim, vó?
V Mais firme! Gira o corpo! Pé no chão!
T Vó, a poeira já saiu faz tempo.
V Ainda tem poeira lá no fundo. Bem no fundo.
B Vó, a almofada está voando.
V Ela gosta de voar.
N A almofada durou dois anos. Depois, se aposentou.
"""),
 ("forca", "CAPÍTULO 4 · Oito anos · ACADEMIA DA VÓ", """
N Com oito anos, a força. Essa foi difícil de esconder.
T Vó, por que isso pesa tanto?
V É só a feira, meu filho!
T Mas a feira tem cabo de ferro?
V É a sacola nova. É ecológica.
T E por que está escrito cem quilos?
V Cem quilos de amor. Agora levanta!
N Ela sempre tinha uma resposta. Sempre.
"""),
 ("inscritos", "CAPÍTULO 4 · A cada inscrito · ACADEMIA DA VÓ", """
V Ei, você aí atrás da tela! A cada inscrito, ele pega mais peso!
T Ei, vó! O que você tá fazendo?
T Tá ficando muito pesado!
V Nada não, meu filho!
T Vó, com quem você está falando?
V Com ninguém! É a televisão!
N Se você quiser ajudar o Tião, não se inscreve. Mentira. Se inscreve sim.
"""),
 ("descanso", "CAPÍTULO 4 · Regra número um · PISTA DA VÓ, FIM DE TARDE", """
N Mas o treino da Vó Zefa não era só força.
T Vó, hoje eu não consegui. Eu sou fraco.
V Senta aqui. Você caiu quantas vezes hoje?
T Umas sete vezes.
V E levantou quantas?
T Umas sete também.
V Então você não é fraco. Fraco é quem conta só as quedas.
T Vó, você já caiu também?
V Já caí tanto, que o chão me chama pelo nome.
N Naquela noite, ela escreveu no caderninho a lição mais importante. Levantar.
"""),
 ("amigos", "CAPÍTULO 5 · Nove anos · PARQUINHO", """
N Com nove anos, o Tião já era diferente dos outros. E era o único que não sabia.
D Tião, cuidado! A bola!
T Oi? Ah, essa aqui?
A Você pegou sem olhar!
T Ué, todo mundo pega.
D Ninguém pega, Tião! Ninguém!
A Quem te ensinou isso?
T Ninguém. A minha vó só joga umas coisas em mim, de vez em quando.
D A sua avó joga coisas em você?
T A sua não joga?
A A minha faz crochê.
T Coitada. E como é que ela treina?
N Foi a primeira vez que ele achou aquela palavra estranha. Treina.
"""),
 ("escola", "CAPÍTULO 6 · Dez anos · CORREDOR DA ESCOLA", """
N E então, com dez anos, chegou o dia.
N Era o fim do recreio. E o armário velho do corredor estava solto.
A Davi, cuidado!
D Tião! Como você fez isso?
T Eu não sei!
A Você atravessou o corredor em um segundo!
D E segurou um armário! Com as mãos!
T Eu só vi caindo, e quando eu percebi, já estava aqui.
D Você salvou a minha vida, cara.
V Dez anos de treino. Funcionou!
A Tião, aquela ali não é a sua avó?
T Vó? O que você está fazendo na minha escola?
V Eu? Vim trazer o seu lanche!
T Vó, cadê o lanche?
V Eu comi no caminho. Tchau!
N O reflexo. A corrida. A força. Tudo, num segundo só.
"""),
 ("sala", "CAPÍTULO 6 · O assunto da escola · SALA DE AULA", """
N No outro dia, a escola inteira só falava nisso.
D Ele é um super-herói! Só pode ser!
A Tião, você foi picado por alguma aranha?
T Não! Só por um pernilongo.
D Então levanta essa mesa!
T Essa aqui? Nossa, que levinha.
A Levinha? Precisa de quatro pessoas pra carregar!
T É que vocês nunca carregaram a feira da minha vó.
A Ninguém tem uma feira desse tamanho, Tião.
N E dessa vez, ele ficou pensando.
"""),
 ("suspeita", "CAPÍTULO 7 · Tem alguma coisa errada · QUARTO DO TIÃO, NOITE", """
N Naquela noite, o Tião não dormiu.
T Bolinha todo dia. Livro na cabeça. Chinelo. A feira de cem quilos.
T Bia, você não acha a nossa avó um pouco estranha?
B Você demorou dez anos pra perceber?
T Você sabia de alguma coisa?
B Eu só sei que ela escreve num caderninho. E esconde embaixo da almofada.
T Que almofada?
B Aquela que parece um saco de pancada.
"""),
 ("caderno", "CAPÍTULO 7 · O caderninho · CASA DA VÓ ZEFA", """
N No dia seguinte, enquanto a avó fazia café, ele achou.
T Treino secreto do Tião. Não deixar o Tião ler.
T Ano um: reflexo. Ano três: reflexo, sem olhar.
T Ano cinco: equilíbrio. Ano seis: velocidade.
T Ano sete: bater na almofada. Ele achou que era poeira.
T Ano oito: força. Falei que era a feira. Ele acreditou.
T Eu acreditei!
N Dez anos. Cada bolinha, cada tombo, cada segundo. Estava tudo ali.
V Tião? Quer café com leite?
T Vó. O que é isso aqui?
V Isso é uma receita de bolo.
T Vó, fala a verdade!
V Tá bom. Senta, meu filho. Chegou a hora.
"""),
 ("segredo", "CAPÍTULO 8 · O segredo da Vó Zefa · RINGUE DA VÓ", """
V Antes de ser sua avó, eu era a Zefa Relâmpago.
T Zefa Relâmpago?
V Campeã de boxe. Trinta e duas lutas. Nenhuma derrota.
T Isso explica o ringue na sala!
V Eu falei que era um cercadinho.
T Mas por que você me treinou escondido?
V Porque quando eu era pequena, eu vi uma amiga precisar de ajuda.
V E eu fiquei parada. Eu tive medo. Eu não consegui fazer nada.
V Aí eu prometi que ninguém que eu amo ia se sentir assim.
T E por que você não me contou?
V Porque se eu contasse, virava obrigação. E eu queria que fosse brincadeira.
N O Tião pensou nas bolinhas, nos livros, no chinelo. Tinha sido a melhor brincadeira da vida dele.
T Então eu posso lutar com todo mundo?
V Não! Escuta bem, porque essa é a última lição.
V Força não é pra machucar. Força é pra cuidar.
"""),
 ("perigo", "CAPÍTULO 9 · A prova final · ACADEMIA DA VÓ", """
N Só que a prova final não estava no caderninho.
V Agora que você já sabe, vou te mostrar os meus pesos de verdade!
B Vó, essa estante está balançando.
V Que nada! Essa estante é mais velha do que eu!
B É por isso mesmo, vó!
T Vó, sai daí!
N Reflexo. Velocidade. Equilíbrio. E força.
T Bia, tira a vó daqui! Eu seguro!
B Vem, vó! Vem comigo!
V Tião! É muito peso, meu filho!
T É só a feira, vó!
N E ele aguentou. Porque não eram só os braços. Eram dez anos.
"""),
 ("abraco", "CAPÍTULO 9 · Dez anos · ACADEMIA DA VÓ", """
V Você está bem? Machucou? Deixa eu ver!
T Eu estou bem, vó. E você?
V Eu te treinei dez anos pra você cuidar dos outros. E você cuidou foi de mim.
T Vó, você está chorando?
V É só um cisco no olho.
T Obrigado por cada bolinha, vó.
N Ela tinha segurado ele no colo, no primeiro dia. Agora, era a vez dele.
"""),
 ("final", "CAPÍTULO 10 · A nova treinadora · RINGUE DA VÓ", """
N No outro dia, o ringue abriu as portas. Agora, sem segredo nenhum.
D Dona Zefa, a senhora treina a gente também?
V Depende. Você sabe carregar feira?
V Carrega essa aqui, então.
D Nossa! O que tem aqui dentro?
V Duas alfaces.
A Dona Zefa, eu deixei cair os livros.
V Quantas vezes?
A Onze vezes!
V Igualzinha ao Tião! Na próxima, você consegue.
T Vó, a treinadora também precisa treinar! Pega!
V Peguei! Sem olhar!
B E eu, vó? Quando é que começa o meu treino?
V O seu? O seu começou junto com o dele, Bia.
B Eu sabia! Eu sabia!
N E na estante da Vó Zefa, tinha mais um caderninho.
"""),
 ("recado", "FINAL · O RECADO", """
N Às vezes, quem ama a gente está ensinando alguma coisa, e a gente nem percebe.
N No jeito de falar, de brincar, de mandar buscar o chinelo.
N Então, hoje, dá um abraço bem forte na sua avó, no seu avô, em quem cuida de você.
T E se eles jogarem uma bolinha em você, pega!
V E se inscreve no canal! Que amanhã tem mais peso!
T Ah, vó! De novo, não!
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
