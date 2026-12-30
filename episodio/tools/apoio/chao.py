"""quanto barulho de fundo tem em cada gravação (nas pausas) comparado com a fala"""
import sys, glob, subprocess, numpy as np, os
def L(p, sr=24000): return np.frombuffer(subprocess.run(["ffmpeg","-nostdin","-v","error","-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32)
def mede(x, sr=24000):
    k = sr // 50; X = np.array([np.abs(np.fft.rfft(x[i:i+k*2]*np.hanning(k*2)))**2 for i in range(0, len(x)-2*k, k)]); f = np.fft.rfftfreq(2*k, 1/sr); e = 10*np.log10(X.sum(1)+1e-12); a, b = np.percentile(e, 95), np.percentile(e, 6); q = X[e <= np.percentile(e, 10)].mean(0); B = lambda lo, hi: 10*np.log10(q[(f>=lo)&(f<hi)].sum()+1e-12) - a; return a - b, B(60,300), B(300,3500), B(3500,11000)
for g in sys.argv[1:]:
    for p in sorted(glob.glob(g)):
        r = mede(L(p)); print(f"{os.path.basename(p)[:38]:38s} fala-fundo {r[0]:5.1f} dB | fundo grave {r[1]:6.1f} medio {r[2]:6.1f} agudo {r[3]:6.1f}")
