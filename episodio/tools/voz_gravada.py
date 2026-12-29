"""Põe no vídeo a gravação da própria pessoa lendo as falas do narrador: voz de verdade, sem voz de computador.

Uso: python3 tools/voz_gravada.py GRAVACAO PASTA_NOVA [PASTA_COM_AS_OUTRAS_VOZES]
Acha cada fala na gravação (Whisper; se a pessoa repetiu, fica a melhor leitura e, no empate, a última), tira o chiado,
corta, iguala o volume e encaixa no tempo da cena. As falas dos outros personagens vêm da terceira pasta.
"""
import sys, os, json, re, difflib, subprocess, unicodedata, shutil
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(ROOT, "src"))
from ep8_tempos import FALAS, INICIO, TOTAL
SR = 48000
LIMPA = "highpass=f=75,afftdn=nr=12:nf=-48:tn=1,acompressor=threshold=-26dB:ratio=2.4:attack=6:release=140:makeup=1"
norm = lambda t: re.sub(r"[^\w ]", "", unicodedata.normalize("NFD", t.lower().replace("para o ", "pro ")).encode("ascii", "ignore").decode()).strip()


def le(f, sr, af=None):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)


def grava(f, x):
    subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", f], stdin=subprocess.PIPE).communicate(np.clip(x, -1, 1).astype(np.float32).tobytes())


def palavras(f):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); return [w for s in m.transcribe(le(f, 16000).astype(np.float32), language="pt", word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]


def acha(W, frase):
    """trecho da gravação que mais parece com a frase"""
    n = len(norm(frase).split()); b = (0, 0, 0)
    for i in range(len(W)):
        for j in range(i + max(1, n - 2), min(len(W), i + n + 3) + 1):
            r = difflib.SequenceMatcher(None, norm(frase), norm("".join(w.word for w in W[i:j]))).ratio()
            if r >= b[0] + (0.0 if i > b[1] and r > 0.9 else 1e-9):
                b = (r, i, j)
    return b


def nivel(x, k):
    return 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-7)


def limite(d, abaixo):
    """abaixo disso é silêncio: leva em conta o barulho de fundo de quem gravou em casa"""
    alto, chao = np.percentile(d, 95), np.percentile(d, 8); return max(alto - abaixo, min(chao + 7, alto - 16))


def corta(x, W, i, j):
    """do começo do primeiro som até o fim do último, sem comer sílaba"""
    k = SR // 100; d = nivel(x, k); lim = limite(d, 34); ini, fim = int(W[i].start * 100), int(W[j - 1].end * 100); a0 = int(W[i - 1].end * 100) + 2 if i else 0; z0 = int(W[j].start * 100) - 2 if j < len(W) else len(d)
    a = min(max(ini, a0), len(d) - 1)
    while a < fim and d[a] < lim: a += 1
    while a > max(a0, ini - 35) and (d[a - 1] > lim or d[max(a0, a - 5):a].max(initial=-99) > lim): a -= 1
    z = min(fim, len(d) - 1)
    while z < min(z0, len(d) - 1, fim + 60) and (d[z] > lim or d[z:z + 6].max(initial=-99) > lim): z += 1
    return x[max(0, a - 3) * k:min(len(d), z + 5) * k].copy()


def encurta(x, sobra, lim, minimo=0.20):
    """tira um pouco do silêncio das pausas de dentro da fala (nunca da voz)"""
    k = SR // 100; d = nivel(x, k); q = d < lim; o, i, tirado = [], 0, 0.0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        p = x[i * k:j * k]; dur = (j - i) / 100
        if q[i] and 0 < i and j < len(q) and dur > minimo and tirado < sobra:
            t = min(dur - minimo, sobra - tirado); tirado += t; m = int(minimo / 2 * SR); m = max(m, int((dur - t) / 2 * SR)); a, b = p[:m].copy(), p[-m:].copy(); f = min(m, SR // 100); a[-f:] *= np.linspace(1, 0, f); b[:f] *= np.linspace(0, 1, f); p = np.r_[a[:-f], a[-f:] + b[:f], b[f:]]
        o.append(p); i = j
    return np.concatenate(o + [x[len(q) * k:]])


def main(grav, pasta, outras=None):
    os.makedirs(pasta, exist_ok=True); W = palavras(grav); print("ouvi:", "".join(w.word for w in W).strip()); x = le(grav, SR, LIMPA); lim = limite(nivel(x, SR // 100), 32); man = {}; ts = [INICIO[c] + d for c, d, _, _ in FALAS] + [TOTAL - 0.30]; ruim = 0
    for n, (c, d, quem, txt) in enumerate(FALAS):
        q = f"{quem}|{txt}"
        if quem != "narr":
            if outras:
                m = json.load(open(os.path.join(outras, "manifest.json"))); shutil.copy(os.path.join(outras, m[q]), os.path.join(pasta, m[q])); man[q] = m[q]
            continue
        r, i, j = acha(W, txt); cabe = ts[n + 1] - ts[n] - 0.04
        if r < 0.72:
            print(f"  NÃO ACHEI: {txt} (o mais parecido: {''.join(w.word for w in W[i:j])!r}, {r:.2f})"); ruim += 1; continue
        y = corta(x, W, i, j); orig = len(y) / SR
        if len(y) / SR > cabe: y = encurta(y, len(y) / SR - cabe, lim)
        v = np.abs(y) > np.abs(y).max() * 0.05; y *= min(10 ** (-20 / 20) / np.sqrt((y[v] ** 2).mean()), 0.89 / np.abs(y).max()); f = int(0.05 * SR); y[-f:] *= np.linspace(1, 0, f); y[:240] *= np.linspace(0, 1, 240); a = f"g{n}.wav"; grava(os.path.join(pasta, a), y); passo = 1.0
        if len(y) / SR > cabe:                     # ainda não coube: acelera um tiquinho, sem mudar o tom
            passo = min(1.14, len(y) / SR / cabe); t = os.path.join(pasta, "_t.wav"); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", os.path.join(pasta, a), "-af", f"rubberband=tempo={passo:.4f}:pitchq=quality:formant=preserved", "-ar", str(SR), "-c:a", "pcm_s16le", t], check=True); os.replace(t, os.path.join(pasta, a))
        fim = len(le(os.path.join(pasta, a), SR)) / SR; man[q] = a; print(f"  {r:.2f}  gravada {orig:.2f} s -> {fim:.2f} s (cabe {cabe:.2f}){'' if passo == 1 else f', {100 * passo - 100:.0f}% mais rápida'}{'   <-- NÃO COUBE' if fim > cabe + 0.03 else ''}  {txt}")
    json.dump(man, open(os.path.join(pasta, "manifest.json"), "w"), ensure_ascii=False, indent=1); print(len(man), "falas prontas em", pasta, f"({ruim} faltando)" if ruim else "")


if __name__ == "__main__":
    main(*sys.argv[1:4])
