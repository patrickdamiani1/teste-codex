"""Corta as tomadas longas do ElevenLabs (uma por personagem) em um WAV por fala.

Entrada: build/chunks.json (falas de cada tomada, na ordem), build/el_raw/<chunk>.mp3 e
<chunk>.times (inicio fim por fala, das marcas de tempo por palavra) ou <chunk>.words.json
(palavras reconhecidas localmente, para as tomadas sem marcas). Saida: build/voz_el/*.wav
e manifest.json ("quem|fala" -> arquivo), lido por src/voices.py.
"""
import json, os, re, subprocess, difflib
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "build", "el_raw"); OUT = os.path.join(ROOT, "build", "voz_el")
SR = 48000
KIDS_PITCH = 1.3

def load(path, pitch=None):
    af = ["-af", f"asetrate={int(SR*pitch)},aresample={SR},atempo={1/pitch:.4f}"] if pitch else []
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, *af, "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16)

def save(path, data):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())

NUM = {"1": "um", "2": "dois", "3": "tres", "5": "cinco", "8": "oito", "10": "dez", "12": "doze",
       "40": "quarenta"}
def norm(s):
    s = re.sub(r"[^0-9a-zà-ü]+", "", s.lower())
    s = NUM.get(s, s)
    return s.translate(str.maketrans("áàâãéêíóôõúüç", "aaaaeeiooouuc"))

def refine(audio, s, e):
    """Aproxima inicio e fim do primeiro e do ultimo trecho com voz dentro de [s, e]."""
    hop = int(0.01*SR); x = audio[int(s*SR):int(e*SR)].astype(np.float32)
    if len(x) < hop*3: return s, e
    rms = np.sqrt(np.mean(x[:len(x)//hop*hop].reshape(-1, hop)**2, axis=1))
    on = np.where(rms > max(300.0, rms.max()*0.06))[0]
    if not len(on): return s, e
    return s + on[0]*0.01, s + (on[-1]+1)*0.01

def times_from_words(lines, words):
    """Casa as palavras do roteiro com as reconhecidas e devolve (inicio, fim) por fala."""
    script = [(i, norm(w)) for i, l in enumerate(lines) for w in l.split() if norm(w)]
    asr = [norm(w[0]) for w in words]
    sm = difflib.SequenceMatcher(None, [s for _, s in script], asr, autojunk=False)
    at = [None]*len(script)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): at[a+k] = words[b+k]
    out = []
    for i in range(len(lines)):
        ws = [at[k] for k, (li, _) in enumerate(script) if li == i and at[k]]
        out.append((ws[0][1], ws[-1][2]) if ws else None)
    for i, t in enumerate(out):
        if t is None: raise SystemExit(f"sem alinhamento: {lines[i]!r}")
    return out

def main():
    chunks = json.load(open(os.path.join(ROOT, "build", "chunks.json")))
    falas = json.load(open(os.path.join(ROOT, "build", "falas.json")))
    who_of = {}
    for who, text in falas: who_of.setdefault(text, []).append(who)
    man_path = os.path.join(OUT, "manifest.json")
    man = json.load(open(man_path)) if os.path.exists(man_path) else {}
    os.makedirs(OUT, exist_ok=True)
    for name, lines in chunks.items():
        tf = os.path.join(RAW, name + ".times")
        if os.path.exists(tf):
            tt = [tuple(map(float, l.split())) for l in open(tf) if l.strip()]
        else:
            tt = times_from_words(lines, json.load(open(os.path.join(RAW, name + ".words.json"))))
        assert len(tt) == len(lines), (name, len(tt), len(lines))
        audio = load(os.path.join(RAW, name + ".mp3")); kids = None
        # ajusta o início e o fim pela energia, sem invadir a fala vizinha
        tt = [refine(audio,
                     max(0.0, s - 0.05, (tt[i-1][1] + 0.02) if i else 0.0),
                     min(e + 0.25, (tt[i+1][0] - 0.02) if i + 1 < len(tt) else e + 0.25))
              for i, (s, e) in enumerate(tt)]
        for i, (text, (s, e)) in enumerate(zip(lines, tt)):
            prev_e = tt[i-1][1] if i else 0.0
            next_s = tt[i+1][0] if i+1 < len(tt) else len(audio)/SR
            a = max(s - 0.06, (prev_e + s)/2); b = min(e + 0.15, (e + next_s)/2)
            whos = who_of.get(text, [])
            who = "criancas" if name.startswith("bia") and "criancas" in whos else (whos[0] if whos else None)
            if who is None: raise SystemExit(f"fala fora do roteiro: {text!r}")
            if b - a < 0.15: raise SystemExit(f"trecho curto demais: {name} {i+1} {text!r} {a:.2f}-{b:.2f}")
            seg = audio[int(a*SR):int(b*SR)]
            if who == "criancas":
                tmp = os.path.join(OUT, "_tmp.wav"); save(tmp, seg)
                seg = load(tmp, KIDS_PITCH); os.remove(tmp)
            if len(seg) < SR//10: raise SystemExit(f"vazio: {name} {i+1} {who} {a:.2f}-{b:.2f} len={len(audio)/SR:.2f}")
            fade = int(0.01*SR); seg = seg.astype(np.float32)
            seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
            fn = f"{name}_{i+1:02d}.wav"
            save(os.path.join(OUT, fn), seg.astype(np.int16))
            man[f"{who}|{text}"] = fn
    json.dump(man, open(man_path, "w"), ensure_ascii=False, indent=1)
    missing = [f"{w}|{t}" for w, t in falas if f"{w}|{t}" not in man]
    print(len(man), "falas no manifesto; faltando:", missing)

if __name__ == "__main__":
    main()
