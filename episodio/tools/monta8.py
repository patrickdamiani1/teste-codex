"""Monta o EP08: abertura aprovada (22 s) + 163 planos, colados sem recomprimir a imagem, com o som final.

  python tools/monta8.py abre [de até]   grava um pedaço da abertura (quadros) no mesmo formato dos planos -> build/ep8/clipes/_abre_XXX.mp4   (ambiente bpy, tem o cv2)
  python tools/monta8.py junta [saida]   cola tudo e põe o som -> out/ep08.mp4        [--parcial = só até o último plano pronto, para teste; --leve = usa os planos de tools/leve8.py, que cabem no chat; --som=ARQ = outro som]
"""
import ast, glob, json, math, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "tools")]
CL = os.path.join(ROOT, "build", "ep8", "clipes"); X264 = ast.literal_eval(re.search(r"^X264 = (\[.*\])$", open(os.path.join(ROOT, "blender", "filma8.py")).read(), re.M).group(1)); FPS = 30


def abre(a, b):
    import numpy as np, cv2
    from previa_ep08 import acabamento
    from ep8_tempos import CENAS, DUR
    cv2.setNumThreads(1); w, h = 1920, 1080; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / math.sqrt(2); vin = (1 - 0.07 * np.clip((r - 0.45) / 0.55, 0, 1) ** 2)[..., None]
    qs = [os.path.join(ROOT, "build", "pov", "final4", c, f"{i:04d}.png") for c in CENAS for i in range(int(round(DUR[c] * FPS)))]; assert len(qs) == 660 and all(os.path.exists(q) for q in qs)
    f = os.path.join(CL, f"_abre_{a:03d}.mp4"); p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", *X264, "-f", "mp4", f + ".fazendo"], stdin=subprocess.PIPE)
    for k in range(a, b):
        p.stdin.write(acabamento(cv2.imread(qs[k]), k, 10 ** 6, vin)[..., ::-1].tobytes())      # sem a saída para o preto: o episódio continua
    p.stdin.close(); assert p.wait() == 0; os.replace(f + ".fazendo", f); print(f, b - a, "quadros")


def quadros(f):
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().strip(","))


def junta(saida="ep08.mp4", parcial=False, leve=False, som=None):
    import ep8_linha as LI
    PL, _ = LI.linha(); DE = os.path.join(ROOT, "build", "ep8", "leve") if leve else CL; ab = sorted(glob.glob(DE + "/_abre_*.mp4")); L, q = list(ab), 660; som = som or os.path.join(ROOT, "build", "ep8", "som", "final.wav")
    assert sum(quadros(f) for f in ab) == 660, "abertura incompleta"
    for p in PL:
        f = os.path.join(DE, p["id"] + ".mp4")
        if p["q0"] < 660:
            continue
        if not os.path.exists(f) or not os.path.exists(os.path.join(CL, p["id"] + ".json")):
            if parcial:
                break
            sys.exit("falta o plano " + p["id"])
        assert p["q0"] == q, p["id"]; q = p["q1"]; L.append(f)
    t = os.path.join(ROOT, "build", "ep8", "lista.txt"); open(t, "w").write("".join(f"file '{f}'\n" for f in L)); o = os.path.join(ROOT, "out", saida); m = os.path.join(ROOT, "build", "ep8", "mudo.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-c", "copy", "-video_track_timescale", "30000", m], check=True); n = quadros(m); print(len(L), "pedaços;", n, "quadros de", q); assert n == q
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", m, "-i", som, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{q / FPS:.4f}", "-movflags", "+faststart", o], check=True)
    print(o, f"{os.path.getsize(o) / 1e6:.0f} MB, {q / FPS:.2f} s")


if __name__ == "__main__":
    if sys.argv[1] == "abre":
        abre(*(int(x) for x in sys.argv[2:4])) if len(sys.argv) > 3 else abre(0, 660)
    else:
        junta(*[a for a in sys.argv[2:] if not a.startswith("--")], parcial="--parcial" in sys.argv, leve="--leve" in sys.argv, som=next((a[6:] for a in sys.argv if a.startswith("--som=")), None))
