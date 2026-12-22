"""Gera falas com o Chatterbox Multilingual (clonagem de voz aberta, licença MIT) para build/voz_chatterbox/.

Cada personagem precisa de uma gravação de referência (10 a 30 s de fala limpa) em
build/referencias/<personagem>.wav. Só usar vozes de pessoas que autorizaram
(ou vozes sintéticas próprias): nunca vozes de terceiros.

Uso (no ambiente com chatterbox-tts instalado):
  python tools/vozes_chatterbox.py falas.json

Variáveis opcionais:
  REF_UNICA=arquivo.wav  usa uma só gravação para todos; o tom de cada personagem vem de PITCH
  SAIDA=pasta            pasta de saída (padrão build/voz_chatterbox)
  SEMENTE=n              outra tentativa da mesma fala (padrão 7)
  FIOS=n                 fios de CPU por processo (para dividir as falas em processos paralelos)
"""
import sys, os, json, hashlib, subprocess, fcntl
import torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REF = os.path.join(ROOT, "build", "referencias")
OUT = os.path.abspath(os.environ.get("SAIDA") or os.path.join(ROOT, "build", "voz_chatterbox"))
REF_UNICA = os.environ.get("REF_UNICA")
os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(int(os.environ.get("FIOS") or os.cpu_count() or 4))

# Semitons e velocidade por personagem quando todos saem da mesma gravação (REF_UNICA).
PITCH = {"narrador": (0, 1.0), "tiao": (4, 1.06), "bia": (2.5, 1.0), "cida": (-2, 0.96), "criancas": (6, 1.05)}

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
    for who, text in falas:
        torch.manual_seed(int(os.environ.get("SEMENTE") or 7))
        wav = model.generate(text, language_id="pt", audio_prompt_path=REF_UNICA or os.path.join(REF, f"{who}.wav"), **CAST[who])
        name = f"{who}_{hashlib.sha1(text.encode()).hexdigest()[:10]}.wav"
        raw = os.path.join(OUT, "raw_" + name)
        ta.save(raw, wav, model.sr)
        af = ["aresample=48000"]
        if REF_UNICA and PITCH[who] != (0, 1.0):
            st, tempo = PITCH[who]
            af.append(f"rubberband=pitch={2 ** (st / 12):.5f}:tempo={tempo}:formant=shifted")
        af += [
              "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04", "areverse",
              "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06", "areverse",
              "highpass=f=70", "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ",".join(af), "-ac", "1", "-ar", "48000",
                        os.path.join(OUT, name)], check=True)
        os.remove(raw)
        with open(man_p + ".lock", "w") as lk:  # vários processos podem escrever no mesmo manifest
            fcntl.flock(lk, fcntl.LOCK_EX)
            man = json.load(open(man_p)) if os.path.exists(man_p) else {}
            man[f"{who}|{text}"] = name
            with open(man_p, "w") as f:
                json.dump(man, f, ensure_ascii=False, indent=1)
        print(who, text, flush=True)
