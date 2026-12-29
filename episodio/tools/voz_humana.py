"""Grava as falas com a voz do dono do canal já no tom de cada personagem.

A referência (a gravação dele) é levada ao tom do personagem sem mudar a velocidade, e o modelo fala direto nesse tom.
Assim a fala não passa por efeito depois de pronta: mantém ritmo, pausas e respiros naturais.
Uso (ambiente do chatterbox): python tools/voz_humana.py REF.wav SAIDA falas.json semente
"""
import sys, os, json, hashlib, subprocess
import torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

TOM = {"bia": 2.5, "lara": 4, "davi": 5, "cida": 1.0, "monstro": -1.2, "pedrinha": 4, "mae_voce": 1.8}  # narrador, Tião e Seu Nilo: voz natural
ref, out, falas, sd = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])), int(sys.argv[4])
CFG, EX, TEMP = 0.3, float(os.environ.get("VIDA", 0.6)), 0.8          # VIDA maior = fala mais animada
torch.set_num_threads(int(os.environ.get("FIOS", 2)))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
est = m.s3gen.flow.decoder.estimator
lento = est.forward


def rapido(*a, **k):
    with torch.autocast("cpu", dtype=torch.bfloat16):
        return lento(*a, **k).float()


est.forward = rapido
os.makedirs(out, exist_ok=True)
mp = os.path.join(out, "manifest.json")
man = json.load(open(mp)) if os.path.exists(mp) else {}
atual = None
for who, text in sorted(falas, key=lambda f: TOM.get(f[0], 0)):
    k = f"{who}|{text}"
    if k in man:
        continue
    st = TOM.get(who, 0)
    if st != atual:
        r = ref
        if st:
            r = os.path.join(out, f"ref_{st:+.1f}.wav")
            p = 2 ** (st / 12)
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", ref, "-af",
                            f"aresample=48000,asetrate={round(48000 * p)},aresample=48000,atempo={1 / p:.5f}", r], check=True)
        m.prepare_conditionals(r, exaggeration=EX)
        atual = st
    torch.manual_seed(sd)
    wav = m.generate(text, language_id="pt", exaggeration=EX, cfg_weight=CFG, temperature=TEMP)
    man[k] = f"{who}_{hashlib.sha1(text.encode()).hexdigest()[:10]}.wav"
    ta.save(os.path.join(out, man[k]), wav, m.sr)
    json.dump(man, open(mp, "w"), ensure_ascii=False, indent=1)
    print("FEITA", round(wav.shape[1] / m.sr, 1), k, flush=True)
