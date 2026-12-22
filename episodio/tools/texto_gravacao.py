"""Gera o texto de gravação do EP01 com as pausas reais do vídeo (tiradas da legenda)."""
import re, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = []
for b in open(f"{R}/out/tudo_que_o_tiao_solta_cai_pra_cima.srt", encoding="utf-8").read().strip().split("\n\n"):
    r = b.split("\n")
    a, z = [int(h) * 3600 + int(m) * 60 + int(s) + int(k) / 1000 for h, m, s, k in re.findall(r"(\d+):(\d+):(\d+),(\d+)", r[1])]
    m = re.match(r"(TIÃO|BIA|DONA CIDA|CRIANÇAS): (.*)", r[2])
    S.append((a, z - 0.25, *(m.groups() if m else ("NARRADOR", r[2]))))  # a legenda dura 0,25 s a mais que a fala
assert [s[0] for s in S] == sorted(s[0] for s in S) and len(S) == 144
CH = [("Abertura", 1, 14), ("Capítulo 1 · Nunca solte nada", 15, 27), ("Capítulo 2 · Chuva de cereal", 28, 38),
      ("Capítulo 3 · Lá fora não tem teto", 39, 57), ("Capítulo 4 · O que sobe, puxa", 58, 101),
      ("Capítulo 5 · A estrela", 102, 138), ("Cena final · Na manhã seguinte", 139, 144)]
D = {14: "percebendo o problema", 40: "com medo", 43: "decepcionadas", 67: "fazendo força", 69: "gritando", 74: "assustada",
     92: "triste", 120: "teve uma ideia", 121: "indignada", 130: "torcida, gravar 3 vezes", 138: "gritando", 144: "gritando"}
o = ["# EP01 · Texto para gravar · Tudo que o Tião Solta Cai pra Cima", "",
     "Todas as falas na ordem do episódio. A coluna Pausa diz quantos segundos ficar em silêncio depois da fala.", "",
     "## Como gravar", "", "- Um áudio por capítulo, em lugar silencioso, celular a um palmo da boca.",
     "- Não ler o número, o nome de quem fala, a pausa nem o que está entre parênteses.",
     "- A pausa não precisa ser exata: o ajuste fino é feito na edição. O importante é nunca emendar uma fala na outra.",
     "- Errou? Pausa e repete só aquela fala.", "- Nos gritos, afastar um pouco o celular.", ""]
chat = []
for t, a, b in CH:
    o += [f"## {t}", "", "| Nº | Quem fala | Fala | Pausa depois |", "|---|---|---|---|"]
    chat.append(f"\n**{t.upper()}**\n")
    for n in range(a, b + 1):
        _, z, w, x = S[n - 1]
        x += f" *({D[n]})*" if n in D else ""
        p = "fim do áudio" if n == b else f"{max(1, int(S[n][0] - z + 0.5))} s"
        o.append(f"| {n} | **{w}** | {x} | {p} |")
        chat.append(f"{n}. **{w.title()}:** {x} **[{p}]**")
    o.append("")
open(f"{R}/drive/04_Texto_para_Gravar_EP01.md", "w", encoding="utf-8").write("\n".join(o))
print("\n".join(chat))
