"""compara: gravação de verdade x voz antiga (t9) x voz nova (tv).  modo: praat | voz | texto"""
import sys, os, glob, json, subprocess, numpy as np, re, difflib, unicodedata
M = sys.argv[1]; os.chdir("/home/user/teste-codex/episodio"); sys.path.insert(0, "src"); from ep9_falas import TEXTO as TX
L = lambda p, sr=16000, a=None, d=None: np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a), "-t", str(d)] if a is not None else []) + ["-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
novos = sorted(glob.glob(sys.argv[2] if len(sys.argv) > 2 else "build/ep9/tv/*.wav")); cod = sorted({os.path.basename(p).split("__")[0] for p in novos}); velhos = [p for c in cod for p in sorted(glob.glob(f"build/ep9/t9/{c}__*.wav"))]
reais = [(f"build/minha7/r{r}.wav", a, 4.5) for r in (1, 2, 3, 4, 5, 6) for a in (5, 12, 19, 26, 33)]
if M == "praat":
    import parselmouth as pm; from parselmouth.praat import call
    def mede(x, sr=24000):
        s = pm.Sound(x.astype(float), sr); f = s.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=500, very_accurate=False).selected_array["frequency"]; v = f[f > 0]; st = 12 * np.log2(v / np.median(v)); pp = call(s, "To PointProcess (periodic, cc)", 75, 500); jit = call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3); shi = call([s, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6); h = s.to_harmonicity_cc(0.01, 75); hv = h.values[h.values > -100]; X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / sr); B = lambda a, b: 10 * np.log10(X[(fr >= a) & (fr < b)].sum() + 1e-12)
        d = np.abs(np.diff(st)); d = d[d < 3]; return dict(tom=np.median(v), sobe_desce=np.percentile(st, 95) - np.percentile(st, 5), micro=np.mean(d), jitter=100 * jit, shimmer=100 * shi, hnr=hv.mean(), agudo=B(6000, 11500) - B(200, 4000), medio=B(3000, 6000) - B(200, 3000))
    G = dict(real=[mede(L(p, 24000, a, d)) for p, a, d in reais], antiga=[mede(L(p, 24000)) for p in velhos], nova=[mede(L(p, 24000)) for p in novos])
    print(f"{'':8s}" + " ".join(f"{k:>11s}" for k in G["real"][0]))
    for g, v in ((g, v) for g, v in G.items() if v): print(f"{g:8s}" + " ".join(f"{np.median([x[k] for x in v]):11.2f}" for k in v[0]))
    print("espalha " + " ".join(f"{np.percentile([x[k] for x in G['real']], 20):5.2f}-{np.percentile([x[k] for x in G['real']], 80):5.2f}" for k in G["real"][0]))
    for p, x in zip(novos, G["nova"]): print(os.path.basename(p)[:34].ljust(34), {k: round(float(v), 2) for k, v in x.items()})
elif M == "voz":
    s = open("build/confere_voz.py").read(); exec(s[s.index("import sys"):s.index("U='/root")].replace("torch.set_num_threads(4)", "torch.set_num_threads(1)")); C = np.mean([e for j in range(1, 8) for e in pedacos(f"build/minha7/r{j}.wav", 5.0, 5)], 0); C /= np.linalg.norm(C); LL = lambda *a: np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a[1]), "-t", str(a[2])] if len(a) > 1 else []) + ["-i", a[0], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    n = lambda *a: float(E(fala(LL(*a))) @ C); R = [n(*x) for x in reais]; print("real   %.3f (de %.2f a %.2f)" % (np.median(R), min(R), max(R)))
    for g, v in ((g, v) for g, v in (("antiga", velhos), ("nova", novos)) if v): q = [n(p) for p in v]; print(f"{g:7s}%.3f" % np.median(q), {os.path.basename(p).split("_0.5")[0][:24] + p[-6:-4]: round(x, 2) for p, x in zip(v, q)})
else:
    from faster_whisper import WhisperModel; m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1); N = lambda t: re.sub(r"[^\w ]", "", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()).strip()
    for p in novos:
        t = "".join(x.text for x in m.transcribe(L(p), language="pt")[0]); c = os.path.basename(p).split("__")[0]; print(os.path.basename(p)[:36].ljust(36), round(difflib.SequenceMatcher(None, N(TX[c]), N(t)).ratio(), 2), t.strip())
