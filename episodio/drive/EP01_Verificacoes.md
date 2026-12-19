# Verificações finais

| Item | Pedido | Resultado |
|---|---|---|
| Duração | 10 a 15 min | 10min48s (647,7 s) |
| Vídeo | 1920×1080, 30 fps, H.264 | 1920×1080, 30/1, h264 |
| Áudio | AAC estéreo 48 kHz | aac, 2 canais, 48000 Hz |
| Volume | cerca de -14 LUFS | -14,6 LUFS (pico real -0,9 dBFS); versão M&E -14,3 LUFS (pico -0,9 dBFS) |
| Versão só música e efeitos | sim | `out/..._musica_e_efeitos.mp4`, mesma duração |
| Legendas | .srt | 144 legendas, última termina em 10:46 (antes do fim do vídeo) |
| Quadros pretos | nenhum fora das transições | nenhum trecho preto de 1,5 s ou mais |
| Decodificação | sem erros | `ffmpeg -v error` sem mensagens |
| Falas cortadas | nenhuma | cada cena dura pelo menos o fim da última fala + respiro |
| Enquadramento | mudar a cada 3 a 8 s | maior plano 15 s (créditos); fora eles, até 10,1 s (abertura, com movimento de câmera) |
| Regra nunca quebra | sim | tabela no fim do roteiro |
| Vozes | ElevenLabs, ou Piper/Faber sem chave | ElevenLabs (conector da conta, plano gratuito); ver `vozes.md` |
| Corpo inteiro | nada de personagem sem perna | câmera mostra o corpo todo ou deixa o personagem fora do quadro; conferido em quadros de todas as cenas |
| Cortes | sem plano picado | cortes com menos de 1,8 s entre si viram movimento suave de câmera |
