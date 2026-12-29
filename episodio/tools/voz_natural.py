"""Muda o tom de um personagem sem efeito metálico: a fala do dono do canal só fica um pouco mais aguda ou mais grave,
como numa fita tocada mais rápido ou mais devagar (reamostragem). Não refaz a voz, então ela não fica robótica.

Uso: python3 tools/voz_natural.py PASTA PERSONAGEM SEMITONS     (ex.: +3 mais agudo, -3 mais grave)
Usa sempre o WAV original (PASTA/original). Tião e narrador nunca passam por aqui.
"""
import sys, os, json, shutil, subprocess

d, quem, st = sys.argv[1], sys.argv[2], float(sys.argv[3])
os.makedirs(os.path.join(d, "original"), exist_ok=True)
for k, nome in json.load(open(os.path.join(d, "manifest.json"))).items():
    if k.split("|")[0] != quem:
        continue
    p, o = os.path.join(d, nome), os.path.join(d, "original", nome)
    if not os.path.exists(o):
        shutil.copy(p, o)
    taxa = round(48000 * 2 ** (st / 12))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", o, "-af", f"aresample=48000,asetrate={taxa},aresample=48000:filter_size=64",
                    "-ac", "1", "-c:a", "pcm_s16le", p], check=True)
    print(f"{st:+.1f} semitons  {k}")
