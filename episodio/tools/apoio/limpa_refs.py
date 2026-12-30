"""limpa uma das 7 gravações (0 a 6) e grava em build/minha7/limpa:  PASTA_MODELOS=... python tools/apoio/limpa_refs.py 0"""
import sys, json, numpy as np, os; sys.path.insert(0, "tools"); import limpa_fundo as LF
M = os.environ["PASTA_MODELOS"]; N = ['19','20','21','23','27','28','29']; os.makedirs("build/minha7/limpa", exist_ok=True); os.makedirs("build/minha7/ref2", exist_ok=True)
i = int(sys.argv[1]); x = LF.le(f"build/minha7/g{N[i]}.m4a"); r = LF.le(f"build/minha7/r{i+1}.wav")
from numpy.fft import rfft, irfft
n = 1 << 18; a, b = x[:n] - x[:n].mean(), r[:n] - r[:n].mean(); c = irfft(rfft(a, 2 * n) * np.conj(rfft(b, 2 * n))); d = int(np.argmax(c)); d = d - 2 * n if d > n else d
y, snr = LF.limpa(x, M + "/limpa"); LF.grava(f"build/minha7/limpa/r{i+1}.wav", y)
def esp(v):
    k = 960; q = np.array([np.abs(rfft(v[j:j+k*2]*np.hanning(k*2)))**2 for j in range(0, len(v)-2*k, k*2)]); e = q.sum(1); q = q[e > np.percentile(e, 60)].mean(0); f = np.fft.rfftfreq(2*k, 1/48000); return [10*np.log10(q[(f>=lo)&(f<hi)].sum()) for lo, hi in ((80,300),(300,1000),(1000,3000),(3000,6000),(6000,10000),(10000,16000))]
print(f"r{i+1} atraso {d} amostras | clareza original {np.percentile(snr,[10,50,90]).round(0)} | mudança na fala por faixa (dB)", np.round(np.array(esp(y)) - np.array(esp(x)), 1), flush=True)
