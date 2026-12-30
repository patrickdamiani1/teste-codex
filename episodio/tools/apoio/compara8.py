"""desenha os mesmos quadros do EP08 com o código da pasta dada (só leitura) e guarda em npz"""
import os, sys, time
os.environ.setdefault("LP_NUM_THREADS", "1"); raiz, saida = sys.argv[1:3]; sys.path[:0] = [raiz + "/blender", raiz + "/src", raiz + "/tools"]; os.chdir(raiz)
import numpy as np, cv2, glob, importlib
cv2.setNumThreads(1); import diretor as D
[importlib.import_module(os.path.splitext(os.path.basename(f))[0]) for f in sorted(glob.glob(raiz + "/blender/cenas8_*.py"))]
import palco, boneco; assert palco.__file__.startswith(raiz) and boneco.__file__.startswith(raiz), palco.__file__
N = sorted(D.CENA, key=lambda n: D.PLANO[n]["q0"]); F = D.Filme(640, 1); o = {}; t = time.time()
for n in [N[int(k * (len(N) - 1))] for k in (0.03, 0.27, 0.5, 0.74, 0.97)]:
    p = D.PLANO[n]; q = (p["q0"] + p["q1"]) // 2; o[n] = F.quadro(n, q).copy(); print(n, p["cen"], round(time.time() - t, 1), "s", flush=True)
np.savez(saida, **o)
