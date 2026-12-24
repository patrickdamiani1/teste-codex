"""Vozes do episódio.

Primeiro procura a fala em build/voz_el/manifest.json: tomadas da ElevenLabs geradas pelo
conector da conta do usuário e cortadas fala a fala por tools/el_split.py. Sem tomada
para a fala, usa a API da ElevenLabs se houver chave; senão Piper (voz Faber no narrador).

Cada fala vira um arquivo WAV próprio em build/voz/, nomeado pelo hash do texto
e da voz. Se o arquivo já existe, não é gerado de novo (economiza créditos).
A chave da ElevenLabs só é lida da variável de ambiente ELEVENLABS_API_KEY e
nunca é gravada em código, log ou arquivo.
"""
import os, json, hashlib, subprocess, wave, io
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "build", "voz")
VOICES_DIR = os.path.join(ROOT, "assets", "voices")
os.makedirs(CACHE, exist_ok=True)

# Elenco de vozes (Piper). Vozes pt_BR disponíveis no Piper são todas masculinas;
# as personagens usam pitch-shift com formantes deslocados (rubberband).
PIPER_CAST = {
    "narrador": dict(model="pt_BR-faber-medium", length=1.12, noise=0.6, pitch=0.0, tempo=1.0),
    "tiao": dict(model="pt_BR-cadu-medium", length=1.02, noise=0.7, pitch=4.0, tempo=1.0),
    "bia": dict(model="pt_BR-jeff-medium", length=1.0, noise=0.7, pitch=5.5, tempo=1.0),
    "cida": dict(model="pt_BR-edresson-low", length=1.1, noise=0.65, pitch=4.5, tempo=1.0),
    "criancas": dict(model="pt_BR-cadu-medium", length=0.95, noise=0.8, pitch=7.0, tempo=1.0),
}

# Preenchido apenas se ELEVENLABS_API_KEY existir: nome -> voice_id escolhido na conta.
ELEVEN_CAST_FILE = os.path.join(ROOT, "build", "elevenlabs_cast.json")

SR = 48000


def engine():
    return "elevenlabs" if os.environ.get("ELEVENLABS_API_KEY") else "piper"


def _hash(*parts):
    return hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:16]


def _read_wav(path):
    with wave.open(path) as w:
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
        return data, w.getframerate()


def _piper(who, text, out):
    c = PIPER_CAST[who]
    raw = out + ".raw.wav"
    model = os.path.join(VOICES_DIR, c["model"] + ".onnx")
    subprocess.run(["piper", "-m", model, "-f", raw, "--length-scale", str(c["length"]),
                    "--noise-scale", str(c["noise"]), "--sentence-silence", "0.15"],
                   input=text.encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    af = [f"aresample={SR}"]
    if c["pitch"]:
        af.append(f"rubberband=pitch={2 ** (c['pitch'] / 12):.5f}:formant=shifted:tempo={c['tempo']}")
    # corta silêncio das pontas, deixa 40 ms
    af += ["silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04",
           "areverse", "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06", "areverse",
           "highpass=f=70", "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ",".join(af), "-ac", "1", "-ar", str(SR), out],
                   check=True)
    os.remove(raw)


def _eleven(who, text, out):
    import urllib.request
    cast = json.load(open(ELEVEN_CAST_FILE))
    vid = cast[who]["voice_id"]
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=pcm_44100",
        data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                         "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35}}).encode(),
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    pcm = urllib.request.urlopen(req).read()
    raw = out + ".pcm"
    open(raw, "wb").write(pcm)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "44100", "-ac", "1", "-i", raw,
                    "-af", f"aresample={SR}", out], check=True)
    os.remove(raw)


# Falas já geradas na ElevenLabs (pelo conector da conta), convertidas para WAV 48 kHz.
EL_DIR = os.path.join(ROOT, "build", "voz_el")
@__import__("functools").lru_cache(maxsize=None)
def risada(nome):
    """(áudio, energia a 100 quadros/s) de uma risada pronta em VOZ_DIR/risos (feita por tools/risadas.py)"""
    x, sr = _read_wav(os.path.join(os.environ["VOZ_DIR"], os.environ.get("RISOS", "risos"), nome + ".wav"))
    q = sr // 100
    e = np.sqrt((x[: len(x) // q * q].reshape(-1, q) ** 2).mean(1))
    e = np.convolve(e, np.ones(5) / 5, "same")
    return x, np.clip(e / (np.percentile(e, 95) + 1e-9), 0, 1)


# VOZ_DIR (opcional): pasta com outro manifest.json (ex.: vozes locais para prévias comparativas).
# As falas dessa pasta têm prioridade; as que faltarem vêm de build/voz_el.
VOZ_DIRS = ([os.path.abspath(os.environ["VOZ_DIR"])] if os.environ.get("VOZ_DIR") else []) + [EL_DIR]


def _manifest(d):
    try:
        return json.load(open(os.path.join(d, "manifest.json")))
    except (OSError, ValueError):
        return {}


def _el_lookup(who, text):
    for d in VOZ_DIRS:
        f = _manifest(d).get(f"{who}|{text}")
        if f:
            return os.path.join(d, f)
    return None


class Line:
    def __init__(self, who, text):
        self.who, self.text = who, text
        el = _el_lookup(who, text)
        if el:
            self.path = el
            self.key = "el_" + _hash(who, text, el)
            self.data, sr = _read_wav(self.path)
            self.dur = len(self.data) / sr
            self._env = None
            return
        if os.environ.get("RASCUNHO"):        # fala ainda não gravada: silêncio do tamanho dela
            self.path, self.key, self._env = "", "rascunho_" + _hash(who, text), None
            self.dur = 0.35 + len(text) / 16.5
            self.data = np.zeros(int(self.dur * 48000), np.float32)
            return
        eng = engine()
        params = PIPER_CAST.get(who) if eng == "piper" else who
        self.key = _hash(eng, who, text, json.dumps(params, sort_keys=True))
        self.path = os.path.join(CACHE, f"{who}_{self.key}.wav")
        if not os.path.exists(self.path):
            (_piper if eng == "piper" else _eleven)(who, text, self.path)
        self.data, sr = _read_wav(self.path)
        self.dur = len(self.data) / sr
        self._env = None

    def envelope(self, fps=100):
        """(abertura 0..1, vogal 'a'|'e'|'o') por quadro de 1/fps s, para sincronia labial."""
        if self._env is None:
            hop = SR // fps
            n = len(self.data) // hop + 1
            x = np.pad(self.data, (0, n * hop - len(self.data)))
            fr = x.reshape(n, hop)
            rms = np.sqrt((fr ** 2).mean(axis=1) + 1e-12)
            db = 20 * np.log10(rms + 1e-9)
            # abertura relativa ao volume da própria fala: a boca abre nas sílabas fortes e
            # fecha entre elas (com áudio alto, a escala absoluta deixava a boca travada aberta)
            ref = np.percentile(db[db > -60], 95) if (db > -60).any() else -20.0
            op = np.clip((db - (ref - 18)) / 20, 0, 1)
            k = np.array([0.25, 0.5, 0.25])
            op = np.convolve(op, k, mode="same")
            # mais movimento: realça a subida e descida de cada sílaba (~4-8 por segundo)
            slow = np.convolve(op, np.ones(15) / 15, mode="same")
            op = np.clip(op + 0.9 * (op - slow), 0, 1) * (op > 0.05)
            spec = np.abs(np.fft.rfft(fr * np.hanning(hop), axis=1))
            freqs = np.fft.rfftfreq(hop, 1 / SR)
            cen = (spec * freqs).sum(axis=1) / (spec.sum(axis=1) + 1e-9)
            vow = np.where(cen < 900, "o", np.where(cen > 1900, "e", "a"))
            self._env = (op, vow)
        return self._env


_lines = {}


def line(who, text):
    k = (who, text)
    if k not in _lines:
        _lines[k] = Line(who, text)
    return _lines[k]
