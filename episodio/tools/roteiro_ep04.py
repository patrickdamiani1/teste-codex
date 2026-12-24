"""Escreve o roteiro completo em roteiro_ep04.md a partir de src/seqs/ep4_roteiro.py."""
import os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [R + "/src/seqs", R]
from ep4_roteiro import CENAS, Q
from build import NAMES
p = R + "/roteiro_ep04.md"
s = open(p).read().split("\n## EPISÓDIO COMPLETO")[0].rstrip()
s += "\n\n## EPISÓDIO COMPLETO (10 a 13 min)\n\nCartela depois da abertura: E SE VOCÊ FOSSE UM CACHORRO?\nO Tião pequeno bate no like e no inscrever-se no capítulo 7, quando o Seu Nilo traz o osso.\nO Tião passa a ouvir como um cachorro, mas continua com a aparência de sempre (sem orelhas).\n"
for _, t, f in CENAS:
    s += f"\n### {t}\n\n" + "\n".join(f"**{NAMES[Q[l[0]]]}:** {l[2:]}  " for l in f.strip().split("\n")) + "\n"
open(p, "w").write(s)
