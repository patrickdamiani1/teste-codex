"""em cada pergunta: quanto a voz sobe na última palavra (em semitons, contra o meio da frase).  praat: python ep10_sobe.py"""
import sys, json, glob, re, numpy as np, parselmouth, warnings; warnings.filterwarnings("ignore")
W="/dev/shm/ep10/"; sys.path.insert(0,W+"src"); sys.path[:0]=["/home/user/teste-codex/episodio/tools","/home/user/teste-codex/episodio/src"]; import corta_bloco as CB
from ep10_blocos import BLOCOS, TEXTO; D=json.load(open(W+"tc/info_0.json")); O={}
C=[c for c in dict.fromkeys(c for b in BLOCOS for c in b[2]) if "?" in TEXTO[c]]
for c in C:
    fr=re.findall(r"[^.!?…]+(?:\.\.\.|[.!?…]+)",TEXTO[c]); qs=[f.strip() for f in fr if "?" in f]
    for p in sorted(glob.glob(f"{W}tc/{c}@*.wav")):
        nm=p.split("@")[1][:-4]; ws=D[f"{nm}|{c}"].get("ws") or []; s=parselmouth.Sound(p); f=s.to_pitch_ac(0.01,70,voicing_threshold=0.35,pitch_ceiling=520); t=f.xs(); h=f.selected_array["frequency"]; ok=h>0
        if not ok.any(): continue
        med=np.median(h[ok]); st=np.where(ok,12*np.log2(np.where(ok,h,med)/med),np.nan); r=[]
        for q in qs:
            fim=CB.limpo(q.split()[-1]); k=[i for i,w in enumerate(ws) if CB.limpo(w[2])==fim]
            if not k: r.append((q,None,None,"")); continue
            w=ws[k[-1]]; m=(t>=w[0]-0.03)&(t<=w[1]+0.08)&ok; z=st[m]
            if len(z)<4: r.append((q,None,None,w[2])); continue
            a=(t>=w[0]-0.5)&(t<w[0])&ok; base=np.nanmedian(st[a]) if a.sum()>5 else 0.0
            r.append((q,round(float(np.percentile(z,92)),1),round(float(np.percentile(z,92)-base),1),w[2]))
        O[f"{c}@{nm}"]=r
json.dump(O,open(W+"sobe.json","w"),ensure_ascii=False)
for k,r in O.items(): c,nm=k.split("@"); print(c.ljust(13),nm.replace("_2.0_10_",":").split("__")[1].ljust(12)," | ".join(f"{q[:34]} → {x[3]} topo {x[1]} sobe {x[2]}" for q,x in ((x[0],x) for x in r)))
