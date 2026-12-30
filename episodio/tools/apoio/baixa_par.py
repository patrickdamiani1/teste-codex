"""continua um download em várias conexões, gravando direto no lugar certo do arquivo.  uso: baixa_par.py url arquivo conexoes"""
import os, subprocess, sys, threading, time
u, f, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); h = subprocess.run(["curl", "-sSIL", "--max-time", "30", u], capture_output=True, text=True).stdout; T = [int(l.split(":")[1]) for l in h.splitlines() if l.lower().startswith("content-length")][-1]; a0 = os.path.getsize(f) if os.path.exists(f) else 0; print("tem", a0, "de", T, flush=True); fd = os.open(f, os.O_WRONLY | os.O_CREAT); P = 32 << 20; L = [(a, min(T, a + P)) for a in range(a0, T, P)]; tr = threading.Lock(); ruim = []
def vai():
    while True:
        with tr:
            if not L: return
            a, b = L.pop(0)
        for k in range(5):
            r = subprocess.run(["curl", "-sSL", "--fail", "--max-time", "120", "-r", f"{a}-{b - 1}", u], capture_output=True)
            if r.returncode == 0 and len(r.stdout) == b - a: os.pwrite(fd, r.stdout, a); break
            time.sleep(1)
        else: ruim.append((a, b))
t0 = time.time(); H = [threading.Thread(target=vai) for _ in range(n)]; [t.start() for t in H]; [t.join() for t in H]; os.close(fd); print("fim", os.path.getsize(f) == T, "falhas", ruim, "em %.0f s" % (time.time() - t0), flush=True)
