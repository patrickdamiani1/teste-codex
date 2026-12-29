"""Escreve o roteiro completo do episódio 5 em roteiro_ep05.md a partir de src/seqs/ep5_roteiro.py."""
import os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [R + "/src", R]
from seqs.ep5_roteiro import FALAS
from build import NAMES
T = dict(nasceu="O dia em que ele nasceu", carinho="Colo, chupeta e um segredo", um_ano="1 ano", mae_desconfia="A mãe desconfia", reflexo="3 anos: reflexo",
         esconde="4 anos: ouvido", equilibrio="5 anos: equilíbrio", corrida="6 anos: velocidade", almofada="7 anos: a almofada", forca="8 anos: força",
         inscritos="O peso dos inscritos", descanso="Regra número um", amigos="9 anos: os amigos", escola="10 anos: o armário da escola", sala="O assunto da escola",
         suspeita="Tem alguma coisa errada", caderno="O caderninho vermelho", segredo="O segredo da Vó Zefa", perigo="A prova final", abraco="Era a vez dele",
         final="A nova treinadora", recado="O recado")
s = """# EP05 · E se a sua avó estivesse te treinando há 10 anos sem você saber?

**Ideia:** a Vó Zefa treina o Tião desde bebê, com brincadeiras. Ele só descobre aos 10 anos, quando acha o caderninho.
**Ensinamento:** ser forte é ter coragem de ajudar, e quem ama a gente ensina todo dia, até sem avisar.
**Bonequinho do Tião no like e no inscrever-se:** perto dos 2 minutos e no final.
"""
for n, f in FALAS.items():
    s += f"\n## {T.get(n, n)}\n\n" + "\n".join(f"**{NAMES.get(w, w.upper()) if w != 'narr' else 'NARRADOR'}:** {t}  " for w, t in f) + "\n"
open(R + "/roteiro_ep05.md", "w").write(s)
