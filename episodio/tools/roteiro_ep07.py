"""Escreve o roteiro completo do episódio 7 em roteiro_ep07.md a partir de src/seqs/ep7_roteiro.py."""
import os, sys, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [R + "/src", R]
import seqs.ep7_roteiro as e
from build import NAMES
s = """# EP07 · E se você fosse um super-herói?

**Ideia:** uma aranha brilhante morde o Tião, ele ganha poderes, solta teias e defende a cidade de um monstro de pedra que come prédios.
**Ensinamento:** herói é quem tenta ajudar, mesmo com medo. E às vezes quem parece malvado só está com fome.
**Bonequinho do Super Tião no like e no inscrever-se:** aos 2min18 e no final.
"""
for sid, tit, _ in e.CENAS:
    falas = e.FALAS[sid]
    s += f"\n## {tit}\n\n" + "\n".join(f"**{NAMES.get(w, w.upper())}:** {t}  " for w, t in falas) + "\n"
open(R + "/roteiro_ep07.md", "w").write(s)
