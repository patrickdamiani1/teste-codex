import sys, glob, numpy as np
for f in sorted(glob.glob(sys.argv[1] + "/*.npy")):
    a, b = np.load(f).astype(int), np.load(f.replace(sys.argv[1], sys.argv[2])).astype(int); d = np.abs(a - b); print(f.split("/")[-1], a.shape, "maior diferença", d.max(), "pontos diferentes", int((d.max(-1) > 0).sum()))
