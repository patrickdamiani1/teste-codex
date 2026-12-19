# Comédia animada 2.5D em vídeo longo

## PREENCHA SÓ ISTO
TEMA: [Tudo que o Tião Solta Cai pra Cima]
DURAÇÃO: [10 a 15] minutos (mínimo 10) · resultado: 10min26s

Se o TEMA estiver vazio, sugira 5 temas e espere minha escolha. Se a DURAÇÃO estiver vazia, use 10 minutos. Se for menor que 10, use 10. Decida todo o resto sozinho, sem me fazer outras perguntas.

## O que criar
Um episódio animado original em português brasileiro, com a duração pedida (tolerância de 5 segundos). Comédia visual sobre uma situação cotidiana com uma regra inusitada, fácil de entender, cujas consequências crescem até o final. A piada visual deve funcionar mesmo sem som.

## Roteiro
Escreva o roteiro completo antes de animar.
- **Abertura (primeiros 30 s):** mostre o problema logo na primeira imagem e faça uma pergunta "E se...?".
- **Capítulos de 1,5 a 3 minutos:** cada um com objetivo, tentativa, complicação e uma piada de fechamento que puxa o próximo.
- **Escalada:** a regra começa pequena (quarto), passa para a casa, a rua e a cidade. Nunca quebre a própria regra.
- **Virada no meio:** o protagonista descobre um efeito da regra que não tinha previsto.
- **Clímax:** as consequências anteriores voltam todas juntas.
- **Final:** a solução usa um detalhe plantado no começo, seguida de uma última piada curta.

A cada 30 a 45 segundos deve acontecer algo novo. Não repita a mesma piada sem mudar o resultado. Elenco de 2 a 4 personagens e de 4 a 8 cenários reaproveitados.

## Narração e vozes (ElevenLabs)
- Use a API da ElevenLabs, modelo `eleven_multilingual_v2` ou mais recente com suporte a português.
- Leia a chave da variável de ambiente `ELEVENLABS_API_KEY`. Nunca escreva a chave no código, nos logs ou nos arquivos entregues.
- Consulte as vozes disponíveis na conta e escolha um narrador adulto, claro e bem-humorado, com bom português brasileiro, e uma voz diferente para cada personagem. Registre nome e `voice_id` e não troque de voz durante o episódio.
- Calcule cerca de 130 palavras por minuto de vídeo, deixando pausas para as ações e os efeitos.
- Gere o áudio fala por fala, salve cada arquivo e não gere de novo o que já existe (economiza créditos). Antes de gerar, informe o total de caracteres e confira o saldo.
- Monte os tempos da animação a partir da duração real de cada áudio e sincronize a boca dos personagens.
- Sem chave ou sem créditos, use Piper com a voz Faber e me avise na entrega.

## Direção de arte
- Personagens vetoriais 2D articulados em cenários com aparência 3D. Silhuetas arredondadas, cabeça grande, olhos expressivos e mãos com gestos legíveis.
- Contornos em ameixa escuro (#321A38), a linha externa mais grossa. Duas ou três faixas suaves de luz e sombra.
- Duas cores dominantes e uma de destaque (ponto de partida: coral, turquesa e amarelo quente). Luz lateral e sombras de contato.
- Fundo suave e com pouco contraste; rosto, gesto e objeto da piada nítidos.
- Antes de animar, crie uma ficha de cada personagem e cenário (roupas, proporções, cores, posições) e siga essa ficha no episódio inteiro.

## Movimento e câmera
- Olhos, sobrancelhas, boca, cabeça, tronco, braços e mãos animados separadamente. O olhar vai primeiro, depois cabeça, corpo e gesto.
- Antecipação, aceleração, desaceleração e acomodação. Trajetórias em arco, pés apoiados.
- Física que explica a piada: colisões, quiques, líquidos e tecidos, só quando importarem.
- Alterne plano geral, plano médio, close do objeto e reação, mudando o enquadramento a cada 3 a 8 segundos. Use paralaxe e aproximações curtas.
- Evite trepidação, zoom constante, dedos extras, objetos que somem, textos aleatórios e marcas-d'água.

## Som
Trilha instrumental leve e original, com variação por capítulo, mais baixa durante as falas. Passos, toques e colisões sincronizados. Faça uma pausa curta antes de cada surpresa. Volume final em torno de -14 LUFS.

## Produção
- Organize em capítulos e cenas, renderize cada cena separadamente e permita retomar de onde parou.
- Cenários em Blender renderizados como imagens paradas; personagens em Python com Skia; áudio e montagem com FFmpeg. Se usar um gerador de vídeo por IA, gere plano a plano usando as fichas como referência.
- Primeiro produza o primeiro minuto, revise e corrija. Depois continue até o fim sem parar.

## Entrega e revisão
- MP4 16:9, 1920 × 1080, 30 fps, H.264, áudio AAC estéreo 48 kHz.
- Versão só com música e efeitos, legendas .srt, roteiro, projeto editável e este prompt preenchido.
- Título, descrição com capítulos marcados por tempo e uma imagem de miniatura.
- Antes de entregar, confira duração, sincronia, continuidade, foco, cortes e se nenhuma fala foi cortada.
