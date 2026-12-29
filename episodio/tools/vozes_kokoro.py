"""Gera falas com o Kokoro (modelo aberto, licença Apache 2.0) para build/voz_kokoro/.

Uso (no ambiente com kokoro-onnx instalado):
  python tools/vozes_kokoro.py falas.json     # lista [[quem, texto], ...]
Modelos em build/kokoro/ (kokoro-v1.0.onnx e voices-v1.0.bin, do GitHub do kokoro-onnx).
Depois: VOZ_DIR=build/voz_kokoro python3 tools/previa_vozes.py ...
"""
import sys, os, json, hashlib, subprocess
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "build", "voz_kokoro")
os.makedirs(OUT, exist_ok=True)
K = Kokoro(os.path.join(ROOT, "build", "kokoro", "kokoro-v1.0.onnx"),
           os.path.join(ROOT, "build", "kokoro", "voices-v1.0.bin"))

# vozes: mistura de estilos do Kokoro + ajuste de tom (semitons, formantes preservados)
CAST = {
    "narrador": dict(mix={"pm_alex": 1.0}, speed=0.95, pitch=0.0),
    "tiao": dict(mix={"pf_dora": 0.6, "pm_alex": 0.4}, speed=1.05, pitch=6.0),
    "bia": dict(mix={"pf_dora": 0.6, "af_heart": 0.4}, speed=1.0, pitch=3.0),
    "cida": dict(mix={"pf_dora": 0.6, "ef_dora": 0.4}, speed=0.93, pitch=-2.0),
    "criancas": dict(mix={"pf_dora": 1.0}, speed=1.1, pitch=5.0),
}


# grafias só para a pronúncia do Kokoro (a fala no roteiro não muda)
PRONUNCIA = {"Tá. Tem pão na cozinha.": "Tá, tem pão na cozinha."}


def style(mix):
    return sum(K.get_voice_style(n) * w for n, w in mix.items())


def gen(who, text):
    c = CAST[who]
    a, sr = K.create(PRONUNCIA.get(text, text), voice=style(c["mix"]), speed=c["speed"], lang="pt-br")
    name = f"{who}_{hashlib.sha1(text.encode()).hexdigest()[:10]}.wav"
    raw = os.path.join(OUT, "raw_" + name)
    sf.write(raw, a, sr)
    af = ["aresample=48000"]
    if c["pitch"]:
        af.append(f"rubberband=pitch={2 ** (c['pitch'] / 12):.5f}:formant=preserved")
    af += ["silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04", "areverse",
           "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06", "areverse",
           "highpass=f=70", "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ",".join(af), "-ac", "1", "-ar", "48000",
                    os.path.join(OUT, name)], check=True)
    os.remove(raw)
    return name


if __name__ == "__main__":
    falas = json.load(open(sys.argv[1]))
    man_p = os.path.join(OUT, "manifest.json")
    man = json.load(open(man_p)) if os.path.exists(man_p) else {}
    for who, text in falas:
        man[f"{who}|{text}"] = gen(who, text)
        print(who, text)
    json.dump(man, open(man_p, "w"), ensure_ascii=False, indent=1)
