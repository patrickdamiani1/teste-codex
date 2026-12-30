# Som, música e montagem

A voz vem sempre na frente. Quem assiste no celular precisa entender cada palavra.

## Volumes aprovados

| Camada | Volume em relação à voz |
| :- | :- |
| Voz | referência |
| Música | −19 LU, e mais 4 dB para baixo enquanto alguém fala |
| Passarinhos, gaivotas | −24 LU |
| Efeitos | ganho × 0,56, e abaixam até 66 % durante a fala |
| Som do lugar (mar, rua, chuva) | ganho × 0,80, e abaixa até 40 % durante a fala |
| Voz acima de todo o resto | pelo menos 10 dB |
| Filme pronto | −14 LUFS, pico de no máximo −1,9 dB |

## Efeitos

- Gravações de verdade, de uso livre (CC0). Já existem 133 arquivos em `assets/sfx`, com a origem de cada um em `assets/sfx/CREDITOS.md`. Se baixar outro, confira a licença e anote lá.
- Som em tudo que se mexe na tela: passo, porta, soco, água, pano. Ação sem som parece erro.
- Nada agudo: sem sininho, apito nem "plim" metálico.
- Risada: gente de verdade, da idade certa.
- Debaixo d'água, dentro de um pote ou longe: filtrar o som para combinar com o lugar.

## Música

- Feita por código com notas gravadas de instrumentos de verdade (CC0). Modelos: `src/trilha8.py` e `src/trilha9.py`.
- Cada episódio tem o seu tema. EP09: harpa, piano, pizzicato e violoncelo, com balanço de mar. **EP10: outro ritmo e outros instrumentos.**
- Segue a história: alegre na parte boa, quase nada no suspense, cheia no final.
- Silêncio também é música: tire tudo por um instante antes de um susto ou de uma revelação.
- Só no EP06 a música de Natal toca o tempo todo, a pedido dele.

## Montagem

1. A imagem e o som usam a **mesma linha do tempo** (`src/ep9_linha.py`): cada plano começa em um quadro exato, e cada fala em um segundo exato. Assim nada sai do lugar.
2. Os planos são gravados no formato final e colados sem recomprimir. Modelo: `tools/monta8.py` (e `tools/monta9.py`, quando o EP09 terminar).
3. A prévia aprovada abre o episódio, com a mesma imagem. Se a voz mudou, troque só a voz.
4. Vídeo: H.264, `crf 20.5`, `preset medium`, `tune animation`, 1920 × 1080, 30 quadros por segundo, cor BT.709. Som: AAC 48 000 Hz.
5. Passou de 400 MB? `tools/leve8.py` refaz os planos mais pesados com um pouco mais de compressão. Não diminua o tamanho da imagem.

## Conferência do filme pronto

| O que conferir | Programa |
| :- | :- |
| Quadro parado, erro de vídeo, corte no lugar errado | `tools/apoio/confere9.py` |
| Falas do filme iguais ao roteiro | `tools/apoio/ouve9.py` |
| Voz acima do fundo | `tools/apoio/voz_fundo.py` |
| Rosto cortado na borda | `tools/apoio/borda.py` |

Alguns desses programas têm dentro deles o caminho da pasta de rascunho da máquina antiga (`/tmp/claude-0/...`). Troque pelo caminho da sua.
