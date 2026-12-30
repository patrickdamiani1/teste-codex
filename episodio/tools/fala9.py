"""Medidas das falas do EP09 já com acabamento (build/voz_ep09):
  python3 tools/fala9.py bocas              -> build/voz_ep09/bocas.json    {código: [[abertura, largura], ...]} a 100 por segundo
  python3 tools/fala9.py palavras [i/n]     -> build/voz_ep09/palavras.json {código: [[começo, fim, palavra], ...]}
"""
import fcntl, json, os, sys, wave
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, "src")]
from ep9_falas import FALAS, TEXTO
D = os.path.join(R, "build", "voz_ep09")


def le(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return x, w.getframerate()


def boca(x, sr):
    """abertura (0 a 1) nas sílabas fortes e largura (0 = "o/u", 1 = "e/i"), 100 vezes por segundo"""
    h = sr // 100; n = len(x) // h + 1; f = np.pad(x, (0, n * h - len(x))).reshape(n, h); db = 20 * np.log10(np.sqrt((f ** 2).mean(1) + 1e-12) + 1e-9); ref = np.percentile(db[db > -60], 95) if (db > -60).any() else -20.0
    op = np.convolve(np.clip((db - (ref - 18)) / 20, 0, 1), [0.25, 0.5, 0.25], "same"); op = np.clip(op + 0.9 * (op - np.convolve(op, np.ones(15) / 15, "same")), 0, 1) * (op > 0.05)
    s = np.abs(np.fft.rfft(f * np.hanning(h), axis=1)); fr = np.fft.rfftfreq(h, 1 / sr); c = (s * fr).sum(1) / (s.sum(1) + 1e-9); v = np.where(c < 900, 0.0, np.where(c > 1900, 1.0, 0.5)); v = np.convolve(np.pad(v, 4, "edge"), np.ones(9) / 9, "valid"); return [[round(float(a), 3), round(float(b), 3)] for a, b in zip(op, v)]


def guarda(nome, novo):
    p = os.path.join(D, nome); t = open(p + ".tranca", "w"); fcntl.flock(t, fcntl.LOCK_EX); o = json.load(open(p)) if os.path.exists(p) else {}; o.update(novo); json.dump(o, open(p, "w"), ensure_ascii=False)


if __name__ == "__main__":
    modo = sys.argv[1]; i, n = (int(v) for v in sys.argv[2].split("/")) if len(sys.argv) > 2 and "/" in sys.argv[2] else (0, 1); so = [a for a in sys.argv[2:] if "/" not in a]; L = [c for c, *_ in FALAS if (not so or c in so)][i::n]
    if modo == "bocas":
        guarda("bocas.json", {c: boca(*le(os.path.join(D, c + ".wav"))) for c in L}); print("bocas:", len(L))
    else:
        from faster_whisper import WhisperModel
        m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1); o = {}
        for c in L:
            x, sr = le(os.path.join(D, c + ".wav")); y = np.interp(np.arange(int(len(x) * 16000 / sr)) * sr / 16000, np.arange(len(x)), np.convolve(x, np.ones(3) / 3, "same")).astype(np.float32); y = np.concatenate([np.zeros(3200, np.float32), y, np.zeros(4800, np.float32)])
            o[c] = [[round(max(0, w.start - 0.2), 2), round(max(0, w.end - 0.2), 2), w.word.strip()] for s in m.transcribe(y, language="pt", word_timestamps=True, initial_prompt=TEXTO[c])[0] for w in s.words]
        guarda("palavras.json", o); print("palavras:", len(L))
