"""EP06 · todas as falas, por cena, na ordem. As cenas pedem a próxima fala; o roteiro .md e a legenda saem daqui."""
Q = {"N": "narrador", "T": "tiao", "P": "noel", "C": "cida", "B": "bia", "d": "duende", "e": "duenda", "D": "davi", "S": "nilo"}
CENAS = [
 ("vila", "ABERTURA · VILA NA NOITE DE NATAL", """
N E se você encontrasse o Papai Noel no dia do Natal?
N Não na televisão. Não no shopping. Na sua sala. Preso na sua chaminé.
N Foi isso que aconteceu com o Tião.
"""),
 ("espera", "ABERTURA · SALA DO TIÃO", """
B Tião, vem dormir! Se você ficar acordado, ele não vem.
T Eu só quero ver ele uma vez, Bia. Uma vezinha só.
C Os dois, já pra cama! Papai Noel não gosta de criança teimosa.
T Mas tia, e se ele precisar de ajuda?
C O Papai Noel? Precisar de você? Ai, ai, ai. Boa noite, Tião.
N O Tião deixou um prato de biscoito, um copo de leite, e fingiu que foi dormir.
"""),
 ("chamine", "CAPÍTULO 1 · Entalado · SALA DO TIÃO", """
N Meia-noite em ponto, a casa inteira tremeu.
P Ho, ho, ho! Acho que eu entalei!
T Papai Noel?!
P Fala baixo, menino! E puxa a minha bota!
T Eu estou puxando! O senhor está muito preso!
P É que essa chaminé encolheu!
T Um, dois, três, e já!
"""),
 ("biscoitos", "CAPÍTULO 1 · Trezentos biscoitos · SALA DO TIÃO", """
T É o senhor mesmo! O Papai Noel, na minha sala!
P Sou eu, sim. E a chaminé não encolheu, não. Fui eu que cresci.
T Como assim, cresceu?
P Em cada casa tem um pratinho de biscoito. E é falta de educação não comer.
T E quantas casas o senhor já visitou hoje?
P Trezentas.
T O senhor comeu trezentos biscoitos?!
P Trezentos e um. Esse aqui estava uma delícia.
N Só que, na sala do lado, alguém também tinha acordado. E vinha armada.
"""),
 ("enfeite", "CAPÍTULO 1 · Só um enfeite · SALA DO TIÃO", """
C Que barulho é esse?
T É só um enfeite, tia!
C Enfeite? Desse tamanho?
T É que estava na promoção.
C E por que ele está suando?
T É daqueles modernos, tia. Vem com água.
C Hum. Que coisa feia. Amanhã a gente devolve.
P Feia?
C Quem falou isso?
T Fui eu, tia! Eu falei: feia mesmo!
C Vai dormir, Tião. E tira esse barrigudo do meio da sala.
"""),
 ("pe", "CAPÍTULO 2 · O pé do Papai Noel · SALA DO TIÃO", """
P Barrigudo. Ela me chamou de barrigudo.
T Ela não falou por mal. O senhor está mancando?
P Machuquei o pé na queda. Mas não é nada. Ai! É um pouquinho, sim.
T E os presentes? Já entregou tudo?
P Quase. Falta uma rua inteira. E eu preciso buscar mais um saco lá na fábrica.
T A fábrica? A fábrica de verdade? Me leva junto!
P De jeito nenhum. Criança, na noite de Natal, é na cama.
P Promete que vai dormir?
T Prometo.
N Ele prometeu. Mas cruzou os dedos.
"""),
 ("escondido", "CAPÍTULO 2 · Escondido no saco · VILA", """
N O Papai Noel saiu mancando pela neve, puxando o saco vazio.
P Engraçado. Esse saco vazio está pesado demais.
T Miau!
P Ah, é só um gato.
N E o gato, bem quietinho, foi parar dentro do trenó.
"""),
 ("subida", "CAPÍTULO 2 · Rumo à fábrica · CÉU", """
P Vamos, meninas! Pra casa!
P Que estranho. O trenó também está pesado. Será que foram os biscoitos?
T Foram os biscoitos, sim!
P Eu sabia. Espera aí. Quem falou isso?
T Miau?
P Gato que fala. Eu preciso mesmo descansar.
"""),
 ("fabrica", "CAPÍTULO 3 · A fábrica · FÁBRICA DO PAPAI NOEL", """
N E, lá no fim do mundo, onde a neve nunca derrete, ficava a fábrica.
d Chefe, o senhor voltou! E trouxe o saco cheio?
P Cheio? Não. Esse saco está vazio, Pitoco.
d Vazio nada! Ele acabou de espirrar!
e Tem um menino dentro do saco!
T Uau! A fábrica do Papai Noel!
P Tião! Você prometeu que ia dormir!
T Eu prometi com o dedo cruzado. Não vale.
e Ele é grande! Olha o tamanho dele!
d E as orelhas? Coitado, são tão pequenininhas!
T Pequenas? As suas é que são enormes!
d Enormes, não. Elegantes.
"""),
 ("doutora", "CAPÍTULO 3 · Repouso · FÁBRICA DO PAPAI NOEL", """
e Chefe, mostra esse pé pra mim.
P Não é nada, Nina. Eu ainda tenho uma rua inteira pra entregar.
e Dói aqui?
P Não. Nem um pouquinho.
e E aqui?
P Ai, ai, ai, ai, ai!
e Pé torcido! O senhor não desce mais em chaminé nenhuma hoje.
d Mas chefe, e as crianças da última rua? Elas vão acordar sem nada!
e A gente podia ir. Mas a gente não alcança nem a maçaneta.
P Em quinhentos anos, eu nunca deixei uma criança sem presente.
N E aí, todo mundo olhou pro mesmo lugar.
T Por que vocês estão me olhando assim?
"""),
 ("treino", "CAPÍTULO 4 · O ajudante · FÁBRICA DO PAPAI NOEL", """
P Tião, você quer ser o meu ajudante?
T Eu quero! Eu quero muito!
d Então, primeira lição: o embrulho! Papel, dobra, fita e laço!
T Papel, dobra, fita. Pitoco, acho que eu embrulhei a minha mão.
d Segunda lição: andar sem fazer barulho. Pé de pluma!
e Isso foi pé de elefante!
P E a terceira lição, a mais importante. A risada. Ho, ho, ho!
T Ho. Ho. Ho?
P Não. Mais da barriga. Ho, ho, ho!
T Eu não tenho barriga, Papai Noel.
P Isso a gente resolve com biscoito.
e E agora, o gorro! Pronto. Ajudante oficial!
N Quinze minutos de treino. E uma rua inteira pela frente.
"""),
 ("voo", "CAPÍTULO 5 · Segura firme · CÉU", """
P Segura firme, meu filho!
T A gente tá voando!
T Olha a minha casa! Olha a escola! Tudo pequenininho!
P Quer pilotar um pouco?
T Eu? Posso mesmo?
P É só falar com carinho. Elas entendem tudo.
T Meninas, por favor, um pouquinho pra direita!
P A outra direita, Tião! A outra direita!
T Desculpa! Desculpa! Pronto! Aprendi!
N E foi aí que a nevasca chegou.
"""),
 ("nevasca", "CAPÍTULO 5 · A nevasca · CÉU", """
P Eu não estou enxergando nada!
T Nem eu! Só estou vendo branco!
P Se a gente não achar a rua, acabou o Natal.
T Espera! E aquele nariz vermelho ali na frente?
P A Pimenta! O nariz dela brilha quando ela fica feliz.
T Então a gente tem que deixar ela feliz! Pimenta, você é a rena mais linda do mundo!
P Olha! Está acendendo!
T A mais rápida! A mais corajosa! E a mais cheirosa!
P Cheirosa já é mentira, Tião.
T Mas funcionou! Olha a rua ali!
"""),
 ("nilo", "CAPÍTULO 6 · A casa do seu Nilo · SALA DO SEU NILO", """
N Primeira casa. A do seu Nilo, o vizinho mais bravo da rua.
T Pé de pluma, pé de pluma, pé de pluma.
S Quem está aí?
T Eu sou, eu sou o ajudante do Papai Noel, seu Nilo.
S Ajudante? Faz trinta anos que ninguém entra por essa porta no Natal.
T Eu entrei pela chaminé.
S E o que é isso aí?
T É pro senhor. Abre!
S Um rádio. Igual ao que eu ouvia com a minha mãe.
T O senhor está chorando, seu Nilo?
S É a fumaça da chaminé, menino.
T Amanhã tem almoço lá em casa. A minha tia sempre faz comida demais.
S Eu posso ir mesmo?
T Pode. E leva o rádio!
N Às vezes, o presente nem é o que está dentro da caixa.
"""),
 ("entregas", "CAPÍTULO 6 · A rua inteira · VILA", """
N E o Tião foi. Casa por casa. Chaminé por chaminé.
T Uma boneca pra casa amarela!
T Uma bola pra casa vermelha!
T E um trenzinho pra casa verde!
P Muito bem! E sem comer nenhum biscoito?
T Só um. Dois. Foram cinco.
P Está virando profissional!
"""),
 ("carta", "CAPÍTULO 7 · O último presente · TELHADO", """
P Só falta uma casa, Tião. A do Davi.
T Deixa eu pegar. Papai Noel, só tem um presente no saco.
P Então está certo. Uma casa, um presente.
T Não está, não. Aqui na etiqueta está escrito o meu nome.
P O seu nome? Então, o do Davi ficou lá na fábrica.
T E dá tempo de voltar?
P Não. O sol já vai nascer.
N O Tião olhou pro presente. Era grande. Era pesado. E era dele.
N Ele esperou o ano inteiro por aquela caixa.
"""),
 ("davi", "CAPÍTULO 7 · A casa do Davi · QUARTO DO DAVI", """
N Mas o Davi também esperou.
D Papai Noel? É você?
T Shhh. Eu sou só o ajudante. Volta a dormir.
D Eu achei que ele tinha esquecido de mim.
T O Papai Noel não esquece de ninguém, Davi.
D Ajudante, e o seu presente? Você já ganhou?
T Já. Eu voei num trenó hoje.
D Nossa! Feliz Natal, ajudante!
T Feliz Natal, Davi.
"""),
 ("despedida", "CAPÍTULO 8 · Feliz Natal · VILA", """
P Tião, cadê o seu presente?
T Eu dei pro Davi. Ele ia acordar sem nada.
P E você?
T Eu estou bem. Só um pouquinho triste. Mas é um triste bom.
N Mas, no fim, não sobrou nenhum presente pra ele.
P Em quinhentos anos, eu tive muitos ajudantes. Nenhum fez o que você fez.
P Toma. É pequenininho. Mas só abre de manhã.
P Feliz Natal, meu querido Tião!
T Feliz Natal, Papai Noel.
"""),
 ("manha", "CAPÍTULO 9 · A manhã de Natal · SALA DO TIÃO", """
B Acorda, Tião! Acorda! É Natal!
C Olha quanto presente! Esse é da Bia, esse é meu. Ué. Cadê o do Tião?
T Tudo bem, tia. O meu, eu dei pra outra pessoa.
C Deu? Pra quem? E que gorro é esse na sua cabeça?
T Tia, eu fui na fábrica do Papai Noel! Eu voei! Eu desci em doze chaminés!
C Você sonhou, meu amor. Foi muito biscoito antes de dormir.
B Tião, tem uma caixinha aqui no seu bolso.
T A caixinha! Ele falou pra abrir de manhã!
B É um sininho. E tem um bilhete.
T Para o meu melhor ajudante.
C Quem escreveu isso, menino?
T O enfeite, tia.
C O enfeite? Aquele barrigudo?
"""),
 ("almoco", "CAPÍTULO 9 · O almoço · SALA DO TIÃO", """
S Com licença. Um ajudante me convidou pro almoço.
C Seu Nilo! Entra, entra! Tem comida pra um batalhão!
D Tião! Olha o que eu ganhei! Quer brincar comigo?
T Quero! É a coisa que eu mais quero!
N E o presente que ele deu, acabou voltando. Só que agora, com um amigo junto.
T Espera. Vocês ouviram? O sininho tocou sozinho!
B Olha lá na janela!
C Minha nossa senhora! Era enfeite nenhum!
"""),
 ("recado", "FINAL · O RECADO · VILA", """
N Dizem que o Papai Noel escolhe um ajudante novo todo ano.
N Pode ser quem divide um brinquedo. Quem chama o vizinho pra almoçar. Quem faz alguém sorrir.
N Vai ver que, esse ano, é você.
T E se você ouvir um barulho na chaminé, puxa pela bota!
P E deixa um biscoitinho pra mim! Só um!
T Se inscreve no canal, deixa o seu like, e Feliz Natal!
P Ho, ho, ho! Feliz Natal!
"""),
 ("creditos", "CENA EXTRA · FÁBRICA DO PAPAI NOEL", """
e Chefe, a chaminé da fábrica está fazendo um barulho.
P Ho, ho, ho! Acho que eu entalei de novo!
d Chama o Tião!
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
