"""Escolhe a melhor tomada de cada fala, corta a sobra do fim e iguala o volume.

Uso: python3 tools/escolher_tomadas.py SAIDA PASTA1 [PASTA2 ...]
Cada pasta tem um manifest.json. A escolhida é a mais parecida com a voz de referência (semelhanca.json, se houver)
entre as que a transcrição (Whisper) confirma que dizem o texto certo.
"""
import sys, os, json, re, subprocess, difflib, unicodedata
import numpy as np
from faster_whisper import WhisperModel

out, dirs = sys.argv[1], sys.argv[2:]
os.makedirs(out, exist_ok=True)
W = WhisperModel("small", device="cpu", compute_type="int8")
sem_acento = lambda t: unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode()  # "quê" = "que"
norm = lambda t: re.sub(r"[^\w ]", "", sem_acento(t.lower().replace("-", ""))).strip()


def load(p, sr):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def fim(x, sr, palavra):
    """fim real da fala: último trecho com voz até 0,35 s depois da última palavra."""
    n = sr // 50
    db = np.array([20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) + 1e-6) for i in range(0, len(x), n)])
    lim = min(len(db), int((palavra + 0.35) * 50))
    voz = np.where(db[:lim] > np.percentile(db, 95) - 24)[0]
    return min(len(x), int((voz[-1] + 1) * n + 0.1 * sr))


falas, semel = {}, {}
for d in dirs:
    sp = os.path.join(d, "semelhanca.json")
    sims = json.load(open(sp)) if os.path.exists(sp) else {}
    for k, f in json.load(open(os.path.join(d, "manifest.json"))).items():
        semel[os.path.join(d, f)] = sims.get(k, 0)
        falas.setdefault(k, []).append(os.path.join(d, f))
man, ruins = {}, []
for k, ps in falas.items():
    alvo, best = norm(k.split("|", 1)[1]), None
    for p in ps:
        ws = [w for s in W.transcribe(load(p, 16000), language="pt", word_timestamps=True)[0] for w in s.words]
        txt = norm("".join(w.word for w in ws))
        nota = difflib.SequenceMatcher(None, alvo, txt).ratio() if ws else 0
        print(f"   {nota:.2f} sem={semel[p]:.2f} {os.path.dirname(p)} «{txt}»")
        rank = (min(nota, 0.95), semel[p])
        if best is None or rank > best[3]:
            best = (nota, p, ws[-1].end if ws else 99, rank)
    x = load(best[1], 48000)
    x = x[:fim(x, 48000, best[2])].copy()
    voz = np.abs(x) > np.abs(x).max() * 0.05
    x *= min(10 ** (-20 / 20) / np.sqrt((x[voz] ** 2).mean()), 0.89 / np.abs(x).max())
    f = int(0.06 * 48000)
    x[-f:] *= np.linspace(1, 0, f)
    name = os.path.basename(best[1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-c:a", "pcm_s16le",
                    os.path.join(out, name)], input=x.astype(np.float32).tobytes(), check=True)
    man[k] = name
    if best[0] < 0.9:
        ruins.append(k)
    print(f"{best[0]:.2f} {len(x) / 48000:.2f}s {k}", flush=True)
json.dump(man, open(os.path.join(out, "manifest.json"), "w"), ensure_ascii=False, indent=1)
print("REVISAR:", ruins)
