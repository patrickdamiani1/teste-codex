"""Gera falas com o Chatterbox Multilingual (clonagem de voz aberta, licença MIT) para build/voz_chatterbox/.

Cada personagem precisa de uma gravação de referência (10 a 30 s de fala limpa) em
build/referencias/<personagem>.wav. Só usar vozes de pessoas que autorizaram
(ou vozes sintéticas próprias): nunca vozes de terceiros.

Uso (no ambiente com chatterbox-tts instalado):
  python tools/vozes_chatterbox.py falas.json
"""
import sys, os, json, hashlib, subprocess
import torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REF = os.path.join(ROOT, "build", "referencias")
OUT = os.path.join(ROOT, "build", "voz_chatterbox")
os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)

# exaggeration: expressividade (0.5 neutro); cfg_weight: ritmo (mais baixo = mais solto)
CAST = {
    "narrador": dict(exaggeration=0.5, cfg_weight=0.5),
    "tiao": dict(exaggeration=0.7, cfg_weight=0.4),
    "bia": dict(exaggeration=0.45, cfg_weight=0.5),
    "cida": dict(exaggeration=0.65, cfg_weight=0.4),
    "criancas": dict(exaggeration=0.8, cfg_weight=0.4),
}

if __name__ == "__main__":
    falas = json.load(open(sys.argv[1]))
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    man_p = os.path.join(OUT, "manifest.json")
    man = json.load(open(man_p)) if os.path.exists(man_p) else {}
    for who, text in falas:
        torch.manual_seed(7)
        wav = model.generate(text, language_id="pt", audio_prompt_path=os.path.join(REF, f"{who}.wav"), **CAST[who])
        name = f"{who}_{hashlib.sha1(text.encode()).hexdigest()[:10]}.wav"
        raw = os.path.join(OUT, "raw_" + name)
        ta.save(raw, wav, model.sr)
        af = ["aresample=48000",
              "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04", "areverse",
              "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06", "areverse",
              "highpass=f=70", "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ",".join(af), "-ac", "1", "-ar", "48000",
                        os.path.join(OUT, name)], check=True)
        os.remove(raw)
        man[f"{who}|{text}"] = name
        json.dump(man, open(man_p, "w"), ensure_ascii=False, indent=1)
        print(who, text, flush=True)
