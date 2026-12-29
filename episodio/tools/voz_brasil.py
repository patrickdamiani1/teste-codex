"""Gera falas com o gerador feito só para português do Brasil (Chatterbox pt-BR, licença MIT), no jeito de uma gravação de referência.

Uso (ambiente do chatterbox): python tools/voz_brasil.py PASTA_MODELO PASTA_CODIGO SAIDA TRABALHO.json
  PASTA_MODELO = t3_pt_br.safetensors + s3gen_v3.safetensors + grapheme_mtl_merged_expanded_v1.json (Hugging Face: ResembleAI/Chatterbox-Multilingual-pt-br)
  PASTA_CODIGO = pasta "src" do repositório resemble-ai/chatterbox (a versão que conhece o modelo novo)
  TRABALHO.json = [[nome, texto, ref_do_jeito, ref_da_voz, exagero, cfg, temperatura, semente], ...]   (as duas referências podem ser a mesma)
"""
import glob, json, os, sys, time, warnings
warnings.filterwarnings("ignore")
mod, cod, sai, trab = sys.argv[1:5]
sys.path.insert(0, cod)
import torch, torchaudio as ta, librosa
from safetensors.torch import load_file
import chatterbox.mtl_tts as M
from chatterbox.models.t3.modules.t3_config import T3Config

torch.set_num_threads(int(os.environ.get("FIOS", 2)))
base = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--ResembleAI--chatterbox/snapshots/*/"))[0]
ve = M.VoiceEncoder(); ve.load_state_dict(torch.load(base + "ve.pt", map_location="cpu", weights_only=True)); ve.eval()
t3 = M.T3(T3Config.multilingual()); t3.load_state_dict(load_file(mod + "/t3_pt_br.safetensors")); t3.eval()
s3 = M.S3Gen(); s3.load_state_dict(load_file(mod + "/s3gen_v3.safetensors"), strict=False); s3.eval()
tk = M.MTLTokenizer(mod + "/grapheme_mtl_merged_expanded_v1.json")
m = M.ChatterboxMultilingualTTS(t3, s3, ve, tk, "cpu")
est = s3.flow.decoder.estimator; lento = est.forward


def rapido(*a, **k):                                         # só a etapa que vira som usa o acelerador da CPU
    with torch.autocast("cpu", dtype=torch.bfloat16):
        return lento(*a, **k).float()


est.forward = rapido
os.makedirs(sai, exist_ok=True); ant = None; C = {}
print("modelo pronto", flush=True)
for nome, texto, jeito, voz, ex, cfg, temp, sd in json.load(open(trab)):
    f = f"{sai}/{nome}__{os.path.basename(jeito)[:-4]}_{os.path.basename(voz)[:-4]}_{ex}_{cfg}_{temp}_{sd}.wav"
    if os.path.exists(f):
        continue
    if ant != (jeito, voz, ex):
        m.prepare_conditionals(jeito, exaggeration=ex)
        if voz != jeito:                                     # o jeito de falar vem de uma gravação e o som da voz vem de outra
            c = m.conds; m.prepare_conditionals(voz, exaggeration=ex); c.gen = m.conds.gen; m.conds = c
        ant = (jeito, voz, ex)
    t0 = time.time(); torch.manual_seed(sd)
    w = m.generate(texto, language_id="pt", exaggeration=ex, cfg_weight=cfg, temperature=temp)
    ta.save(f, w, m.sr); print(os.path.basename(f), round(w.shape[1] / m.sr, 2), "s em", round(time.time() - t0, 1), flush=True)
