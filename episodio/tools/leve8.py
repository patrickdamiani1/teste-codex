"""Versão que cabe no chat (limite de 400 MiB): recomprime cada plano pronto, um por um, enquanto os outros ainda gravam.

  python3 tools/leve8.py faz [crf] [--fim]     pega planos prontos de build/ep8/clipes e grava em build/ep8/leve; pode ter vários ao mesmo tempo. --fim = para quando não houver mais nada pronto
  python3 tools/leve8.py soma                  mostra o tamanho que o episódio vai ter

Os planos são cortes de cena, então separar por plano não custa nada na imagem. stitchable=1 deixa os cabeçalhos iguais, para colar sem recomprimir.
"""
import glob, os, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.join(ROOT, "src")); CL, LV = (os.path.join(ROOT, "build", "ep8", d) for d in ("clipes", "leve")); LIMITE = 400 * 2 ** 20


def ajuste(crf):
    return ["-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", str(crf), "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", "-x264-params", "keyint=300:open-gop=0:threads=1:ref=4:stitchable=1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "30000"]


def ordem():
    import ep8_linha as LI
    return [(os.path.basename(f)[:-4], int(os.path.basename(f)[6:9]), 330) for f in sorted(glob.glob(CL + "/_abre_*.mp4"))] + [(p["id"], p["q0"], p["q1"] - p["q0"]) for p in LI.linha()[0] if p["q0"] >= 660]


def quadros(f):
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().strip(","))


def faz(crf=21.3, fim=False):
    os.makedirs(LV, exist_ok=True); L = ordem()
    while True:
        falta = 0
        for n, _, q in L:
            a, b, t = f"{CL}/{n}.mp4", f"{LV}/{n}.mp4", f"{LV}/{n}.trava"
            if os.path.exists(b) and os.path.exists(a) and os.path.getmtime(b) > os.path.getmtime(a):
                continue
            falta += 1
            if not os.path.exists(a) or not (n[0] == "_" or os.path.exists(a[:-4] + ".json")):
                continue
            try:
                os.close(os.open(t, os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                continue
            try:
                r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a, "-an", *ajuste(crf), "-f", "mp4", b + ".fazendo"]); assert r.returncode == 0 and quadros(b + ".fazendo") == q, n; os.replace(b + ".fazendo", b); print(time.strftime("%H:%M:%S"), n, f"{os.path.getsize(b) / os.path.getsize(a):.3f}", flush=True)
            finally:
                os.remove(t)
        if not falta or fim:
            return
        time.sleep(4)


def soma():
    L = ordem(); tem = [(n, q) for n, _, q in L if os.path.exists(f"{LV}/{n}.mp4")]; b = sum(os.path.getsize(f"{LV}/{n}.mp4") for n, _ in tem); q = sum(q for _, q in tem); prontos = [(n, q) for n, _, q in L if os.path.exists(f"{CL}/{n}.mp4")]; o = sum(os.path.getsize(f"{CL}/{n}.mp4") for n, _ in tem); r = b / max(1, o)
    tudo = sum(os.path.getsize(f"{CL}/{n}.mp4") for n, _ in prontos) * r; Q = sum(x[2] for x in L); qp = sum(q for _, q in prontos); est = tudo * Q / qp + 656 * 32000 + 9e5
    print(f"{len(tem)}/{len(L)} planos leves ({q} quadros), {b / 2 ** 20:.0f} MiB, razão {r:.3f}; episódio previsto {est / 2 ** 20:.0f} MiB de {LIMITE / 2 ** 20:.0f}")


if __name__ == "__main__":
    a = [x for x in sys.argv[2:] if not x.startswith("--")]
    faz(float(a[0]) if a else 21.3, "--fim" in sys.argv) if sys.argv[1] == "faz" else soma()
