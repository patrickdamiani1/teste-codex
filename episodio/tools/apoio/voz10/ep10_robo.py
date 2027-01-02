"""aprende a diferença entre a voz de verdade e a voz que o dono achou robótica (EP08 e a primeira versão do EP09) e dá uma nota para cada janela.  cb: python ep10_robo.py treina MODELO | nota MODELO ENTRADA.npz SAIDA.json"""
import sys, numpy as np, json, pickle, warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler; from sklearn.pipeline import make_pipeline; from sklearn.ensemble import ExtraTreesClassifier; from sklearn.metrics import roc_auc_score
W = "/dev/shm/ep10/j/"; L = lambda n: (lambda d: (d["X"], d["G"], d["T"]))(np.load(W + n + ".npz"))
# so_mov: só o que muda no tempo (sem o timbre médio), para não julgar pelo microfone
MOV = np.r_[40:104]
if sys.argv[1] == "treina":
    R, Gr, _ = L("real"); A, Ga, _ = L("ep08"); B, Gb, _ = L("t9"); E, Ge, _ = L("ep09"); X = np.concatenate([R, A, B]); y = np.r_[np.ones(len(R)), np.zeros(len(A) + len(B))]; w = np.where(y > 0, 1 / len(R), 1 / (len(A) + len(B))); w *= len(w) / w.sum() ; G = np.concatenate([Gr, Ga, Gb]); f = np.array([hash(g) % 7 for g in G]); f[:len(Gr)] = [int(g[1]) - 1 for g in Gr]
    for nome, C in (("tudo", np.arange(104)), ("movimento", MOV)):
        p = np.zeros(len(y))
        for k in range(7):
            t = f == k; m = make_pipeline(StandardScaler(), LogisticRegression(C=0.02, max_iter=500)); m.fit(X[~t][:, C], y[~t], logisticregression__sample_weight=w[~t]); p[t] = m.decision_function(X[t][:, C])
        m = make_pipeline(StandardScaler(), LogisticRegression(C=0.02, max_iter=500)); m.fit(X[:, C], y, logisticregression__sample_weight=w); e = m.decision_function(E[:, C]); q = lambda v: " ".join(f"{x:6.2f}" for x in np.percentile(v, (5, 25, 50, 75, 95)))
        print(nome, "acerto (AUC)", round(roc_auc_score(y, p, sample_weight=w), 3)); print("   verdade ", q(p[y > 0])); print("   EP08    ", q(p[len(R):len(R) + len(A)])); print("   t9      ", q(p[len(R) + len(A):])); print("   EP09 v2 ", q(e)); pickle.dump((C, m), open(f"{sys.argv[2]}_{nome}.pkl", "wb"))
else:
    X, G, T = (lambda d: (d["X"], d["G"], d["T"]))(np.load(sys.argv[3])); O = {}
    for nome in ("tudo", "movimento"):
        C, m = pickle.load(open(f"{sys.argv[2]}_{nome}.pkl", "rb")); p = m.decision_function(X[:, C])
        for g, t, v in zip(G, T, p): O.setdefault(str(g), {}).setdefault(nome, []).append([round(float(t), 2), round(float(v), 2)])
    json.dump(O, open(sys.argv[4], "w")); print(len(O), "falas com nota")
