# Capa, título, entrega e Drive

## Capa

Modelo aprovado no estilo: `assets/visual/8_capa_animada.jpg`. Código: `blender/capa_ep08_animada.py` (desenha as partes) e `tools/capa_ep08_animada.py` (junta tudo).

| Item | Como é |
| :- | :- |
| Tamanho | 1280 × 720 ou maior, na proporção 16:9, JPG com menos de 2 MB |
| Cena | Do próprio episódio, no momento mais curioso |
| Personagem | Grande, de corpo inteiro ou quase, com expressão forte (confuso, assustado, animado). Mãos normais |
| Contorno | Preto e grosso em volta de cada personagem, com um fio claro por fora |
| Cor | Muito forte. Céu azul vivo, sol, nuvens com volume |
| Sombra | Marcada, em dois tons, com dobras na roupa e brilho |
| Frase | Uma só, de 2 a 4 palavras. Branca, grossa, inclinada, contorno colorido e brilho em volta. Fonte: `assets/fonts/OpenSans_800ExtraBold_Italic.ttf` |
| Teste | Diminuir para o tamanho do celular (uns 320 pixels): ainda dá para ler e entender? |

Evite: frase que explica demais, personagem chorando, mão grande, enfeite solto sem sentido, cena que não existe no vídeo.

## Título

`E Se <situação> 😮 | <gancho que dá curiosidade> (episódio completo animado)`

Exemplo do EP08: **E Se NINGUÉM Lembrasse de Você? 😢 | Até a sua mãe te ESQUECEU (episódio completo animado)**

Uma ou duas palavras em maiúsculas, no máximo 100 letras, a parte importante nas primeiras 60. O título só promete o que o vídeo mostra.

## Descrição

1. Duas linhas de história, terminando em suspense.
2. Um parágrafo com a parte boa e a virada.
3. "Assiste até o fim, porque o final vai te surpreender!"
4. Pergunta para os comentários.
5. Pedido de like e inscrição, com uma piada do episódio.
6. Capítulos, começando em `00:00`, com pelo menos 10 segundos cada.
7. "Todas as falas com a voz do criador do canal, gerada com IA. História, desenhos e música originais. Efeitos sonoros de uso livre (CC0)."
8. De 4 a 6 hashtags.

Modelo pronto: `entrega/ep08/titulo_e_descricao.md`. O programa `tools/textos9.py` calcula os capítulos e a legenda pela linha do tempo.

No YouTube, ao publicar, marque que o vídeo tem **conteúdo gerado ou alterado** quando a pergunta aparecer, porque a voz é feita com IA.

## Legenda

Arquivo `.srt` em português, no tempo de cada fala, no máximo duas linhas por vez. Enviar no YouTube em **Legendas**, idioma português.

## Entrega no chat

Nesta ordem: vídeo, capa, legenda, título e descrição prontos para copiar. Vídeo com menos de 400 MB. Uma frase curta de abertura e, no fim, no máximo uma pergunta.

## Google Drive

Pasta do projeto: https://drive.google.com/drive/folders/1x1AbB_uR6FAkkCygYjN1aA4uY2C5Fivu

É o arquivo oficial do canal. Nada pode ficar de fora, e tudo organizado.

| Pasta | O que tem |
| :- | :- |
| 01 · Projeto e Regras | Bíblia do projeto e o pedido original |
| 02 · Personagens | Fichas e foto do canal |
| 03 · Vozes | As 7 gravações e o elenco de vozes |
| 04 · Roteiros | Lista de episódios e ideias, roteiros do EP01 ao EP05 |
| 05 · Cenários e Arte | Ficha dos cenários |
| 06 · Episódios | Uma pasta por episódio. **Crie aqui a do EP10** |
| 07 · Decisões e Feedback | Histórico de decisões |
| 08 · Produção Técnica | Como o vídeo é feito |
| 09 · Modelos | Modelos de roteiro, título e checklist |

- A cada decisão aprovada, anote no **Histórico** e no documento do assunto.
- O conector do Drive não edita documento por dentro. O jeito usado: criar a versão nova com "(ATUAL · data)" no nome e marcar a antiga como "(substituído)". Não apague nada que ele não pediu.
- Vídeo grande não passa pelo conector (limite de uns 7 MB): ele mesmo arrasta para a pasta.
- Links de todos os documentos: `entrega/RESUMO_DO_PROJETO.md` no repositório, e o "Resumo completo do projeto" na entrada da pasta.
- Há arquivos pessoais dele no mesmo Drive. Não abra nem comente.

## Vídeo em inglês

O YouTube aceita outra faixa de áudio no mesmo vídeo: YouTube Studio, **Idiomas**, adicionar o idioma e enviar o áudio com a mesma duração do vídeo. O recurso precisa estar liberado no canal. Para quem assiste, a troca fica na engrenagem do vídeo, em **Faixa de áudio**.
