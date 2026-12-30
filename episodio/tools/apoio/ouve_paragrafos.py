"""ouve os parágrafos de teste: texto, ritmo e fundo"""
import sys, glob, os, numpy as np, re; sys.path[:0] = ["tools", "src"]; import limpa_fundo as LF, corta_bloco as CB
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1); P = sorted(glob.glob(sys.argv[1])); i, n = map(int, sys.argv[2].split("/")); S = "/tmp/claude-0/s/729118619992/scratchpad/modelos/limpa"
for p in P[i::n]:
    x = LF.le(p); y, snr = LF.limpa(x, S); e = CB.energia(x); e2 = CB.energia(y); ws = [w for s in m.transcribe(x[:len(x)//3*3].reshape(-1,3).mean(1).astype(np.float32), language="pt", word_timestamps=True)[0] for w in s.words]; t = "".join(w.word for w in ws); q = e < np.percentile(e, 95) - 30; sil = len(re.findall("[aeiouáéíóúâêôãõà]+", t.lower())); r, k = [], None
    for j in range(len(q)):
        if q[j]: k = j if k is None else k
        elif k is not None:
            if j - k >= 9: r.append(j - k)
            k = None
    print(os.path.basename(p)[:30].ljust(30), f"{len(x)/48000:5.1f} s | {sil/((~q).sum()/100):.2f} sílabas/s falando, {sil/(len(x)/48000):.2f} no total | pausas {[round(v/100,2) for v in r]} | fundo {np.percentile(e,95)-np.percentile(e,6):.0f} -> {np.percentile(e2,95)-np.percentile(e2,6):.0f} dB | clareza {np.median(snr):.0f} |", t.strip(), flush=True)
