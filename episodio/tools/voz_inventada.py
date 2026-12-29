"""Cria uma voz do zero, só pela descrição (não é a voz de ninguém), e depois fala qualquer texto com ela.  Gerador: VoxCPM2 (licença Apache 2.0)

Uso: python tools/voz_inventada.py PASTA_MODELO SAIDA TRABALHO.json
  TRABALHO.json = [[nome, texto, voz_de_referencia_ou_null, texto_da_referencia_ou_null, cfg, passos, semente], ...]
  A descrição da voz ou do jeito vai entre parênteses no começo do texto: "(jovem, animado)Oi, tudo bem?"
"""
import json, os, sys, time, warnings
warnings.filterwarnings("ignore")
import torch, soundfile as sf
from voxcpm import VoxCPM

mod, sai, trab = sys.argv[1:4]
torch.set_num_threads(int(os.environ.get("FIOS", 2))); os.makedirs(sai, exist_ok=True)
for K in (torch.nn.Linear, torch.nn.Embedding):              # monta o modelo já no formato leve (metade da memória)
    def leve(self, *a, _i=K.__init__, **k):
        k.setdefault("dtype", torch.bfloat16); _i(self, *a, **k)
    K.__init__ = leve
t0 = time.time(); m = VoxCPM(mod, enable_denoiser=False, optimize=False, device="cpu"); sr = m.tts_model.sample_rate
print("modelo pronto em %.0f s" % (time.time() - t0), sr, flush=True)
for nome, texto, ref, dito, cfg, passos, sd in json.load(open(trab)):
    f = f"{sai}/{nome}_{sd}.wav"
    if os.path.exists(f):
        continue
    t0 = time.time(); torch.manual_seed(sd); k = {}
    if ref: k["reference_wav_path"] = ref
    if ref and dito: k.update(prompt_wav_path=ref, prompt_text=dito)
    w = m.generate(text=texto, cfg_value=cfg, inference_timesteps=passos, retry_badcase_max_times=1, **k)
    sf.write(f, w, sr); print(os.path.basename(f), round(len(w) / sr, 2), "s em", round(time.time() - t0, 1), flush=True)
