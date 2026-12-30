import sys, importlib.util
sys.path.insert(0, "/home/user/teste-codex/episodio/blender")
for f in sys.argv[1:]:
    n = f.split("/")[-1][:-3]; sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sys.modules[n] = m; sp.loader.exec_module(m); print("importou", n, flush=True)
