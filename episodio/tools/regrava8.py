"""Regrava poucos planos bem rápido: divide os quadros entre os processadores e cola os pedaços (ambiente bpy, a partir de episodio/).

  python tools/regrava8.py i5 i7        grava, cola e deixa em build/ep8/clipes no mesmo formato de blender/filma8.py
"""
import json, os, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.join(ROOT, "blender"))


def pedaco(itens):
    import filma8 as f
    F = f.D.Filme()
    for a in itens:
        n, x, y = a.split(":"); q0 = f.D.PLANO[n]["q0"]; t = os.path.join(f.CL, f"_{n}_{int(x):04d}.parte"); p = f.codifica(t, F.P.W, F.P.H)
        for k in range(int(x), int(y)):
            p.stdin.write(F.quadro(n, q0 + k).tobytes())
        p.stdin.close(); assert p.wait() == 0, a


def tudo(ids, nucleos=4):
    import filma8 as f
    Q = [(n, k) for n in ids for k in range(f.D.PLANO[n]["q1"] - f.D.PLANO[n]["q0"])]; t0 = time.time(); P = []; partes = {n: [] for n in ids}
    for i in range(nucleos):
        b = Q[len(Q) * i // nucleos:len(Q) * (i + 1) // nucleos]; it = []
        for n in ids:
            k = [x for m, x in b if m == n]
            if k:
                it.append(f"{n}:{k[0]}:{k[-1] + 1}"); partes[n].append((k[0], len(k)))
        P.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), "--pedaco", *it]))
    assert all(p.wait() == 0 for p in P)
    for n in ids:
        L = [os.path.join(f.CL, f"_{n}_{a:04d}.parte") for a, _ in sorted(partes[n])]; t = os.path.join(f.CL, f"_{n}.txt"); open(t, "w").write("".join(f"file '{x}'\n" for x in L)); s = os.path.join(f.CL, n + ".fazendo")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-c", "copy", "-f", "mp4", s], check=True); m = f.marca(n)
        c = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", s], capture_output=True, text=True).stdout.strip().strip(",")); assert c == m["q1"] - m["q0"], (n, c)
        os.replace(s, os.path.join(f.CL, n + ".mp4")); json.dump(dict(m, seg=round(time.time() - t0, 1)), open(os.path.join(f.CL, n + ".json"), "w")); [os.remove(x) for x in L + [t]]; print(n, c, "quadros", flush=True)


if __name__ == "__main__":
    pedaco(sys.argv[2:]) if sys.argv[1] == "--pedaco" else tudo(sys.argv[1:])
