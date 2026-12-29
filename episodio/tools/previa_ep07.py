"""Monta out/previa_ep07.mp4: o Super Tião contra o monstro de pedra.
Uso: VOZ_DIR=build/voz_ep07_previa python3 tools/previa_ep07.py [cenas 0 1 ... | som]
Com números, renderiza só essas cenas; com "som", mixa e junta o que já foi renderizado."""
import sys, os, subprocess
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
B = os.path.join(ROOT, "build")
from seqs.ep7_previa import CENAS

args = sys.argv[1:]
nums = [int(a) for a in args if a.isdigit()] or ([] if "som" in args else list(range(len(CENAS))))
for i in nums:
    CENAS[i]().render(os.path.join(B, f"ep7_{i}.mp4"))
    print("cena", i, "pronta", flush=True)
if "som" in args or not args:
    import audio
    items, off = [], 0.0
    for fn in CENAS:
        S = fn()
        items.append(dict(spec=fn.__name__, seq=S, offset=off, music_ch=9))     # violãozinho animado, na prévia inteira
        off += S.duration
    audio.mix(items, off, out_full=B + "/e7_raw.wav", out_me=B + "/e7_me.wav")
    audio.loudnorm(B + "/e7_raw.wav", B + "/e7.wav")
    open(B + "/e7.txt", "w").write("".join(f"file 'ep7_{i}.mp4'\n" for i in range(len(CENAS))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", B + "/e7.txt", "-i", B + "/e7.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{off:.3f}",
                    "-movflags", "+faststart", os.path.join(ROOT, "out", "previa_ep07.mp4")], check=True)
    print(f"pronto {off:.1f}s")
