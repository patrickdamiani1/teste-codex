# A voz do canal

Versão aprovada pelo dono do canal em 30/12/2026: **voz v2**. Todas as falas, do narrador e dos personagens, usam essa voz.

## A receita aprovada

| Item | Valor |
| :- | :- |
| Programa | VoxCPM2 (`openbmb/VoxCPM2`, licença Apache 2.0, uso comercial permitido), pacote `voxcpm==2.0.3` |
| Jeito de usar | Continuar uma gravação real dele: o exemplo entra como **som de referência** e como **começo da fala**, junto com o texto exato do que ele diz no exemplo |
| Exemplos | 7 gravações dele, já limpas e cortadas por emoção (`assets/voz`), textos em `assets/voz/frases.json` |
| O que falar de cada vez | **Parágrafos inteiros** de 10 a 20 segundos (2 a 4 falas seguidas). Frase por frase sai travado |
| `cfg_value` | 2.0 |
| `inference_timesteps` | 10 |
| Sementes | 1 e 2, com **dois jeitos de falar diferentes** por parágrafo. Fica a melhor de cada fala |
| Mudança de tom | **Nenhuma**. Nem para criança, nem para idoso |
| Limpeza | DeepFilterNet3 depois de gravar (`tools/limpa_fundo.py`), para não sobrar barulho de sala |
| Formato | 48 000 Hz, mono, 16 bits |

O que fez a diferença entre a voz recusada e a aprovada: antes, cada frase era feita sozinha, a partir de gravação com barulho no fundo. Saía "robótica", "travada" e "num lugar cheio de gente". Com as gravações limpas e o parágrafo inteiro de uma vez, a fala ganha ritmo e respiração de verdade.

## Escolher o jeito de falar

| Jeito | Quando usar |
| :- | :- |
| `normal`, `dia` | Contar a história com calma |
| `canal2` | Pedir like, inscrição, "fica até o fim", perguntas para quem assiste |
| `engracado` | Piada, mico, personagem atrapalhado |
| `alegria` | Descoberta, vitória, animação |
| `acao` | Corrida, fuga, contagem |
| `suspense` | Mistério, perigo, lugar escuro |
| `triste` | Despedida, erro, choro |
| `carinho` | Abraço, saudade, conversa baixinha |

Para cada parágrafo, escolha dois jeitos que combinem (por exemplo `engracado` e `dia`) e grave uma vez com cada um. Na hora de escolher, ouça fala por fala.

## Pedaços de gravação de verdade

Quando uma frase do roteiro já existe nas 7 gravações, use o pedaço original. É a voz mais natural que existe. No EP09 são 23 pedaços. Frases que dá para reaproveitar, com variações pequenas no roteiro:

- "Fica comigo até o fim, porque o final vai te surpreender!"
- "Gostou? Então deixa o like, se inscreve no canal e comenta aqui embaixo."
- "O que você faria?", "Eu quero muito saber!", "Então, até o próximo vídeo!"
- "Hoje era um dia igual aos outros."
- "Nossa! Eu consegui!", "Eita!", "Ué?", "Calma, calma."
- "Chama sua mãe? Liga pra polícia?"

No código, um pedaço de verdade se escreve `R("r1", 4.55, 6.85)`: gravação 1, do segundo 4,55 ao 6,85. Tabela completa em `src/ep9_falas.py`.

A primeira frase da gravação 1 é a **autorização para usar a voz**. Ela nunca pode aparecer em um vídeo.

## Passo a passo

1. Escreva as falas em `src/ep10_falas.py` (copie o formato de `ep9_falas.py`): código, quem fala, texto, jeito.
2. Junte as falas em parágrafos em `src/ep10_blocos.py`.
3. Gere a lista de trabalho: `python src/ep10_blocos.py lista.json 0,1`.
4. Grave:
   - Mac: `scripts/voz_mac.py` (usa a placa de vídeo do Mac).
   - Linux: `tools/voz_aos_poucos.sh` (abre o programa de novo a cada 16 parágrafos, porque a memória vai enchendo).
5. Corte e limpe: `tools/corta_bloco.py`. Ele escuta cada parágrafo, acha onde cada fala começa e termina e tira o fundo.
6. Escolha a melhor versão de cada fala: texto certo, tom perto da gravação real, sem pressa nem arrasto.
7. Guarde em `build/voz_ep10/<código>.wav` e gere a boca e o tempo das palavras com `tools/fala9.py` (copie para `fala10.py`).

## Conferir antes de usar

- Ouvir de volta com o Whisper e comparar com o texto. Fala trocada é regravada.
- Tom médio e variação dentro do que ele faz nas gravações reais (`tools/apoio/compvoz.py`).
- Silêncio entre as falas realmente em silêncio: nada de chiado nem de vozes ao longe.
- Sem estalo no começo ou no fim: 20 milésimos de subida e de descida.
- Volume parecido entre as falas. Acertar só o ganho, até 7 dB. Não comprimir demais.

## Se algo sair errado

| Problema | O que fazer |
| :- | :- |
| Saiu travado | Aumentar o parágrafo: juntar com a fala vizinha |
| Engoliu uma palavra | Trocar a semente ou o jeito. Escrever o número por extenso |
| Sotaque ou palavra estranha | Escrever como se fala ("pra", "tá") e cortar palavra difícil |
| Barulho de fundo | Conferir se o exemplo usado é o limpo, de `assets/voz` |
| Som agudo ou metálico | Baixar `cfg_value` para 1.8 e gravar de novo |
| Muito rápido ou muito devagar | Trocar o jeito: `dia` é mais calmo, `acao` é mais rápido |

## Amostra para aprovar

De 10 a 14 segundos, com pelo menos duas emoções. Só mande de novo se mudar alguma coisa na voz: esta já está aprovada.

## Limites

- A voz é de uma pessoa de verdade, que autorizou o uso nos vídeos deste canal. Nunca use para outra coisa.
- Não crie a voz de outra pessoa, mesmo que peçam para ficar "igual à do canal tal".
- As gravações não vão para o GitHub. No Drive, elas estão na pasta 03 · Vozes.
