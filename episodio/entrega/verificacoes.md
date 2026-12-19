# Verificações finais

| Item | Pedido | Resultado |
|---|---|---|
| Duração | 10 a 15 min | 10min26s (626,5 s) |
| Vídeo | 1920×1080, 30 fps, H.264 | 1920×1080, 30/1, h264 |
| Áudio | AAC estéreo 48 kHz | aac, 2 canais, 48000 Hz |
| Volume | cerca de -14 LUFS | -14,0 LUFS (pico -0,5 dBFS); versão M&E -14,3 LUFS |
| Versão só música e efeitos | sim | `out/..._musica_e_efeitos.mp4`, mesma duração |
| Legendas | .srt | 144 falas, última termina em 10:25 (antes do fim do vídeo) |
| Quadros pretos | nenhum fora das transições | nenhum trecho preto de 1,5 s ou mais |
| Decodificação | sem erros | `ffmpeg -v error` sem mensagens |
| Falas cortadas | nenhuma | cada cena dura pelo menos o fim da última fala + respiro |
| Enquadramento | mudar a cada 3 a 8 s | maior plano 15 s (créditos); fora eles, até 11,3 s (melancia, um plano em movimento) |
| Regra nunca quebra | sim | tabela no fim do roteiro |
| Vozes | ElevenLabs, ou Piper/Faber sem chave | Piper/Faber (sem chave e sem acesso à API); ver `vozes.md` |
