# Produção técnica

## Ferramentas

- Cenários: Blender, renderizados como imagens paradas.
- Personagens: rig 2D articulado em Python + Skia (olhos, sobrancelhas, boca, cabeça, tronco, braços, mãos e pernas animados separadamente).
- Vozes: ElevenLabs (conector da conta). Reserva: Piper com a voz Faber.
- Trilha e efeitos: gerados em Python (numpy), originais.
- Montagem, mixagem e codificação: FFmpeg.

## Repositório

- GitHub: patrickdamiani1/teste-codex, pasta "episodio", branch claude/keen-johnson-6j79cs.
- Vídeos (MP4) ficam fora do git; as entregas ficam no Drive (06 · Episódios).
- Cópia do código-fonte no Drive: "Código-fonte do pipeline (zip)" nesta pasta (08). Os fundos dos cenários estão em 05.
- Limite da conexão com o Drive: cerca de 7 MB por arquivo. O vídeo final vai pelo chat e é colocado na pasta do episódio à mão.

## Comandos principais (pasta episodio)

| Comando | O que faz |
|---|---|
| python3 build.py plan | Mostra a duração de cada cena e o total |
| python3 build.py all | Renderiza todas as cenas e monta o episódio final |
| python3 tools/stills.py cena:função saida.png auto 16 | Folha de quadros para conferir enquadramento |
| python3 tools/el_split.py | Corta as tomadas longas da ElevenLabs em um arquivo por fala |
| python3 tools/teste_render.py | Renderiza a prévia de 10 s |

## Como as vozes entram

1. Uma tomada longa por personagem na ElevenLabs (todas as falas em ordem).
2. tools/el_split.py corta fala a fala usando as marcas de tempo por palavra (ou reconhecimento de fala local quando o modelo não devolve marcas).
3. build/voz_el/manifest.json liga cada fala ao arquivo; a animação e a boca usam a duração e o volume reais de cada fala.

## Regras automáticas de câmera

- Personagem em quadro aparece de corpo inteiro ou fica fora do quadro.
- Cortes a menos de 1,8 s um do outro viram movimento suave.

## Tempo de render

- Episódio completo: cerca de 60 a 90 minutos.
