"""desenha alguns quadros e guarda (para comparar antes e depois) + tempo de cada um"""
import os, sys, time; os.environ.setdefault("LP_NUM_THREADS", "1"); sys.path.insert(0, "/home/user/teste-codex/episodio/blender")
import numpy as np
import filma9 as F9, diretor as D
F = F9.Z.Filme9b(1920, 2); sai = sys.argv[1]; os.makedirs(sai, exist_ok=True)
for n in sys.argv[2:]:
    p = D.PLANO[n]; q = p["q0"] + (p["q1"] - p["q0"]) * 2 // 5; F.quadro(n, q); r = []
    for i in (1, 2):
        t = time.process_time(); im = F.quadro(n, q + i); r.append(time.process_time() - t); np.save(f"{sai}/{n}_{i}.npy", np.asarray(im))
    print(n, p["cen"], " ".join(f"{v:.2f}" for v in r), flush=True)
