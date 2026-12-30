# Personagens e gráficos

Olhe as fotos de `assets/visual` antes de começar. Elas são o padrão aprovado: se a sua imagem não parecer do mesmo desenho, ainda não está pronta.

| Foto | O que mostra |
| :- | :- |
| `1_personagem_principal.jpg` | Ele de corpo inteiro, de braços abertos |
| `2_rosto_e_atuacao.jpg` | Rosto de perto, segurando o ar |
| `3_acao_com_bichos.jpg` | Cena cheia: tartaruga, cardume, recife |
| `4_dois_personagens_de_dia.jpg` | Pracinha, luz do dia, dois personagens |
| `5_noite_e_chuva.jpg` | Noite, chuva, a mãe |
| `6_soco_no_like.jpg` | O soco no LIKE |
| `7_dentro_de_casa.jpg` | Interior, a avó, lágrima e carinho |
| `8_capa_animada.jpg` | O estilo da capa |

## O estilo em uma frase

Boneco 3D de formas redondas, com contorno escuro desenhado em volta de cada peça e sombra lilás suave, dentro de um cenário 3D limpo, colorido e bem iluminado, sem nada fora de foco.

## O personagem principal

Medidas em "raios da cabeça" (R = 1):

| Parte | Como é |
| :- | :- |
| Cabeça | Bola quase perfeita, branca, sem nariz, sem orelha, sem cabelo. Ocupa mais ou menos um terço da altura |
| Olhos | Ovais em pé, grandes, roxo-escuro com azul embaixo e dois brilhos brancos. Olham para onde a ação está |
| Sobrancelhas | Grossas, separadas da cabeça, fazem metade da expressão |
| Boca | Pequena, no centro. Abre com a fala; no riso mostra a língua |
| Moletom | Amarelo `#FFC21F`, sombra `#F29A12`, capuz atrás do pescoço, cordão branco, bolso na barriga, "?" roxo no peito, punhos e barra sanfonados |
| Calça | Azul-escura `#35308A` |
| Tênis | Vermelho `#F0503F`, sola e bico brancos |
| Mãos | Brancas, quatro dedos e polegar, tamanho normal |
| Contorno | Roxo-escuro `#1E0B50`, grossura 0,034 do raio da cabeça, em todas as peças |
| Raio da cabeça na cena | 0,28 m. Os adultos usam 0,262, com corpo mais comprido |

## A pintura (sombra de desenho)

A cor vem do próprio boneco, sem luz do Blender:

- luz de frente: a cor pura
- meia sombra: cor × `#D9C6F0`
- sombra: cor × `#B79BDC`
- canto escondido: cor × `#8F6FC4`
- ponto de brilho em cima: cor × 1,12

As passagens são suaves, nunca um degrau duro. A **capa** é diferente: lá a sombra é marcada em dois tons.

## Outros personagens

- Mesma receita: cabeça redonda, contorno roxo, olhos ovais. Muda pele, cabelo, roupa e altura.
- Variedade de verdade: peles, cabelos, idades e corpos diferentes. Na série do Tião, ele e a Bia são brancos e a Dona Cida é negra.
- Uma marca forte em cada um, que se reconhece pela sombra: óculos na testa, tiara, gorro vermelho, um chinelo só.
- Bicho e monstro seguem o mesmo desenho: corpo de formas simples, rosto com a mesma expressão dos humanos.
- Já existem prontos em `elenco8.py`: amigo, menina, colega, seis crianças de escola, professora, avó, seu Zeca, cantineira, sorveteiro, vizinhos, mãe e cachorro. Em `elenco9b.py`: seu Nilo (velho e jovem), Tonico, Flora, padeiro, Beto, Otávio, sardinha, caranguejo, caracol, baleia, peixe-lanterna.

## Atuação

- **Olhar primeiro, corpo depois.** Os olhos chegam ao alvo um instante antes da cabeça.
- Antes de uma ação grande, um movimento pequeno para o lado contrário.
- Ninguém fica parado: respiração, piscada, peso trocando de perna, cabelo e cordão atrasados.
- Troca de expressão rápida, de 0,1 a 0,2 segundo, em cima da palavra certa.
- Reação de quem ouve vale tanto quanto a fala.
- Lágrima com volume, escorrendo, quando alguém chora.

## Cenários

- Formas simples com quina arredondada, cores claras e saturadas, telhado e placa coloridos.
- Três distâncias sempre: algo perto, o lugar da ação, e um fundo com vida (morros, nuvens, casas, peixes).
- Sol vindo de cima e da esquerda; sombra macia no chão. Luz da tarde alaranjada, noite azulada com janelas amarelas.
- Placas e letreiros legíveis, com piada. Fonte Fredoka.
- Pelo menos seis cenários diferentes por episódio, e no máximo 45 segundos seguidos em cada um.
- Prontos para reaproveitar: quarto de noite, casa da avó, cozinha, sala, escola (dia e noite), refeitório, pracinha, rua (dia e noite), estúdio branco, píer (dia, tarde e festa), recife, mar aberto, cidade dos peixes, fundo do mar, Achados e Perdidos, vila (dia e tarde).

## Câmera

- Sempre em movimento leve: de 0,2 a 0,5 metro por plano, começo e fim suaves.
- Abertura do campo entre 44 e 54 graus. Altura dos olhos do personagem.
- Primeiro plano em cada lugar novo: bem aberto, para o público saber onde está.
- Conversa: plano médio, os dois rostos inteiros. Emoção: chega perto devagar.
- Deixe folga acima da cabeça, principalmente com chapéu, gorro ou aquário.
- Tremor só em susto ou queda, menos de meio segundo.

## Letras na tela

Palavras de efeito em 3D ou com contorno grosso ("PLOP!", "NHAC!", "8 LIKES!"), Fredoka, no máximo uma por vez, por menos de um segundo, sem tapar rosto.

## LIKE e INSCREVER-SE

O personagem principal fica de frente, junta o braço, dá um soco no botão do LIKE e outro no do INSCREVER-SE, cada um em cima da palavra falada. O botão amassa, volta e solta papel picado. Função pronta: `soco9` em `base9.py` (exemplo de uso na cena b10, em `cenas9_2.py`).

## O que evitar

- Copiar personagem, roupa ou cena de outro canal. O canal de referência serviu só para o jeito 3D com contorno.
- Boneco olhando para o nada, braço atravessando o corpo, pé enterrado no chão.
- Fundo vazio, cor apagada, imagem escura demais.
