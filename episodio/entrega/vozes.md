# Vozes

**A ElevenLabs não foi usada.** A variável `ELEVENLABS_API_KEY` não existe neste ambiente, e o acesso à api.elevenlabs.io é bloqueado pela rede. Como o prompt manda nesse caso, as vozes foram geradas com **Piper**, com a voz **Faber** no narrador.

| Papel | Voz Piper | Ajuste |
|---|---|---|
| Narrador | pt_BR-faber-medium | tom original, fala um pouco mais lenta |
| Tião | pt_BR-cadu-medium | +4 semitons |
| Bia | pt_BR-jeff-medium | +5,5 semitons |
| Dona Cida | pt_BR-edresson-low | +4,5 semitons |
| Crianças | pt_BR-cadu-medium | +7 semitons |

- 144 falas · 4.239 caracteres · 805 palavras (narrador 2.170, Bia 723, Dona Cida 744, Tião 562, crianças 40 caracteres).
- Cada fala é gerada uma vez e guardada em cache (`build/voz/`); só falas novas ou alteradas são geradas de novo.
- O ritmo médio fica em cerca de 77 palavras por minuto, abaixo das 130 de referência: o episódio é de comédia visual e as pausas para as ações ocupam esse espaço.
- Para trocar pela ElevenLabs depois: defina `ELEVENLABS_API_KEY`, libere api.elevenlabs.io e troque o gerador em `src/voices.py`. Todos os tempos da animação são recalculados a partir da duração real de cada áudio.
