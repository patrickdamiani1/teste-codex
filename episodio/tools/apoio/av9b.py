"""confere cada tomada do EP09: diz o texto certo? é a voz das gravações? sobe e desce como a voz de verdade?   av9b.py texto|voz|tom [i/n]   (grava build/ep9/m_<modo>_<i>.json; quem lê junta todos)"""
import glob, json, os, re, sys, subprocess, difflib, unicodedata, numpy as np
A = sys.argv[1]; i, n = (int(v) for v in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/")); J = f"build/ep9/m_{A}_{i}.json"; TODOS = {}
for f in glob.glob(f"build/ep9/m_{A}_*.json"): TODOS.update(json.load(open(f)))
D = json.load(open(J)) if os.path.exists(J) else {}; P = [p for p in sorted(glob.glob("build/ep9/t9/*.wav")) if p not in TODOS][i::n]
L = lambda p, sr=16000: np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
K = lambda p: os.path.basename(p).split("__")[0]
sys.path.insert(0, "src"); from ep9_falas import TEXTO as TX
if A == "texto":
    from faster_whisper import WhisperModel
    N = lambda t: re.sub(r"[^\w ]", "", unicodedata.normalize("NFD", t.lower().replace("para o ", "pro ").replace("para a ", "pra ").replace("para ", "pra ")).encode("ascii", "ignore").decode()).strip(); m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1)
    for p in P:
        ws = [w for s in m.transcribe(L(p), language="pt", word_timestamps=True)[0] for w in s.words]; t = N("".join(w.word for w in ws)); D[p] = [round(difflib.SequenceMatcher(None, N(TX[K(p)]), t).ratio(), 2), round(ws[0].start, 2) if ws else 0, round(ws[-1].end, 2) if ws else 0, t, [[round(w.start, 2), round(w.end, 2), w.word] for w in ws]]; json.dump(D, open(J, "w"), ensure_ascii=False)
elif A == "voz":
    s = open("build/confere_voz.py").read(); exec(s[s.index("import sys"):s.index("U='/root")].replace("torch.set_num_threads(4)", "torch.set_num_threads(1)")); C = np.mean([e for j in range(1, 8) for e in pedacos(f"build/minha7/r{j}.wav", 5.0, 5)], 0); C /= np.linalg.norm(C)
    for p in P: e = E(fala(globals()["L"](p))); D[p] = [round(float(e @ C), 2)]
    json.dump(D, open(J, "w"))
else:
    sys.path.insert(0, "build"); from ritmo import mede
    for p in P: D[p] = {k: float(v) for k, v in mede(L(p).astype(float), len(re.findall("[aeiouáéíóúâêôãõà]+", TX[K(p)].lower()))).items()}
    json.dump(D, open(J, "w"))
print(A, len(P), "novas, total", len(TODOS) + len(P))
