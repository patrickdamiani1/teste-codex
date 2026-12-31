"""Monta o EP09: abertura aprovada (24,9 s, a imagem da prévia) + 130 planos, colados sem recomprimir a imagem, com o som final.

  python3 tools/monta9.py abre               grava a abertura no mesmo formato dos planos -> build/ep9/planos/_abre.mp4
  python3 tools/monta9.py junta [SAIDA]      cola tudo e põe o som -> SAIDA (padrão: out/ep09_e_se_voce_pudesse_respirar_debaixo_dagua.mp4)      [--parcial = só até o último plano pronto, para teste; --som=ARQ = outro som; --leve = usa os planos de tools/leve9.py]
"""
import ast, json, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.join(ROOT, "src"))
CL = os.path.join(ROOT, "build", "ep9", "planos"); FPS = 30; F9 = open(os.path.join(ROOT, "blender", "filma9.py")).read()
CRF = re.search(r'^CRF = .*?"([\d.]+)"', F9, re.M).group(1); X264 = ast.literal_eval(re.search(r"^X264 = (\[.*\])$", F9, re.M).group(1).replace("CRF", repr(CRF)))


def quadros(f):
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().strip(","))


def abre():
    f = os.path.join(CL, "_abre.mp4"); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", os.path.join(ROOT, "build", "ep9", "mudo.mp4"), "-an", *X264, "-f", "mp4", f + ".fazendo"], check=True); os.replace(f + ".fazendo", f); print(f, quadros(f), "quadros", f"{os.path.getsize(f) / 1e6:.1f} MB")


def junta(saida="out/ep09_e_se_voce_pudesse_respirar_debaixo_dagua.mp4", parcial=False, som="/dev/shm/som9/final.wav", leve=False):
    import ep9_linha as LI
    PL, _ = LI.linha(); q = PL[0]["q0"]; V = "/dev/shm/leve" if leve else CL; L = [os.path.join(V, "_abre.mp4")]; assert quadros(L[0]) == q, "abertura com outro tamanho"
    for p in PL:
        f = os.path.join(CL, p["id"] + ".mp4"); k = f[:-4] + ".json"
        if not (os.path.exists(f) and os.path.exists(k)):
            if parcial:
                break
            sys.exit("falta o plano " + p["id"])
        assert p["q0"] == q and json.load(open(k))["n"] == p["q1"] - p["q0"], p["id"]; q = p["q1"]; L.append(os.path.join(V, p["id"] + ".mp4"))
    t = "/dev/shm/som9/lista.txt"; open(t, "w").write("".join(f"file '{f}'\n" for f in L)); o = os.path.join(ROOT, saida) if not saida.startswith("/") else saida
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-i", som, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-video_track_timescale", "30000", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{q / FPS:.4f}", "-movflags", "+faststart", o], check=True)
    n = quadros(o); print(len(L), "pedaços;", n, "quadros de", q); assert n == q; print(o, f"{os.path.getsize(o) / 2 ** 20:.0f} MiB, {q / FPS:.2f} s")


if __name__ == "__main__":
    if sys.argv[1] == "abre":
        abre()
    else:
        junta(*[a for a in sys.argv[2:] if not a.startswith("--")], parcial="--parcial" in sys.argv, leve="--leve" in sys.argv, **({"som": s[0]} if (s := [a[6:] for a in sys.argv if a.startswith("--som=")]) else {}))
