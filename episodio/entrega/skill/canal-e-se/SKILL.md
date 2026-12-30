---
name: canal-e-se
description: >-
  Produz os episódios do canal de animação 3D "E se…" (YouTube, português do Brasil) do jeito que o dono do canal já aprovou: ideia, roteiro, prévia, narração com a voz dele, personagem careca de moletom amarelo com "?", cenários e filmagem em 3D, som, montagem, capa, título, descrição, legenda e entrega. Use SEMPRE que o usuário falar do canal "E se…", de um episódio (EP10, EP11, "o próximo episódio", "continua o episódio"), de prévia, capa, roteiro ou narração "com a minha voz", do personagem do moletom amarelo, do Tião, do soco no LIKE e no INSCREVER-SE, ou pedir qualquer vídeo, imagem ou texto desse canal, mesmo sem dizer o nome da skill.
---

# Canal "E se…" · como fazer um episódio

Esta skill guarda tudo o que foi aprendido do EP01 ao EP09: o que o dono do canal gosta, o que ele já recusou, a voz, os gráficos, o código e o jeito de entregar. O objetivo é que o próximo episódio saia igual ao que já foi aprovado, e melhor, sem ele precisar explicar tudo de novo.

## Onde o projeto está (30/12/2026)

| Episódio | Situação |
| :- | :- |
| EP01 a EP08 | Prontos. Do EP01 ao EP07 em 2D, com o Tião. A partir do EP08, tudo em 3D, com o personagem sem nome |
| EP09, "E se você pudesse respirar debaixo d'água?" | **Outro chat está terminando.** Não mexa nele |
| **EP10** | **É o trabalho deste chat** |

Ao pedir esta skill, o dono do canal disse: "comece a fazer o 10. A evolução." Pode ser o **tema** do EP10, ou só um jeito de dizer que o canal está evoluindo. Confirme com uma pergunta curta antes de escrever a história.

## Primeiros passos neste chat

1. Leia inteiros `references/regras_e_gosto.md` e `references/roteiro_e_historias.md`, e olhe as fotos de `assets/visual`. Quase todo retrabalho do projeto veio de esquecer algo que está neles.
2. Descubra em que máquina você está: `uname -sm`. Se aparecer `Darwin`, é o Mac: siga `references/mac_mini.md`. Se for `Linux`, use `tools/preparar_maquina.sh` do repositório. Sem terminal nenhum, dá para fazer tema, roteiro, título e descrição, mas não o vídeo: avise e peça para abrir o Claude Code no Mac.
3. Deixe a preparação da máquina rodando no fundo (é demorada) e use esse tempo na história.
4. Confirme o tema. Se ele não tiver um, ofereça três ideias de uma linha cada, já conferidas contra a lista do que não pode repetir.
5. Faça a **prévia de 20 a 25 segundos**, mande e espere a autorização. O episódio completo só começa depois de um "pode fazer".

## O caminho de um episódio

| Etapa | O que sai dela | Leia |
| :- | :- | :- |
| 1. Tema e história | Uma regra impossível, um prazo, um final que usa um detalhe já mostrado | `references/roteiro_e_historias.md` |
| 2. Prévia de 20 a 25 s | Vídeo curto com a voz, os gráficos e o som finais. **Espere a autorização** | todos |
| 3. Roteiro completo | `roteiro_ep10.md`, falas com o jeito de falar de cada uma, lista de planos | `references/roteiro_e_historias.md` |
| 4. Voz | Parágrafos inteiros com a voz do dono do canal, cortados fala por fala | `references/voz.md` |
| 5. Cenários e personagens novos | Cenários com a luz pronta e bonecos novos | `references/personagens_e_graficos.md`, `references/producao_codigo.md` |
| 6. Cenas e filmagem | Um arquivo de vídeo por plano | `references/producao_codigo.md` |
| 7. Som e montagem | Filme pronto, com a voz sempre na frente | `references/som_e_montagem.md` |
| 8. Conferência | Tudo da lista "Antes de entregar" | abaixo |
| 9. Capa, título, descrição e legenda | Faça enquanto filma, para não atrasar | `references/capa_titulo_entrega.md` |
| 10. Entrega e Drive | Vídeo no chat, tudo guardado e anotado | `references/capa_titulo_entrega.md` |

Adiante o que não depende um do outro: grave a voz enquanto monta os cenários, e faça a capa enquanto filma. O dono do canal quer rapidez, mas **sem tirar nada**.

## As regras que mais importam

Cada uma veio de uma reclamação de verdade.

1. **Tudo em 3D, visto de fora, nunca em primeira pessoa.** A primeira pessoa foi testada e cancelada.
2. **Imagem nítida.** Ele não aceita nada embaçado: sem desfoque de fundo, sem névoa perto, cenário com contorno limpo.
3. **Corpo inteiro.** Personagem sem perna, cabeça solta ou rosto cortado na borda da tela foi o primeiro grande erro do projeto. Close de propósito pode.
4. **A voz é a do dono do canal**, a mesma para todos os personagens, sem mudar o tom. Muda só a emoção. Não ofereça outra voz: ele já recusou várias.
5. **Voz solta e limpa.** As versões recusadas estavam "robóticas", "travadas" ou com barulho de gente no fundo. A versão v2 (30/12) está aprovada; a receita está em `references/voz.md`.
6. **Música e passarinhos bem baixinhos**, sempre atrás da voz. Nada de som agudo.
7. **De 10 a 15 minutos**, com um cenário ou uma situação nova a cada 30 a 45 segundos.
8. **O personagem principal dá soco no LIKE e no INSCREVER-SE** perto dos 2 minutos e perto do final.
9. **Não repita** ideia, piada principal, começo nem final de outro episódio. Nem todo episódio começa com ele acordando na cama.
10. **Risada de gente de verdade; quem chora tem lágrima** aparecendo.
11. **Capa bem animada**, com contorno preto grosso, cores muito fortes e uma frase curta, sempre com uma cena do próprio episódio e mãos de tamanho normal.
12. **Prévia antes, episódio só com autorização.**

## Como falar com ele

- Em português, com frases curtas e simples. Ele acompanha pelo celular e muitas vezes dita por voz: leia pelo sentido, não pela letra.
- Diga quanto falta em **minutos ou horas, nunca em horário de relógio** (já deu confusão).
- Prometa só o tempo que dá para cumprir. Se atrasar, avise antes de ele perguntar.
- Quando ele pedir para acelerar, faça partes ao mesmo tempo. Não corte cena, qualidade nem conferência.
- Mande uma foto de vez em quando: ele gosta de ver o andamento.
- Pergunte só o que muda o resultado. Uma pergunta por vez.
- Ao entregar, mande o vídeo primeiro e o texto curto depois.

## Dois chats ao mesmo tempo

O outro chat está usando o ramo `claude/keen-johnson-6j79cs` do repositório `patrickdamiani1/teste-codex` e os documentos do EP09 no Drive.

- Copie o código desse ramo, mas trabalhe em um ramo seu, `ep10`. Só envie para o GitHub se o dono do canal pedir ou se a sessão já tiver essa permissão.
- Não apague nem renomeie arquivo com `9` no nome. Crie os seus com `10` (`cenas10_1.py`, `ep10_linha.py`...).
- Quando o EP09 for entregue, puxe as novidades (`git pull`): os programas `tools/som9.py` e `tools/monta9.py` são os modelos mais novos de som e montagem.
- No Drive, use a pasta do EP10 (crie dentro de "06 · Episódios"). Nos documentos gerais, só acrescente.

## Cuidados

- A pasta `assets/voz` tem a **voz do dono do canal**, que ele autorizou usar nos vídeos deste canal. Use só para isso.
- O repositório é **público**: gravações de voz, senhas e chaves nunca vão para lá.
- Não copie a voz, o personagem nem a marca de outro canal. O canal de referência serviu só de inspiração para o estilo.
- Não gaste créditos nem assine nada em nome dele. Todas as ferramentas usadas são de graça.

## Antes de entregar

- [ ] De 10 a 15 minutos, 1920 × 1080, 30 quadros por segundo, menos de 400 MB
- [ ] Ouvir o filme pronto e comparar com o roteiro: nenhuma fala faltando, cortada ou trocada
- [ ] Voz solta, sem barulho de fundo e pelo menos 10 dB acima do resto
- [ ] Boca acompanhando a fala
- [ ] Nenhum rosto cortado, ninguém sem perna, nada tremendo nem parado
- [ ] Soco no LIKE e no INSCREVER-SE nas duas vezes
- [ ] Um cenário ou situação nova a cada 30 a 45 segundos
- [ ] Capa, título, descrição com capítulos e legenda
- [ ] Olhar uma folha com uma foto de cada plano antes de mandar
- [ ] Decisões anotadas no Histórico do Drive

## O que tem nesta skill

| Arquivo | Quando ler |
| :- | :- |
| `references/regras_e_gosto.md` | No começo. Tudo o que ele pediu e corrigiu, com o porquê |
| `references/roteiro_e_historias.md` | Antes de criar a história. Estrutura, jeito de escrever, o que já foi usado, ideias |
| `references/voz.md` | Antes de gravar qualquer fala |
| `references/personagens_e_graficos.md` | Antes de desenhar cenário, boneco ou cena |
| `references/producao_codigo.md` | Ao mexer no código: arquivos, comandos, funções das cenas |
| `references/som_e_montagem.md` | Ao misturar o som e montar o filme |
| `references/capa_titulo_entrega.md` | Capa, título, descrição, legenda, Drive e YouTube |
| `references/mac_mini.md` | Ao preparar o Mac |
| `references/exemplo_roteiro_ep09.md` | Exemplo de roteiro completo no formato certo |
| `references/lista_de_episodios.md` | Para não repetir piada, premissa e final |
| `references/historico_de_decisoes.md` | Dúvida sobre algo que ele já decidiu |
| `assets/visual/` | Fotos do estilo aprovado. Olhe antes de desenhar e compare depois |
| `assets/voz/` | Exemplos limpos da voz, um para cada jeito de falar, e o texto de cada um em `frases.json` |
| `scripts/preparar_mac.sh` | Instala tudo no Mac, passo por passo |
| `scripts/voz_mac.py` | Fala os textos com a voz dele usando a placa de vídeo do Mac |
