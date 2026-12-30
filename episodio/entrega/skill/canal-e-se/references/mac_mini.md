# No Mac Mini

O projeto nasceu numa máquina Linux sem placa de vídeo. No Mac com chip da Apple, o desenho 3D usa a placa de vídeo e deve ficar bem mais rápido.

**O que já foi conferido e o que não foi:**

| Item | Situação |
| :- | :- |
| Desenho 3D no jeito do Mac (OpenGL 4.1) | O código foi adaptado e testado no Linux nesse modo: a imagem saiu idêntica. **Ainda não rodou num Mac de verdade** |
| Programas prontos para Mac | Conferido um por um: todos existem para chip da Apple. Só o `argbind` é montado na hora, e é simples |
| Voz na placa de vídeo do Mac | O programa aceita (`mps`). **Não testado.** Plano B: usar o processador |

Então comece pelo teste do passo 5. Se a imagem sair igual à foto de exemplo, o resto segue.

## O que o Mac precisa ter

- Chip da Apple (M1 ou mais novo) e macOS 14 ou mais novo. Em Mac com chip Intel, esta versão do Blender não existe: faça a parte 3D em uma máquina Linux.
- 16 GB de memória de preferência. Com 8 GB, a voz fica apertada: grave a voz com todo o resto fechado, ou peça para gravar no outro chat.
- Uns 30 GB livres.
- [Homebrew](https://brew.sh). Se não tiver, quem instala é o dono do Mac, porque pede a senha dele.

## Passo a passo

O programa `scripts/preparar_mac.sh` faz tudo, um passo de cada vez. O que já existe é pulado. Antes de rodar, conte ao dono do Mac, em uma frase, o que vai ser instalado.

```
bash scripts/preparar_mac.sh ~/canal-e-se confere       # 1. mostra o Mac e o que falta
bash scripts/preparar_mac.sh ~/canal-e-se codigo        # 2. baixa o código e cria o ramo ep10
bash scripts/preparar_mac.sh ~/canal-e-se programas     # 3. Blender, desenho 3D e som
bash scripts/preparar_mac.sh ~/canal-e-se voz           # 4. voz: baixa 4,7 GB (deixe no fundo)
bash scripts/preparar_mac.sh ~/canal-e-se desenhos cenario:mar_pier_tarde teste     # 5. cenário e foto de teste
```

Compare `~/canal-e-se/teste.jpg` com `assets/visual/teste_do_mac.jpg`. Tem que ser a mesma cena: seu Nilo no píer, sol se pondo, pão voando. A posição do pão e das ondas muda um pouco enquanto não houver voz gravada; cores, contornos e formas têm que ser iguais.

## Os três ambientes

| Pasta | Para quê |
| :- | :- |
| `~/canal-e-se/venvs/bpy/bin/python` (3.11) | Tudo em `blender/` |
| `~/canal-e-se/venvs/geral/bin/python` (3.13) | Tudo em `tools/` e `src/`. Onde os guias dizem `python3`, use este |
| `~/canal-e-se/venvs/vox/bin/python` (3.13) | Só a voz |

## Gravar a voz

```
~/canal-e-se/venvs/vox/bin/python scripts/voz_mac.py ~/canal-e-se/modelos/vox assets/voz SAIDA lista.json mps
```

- A lista tem o mesmo formato do projeto: `[[nome, texto, jeito, 2.0, 10, semente], …]`.
- Os arquivos saem com o mesmo nome que os outros programas esperam, então `corta_bloco.py` funciona igual.
- Se a placa de vídeo der erro ou som estranho, troque `mps` por `cpu`. Existe também o `tools/voz_minha.py`, que grava 8 parágrafos ao mesmo tempo no processador.
- Sem a pasta `assets/voz` (por exemplo, se você só recebeu o PDF)? Baixe as 7 gravações da pasta 03 · Vozes do Drive e siga o passo `gravacoes` de `tools/preparar_maquina.sh`: ele limpa e corta os mesmos exemplos. Os textos estão em `DITO`, no começo de `tools/voz_minha.py`.
- Depois do primeiro parágrafo, **ouça e compare** com os exemplos de `assets/voz`. A voz tem que ser a mesma.

## Diferenças do Linux que atrapalham

| No Linux | No Mac |
| :- | :- |
| `python3 tools/…` | `~/canal-e-se/venvs/geral/bin/python tools/…` |
| `setsid nohup … &` | `nohup … &`, ou deixar rodando no fundo pelo próprio Claude Code |
| `realpath -m`, `mktemp -p`, `nproc`, `/proc` | não existem. Use `python`, `mktemp -d`, `sysctl -n hw.ncpu`, `ps` |
| `sed -i` | `sed -i ''` |
| 4 filmadores ao mesmo tempo | comece com 2 e meça. O gargalo passa a ser o cálculo dos bonecos, no processador |
| Caminhos `/tmp/claude-0/…` em `tools/apoio` | troque pela sua pasta |

Para o Mac não dormir no meio de um trabalho longo: `caffeinate -i COMANDO`.

## Se o desenho 3D não abrir

1. Veja a mensagem de erro inteira. O caminho do Mac liga sozinho em `blender/palco.py` (variáveis `MAC` e `VER`).
2. Se for um erro de "shader", a placa da Apple é mais rigorosa: conserte a linha apontada e teste de novo com a mesma cena.
3. No Linux, dá para simular o modo do Mac com `PALCO_GL=410`.
4. Se nada resolver, a saída é filmar numa sessão na nuvem (Linux), com `tools/preparar_maquina.sh`, e usar o Mac para o resto.
