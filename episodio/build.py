"""Monta o episódio inteiro.

  python3 build.py plan            # mostra duração de cada cena e total (gera vozes que faltam)
  python3 build.py render [ids]    # renderiza cenas (pula as que não mudaram: retomável)
  python3 build.py mix             # áudio: vozes + efeitos + trilha, -14 LUFS
  python3 build.py final           # concatena vídeo + áudio, legendas, versão M&E
  python3 build.py all
  EP=2 python3 build.py ...        # o mesmo, para o episódio 2
  --until SEGUNDOS  limita a montagem aos primeiros N segundos (revisão do primeiro minuto)
"""
import sys, os, json, time, importlib, subprocess, hashlib
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))
OUT = os.path.join(ROOT, "out")
SCENES = os.path.join(ROOT, "build", "cenas")
os.makedirs(OUT, exist_ok=True)
os.makedirs(SCENES, exist_ok=True)

# ordem do episódio: (módulo:função, capítulo da trilha)
ORDER = [
    ("c0_abertura:build", 0),
    ("c0_abertura:build_title", None),
    ("c1_quarto:build", 1),
    ("c2_cozinha:build", 2),
    ("c2_cozinha:build_sala", 2),
    ("c2_cozinha:build_porta", 2),
    ("c3_rua:build", 3),
    ("c4_feira:build", 4),
    ("c4_feira:build_tarde", 4),
    ("c4_feira:build_casa", 7),
    ("c4_feira:build_saida", 7),
    ("c5_praca:build", 5),
    ("c5_praca:build_climax", 6),
    ("c5_praca:build_final", 5),
    ("c5_praca:build_credits", None),
    ("c5_praca:build_pos", 2),
]

ORDER_EP02 = [
    ("ep2_a:build", 7),
    ("ep2_a:build_titulo", None),
    ("ep2_a:build_vila", 2),
    ("ep2_a:build_espelho", 7),
    ("ep2_a:build_medo", 7),
    ("ep2_a:build_limpa", 3),
    ("ep2_b:build_cafe", 3),
    ("ep2_b:build_viu", None),
    ("ep2_b:build_dino", 5),
    ("ep2_b:build_lara", 7),
    ("ep2_b:build_esconde", 2),
    ("ep2_b:build_conversa", 7),
    ("ep2_c:build_sol", 5),
    ("ep2_c:build_sozinho", 7),
    ("ep2_c:build_seis", 5),
    ("ep2_c:build_ajuda", None),
    ("ep2_c:build_creditos", None),
    ("ep2_c:build_pos", 2),
]

ORDER_EP03 = [
    ("ep3_a:build", 2),
    ("ep3_a:build_bola", 2),
    ("ep3_a:build_titulo", None),
    ("ep3_a:build_noticia", 2),
    ("ep3_a:build_avo", 7),
    ("ep3_a:build_segundo", 2),
    ("ep3_a:build_bolo", 2),
    ("ep3_b:build_cartaz", 3),
    ("ep3_b:build_sono", 2),
    ("ep3_b:build_balao", 3),
    ("ep3_b:build_passos", 7),
    ("ep3_c:build_sozinho", 5),
    ("ep3_c:build_show", 5),
    ("ep3_c:build_quebrou", 7),
    ("ep3_c:build_tia", 7),
    ("ep3_c:build_pode_ir", 5),
    ("ep3_c:build_onibus", 7),
    ("ep3_c:build_andou", 3),
    ("ep3_c:build_cartaz2", 3),
    ("ep3_c:build_volta", 5),
    ("ep3_c:build_creditos", None),
    ("ep3_c:build_pos", 2),
]

ORDER_EP04 = [
    ("ep4_a:build", 2),
    ("ep4_a:build_ceu", 6),
    ("ep4_a:build_titulo", None),
    ("ep4_a:build_turma", 2),
    ("ep4_a:build_caixa", 3),
    ("ep4_a:build_sala", 2),
    ("ep4_a:build_plano", 2),
    ("ep4_a:build_au", 7),
    ("ep4_a:build_teste", 5),
    ("ep4_a:build_susto", 7),
    ("ep4_a:build_estrela", 7),
    ("ep4_b:build_orelhas", 2),
    ("ep4_b:build_estouro", 7),
    ("ep4_b:build_portao", 6),
    ("ep4_b:build_busca", 3),
    ("ep4_b:build_achou", 7),
    ("ep4_b:build_nilo", 7),
    ("ep4_b:build_luzes", 5),
    ("ep4_b:build_manha", 2),
    ("ep4_b:build_recado", 7),
    ("ep4_b:build_creditos", None),
]

ORDER_EP05 = [(f"ep5_{m}:build_{n}", ch) for m, n, ch in (
    ("a", "nasceu", 7), ("a", "carinho", 7), ("a", "titulo", None), ("a", "um_ano", 2), ("a", "mae", 2), ("a", "reflexo", 4),
    ("a", "esconde", 1), ("a", "equilibrio", 3), ("a", "corrida", 4), ("a", "almofada", 2), ("b", "forca", 1), ("b", "inscritos", 2),
    ("b", "descanso", 7), ("b", "amigos", 3), ("b", "recreio", 7), ("b", "escola", 6), ("b", "sala", 2), ("b", "suspeita", 7),
    ("b", "caderno", 7), ("b", "segredo", 5), ("b", "perigo", 6), ("b", "abraco", 7), ("b", "final", 2), ("b", "recado", 5), ("b", "creditos", None))]

# EP06: a música de Natal (8) toca sem parar do primeiro ao último segundo, inclusive no título e nos créditos
ORDER_EP06 = [(f"ep6_{m}:build_{n}", 8) for m, nn in (
    ("a", "vila espera titulo chamine biscoitos enfeite pe escondido subida"),
    ("b", "fabrica doutora treino voo nevasca nilo rua amarela vermelha verde conta"),
    ("c", "carta davi despedida manha almoco recado creditos")) for n in nn.split()]

# EP07: musiquinha normal (9) do começo ao fim, nada de Natal
ORDER_EP07 = [(f"ep7_{m}:build_{n}", 9) for m, nn in (
    ("a", "voo bola picada titulo teto sofa teste roupa"),
    ("b", "ajuda gata cortina fome pessoas queda segura"),
    ("c", "peteleco terraco socos golpe bebe obra meia recado creditos")) for n in nn.split()]

# EP=2 python3 build.py ...  monta o episódio 2
NAME, TARGET = "tudo_que_o_tiao_solta_cai_pra_cima", 600.0
if os.environ.get("EP") == "2":
    ORDER, NAME, TARGET = ORDER_EP02, "ep02_no_corpo_de_um_pai_violento", 660.0
if os.environ.get("EP") == "3":
    ORDER, NAME, TARGET = ORDER_EP03, "ep03_parar_o_tempo", 660.0

if os.environ.get("EP") == "4":
    ORDER, NAME, TARGET = ORDER_EP04, "ep04_um_cachorro_na_virada", 660.0

if os.environ.get("EP") == "5":
    ORDER, NAME, TARGET = ORDER_EP05, "ep05_treinado_pela_minha_avo", 780.0

if os.environ.get("EP") == "6":
    ORDER, NAME, TARGET = ORDER_EP06, "ep06_o_ajudante_do_papai_noel", 780.0


if os.environ.get("EP") == "7":
    ORDER, NAME, TARGET = ORDER_EP07, "ep07_e_se_voce_fosse_um_super_heroi", 780.0


def load(spec):
    mod, fn = spec.split(":")
    try:
        m = importlib.import_module("seqs." + mod)
    except ModuleNotFoundError:
        return None
    if not hasattr(m, fn):
        return None
    return getattr(m, fn)()


def plan(verbose=True):
    items, off = [], 0.0
    for spec, ch in ORDER:
        S = load(spec)
        if S is None:
            continue
        items.append(dict(spec=spec, seq=S, offset=off, music_ch=ch))
        off += S.duration
    if verbose:
        for it in items:
            S = it["seq"]
            cuts = sorted(set(round(c, 2) for c in S.cuts if c < S.duration))
            gaps = [b - a for a, b in zip(cuts, cuts[1:] + [S.duration])]
            longest = max(gaps) if gaps else S.duration
            print(f"{it['offset']:7.2f}  {S.duration:6.2f}s  {S.sid:24s} planos={len(cuts):3d} maior_plano={longest:4.1f}s")
        print(f"TOTAL {off:.2f}s (alvo {TARGET}s, diferença {off - TARGET:+.2f}s)")
    return items, off


def scene_key(S):
    src = []
    for f in sorted(os.listdir(os.path.join(ROOT, "src"))) + ["seqs/" + x for x in sorted(os.listdir(os.path.join(ROOT, "src", "seqs")))]:
        p = os.path.join(ROOT, "src", f)
        if os.path.isfile(p) and p.endswith(".py"):
            src.append(open(p, "rb").read())
    h = hashlib.sha1(b"".join(src))
    h.update(S.signature().encode())
    h.update(S.sid.encode())
    return h.hexdigest()[:16]


def _render_one(spec):
    S = load(spec)
    out = os.path.join(SCENES, S.sid + ".mp4")
    key = scene_key(S)
    kf = out + ".key"
    if os.path.exists(out) and os.path.exists(kf) and open(kf).read() == key:
        return S.sid, "pulada (sem mudanças)", 0
    t = time.time()
    S.render(out + ".tmp.mp4")
    os.replace(out + ".tmp.mp4", out)
    open(kf, "w").write(key)
    return S.sid, f"renderizada em {time.time() - t:.0f}s", S.duration


def render(only=None, until=None, workers=int(os.environ.get("WORKERS", 4))):
    items, total = plan(verbose=False)
    specs = [it["spec"] for it in items if (not only or it["seq"].sid in only)
             and (until is None or it["offset"] < until)]
    with ProcessPoolExecutor(workers) as ex:
        for sid, msg, d in ex.map(_render_one, specs):
            print(f"  {sid}: {msg}", flush=True)


def fmt_srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


NAMES = {"narr": "NARRADOR", "monstro": "MONSTRO", "pedrinha": "PEDRINHA", "narrador": "NARRADOR", "tiao": "TIÃO", "bia": "BIA", "cida": "DONA CIDA", "criancas": "CRIANÇAS",
         "roberto": "ROBERTO", "luciana": "LUCIANA", "lara": "LARA", "davi": "DAVI",
         "joaozinho": "JOÃOZINHO", "pipoca": "PIPOCA", "trovao": "TROVÃO", "sardinha": "SARDINHA", "zebico": "ZÉ BICO",
         "lenta": "DONA LENTA", "nilo": "SEU NILO", "vo": "VÓ ZEFA", "mae": "MÃE", "tiaozinho": "TIÃO", "noel": "PAPAI NOEL", "duende": "PITOCO", "duenda": "NINA"}


def final(until=None):
    import audio
    items, total = plan(verbose=False)
    if until:
        items = [it for it in items if it["offset"] < until]
        total = items[-1]["offset"] + items[-1]["seq"].duration
    tag = "" if not until else f"_primeiros_{int(until)}s"
    # áudio
    raw = os.path.join(ROOT, "build", "mix_raw.wav")
    raw_me = os.path.join(ROOT, "build", "mix_me_raw.wav")
    audio.mix(items, total, out_full=raw, out_me=raw_me)
    full = os.path.join(ROOT, "build", "mix_full.wav")
    me = os.path.join(ROOT, "build", "mix_me.wav")
    m = audio.loudnorm(raw, full)
    audio.loudnorm(raw_me, me)
    for f in (full, me):  # segura os picos: o AAC passava de 0 dBTP
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f, "-af",
                        "aresample=192000,alimiter=limit=0.72:attack=2:release=60:level=disabled,aresample=48000", f + ".lim.wav"], check=True)
        os.replace(f + ".lim.wav", f)
    print("loudness medido antes:", m["input_i"], "LUFS")
    # vídeo: concatena cenas
    lst = os.path.join(ROOT, "build", "concat.txt")
    with open(lst, "w") as f:
        for it in items:
            f.write(f"file '{os.path.join(SCENES, it['seq'].sid + '.mp4')}'\n")
    video = os.path.join(ROOT, "build", "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video], check=True)
    name = NAME + tag
    for src, suffix in ((full, ""), (me, "_musica_e_efeitos")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", src, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                        "-movflags", "+faststart", "-t", f"{total:.3f}",
                        os.path.join(OUT, name + suffix + ".mp4")], check=True)
    # legendas
    n = 1
    with open(os.path.join(OUT, name + ".srt"), "w", encoding="utf-8") as f:
        for it in items:
            for ln in it["seq"].lines:
                a = it["offset"] + ln["t0"]
                b = it["offset"] + ln["t1"] + 0.25
                who = NAMES.get(ln["who"], ln["who"].upper())
                txt = ln["text"] if ln["who"] in ("narrador", "narr") else f"{who}: {ln['text']}"
                f.write(f"{n}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{txt}\n\n")
                n += 1
    # tempos e capítulos
    json.dump([dict(sid=it["seq"].sid, chapter=it["seq"].chapter, title=it["seq"].title, offset=round(it["offset"], 3),
                    duration=round(it["seq"].duration, 3)) for it in items],
              open(os.path.join(ROOT, "build", "timeline.json"), "w"), indent=1)
    print("pronto:", os.path.join(OUT, name + ".mp4"), f"{total:.2f}s")


if __name__ == "__main__":
    args = sys.argv[1:]
    until = None
    if "--until" in args:
        i = args.index("--until"); until = float(args[i + 1]); del args[i:i + 2]
    cmd = args[0] if args else "plan"
    if cmd == "plan":
        plan()
    elif cmd == "render":
        render(args[1:] or None, until)
    elif cmd == "final":
        final(until)
    elif cmd == "all":
        render(None, until)
        final(until)
