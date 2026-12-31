"""Confere o EP09 montado.  python tools/apoio/confere_ep09.py FILME.mp4 [ficha|som|folhas i/n]
ficha  = tamanho, formato, número de quadros e erros ao abrir     som = volume, pico e se o som está no lugar certo (compara com o som original)     folhas i/n = folhas com um quadro a cada 1,5 s, com a hora"""
import json, os, subprocess, sys, wave
import numpy as np
sys.path[:0] = ["src", "tools"]; F = sys.argv[1]; O = "/dev/shm/som9"; QT = 18912


def ficha():
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", F], capture_output=True, text=True).stdout)
    for s in j["streams"]: print({k: s.get(k) for k in ("codec_name", "width", "height", "pix_fmt", "r_frame_rate", "nb_read_packets", "duration", "color_space", "color_range", "sample_rate", "channels") if s.get(k)})
    n = int(j["streams"][0]["nb_read_packets"]); print("tamanho %.1f MiB; tempo %s s; quadros %d de %d: %s" % (os.path.getsize(F) / 2 ** 20, j["format"]["duration"], n, QT, "certo" if n == QT else "ERRADO"))
    t = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", F], capture_output=True, text=True).stdout.split(); t = np.sort(np.array([float(x.strip(",")) for x in t])); d = np.diff(t); print("passo entre quadros: %.5f a %.5f s (certo: 0.03333)" % (d.min(), d.max()))


def som():
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", F, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(" ".join(x.strip() for x in r[r.rindex("Summary"):].splitlines() if any(k in x for k in ("I:", "LRA:", "Peak:"))))
    y = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", F, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", O + "/final.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    for t in (5, 150, 300, 450, 610):
        a, b = x[t * 16000:(t + 8) * 16000], y[t * 16000:(t + 8) * 16000]; c = np.fft.irfft(np.fft.rfft(b, 2 ** 18) * np.conj(np.fft.rfft(a, 2 ** 18))); k = int(c.argmax()); k = k - 2 ** 18 if k > 2 ** 17 else k; print("  aos %3d s: som deslocado %.1f ms" % (t, k / 16))


def folhas(q="0/1", passo=45, l=300, col=8, lin=9):
    import cv2; cv2.setNumThreads(1); i, n = map(int, q.split("/")); K = list(range(20, QT, passo)); P = [K[a:a + col * lin] for a in range(0, len(K), col * lin)]; h = l * 9 // 16
    for p, L in list(enumerate(P))[i::n]:
        a = max(0, L[0] / 30 - .001); r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-ss", f"{a:.4f}", "-i", F, "-vf", f"select='not(mod(n,{passo}))',scale={l}:{h}:flags=area", "-vsync", "0", "-frames:v", str(len(L)), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout; I = [m.copy() for m in np.frombuffer(r, np.uint8).reshape(-1, h, l, 3)]
        for k, m in zip(L, I):
            t = "%d:%04.1f" % (k // 1800, k % 1800 / 30); [cv2.putText(m, t, (5, 15), 0, 0.45, c, w, cv2.LINE_AA) for c, w in (((0, 0, 0), 3), ((255, 255, 255), 1))]
        while len(I) % col: I.append(np.zeros_like(I[0]))
        cv2.imwrite(f"{O}/folha_{p}.jpg", np.vstack([np.hstack(I[z:z + col]) for z in range(0, len(I), col)]), [1, 88]); print("folha", p, len(L), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[2]](*sys.argv[3:])
