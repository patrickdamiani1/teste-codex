"""Monta out/previa_ep02.mp4 (cerca de 20 s). Uso: VOZ_DIR=build/voz_ep02_previa python3 tools/previa_ep02.py"""
import sys, os, subprocess
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
B = os.path.join(ROOT, "build")


def cena(fn):
    from seqs import ep2_previa
    getattr(ep2_previa, fn)().render(os.path.join(B, f"ep2_{fn}.mp4"))


if __name__ == "__main__":
    import audio
    from seqs import ep2_previa
    fns = ["build", "build_depois"]
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(cena, fns))
    items, off = [], 0.0
    for fn, ch in zip(fns, (7, 5)):
        S = getattr(ep2_previa, fn)()
        items.append(dict(spec=fn, seq=S, offset=off, music_ch=ch))
        off += S.duration
    audio.mix(items, off, out_full=B + "/e2_raw.wav", out_me=B + "/e2_me.wav")
    audio.loudnorm(B + "/e2_raw.wav", B + "/e2.wav")
    open(B + "/e2.txt", "w").write("".join(f"file 'ep2_{fn}.mp4'\n" for fn in fns))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", B + "/e2.txt", "-i", B + "/e2.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{off:.3f}",
                    "-movflags", "+faststart", os.path.join(ROOT, "out", "previa_ep02.mp4")], check=True)
    print(f"pronto {off:.1f}s")
