"""EP04 · todas as falas, por cena, na ordem. As cenas pedem a próxima fala; o roteiro .md e a legenda saem daqui."""
Q = {"N": "narrador", "T": "tiao", "J": "joaozinho", "P": "pipoca", "V": "trovao", "S": "sardinha", "Z": "zebico", "L": "lenta",
     "B": "bia", "C": "cida", "O": "nilo", "A": "lara", "D": "davi", "U": "luciana"}
CENAS = [
 ("pergunta", "ABERTURA · QUINTAL", """
N E se você fosse um cachorro, na noite da virada?
J Oi! Eu sou o Joãozinho!
N O Joãozinho tem quatro patas, um rabo que não para quieto, e o melhor amigo do mundo.
J Esse aqui é o Tião. Ele é meu.
N Ele gosta de quase tudo nessa vida. Quase.
J Só tem uma noite do ano que eu não gosto.
"""),
 ("ceu", "ABERTURA · O CÉU CAINDO", """
Z Salve-se quem puder!
J Socorro! O céu está caindo!
N Pra você, é uma festa. Pra ele, é um susto atrás do outro.
N Mas essa história começa algumas horas antes, com o sol ainda no céu.
"""),
 ("turma", "CAPÍTULO 1 · A turma do quintal · QUINTAL, FIM DE TARDE", """
N Era o último dia do ano. E o quintal estava em reunião.
S Aproveita, Joãozinho. Hoje é a noite do barulho.
V Barulho? Que barulho?
P Os fogos, Trovão! Os fogos!
N Esse é o Trovão. Ele tem esse nome, mas morre de medo de trovão.
V Eu não tenho medo. Eu tenho cuidado.
N Essa é a Pipoca. Pequena por fora, e enorme por dentro.
P Se o barulho vier, eu mordo ele!
S Querida, ninguém morde barulho.
N A Sardinha é a gata. Ela sabe de tudo, e gosta que todo mundo saiba disso.
Z Notícia urgente! Notícia urgente! Chegou uma caixa enorme na vila!
N E esse é o Zé Bico, o jornal do bairro.
J Uma caixa de osso?
Z Uma caixa de fogos!
L Eu já estou em casa.
N A Dona Lenta é tartaruga. Ela mora no emprego.
"""),
 ("caixa", "CAPÍTULO 1 · A caixa do Seu Nilo · VILA, FIM DE TARDE", """
N Na vila, todo mundo preparava a festa.
O Olha só o que chegou, criançada! O maior show de fogos que essa vila já viu!
T Uau! Tudo isso é pra hoje?
O Meia-noite em ponto! Vai tremer até a janela!
A Eu quero ver o azul!
D Eu quero ver o que faz mais barulho!
T Eu também! Quanto mais barulho, melhor!
N O Tião adorava fogos. Ele nunca tinha pensado que alguém podia não gostar.
U Seu Nilo, isso não assusta os bichos, não?
O Que nada! É só um barulhinho. Passa rápido.
N Só um barulhinho. Guarda bem essa frase.
"""),
 ("sala", "CAPÍTULO 2 · O ano passado · SALA DA DONA CIDA", """
C Tião, me ajuda com a toalha branca?
T Tia, o Seu Nilo comprou uma caixa deste tamanho!
B E o Joãozinho? Você lembra do ano passado?
T O que é que teve no ano passado?
B Ele se escondeu atrás do sofá, e só saiu no dia seguinte.
C Nem o frango ele quis. E olha que ele nunca disse não pro meu frango.
T Ah, mas ele é medroso mesmo. Depois ele acostuma.
N O Joãozinho não entendeu todas as palavras. Mas entendeu uma.
J Medroso?
N E o rabo dele, que nunca parava, parou.
"""),
 ("plano", "CAPÍTULO 2 · O plano · QUINTAL, ANOITECENDO", """
P Atenção, tropa! Precisamos de um plano!
V Eu voto em ir embora. Pra bem longe.
P Longe onde?
V Outro país. Ou a casa da minha avó.
S Eu tenho um plano. Subir no telhado e fingir que não é comigo.
Z E eu voo até acabar!
L Eu trouxe a minha casa.
J E quem não voa, não sobe, e não tem casco?
N Ninguém respondeu. Porque ninguém sabia.
J Eu vou falar com o Tião. Ele sempre dá um jeito.
"""),
 ("au", "CAPÍTULO 2 · Au, au · QUINTAL, NOITE", """
J Tião, por favor. Hoje à noite, não deixa o céu cair.
N Foi isso que o Joãozinho disse. Mas o que o Tião escutou foi isso aqui.
J Au! Au, au! Au!
T O que foi, garoto? Quer brincar? Toma a bolinha!
J Não é a bolinha! Bom... a bolinha também. Mas não é a bolinha!
T Já sei! Você está animado com os fogos!
J Não! É o contrário disso!
N É difícil pedir ajuda, quando ninguém fala a sua língua.
"""),
 ("teste", "CAPÍTULO 3 · Só um pra testar · VILA, NOITE", """
O Vou soltar só um, pra testar!
D Solta! Solta! Solta!
U Seu Nilo, ainda são nove horas.
O É rapidinho!
T Caramba! Que barulhão!
N Do lado de cá, palmas. Agora, escuta do lado de lá.
"""),
 ("susto", "CAPÍTULO 3 · Do lado de lá · QUINTAL, NOITE", """
V Eu não estou com medo! Eu estou deitado de propósito!
P Eu vou morder! Eu vou... eu vou pra casa!
J É alto demais! Está dentro da minha cabeça!
N Um cachorro escuta muito mais do que a gente. Sons mais baixos, sons mais finos, sons mais longe.
N O que pra você é um estouro, pra ele parece que estourou dentro do ouvido.
N E ninguém avisou que ia acontecer. Ninguém explicou que ia acabar.
"""),
 ("estrela", "CAPÍTULO 3 · A estrela · QUINTAL, NOITE", """
T Joãozinho? Sai daí, garoto. É só um barulhinho.
N Ele não saiu. Ele tremia tanto, que a casinha tremia junto.
T Você está tremendo... Eu nunca tinha visto você assim de perto.
T Eu queria tanto saber o que você está ouvindo.
N Naquela hora, passou uma estrela bem em cima do quintal.
N E tem estrela que leva o pedido da gente muito a sério.
"""),
 ("orelhas", "CAPÍTULO 4 · Orelhas novas · QUARTO DO TIÃO, NOITE", """
T Ué... Que coceira é essa na minha cabeça?
T Eu tenho orelhas! Quer dizer, eu já tinha. Mas agora eu tenho mais!
N O Tião ganhou orelhas de cachorro. Com pelo e tudo.
T Que barulho é esse? Parece um martelo!
N Era o relógio. Da sala. Do outro lado da casa.
T E isso? Parece uma cachoeira!
N Era a torneira. Pingando.
T Tem alguém mastigando dentro do meu ouvido!
N Era a Dona Cida, provando a farofa. Escondida.
J Agora você entende como é difícil dormir de tarde.
T Joãozinho? Você fala?
J Eu sempre falei. Você é que nunca escutou.
"""),
 ("estouro", "CAPÍTULO 4 · Mais alto que o mundo · QUARTO DO TIÃO, NOITE", """
T Isso é demais! Eu consigo ouvir até a festa lá fora!
J Tião, tampa os ouvidos.
T Por quê?
J Porque o moço da caixa acabou de riscar um fósforo.
T Para! Faz parar! Está muito alto!
N Era o mesmo barulhinho das nove horas. O mesmo que ele tinha aplaudido.
T Meu coração não quer desacelerar.
J O meu também não. Todo ano é assim.
T Todo ano? E eu disse que você era medroso.
J Eu não sou medroso. Eu só escuto mais.
T Me desculpa, Joãozinho. Eu não sabia.
"""),
 ("portao", "CAPÍTULO 5 · O portão aberto · QUINTAL, ONZE HORAS", """
N E foi aí que veio o terceiro estouro. O mais forte de todos.
J Não! De novo não!
T Joãozinho, espera! Não corre!
N Quando o medo é grande demais, as patas correm sozinhas.
P Tião! O portão ficou aberto!
T Vocês também falam?
S Querido, foco. O Joãozinho sumiu.
Z Eu procuro por cima!
P Eu procuro por baixo!
V E eu... eu vou com vocês. Mesmo com medo.
L Eu também vou. Me esperem!
N Faltava uma hora para o ano novo. E o Joãozinho estava sozinho, no escuro.
"""),
 ("busca", "CAPÍTULO 5 · A busca · PARQUINHO, NOITE", """
T Joãozinho! Joãozinho!
B Tião! O que aconteceu? E que orelhas são essas?
T Depois eu explico! O Joãozinho fugiu com medo dos fogos!
B Ai, meu Deus. Tem muito cachorro que se perde nessa noite, e não acha mais o caminho.
T Não o meu. O meu eu vou achar.
Z Nada na padaria! Nada na escola! Nada na árvore grande!
V Eu achei uma coisa! Ah, não. É a minha sombra.
B Tião, está muito barulho de festa. Como a gente vai ouvir ele?
T Você, eu não sei. Mas eu tenho orelhas novas.
"""),
 ("achou", "CAPÍTULO 5 · Bem baixinho · PRAÇA DA FONTE, NOITE", """
N Ele fechou os olhos. E escutou como um cachorro escuta.
N A música da vila. O vento nas folhas. A água da fonte.
N E lá no fundo, bem baixinho, um choro que só ele podia ouvir.
T Joãozinho?
J Tião... faz parar?
T Calma, amigão. Eu estou aqui.
J Eu corri, e corri. E depois eu não sabia mais voltar.
T Eu também fiquei com medo. Medo de não te achar.
J Falta muito pra acabar?
T Ainda nem começou, Joãozinho. A caixa inteira é pra meia-noite.
J Então eu não consigo voltar.
T Você não precisa. Quem vai lá sou eu.
"""),
 ("nilo", "CAPÍTULO 6 · Cinco minutos · VILA, QUASE MEIA-NOITE", """
O Faltam cinco minutos, minha gente!
T Seu Nilo! Para! Não solta!
O Tião? Que chapéu engraçado é esse?
T Não é chapéu. São as orelhas do Joãozinho. Eu ouvi o que ele ouve.
O Ah, menino. É só um barulhinho.
T Eu também falava isso. Mas não é um barulhinho. Pra ele, é o céu caindo na cabeça.
D O Joãozinho está chorando?
T Está. E não é só ele. É o Trovão, a Pipoca, os passarinhos, os gatos da rua.
C E tem bebê que assusta. E gente mais velha também.
A E o meu irmãozinho. Ele tampa os ouvidos, e chora.
O Mas virada sem fogos não é virada. É tradição!
N E então o Seu Nilo olhou para o Joãozinho, lá longe, tremendo no colo da Bia.
O Eu tive um cachorro, quando eu era menino. O nome dele era Faísca.
O Numa noite de fogos, ele pulou o muro. E eu nunca mais vi o Faísca.
O Eu fiquei a vida inteira achando que ele não gostava de mim.
T Ele gostava, Seu Nilo. Ele só estava com medo.
N Faltava um minuto. E o Seu Nilo fechou a caixa.
"""),
 ("luzes", "CAPÍTULO 6 · A virada das luzes · VILA, MEIA-NOITE", """
A Mas e agora? Como a gente comemora?
T Eu tenho uma ideia! Quem tem lanterna? Quem tem luzinha?
C Eu tenho uma caixa cheia, lá do Natal!
U Eu acendo as janelas!
T Mas tem que ser bem baixinho.
O Então vamos lá. Baixinho, hein?
C Três.
A Dois.
U Um.
T Feliz ano novo!
B Feliz ano novo, Joãozinho.
N Não teve estouro. Teve luz. E pela primeira vez, a turma do quintal viu a virada inteira.
V Eu fiquei até o fim! Alguém viu? Eu fiquei até o fim!
P Eu nem precisei morder ninguém!
S Até que ficou bonito. Mas eu nunca disse isso.
J Tião... o céu não caiu.
T Não caiu, amigão. Esse ano, não.
"""),
 ("manha", "CAPÍTULO 7 · O primeiro dia do ano · QUINTAL, MANHÃ", """
N No primeiro dia do ano, o Tião acordou só com as orelhas dele.
T Joãozinho! Fala comigo!
J Au! Au!
N A mágica tinha acabado. Mas ele já não precisava dela.
T Eu sei. Eu também te amo. E sim, a bolinha também.
O Bom dia! Eu trouxe um osso. Dos grandes!
N O Seu Nilo nunca mais comprou aquela caixa. Agora ele cuida das luzes.
L Cheguei! E aí? Já começou a festa?
"""),
 ("recado", "FINAL · O RECADO", """
N Na noite da virada, muitos bichos fogem, se machucam, e se perdem de casa.
N Eles não sabem que é festa. Eles só sabem que estão com medo.
N Então, esse ano, faz um favor pra eles. Não solta fogos.
N E se na sua rua tiver barulho, deixa o seu bicho dentro de casa, com a porta fechada, num cantinho escurinho.
N Coloca a coleira com o nome e o telefone. E o mais importante: fica pertinho dele.
T Dá pra comemorar com luz, com música, e com abraço.
J E com frango! Não esquece do frango!
N Porque ano novo feliz de verdade é quando ninguém precisa se esconder.
T Feliz ano novo!
"""),
]
FALAS = {i: [(Q[l[0]], l[2:]) for l in f.strip().split("\n")] for i, _, f in CENAS}

if __name__ == "__main__":
    import json, sys
    v = []
    for f in FALAS.values():
        for x in f:
            if x not in v: v.append(x)
    json.dump(v, open(sys.argv[1], "w"), ensure_ascii=False)
    print(len(v), "falas", sum(len(x[1]) for x in v), "letras")
