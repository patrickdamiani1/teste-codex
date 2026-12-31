"""EP09 na versão que cabe no chat (limite de 400 MiB): recomprime cada plano pronto, um por um; pode rodar vários ao mesmo tempo.

  python3 tools/leve9.py faz [crf] [--fim]     planos prontos de build/ep9/planos -> /dev/shm/leve (na memória, porque o disco está cheio). --fim = para quando não houver mais nada pronto
  python3 tools/leve9.py soma                  mostra o tamanho que o episódio vai ter
  depois: python3 tools/monta9.py junta SAIDA --leve
"""
import glob, os, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "tools")]
from leve8 import ajuste, quadros
CL, LV, LIMITE = os.path.join(ROOT, "build", "ep9", "planos"), "/dev/shm/leve", 400 * 2 ** 20


def ordem():
    import ep9_linha as LI
    P = LI.linha()[0]; return [("_abre", P[0]["q0"])] + [(p["id"], p["q1"] - p["q0"]) for p in P]


def faz(crf=22.0, fim=False):
    os.makedirs(LV, exist_ok=True); L = ordem()
    while True:
        falta = 0
        for n, q in L:
            a, b, t = f"{CL}/{n}.mp4", f"{LV}/{n}.mp4", f"{LV}/{n}.trava"
            if os.path.exists(b) and os.path.exists(a) and os.path.getmtime(b) > os.path.getmtime(a):
                continue
            falta += 1
            if not os.path.exists(a) or not (n[0] == "_" or os.path.exists(a[:-4] + ".json")):
                continue
            try:
                os.close(os.open(t, os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                continue
            try:
                r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a, "-an", *ajuste(crf), "-f", "mp4", b + ".fazendo"]); assert r.returncode == 0 and quadros(b + ".fazendo") == q, n; os.replace(b + ".fazendo", b); print(time.strftime("%H:%M:%S"), n, f"{os.path.getsize(b) / os.path.getsize(a):.3f}", flush=True)
            finally:
                os.remove(t)
        if not falta or fim:
            return
        time.sleep(4)


def soma():
    L = ordem(); T = lambda d, n: os.path.getsize(f"{d}/{n}.mp4"); tem = [(n, q) for n, q in L if os.path.exists(f"{LV}/{n}.mp4")]; pr = [(n, q) for n, q in L if os.path.exists(f"{CL}/{n}.mp4")]; b = sum(T(LV, n) for n, _ in tem); r = b / max(1, sum(T(CL, n) for n, _ in tem)); Q = sum(q for _, q in L)
    est = sum(T(CL, n) for n, _ in pr) * r * Q / sum(q for _, q in pr) + Q / 30 * 32000 + 9e5; print(f"{len(tem)}/{len(L)} planos leves, {b / 2 ** 20:.0f} MiB, razão {r:.3f}; episódio previsto {est / 2 ** 20:.0f} MiB de {LIMITE / 2 ** 20:.0f}")


if __name__ == "__main__":
    a = [x for x in sys.argv[2:] if not x.startswith("--")]
    faz(float(a[0]) if a else 22.0, "--fim" in sys.argv) if sys.argv[1] == "faz" else soma()
