"""onde vai o tempo de cada quadro (contas em Python x desenho)"""
import os, sys, time; os.environ.setdefault("LP_NUM_THREADS", "1"); sys.path.insert(0, "/home/user/teste-codex/episodio/blender")
import numpy as np
import filma9 as F9, palco as PL, mar9, diretor as D
T = {}
def mede(obj, nome, rot, gl=False):
    f = getattr(obj, nome)
    def g(*a, **k):
        t = time.process_time(); r = f(*a, **k)
        if gl: a[0].ctx.finish()
        T[rot] = T.get(rot, 0) + time.process_time() - t; return r
    setattr(obj, nome, g)
mede(PL.Palco, "_ator", "envia atores"); mede(PL.Palco, "_passe", "passe (cenario+bonecos+agua)", True); mede(mar9.PalcoMar, "depois_do_ceu", "  so a agua", True); mede(mar9.PalcoMar, "quadro", "palco inteiro"); mede(D.Quadro, "fim", "fim da cena (com palco)")
F = F9.Z.Filme9b(1920, 2)
for n in sys.argv[1:]:
    p = D.PLANO[n]; q = (p["q0"] + p["q1"]) // 2; F.quadro(n, q); T.clear(); t = time.process_time()
    for i in (1, 2, 3): F.quadro(n, q + i)
    tt = time.process_time() - t; x = {k: v / 3 for k, v in T.items()}; tt /= 3; x["cena em Python"] = tt - x["fim da cena (com palco)"]; x["acabamento 2D"] = x["fim da cena (com palco)"] - x["palco inteiro"]; x["reducao final + leitura"] = x["palco inteiro"] - x.get("passe (cenario+bonecos+agua)", 0) - x.get("envia atores", 0)
    print(n, p["cen"], f"total {tt:.2f} s |", " | ".join(f"{k.strip()} {v:.2f}" for k, v in sorted(x.items())), flush=True)
