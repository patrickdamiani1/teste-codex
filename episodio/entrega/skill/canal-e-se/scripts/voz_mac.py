"""Fala os textos com a voz do dono do canal usando a placa de vídeo do Mac, um parágrafo de cada vez (VoxCPM2, licença Apache 2.0).

Uso: venvs/vox/bin/python voz_mac.py PASTA_DO_MODELO PASTA_DOS_EXEMPLOS SAIDA LISTA.json [mps|cpu]

  PASTA_DOS_EXEMPLOS = assets/voz desta skill (um som por jeito de falar e frases.json, com o texto exato de cada um)
  LISTA.json = [[nome, texto, jeito, cfg, passos, semente], ...]     receita aprovada: cfg 2.0, passos 10, sementes 1 e 2

Os arquivos saem com o mesmo nome que tools/voz_minha.py usa, então tools/corta_bloco.py funciona igual. O que já existe é pulado.
A voz é de uma pessoa de verdade, que autorizou o uso nos vídeos deste canal: não use para outra coisa.
"""
import json, os, sys, time


def main():
    modelo, voz, saida, lista = sys.argv[1:5]; placa = sys.argv[5] if len(sys.argv) > 5 else "mps"
    os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")                    # o que a placa não souber fazer, o processador faz
    import numpy as np, soundfile as sf, torch
    from voxcpm import VoxCPM
    dito = json.load(open(os.path.join(voz, "frases.json"), encoding="utf-8")); os.makedirs(saida, exist_ok=True)
    trabalho = [q for q in json.load(open(lista, encoding="utf-8")) if not os.path.exists(arquivo(saida, q))]
    falta = sorted({q[2] for q in trabalho} - set(dito)); assert not falta, f"jeito sem texto em frases.json: {falta}"
    t0 = time.time(); m = VoxCPM(modelo, enable_denoiser=False, optimize=False, device=placa); sr = m.tts_model.sample_rate; print(f"modelo pronto em {time.time() - t0:.0f} s, placa: {placa}", flush=True)
    for i, q in enumerate(trabalho, 1):
        nome, texto, jeito, cfg, passos, semente = q; torch.manual_seed(semente); np.random.seed(semente); t0 = time.time(); ex = som(voz, jeito)
        w = m.generate(text=texto, prompt_wav_path=ex, prompt_text=dito[jeito], reference_wav_path=ex, cfg_value=cfg, inference_timesteps=passos, normalize=False, denoise=False)
        f = arquivo(saida, q); sf.write(f + ".parte", np.asarray(w, "float32"), sr, format="WAV"); os.replace(f + ".parte", f); print(f"{i}/{len(trabalho)} {nome} ({jeito}): {len(w) / sr:.1f} s de voz em {time.time() - t0:.0f} s", flush=True)


def arquivo(saida, q):
    return os.path.join(saida, f"{q[0]}__{q[2]}_{q[3]}_{q[4]}_{q[5]}.wav")


def som(voz, jeito):
    for x in (".wav", ".flac"):
        if os.path.exists(os.path.join(voz, jeito + x)):
            return os.path.join(voz, jeito + x)
    raise SystemExit(f"não achei o exemplo {jeito} em {voz}")


if __name__ == "__main__":
    main()
