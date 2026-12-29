"""Gera tomadas com a voz do canal em qualquer língua, no jeito (emoção) de cada gravação.

Uso (ambiente do chatterbox): python tools/voz_lingua.py LINGUA PASTA_REF PASTA_SAIDA TRABALHO.json
  LINGUA = "pt", "en"...   TRABALHO.json = [[nome, texto, jeito, exagero, cfg, temperatura, semente], ...]
cfg perto de 0 = menos sotaque da gravação original. As gravações ficam só em build/ (ignorada pelo git).
"""
import json, os, sys, time
import torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

lingua, refs, sai, trab = sys.argv[1:5]
os.makedirs(sai, exist_ok=True)
torch.set_num_threads(int(os.environ.get("FIOS", 2)))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
est = m.s3gen.flow.decoder.estimator
lento = est.forward


def rapido(*a, **k):                                         # só a etapa que vira som usa o acelerador da CPU
    with torch.autocast("cpu", dtype=torch.bfloat16):
        return lento(*a, **k).float()


est.forward = rapido
ant = None
for nome, texto, ref, ex, cfg, temp, sd in json.load(open(trab)):
    f = f"{sai}/{nome}__{ref}_{ex}_{cfg}_{temp}_{sd}.wav"
    if os.path.exists(f):
        continue
    if ant != (ref, ex):
        m.prepare_conditionals(f"{refs}/{ref}.wav", exaggeration=ex)
        ant = (ref, ex)
    t0 = time.time()
    torch.manual_seed(sd)
    w = m.generate(texto, language_id=lingua, exaggeration=ex, cfg_weight=cfg, temperature=temp)
    ta.save(f, w, m.sr)
    print(os.path.basename(f), round(w.shape[1] / m.sr, 2), "s em", round(time.time() - t0, 1), flush=True)
