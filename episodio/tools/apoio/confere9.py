"""confere o filme pronto: quadros, tempo, cores, erros, nitidez, quadros parados e trocas de plano"""
import subprocess, sys, json, numpy as np, cv2
sys.path[:0] = ["src"]
import ep9_previa as R
f = sys.argv[1]; j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f], capture_output=True, text=True).stdout)
for s in j["streams"]: print({k: s.get(k) for k in ("codec_name", "width", "height", "pix_fmt", "avg_frame_rate", "nb_frames", "duration", "color_space", "color_range", "sample_rate", "channels") if s.get(k)})
print("tempo", j["format"]["duration"], "tamanho", round(int(j["format"]["size"]) / 1e6, 1), "MB"); e = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-f", "null", "-"], capture_output=True, text=True).stderr; print("erros ao abrir:", e.strip() or "nenhum")
c = cv2.VideoCapture(f); q = 0; ant = None; par = []; pre = []; nit = {}; mud = []; fol = []; tro = []; ini = {p["q0"] for p in R.PLANOS}; plano = lambda q: next(p["id"] for p in R.PLANOS if p["q0"] <= q < p["q1"])
while True:
    ok, im = c.read()
    if not ok: break
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA)
    if q % 6 == 0: nit.setdefault(plano(q), []).append(cv2.Laplacian(g, cv2.CV_64F).var())
    if g.mean() < 6: pre.append(q)
    if ant is not None:
        d = float(np.abs(m.astype(int) - ant.astype(int)).mean()); mud.append(d)
        if d < 0.02: par.append(q)
        if d > 26 and q not in ini: print(f"mudança grande fora da troca de plano: quadro {q} ({plano(q)} {q / 30:.2f}s) {d:.0f}")
    if q in ini or q + 1 in ini or q == R.QUADROS - 1:
        t = m.copy(); cv2.putText(t, f"{plano(q)} {q / 30:.2f}s", (6, 18), 0, 0.5, (0, 0, 255), 1, cv2.LINE_AA); tro.append(t)
    if q % 21 == 10:
        t = m.copy(); cv2.putText(t, f"{q / 30:.2f}s", (6, 18), 0, 0.5, (0, 0, 255), 1, cv2.LINE_AA); fol.append(t)
    ant = m; q += 1
print("quadros", q, "esperado", R.QUADROS, "| parados:", par[:12], len(par), "| pretos:", pre); print("nitidez por plano:", {k: int(np.median(v)) for k, v in nit.items()})
for nome, L, col in (("trocas", tro, 4), ("filme", fol, 6)):
    while len(L) % col: L.append(np.zeros_like(L[0]))
    cv2.imwrite(f"build/ep9/ver/{nome}.jpg", np.vstack([np.hstack(L[i:i + col]) for i in range(0, len(L), col)]), [1, 88])
