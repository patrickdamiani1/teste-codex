# Ferramentas de apoio

Programinhas pequenos usados para conferir e comparar durante a produção. Não entram no vídeo.
Alguns têm escrito dentro deles o caminho da pasta de rascunho da máquina antiga (`/tmp/claude-0/s/.../scratchpad`): troque pelo caminho da máquina nova.
As gravações de voz e os modelos não ficam no GitHub.

| Arquivo | Para que serve |
| :- | :- |
| `limpa_refs.py` | limpa uma das 7 gravações (tira o barulho de fundo) e grava em `build/minha7/limpa` |
| `refs2.py` | corta os trechos de referência de cada jeito de falar em `build/minha7/ref2` |
| `ouve_paragrafos.py` | ouve os parágrafos gravados e confere texto, ritmo e fundo |
| `compvoz.py`, `compara8.py`, `ritmo.py`, `ritmo.sh`, `chao.py` | comparam a voz feita com a voz verdadeira (tom, ritmo, barulho de fundo) |
| `amostra3.py`, `confere_voz.py` | montam e conferem uma amostra curta de voz |
| `confere9.py`, `ouve9.py`, `voz_fundo.py` | conferem o filme pronto (quadros, cores, falas, voz acima do fundo) |
| `borda.py` | procura rosto cortado na borda da tela, sem desenhar nada |
| `ve_el.py`, `ve_cen.py` | desenham um personagem ou um cenário para olhar |
| `igual.py`, `difere.py`, `perfil9.py`, `importa.py`, `av9b.py`, `escolhe9b.py`, `baixa_par.py` | testes de velocidade, de imagem igual, de escolha de fala e de download |
| `voz10/` | conferência das falas do EP10, na ordem: `ep10_passa4.sh` (corta, limpa, dá nota e escolhe), `ep10_sobe.py` (a voz sobe na pergunta?), `ep10_par.py` (escolhe por conversa), `ep10_outras.sh` + `ep10_ve.py` (escuta às cegas todas as tentativas de uma fala), `ep10_certo.sh` (cada palavra do texto está mesmo no som?), `ep10_fim.sh` + `ep10_conf.py` (escuta os arquivos prontos), `ep10_flac.py` (nomes, formato, folga e volume), `ep10_quem.py` (é a mesma voz?) |
