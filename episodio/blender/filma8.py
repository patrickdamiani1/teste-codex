"""Grava os planos do EP08 (ambiente bpy, que tem o OpenGL).

  python blender/filma8.py folha SAIDA.jpg a1 a2:0.5 a3:0.2,0.8 ... [--res 960] [--col 4]   -> folha de conferência (hora em fração do plano)
  python blender/filma8.py tira SAIDA.jpg a1 [--n 12] [--res 640]                            -> um plano em vários momentos
  python blender/filma8.py grava a1 a2 ...                                                   -> grava já
  python blender/filma8.py fila                                                              -> trabalhador: grava o que estiver em build/ep8/fila.txt
"""
import glob, hashlib, importlib, json, os, subprocess, sys, time
os.environ.setdefault("LP_NUM_THREADS", "1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import cv2
import numpy as np
cv2.setNumThreads(1)
import diretor as D
CL = os.path.join(D.RAIZ, "build", "ep8", "clipes"); FILA = os.path.join(D.RAIZ, "build", "ep8", "fila.txt")
MODS = [os.path.splitext(os.path.basename(f))[0] for f in sorted(glob.glob(os.path.join(AQUI, "cenas8_*.py")))]
[importlib.import_module(m) for m in MODS]
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "60", "-bf", "2", "-x264-params", "open-gop=0:threads=1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "30000"]


def codifica(saida, w, h):
    return subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(D.FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", *X264, "-f", "mp4", saida], stdin=subprocess.PIPE)


def marca(n):
    p = D.PLANO[n]; import inspect; return dict(q0=p["q0"], q1=p["q1"], codigo=hashlib.sha1(inspect.getsource(D.CENA[n]).encode()).hexdigest()[:12])


def pronto(n):
    f = os.path.join(CL, n + ".json")
    if not (os.path.exists(f) and os.path.exists(os.path.join(CL, n + ".mp4"))):
        return False
    a, b = json.load(open(f)), marca(n); return a["q1"] - a["q0"] == b["q1"] - b["q0"] and a["q0"] == b["q0"] and a["codigo"] == b["codigo"]


def grava(F, n):
    p = D.PLANO[n]; os.makedirs(CL, exist_ok=True); tmp = os.path.join(CL, n + ".fazendo"); x = codifica(tmp, F.P.W, F.P.H); t0 = time.time(); m = marca(n)
    for q in range(p["q0"], p["q1"]):
        x.stdin.write(F.quadro(n, q).tobytes())
    x.stdin.close(); r = x.wait(); assert r == 0, n; os.replace(tmp, os.path.join(CL, n + ".mp4")); json.dump(dict(m, seg=round(time.time() - t0, 1)), open(os.path.join(CL, n + ".json"), "w")); k = p["q1"] - p["q0"]; print(f"{time.strftime('%H:%M:%S')} {n} {k} quadros {time.time() - t0:.0f} s ({(time.time() - t0) / k:.2f} por quadro)", flush=True)


def arg(n, d):
    return type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


def folha(F, itens, saida, col, larg):
    o = []
    for n, u in itens:
        p = D.PLANO[n]; q = p["q0"] + min(p["q1"] - p["q0"] - 1, int(u * (p["q1"] - p["q0"]))); t = time.time(); im = F.quadro(n, q)[..., ::-1]; im = cv2.resize(im, (larg, larg * 9 // 16), interpolation=cv2.INTER_AREA).copy(); cv2.putText(im, f"{n} {(q - p['q0']) / D.FPS:.1f}", (8, 24), 0, 0.7, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(im, f"{n} {(q - p['q0']) / D.FPS:.1f}", (8, 24), 0, 0.7, (255, 255, 255), 2, cv2.LINE_AA); o.append(im)
    while len(o) % col:
        o.append(np.zeros_like(o[0]))
    cv2.imwrite(saida, np.vstack([np.hstack(o[i:i + col]) for i in range(0, len(o), col)]), [1, 88])


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo in ("folha", "tira"):
        F = D.Filme(arg("--res", 960), arg("--ss", 1)); it = []; A_ = [a for i, a in enumerate(sys.argv[3:], 3) if not a.startswith("--") and not sys.argv[i - 1].startswith("--")]
        for a in A_:
            n, _, u = a.partition(":"); it += [(n, float(x)) for x in u.split(",")] if u else [(n, (i + 0.5) / arg("--n", 12)) for i in range(arg("--n", 12))] if modo == "tira" else [(n, 0.5)]
        folha(F, it, sys.argv[2], arg("--col", 4 if modo == "tira" else 3), arg("--larg", 480))
    elif modo == "grava":
        F = D.Filme(); [grava(F, n) for n in sys.argv[2:]]
    elif modo == "fila":
        F = D.Filme(); os.makedirs(CL, exist_ok=True); arqs = [os.path.join(AQUI, m + ".py") for m in MODS] + [os.path.join(AQUI, x) for x in ("diretor.py", "elenco8.py", "boneco.py", "palco.py", "filma8.py")] + [os.path.join(D.RAIZ, "build", "voz_ep08", x) for x in ("bocas.json", "palavras.json")] + [os.path.join(D.RAIZ, "src", "ep8_linha.py")]; quando = lambda: tuple(os.path.getmtime(a) for a in arqs if os.path.exists(a)) + (len(glob.glob(os.path.join(AQUI, "cenas8_*.py"))),); t0 = quando(); erros = set()
        while True:
            if quando() != t0:                                   # o código mudou: recomeça com o novo
                time.sleep(2); os.execv(sys.executable, [sys.executable] + sys.argv)
            L = [x for x in open(FILA).read().split() if x in D.CENA] if os.path.exists(FILA) else []; L = [n for n in L if n not in erros and not pronto(n)]; L.sort(key=lambda n: D.PLANO[n]["cen"] not in F.P.cen); fez = False
            for n in L:
                tr = os.path.join(CL, n + ".trava")
                try:
                    os.close(os.open(tr, os.O_CREAT | os.O_EXCL))
                except FileExistsError:
                    if time.time() - os.path.getmtime(tr) > 1800:
                        os.remove(tr)
                    continue
                try:
                    if not pronto(n):
                        grava(F, n); fez = True
                except Exception as x:
                    erros.add(n); print("ERRO", n, repr(x)[:300], flush=True)
                finally:
                    os.remove(tr)
                if fez:
                    break
            if not fez:
                if os.path.exists(FILA + ".fim"):
                    break
                time.sleep(4)
