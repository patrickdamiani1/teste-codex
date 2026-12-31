"""Escuta cada fala pronta sozinha, sem dizer antes o que era para ser ouvido, e compara com o texto. Palavra que não é entendida (ou som a mais) aparece aqui.

Uso: python tools/confere_falas.py TEXTOS.json SAIDA.json i/n ARQUIVO.wav...      (TEXTOS.json = {código: texto}; código = nome do arquivo até o @ ou o ponto)
"""
import difflib, json, os, sys
import numpy as np
sys.path[:0] = ["src", "tools"]
import limpa_fundo as LF
import corta_bloco as CB
from corta_bloco import limpo


CB.NUM.update({"100": "cem", "150": "cento e cinquenta", "350": "trezentos e cinquenta", "500": "quinhentos", "300": "trezentos", "1000": "mil", "1.000": "mil", "12": "doze", "60": "sessenta", "70": "setenta", "80": "oitenta", "90": "noventa", "4": "quatro", "6": "seis", "99": "noventa e nove", "999": "novecentos e noventa e nove", "99.999": "noventa e nove mil novecentos e noventa e nove", "99999": "noventa e nove mil novecentos e noventa e nove", "100.000": "cem mil", "60.000": "sessenta mil", "40.000": "quarenta mil", "90.000": "noventa mil", "2.000": "dois mil"})


def compara(texto, ws):
    """parte do texto que foi ouvida, sons a mais, e a confiança de cada palavra do texto"""
    P = texto.replace("...", "... ").split(); E, dono = "", []
    for i, w in enumerate(P): q = limpo(w); E += q; dono += [i] * len(q)
    H, pr = "", []
    for w, p in ws: q = limpo(w); H += q; pr += [p] * len(q)
    v = [[] for _ in P]; n = 0
    for m in difflib.SequenceMatcher(None, E, H, autojunk=False).get_matching_blocks():
        for d in range(m.size): v[dono[m.a + d]].append(pr[m.b + d]); n += 1
    return n / max(1, len(E)), max(0, len(H) - n), [(w, round(len(q) / max(1, dono.count(i)), 2), round(float(np.mean(q)) if q else 0.0, 2)) for i, (w, q) in enumerate(zip(P, v)) if dono.count(i)]


if __name__ == "__main__":
    from faster_whisper import WhisperModel
    TX, sai, (i, n), A = json.load(open(sys.argv[1])), sys.argv[2], map(int, sys.argv[3].split("/")), sorted(sys.argv[4:]); J = sai.replace(".json", f"_{i}.json"); O = json.load(open(J)) if os.path.exists(J) else {}; m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("FIOS", 1)))
    for p in A[i::n]:
        k = os.path.basename(p)[:-4]; c = k.split("@")[0]
        if k in O: continue
        x = LF.le(p); x = np.concatenate([np.zeros(9600), x, np.zeros(14400)]); y = x[:len(x) // 3 * 3].reshape(-1, 3).mean(1).astype(np.float32); y *= 0.1 / (np.sqrt((y[np.abs(y) > 0.1 * np.abs(y).max()] ** 2).mean()) + 1e-9)
        ws = [(w.word.strip(), w.probability) for s in m.transcribe(y, language="pt", word_timestamps=True, condition_on_previous_text=False, beam_size=3)[0] for w in s.words]; ok, extra, v = compara(TX[c], ws); O[k] = dict(ok=round(ok, 2), extra=extra, ouviu=" ".join(w for w, _ in ws), palavras=v); json.dump(O, open(J, "w"), ensure_ascii=False)
    print("pronto", len(O), flush=True)
