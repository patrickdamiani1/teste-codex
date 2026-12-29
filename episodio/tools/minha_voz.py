"""Clona a voz do dono do canal (Chatterbox) sem nenhum efeito: a mesma voz para todos os personagens.

Uso (ambiente do chatterbox): python tools/minha_voz.py REF.wav SAIDA falas.json cfg exaggeration semente [semente...]
Cria SAIDA/s<semente>/ com os WAVs, o manifest.json e semelhanca.json (0 a 1, comparado com REF).
Depois: tools/escolher_tomadas.py fica com a melhor tomada de cada fala.
"""
import sys, os, json, hashlib
import numpy as np, torch, librosa, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ref, out, falas, cfg, ex = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])), float(sys.argv[4]), float(sys.argv[5])
# Como escrever para a voz clonada as falas que ela não lê bem (o texto do episódio não muda).
DIZER = {"TIÃÃÃO!": "Tião!", "Tiãããão!": "Tião!", "Ti-ão! Ti-ão! Ti-ão!": "Tião! Tião! Tião!", "Ahhh...": "Ah...",
         "A... a...": "Ah... ah...", "Mas por quê?!": "Mas... por quê?",
         "Aaah! O espelho fala!": "Ah! O espelho fala!", "Um múmia-ssauro!": "Um mumiassáuro!",
         "TIÃO, VOCÊ COMEU MEU PÃO?!": "Tião, você comeu meu pão?!",
         "Você dormiu o dia inteiro. E falou \"múmia-ssauro\" dormindo.": "Você dormiu o dia inteiro. E falou mumiassáuro dormindo."}
if os.path.exists("tools/dizer_ep06.json"):
    DIZER.update(json.load(open("tools/dizer_ep06.json")))
torch.set_num_threads(int(os.environ.get("FIOS") or os.cpu_count()))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
if os.environ.get("RAPIDO"):  # só a etapa que vira som usa o acelerador da CPU (bf16); a fala e o jeito de falar são os mesmos
    est = m.s3gen.flow.decoder.estimator
    lento = est.forward

    def rapido(*a, **k):
        with torch.autocast("cpu", dtype=torch.bfloat16):
            return lento(*a, **k).float()
    est.forward = rapido
emb = lambda x: m.ve.embeds_from_wavs([x], sample_rate=16000).mean(0)
E = emb(librosa.load(ref, sr=16000)[0])
m.prepare_conditionals(ref, exaggeration=ex)
for sd in sys.argv[6:]:
    d = os.path.join(out, "s" + sd)
    os.makedirs(d, exist_ok=True)
    ler = lambda f: json.load(open(os.path.join(d, f))) if os.path.exists(os.path.join(d, f)) else {}
    man, sim = ler("manifest.json"), ler("semelhanca.json")  # retoma de onde parou
    for who, text in falas:
        if f"{who}|{text}" in sim:
            continue
        torch.manual_seed(int(sd))
        wav = m.generate(DIZER.get(text, text), language_id="pt", exaggeration=ex, cfg_weight=cfg, temperature=float(os.environ.get("TEMP_VOZ", 0.7)))
        name = f"{who}_{hashlib.sha1(text.encode()).hexdigest()[:10]}.wav"
        ta.save(os.path.join(d, name), wav, m.sr)
        e = emb(librosa.effects.trim(librosa.resample(wav.squeeze().numpy(), orig_sr=m.sr, target_sr=16000), top_db=30)[0])
        k = f"{who}|{text}"
        man[k], sim[k] = name, float(E @ e / np.linalg.norm(E) / np.linalg.norm(e))
        json.dump(man, open(os.path.join(d, "manifest.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(sim, open(os.path.join(d, "semelhanca.json"), "w"), ensure_ascii=False, indent=1)
        print("FEITA", sd, round(sim[k], 3), k, flush=True)
