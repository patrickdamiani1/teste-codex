"""Renderiza a prévia de 10 s (src/seqs/teste.py) com áudio mixado a -14 LUFS."""
import sys, os, subprocess
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import audio
from seqs import teste
S = teste.build()
b = os.path.join(ROOT, "build", "teste")
os.makedirs(b, exist_ok=True)
vid = os.path.join(b, "video.mp4")
S.render(vid)
items = [dict(spec="teste:build", seq=S, offset=0.0, music_ch=1)]
audio.mix(items, S.duration, out_full=os.path.join(b, "mix_raw.wav"), out_me=os.path.join(b, "me_raw.wav"))
audio.loudnorm(os.path.join(b, "mix_raw.wav"), os.path.join(b, "mix.wav"))
out = os.path.join(ROOT, "out", "previa_10s_elevenlabs.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", os.path.join(b, "mix.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
                "-t", f"{S.duration:.3f}", out], check=True)
print(out, round(S.duration, 2))
