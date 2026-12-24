"""Prévia comparativa de vozes: mesmos 3 trechos do EP01 com o conjunto de vozes de VOZ_DIR.

  VOZ_DIR=build/voz_kokoro python3 tools/previa_vozes.py "Opção B · Kokoro" out/previa_vozes_B_kokoro.mp4

Trechos: abertura (Narrador + Tião), quarto (Bia + Tião), feira (Tião + Dona Cida).
Falas que não estiverem em VOZ_DIR vêm das tomadas ElevenLabs (build/voz_el).
"""
import sys, os, subprocess, importlib
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import audio
from scene import FPS

label, out = sys.argv[1], os.path.abspath(sys.argv[2])
tag = os.path.splitext(os.path.basename(out))[0]
B = os.path.join(ROOT, "build", "previa_vozes", tag)
os.makedirs(B, exist_ok=True)


def find(S, who, text):
    for l in S.lines:
        if l["who"] == who and l["text"] == text:
            return l["t0"], l["t1"]
    raise KeyError(text)


SEGS = [
    ("teste:build", 1, None),
    ("c1_quarto:build", 1, (("bia", "Por que tem um despertador no teto?"), ("bia", "Tá. Tem pão na cozinha."), 0.9, 0.7)),
    ("c4_feira:build", 4, (("tiao", "Uma dúzia de laranja, por favor."), ("cida", "Rá! Quarenta anos de feira, meu filho."), 0.6, 0.9)),
]

parts = []
for i, (spec, ch, rng) in enumerate(SEGS):
    mod, fn = spec.split(":")
    S = getattr(importlib.import_module("seqs." + mod), fn)()
    if rng:
        a = find(S, *rng[0])[0] - rng[2]
        b = find(S, *rng[1])[1] + rng[3]
    else:
        a, b = 0.0, S.duration
    f0, f1 = int(round(a * FPS)), int(round(b * FPS))
    vid = os.path.join(B, f"v{i}.mp4")
    S.render(vid, frames=range(f0, f1))
    wav = os.path.join(B, f"a{i}_full.wav")
    audio.mix([dict(spec=spec, seq=S, offset=0.0, music_ch=ch)], S.duration, out_full=wav,
              out_me=os.path.join(B, f"a{i}_me.wav"))
    seg = os.path.join(B, f"s{i}.mp4")
    fade = (f1 - f0) / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-ss", f"{f0 / FPS:.3f}", "-t", f"{fade:.3f}", "-i", wav,
                    "-map", "0:v", "-map", "1:a", "-af", f"afade=t=in:d=0.15,afade=t=out:st={fade - 0.25:.3f}:d=0.25",
                    "-vf", f"fade=t=in:d=0.2,fade=t=out:st={fade - 0.2:.3f}:d=0.2",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "pcm_s16le", "-ar", "48000", seg],
                   check=True)
    parts.append(seg)

lst = os.path.join(B, "lista.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
cat = os.path.join(B, "cat.mkv")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cat], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cat, "-vn", os.path.join(B, "mix_raw.wav")], check=True)
audio.loudnorm(os.path.join(B, "mix_raw.wav"), os.path.join(B, "mix.wav"))
font = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")
txt = label.replace(":", "\\:")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cat, "-i", os.path.join(B, "mix.wav"), "-map", "0:v", "-map", "1:a",
                "-vf", f"drawtext=fontfile={font}:text='{txt}':x=40:y=34:fontsize=46:fontcolor=white:"
                       f"box=1:boxcolor=0x321A38CC:boxborderw=16",
                "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], check=True)
print(out)
