# Vozes

As vozes desta versão são da **ElevenLabs**, geradas pelo conector da ElevenLabs ligado à conta do usuário (plano gratuito). A chave da API não passou por este projeto: nada de chave no código, nos logs ou nos arquivos entregues. O Piper continua no código só como reserva para falas novas sem tomada da ElevenLabs.

| Papel | Voz ElevenLabs | Modelo | Observação |
|---|---|---|---|
| Narrador | Pedro (Expressive Brazilian Portuguese) | Eleven v3 | aprovada na prévia 2: mais aguda e mais natural que a primeira (Yuri) |
| Tião | Zel | Multilingual v2 | aprovada na prévia 1 |
| Bia | Bianca (Quirky and Animated) | Flash v2.5 | |
| Dona Cida | Lucinda (Earthy and Wise) | Flash v2.5 | |
| Crianças | Bianca, tom subido em 30% | Flash v2.5 | 3 falas curtas |

## Como foi feito

- Uma tomada longa por personagem, com todas as falas dele em ordem. Isso mantém a voz igual do começo ao fim e gasta menos créditos do que gerar fala por fala.
- `tools/el_split.py` corta cada tomada em um arquivo por fala:
  - Tião, Bia e Dona Cida: marcas de tempo por palavra que a própria ElevenLabs devolve.
  - Narrador (modelo v3, sem marcas de tempo): reconhecimento de fala local, palavra a palavra.
- Cada corte foi conferido com reconhecimento de fala: as 142 falas estão no lugar certo.
- A animação e a sincronia labial são recalculadas a partir da duração real de cada fala.

## Números

- 142 falas, 4.222 caracteres.
- Créditos gastos: cerca de 3.500 (o v3 custa 1 crédito por caractere, o Flash 0,5).
- Restam cerca de 170 créditos dos 10.000 do mês no plano gratuito. **Não dá para regenerar o episódio inteiro este mês.** Dá só para refazer algumas falas curtas.
