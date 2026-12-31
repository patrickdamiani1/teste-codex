"""Confere cada plano pronto do EP09, quadro por quadro: tamanho, quadro preto, imagem parada, salto e piscada.  python tools/apoio/confere_planos9.py [planos...]   (sem nome: todos os prontos que ainda não foram conferidos)"""
import glob, json, os, subprocess, sys
import numpy as np
W, H = 480, 270; P = "build/ep9/planos"; G = "/dev/shm/som9/confere_planos.json"; J = json.load(open(G)) if os.path.exists(G) else {}


def confere(n):
    f = f"{P}/{n}.mp4"; k = json.load(open(f[:-4] + ".json"))["n"]; r = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-i", f, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE); q = []; ant = None; A2 = None; d1, d2, me, cl = [], [], [], []
    while len(b := r.stdout.read(W * H * 3)) == W * H * 3:
        x = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16); me.append(float(x.mean())); cl.append(float((x.max(2) - x.min(2)).mean()))
        d1.append(float(np.abs(x - ant).mean()) if ant is not None else 0.0); d2.append(float(np.abs(x - A2).mean()) if A2 is not None else 0.0); A2, ant = ant, x
    e = r.stderr.read().decode().strip(); o = []; m = len(me)
    if m != k: o.append(f"tem {m} quadros, devia ter {k}")
    if e: o.append("erro: " + e[:80])
    if (z := [i for i, v in enumerate(me) if v < 6]): o.append(f"preto em {len(z)} quadros ({z[0] / 30:.2f}s)")
    s = 0
    for i in range(1, m):                                        # parado por 4 quadros ou mais
        s = s + 1 if d1[i] < 0.02 else 0
        if s == 4: o.append(f"parado perto de {i / 30:.2f}s")
    for i in range(1, m):
        if d1[i] > 30: o.append(f"salto {d1[i]:.0f} em {i / 30:.2f}s")
    for i in range(1, m - 1):                                     # quadro sozinho, diferente do de antes e do de depois
        if min(d1[i], d1[i + 1]) > 5 and d2[i + 1] < 0.35 * min(d1[i], d1[i + 1]): o.append(f"piscada em {i / 30:.2f}s ({d1[i]:.0f}/{d1[i + 1]:.0f}/{d2[i + 1]:.0f})")
    return dict(n=m, luz=round(float(np.mean(me)), 1), cor=round(float(np.mean(cl)), 1), mexe=round(float(np.mean(d1[1:])), 2), avisos=o, hora=os.path.getmtime(f))


if __name__ == "__main__":
    L = sys.argv[1:] or [n for n in (os.path.basename(f)[:-5] for f in sorted(glob.glob(P + "/*.json"))) if J.get(n, {}).get("hora") != os.path.getmtime(f"{P}/{n}.mp4")]
    for n in L:
        J[n] = confere(n); json.dump(J, open(G, "w"))
        if J[n]["avisos"]: print(n, J[n]["avisos"][:6], flush=True)
    print(len(L), "planos conferidos agora;", len(J), "ao todo;", sum(bool(v["avisos"]) for v in J.values()), "com aviso; menos coloridos:", sorted(((v["cor"], n) for n, v in J.items()))[:4])
