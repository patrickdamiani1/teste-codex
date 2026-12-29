"""Risadas humanas: recortes inteiros de gravações reais em domínio público (CC0, FSD50K/Freesound).

Uso (ambiente do chatterbox): python tools/risadas.py FONTES SAIDA [REF.wav]
Sem REF: a gravação real, só recortada e com o volume acertado, sem emenda nem efeito.
A do Roberto ainda passa por tools/risada_grave.py (ambiente do praat), com o mesmo tom das falas dele.
Com REF: a mesma risada real passada para o timbre da voz de REF (conversão de voz).
"""
import sys, os, numpy as np, librosa, soundfile as sf
ent, sai = sys.argv[1:3]
ref = sys.argv[3] if len(sys.argv) > 3 else None
SR = 48000
RISOS = {                                   # nome: (id no Freesound, início, fim)
    "davi": (434108, 2.0, 4.7), "davi_curta": (434108, 0.45, 1.5),
    "lara": (235101, 0.03, 2.35), "lara_curta": (235098, 0.0, 0.85),
    "tiao": (401214, 3.65, 6.3), "roberto": (154507, 0.04, 1.7), "luciana": (241539, 0.02, 0.8)}
os.makedirs(sai, exist_ok=True)
if ref:
    import torch
    from chatterbox.vc import ChatterboxVC
    torch.set_num_threads(4); torch.manual_seed(1)
    vc = ChatterboxVC.from_pretrained("cpu"); vc.set_target_voice(ref)
for nome, (i, a, b) in RISOS.items():
    x, _ = librosa.load(f"{ent}/{i}.wav", sr=SR, offset=a, duration=b - a)
    if ref:
        tmp = f"{sai}/_{nome}.wav"; sf.write(tmp, x / np.abs(x).max() * 0.8, SR)
        y = vc.generate(tmp).squeeze(0).numpy(); os.remove(tmp)
        x = librosa.resample(y, orig_sr=vc.sr, target_sr=SR)
    x = x * min(0.075 / np.sqrt((x ** 2).mean()), 0.85 / np.abs(x).max())
    k, f = 480, 7200                        # entra rápido e sai suave
    x[:k] *= np.linspace(0, 1, k); x[-f:] *= np.linspace(1, 0, f) ** 1.5
    sf.write(f"{sai}/{nome}.wav", x, SR, subtype="PCM_16")
    print(f"{nome}: {len(x) / SR:.2f}s rms={np.sqrt((x ** 2).mean()):.3f}", flush=True)
