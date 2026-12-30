# Produção: o código e os comandos

Conteúdo: 1. Onde está · 2. Como as peças se encaixam · 3. Começar o EP10 · 4. Linha do tempo · 5. Escrever uma cena · 6. Cenário novo · 7. Personagem novo · 8. Filmar · 9. Tempo e memória · 10. Erros que já aconteceram

## 1. Onde está

- Repositório público: https://github.com/patrickdamiani1/teste-codex, ramo `claude/keen-johnson-6j79cs`, pasta `episodio`. O ramo `main` está vazio.
- `build/` e `out/` não vão para o GitHub: cenários prontos, vozes, planos gravados. Numa máquina nova, eles são refeitos.
- Dois ambientes de Python: **3.11** para o Blender e o desenho (`bpy`), **3.13** para voz e som.

## 2. Como as peças se encaixam

```
falas (ep9_falas.py) ──> voz ──> linha do tempo (ep9_linha.py) ──> cenas (cenas9_*.py) ──> filma9.py ──> planos .mp4 ─┐
cenário em Blender ──> assar_cenario.py (luz pronta, .npz) ────────────────^                                           ├─> monta ──> filme
efeitos + música + voz ──> som ────────────────────────────────────────────────────────────────────────────────────────┘
```

| Arquivo | O que faz |
| :- | :- |
| `blender/palco.py` | Desenha cada quadro em OpenGL. Funciona no Linux e tem um caminho para o Mac (OpenGL 4.1) |
| `blender/mar9.py` | Água: mar por cima, por baixo e luz dançando |
| `blender/boneco.py` | Peças dos personagens e o personagem principal |
| `blender/elenco8.py`, `elenco9.py`, `elenco9b.py` | Expressões, poses, fichas das pessoas, bichos e objetos |
| `blender/diretor.py` | Câmera, tempo, expressões, braços, brilhos, letreiros |
| `blender/base9.py`, `previa9.py` | Junta tudo e dá as funções usadas nas cenas |
| `blender/cenarios8.py`, `cenarios8_fora.py`, `cenarios9.py`, `cenarios9_vila.py`, `cenarios9_fundo.py` | Cenários, feitos por código |
| `blender/cenas9_1.py` a `cenas9_7.py` | As cenas do EP09, um capítulo ou dois por arquivo |
| `tools/figuras9.py` | Placas, letreiros, cartas (Skia e Pillow) |
| `src/ep9_falas.py`, `ep9_blocos.py`, `ep9_linha.py` | Falas, parágrafos de gravação e linha do tempo |
| `tools/som8.py`, `src/trilha8.py`, `src/trilha9.py` | Som e música |
| `tools/monta8.py`, `tools/leve8.py`, `tools/textos9.py` | Montagem, versão menor e textos |

## 3. Começar o EP10

1. Crie o ramo: `git switch -c ep10`.
2. Copie, trocando 9 por 10 no nome e por dentro: `ep9_falas.py`, `ep9_blocos.py`, `ep9_linha.py`, `fala9.py`, `figuras9.py`, `textos9.py`, `base9.py`, `filma9.py`.
3. Em `ep10_linha.py`, use `VOZ = build/voz_ep10` e a pasta `build/ep10`. Em `filma10.py`, procure `cenas10_*.py`.
4. Personagens, água e palco continuam sendo importados do que já existe. Só crie `elenco10.py` para o que for novo.
5. Escreva a prévia primeiro (6 a 10 planos). Ela vira a abertura do episódio, então já faça com qualidade final.

## 4. Linha do tempo

```python
SEQ = [
    P("a6", "vila"), 0.15, "tonico", 0.35,          # plano a6 no cenário vila: pausa, fala, pausa
    P("a7", "mar_pier"), 0.20, "noventa", 1.25,
    P("a4", "vila", ("bomdia", "a", 0)),            # plano que começa no meio de uma fala, em cima de uma palavra
]
```

`python src/ep9_linha.py` mostra cada plano, a hora em que começa e o tempo total. Sem a voz gravada, ele calcula pela quantidade de letras: dá para começar a animar antes de a voz ficar pronta.

## 5. Escrever uma cena

```python
@cena
def a14(s):                                                     # mesmo nome do plano
    t = s.t                                                     # segundos desde o começo do plano
    u = s.f("vara", "usa")                                      # hora em que a palavra "usa" é dita na fala "vara"
    s.trav(((-2.05, -8.5, 1.95), (0.16, -3.7, 1.68), 45),       # câmera no começo: lugar, alvo, abertura
           ((-1.80, -8.1, 1.93), (0.14, -3.7, 1.68), 44))       # câmera no fim
    s.pessoa("nilo", (-0.46, -3.75, PIER_Z), 58,                # ficha, lugar dos pés, giro em graus
             ke(t, (0, "alegre"), (u, "feliz", 0.2)),           # rosto: (hora, expressão, duração da troca)
             "acena", kb(t, (0, "segura"), (u, "mostra", 0.3)), # braço esquerdo, braço direito
             extra=SEDE, chao=PIER_Z)
    s.ele((0.66, -3.72, PIER_Z), -38, ke(t, (0, "alegre"), (u, "pasmo", 0.15)), "solto", "bochecha", chao=PIER_Z)
```

Eixos: X para a direita, Z para cima, os personagens olham para −Y.

| Função | Para quê |
| :- | :- |
| `s.t`, `s.d`, `s.u`, `s.T` | tempo no plano, duração, fração de 0 a 1, tempo no filme |
| `s.f(fala, palavra, n)`, `s.ff(fala)` | começo de uma palavra, fim da fala |
| `s.cam(lugar, alvo, abertura, rolagem, tremor)`, `s.trav(a, b)` | câmera livre, câmera de um ponto a outro |
| `ke(t, …)`, `kb(t, …)`, `K(t, …)` | troca de rosto, de braço, de qualquer número ou ponto |
| `mv(pose, (dx, dy, dz))` | mesma pose com a mão um pouco deslocada |
| `vai(t, a, b)`, `pulso(t, t0, d)`, `mola(u, amortece)`, `lanca(t, a, b, d, alto)` | subir de 0 a 1, ir e voltar, chegar balançando, jogar em arco |
| `andando(s, …)`, `corrida(L)`, `boiando(t)`, `batendo(t)`, `PENDURADO`, `SENTADO` | pernas andando, correndo, boiando, nadando, pendurado, sentado |
| `s.ele`, `s.pessoa`, `s.figurante`, `s.beto`, `s.otavio`, `s.obj`, `s.mundo` | pôr personagem, gente do fundo, objeto |
| `mao_mundo`, `na_mao`, `pao_mao` | objeto que acompanha a mão |
| `s.placa`, `s.grito`, `s.letreiro`, `s.brilho`, `s.faiscas`, `s.papelinhos`, `s.linhas`, `s.clarao` | imagens, palavras de efeito, luzes e enfeites |

Expressões: neutro, alegre, sorri, feliz, rimuito, carinho, triste, chora, chorafeliz, pasmo, susto, medo, duvida, firme, esforco, bravo, sem_graca, vergonha, arrasado. Poses de braço: solto, cintura, aponta, acena, cima, vitoria, boca, bochecha, bandeja, segura, mostra, coracao, queixo, soco0, soco1, guarda, abraco, aberto, ombros, estica, pede, reza, careta, concha e outras em `BR`, no `elenco8.py`.

## 6. Cenário novo

1. Escreva uma função que monta o lugar com `cx` (caixa), `cl` (cilindro), `bl` (bola), `torno`, `prisma`, `arco`, `texto`, e termina devolvendo `dict(ceu=…, sala=…, perto=…, longe=…, bloco=…, sol=…, nevoa=…)`. Veja `pier` em `cenarios9.py`.
2. Registre o nome no dicionário do arquivo (como `VILA` em `cenarios9_vila.py`) e importe o arquivo em `assar_cenario.py`.
3. Grave a luz: `python blender/assar_cenario.py -- --cenario NOME --tam 4096 --samples 16`. Faça antes um teste rápido com `--tam 1024 --samples 4`.
4. Olhe o resultado com `tools/apoio/ve_cen.py` e corrija antes de animar.

## 7. Personagem novo

- Gente: uma ficha em `FICHAS` (tipo, pele, íris, cabelo, roupa, cores, calça, sapato). Copie uma parecida.
- Bicho ou objeto: uma função que recebe `B` e põe as peças com `B.poe(formas, cor)`. Formas: `E.bola`, `E.Tubo`, `E.Corpo`. Veja `sardinha` e `caranguejo` em `elenco9b.py`.
- Teste com `tools/apoio/ve_el.py` antes de pôr na cena.

## 8. Filmar

```
python blender/filma9.py folha saida.jpg a12:0.4 b10:0.2,0.8 --col 2 --larg 640    # fotos de conferência (hora em fração do plano)
python blender/filma9.py tira saida.jpg a12 --n 12                                  # um plano em 12 momentos
python blender/filma9.py fila                                                       # filma o que estiver em build/ep9/fila.txt
```

- Olhe **todas** as cenas na folha antes de filmar. Consertar depois custa muito mais.
- Pode abrir vários `fila` ao mesmo tempo: cada um pega um plano. O plano só é refeito se a cena ou a voz mudar.
- Quando a voz de um capítulo ficar pronta, já dá para filmar esse capítulo.

## 9. Tempo e memória

Numa máquina com 4 núcleos e **sem placa de vídeo**: 19 mil quadros em 2h30 a 3 horas, cada cenário em 4 a 6 minutos, 104 gravações de parágrafo em cerca de 1h30. No Mac, a placa de vídeo faz o desenho; **meça um plano e calcule antes de prometer um prazo**.

- Voz: de 6 a 12 GB de memória enquanto grava. Não rode com mais de dois filmadores ao mesmo tempo em 16 GB.
- Disco: cenários prontos usam de 70 a 260 MB cada; um episódio inteiro, uns 5 GB.

## 10. Erros que já aconteceram

| Erro | Como evitar |
| :- | :- |
| A voz parou no meio por falta de memória | Gravar em rodadas de 16 parágrafos |
| `faster-whisper` falha ao abrir um arquivo (`metadata_errors`) com `av` 19 | Entregar o som já lido, em lista de números a 16 000 Hz, como em `corta_bloco.py` |
| Personagem cortado na borda | `tools/apoio/borda.py` e folga na câmera |
| Placa tapando o rosto | Olhar a folha em três momentos do plano, não só no meio |
| Boca parada | Gerar `bocas.json` depois da última mudança na voz |
| Fala começando antes da imagem | Mudar a linha do tempo, nunca o som solto |
| Prazo prometido e furado | Medir antes, somar conferência e envio |
