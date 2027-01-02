"""escolha com jeito: entre as gravações boas de cada fala, prefere a que tem o jeito pedido e troca de jeito entre a pergunta e a resposta.  python3 ep10_par.py [grava]"""
import json, sys
W="/dev/shm/ep10/"; sys.path.insert(0,W+"src"); from ep10_blocos import BLOCOS; from ep10_falas import COMO, QUEM, TEXTO
E=json.load(open(W+"v/escolha.json")); M=json.load(open(W+"mao.json")) if __import__("os").path.exists(W+"mao.json") else {}; F={}; T=[]
j=lambda q:q["nm"].split("__")[1].split("_")[0]
import os
SB=json.load(open(W+"sobe.json")) if os.path.exists(W+"sobe.json") else {}
import re
simnao=lambda f: not re.search(r"\b(o que|quem|quanto|por que|onde|como|qual|quando|que horas)\b",f.lower())   # pergunta de sim ou não
def pergunta(c,q):
    """pergunta de sim ou não tem que subir no fim"""
    x=0.0
    for f,topo,sobe,_ in SB.get(c+"@"+q["nm"],[]):
        if topo is None: continue
        v=max(sobe,topo-1.0)
        if simnao(f): x+=0.35 if v>=2 else 0.1 if v>=1.2 else -0.9 if v<0.6 else -0.3
        else: x+=0.1 if v>=1 else 0.0
    return x
def boa(q): return q["ok"]>=0.9 and q["med"]>=0.9 and q["pior"]>=-0.3 and q["fraca"][1]>=-0.8
def base(c,q):
    p=COMO.get(c); p=("engracado","alegria","acao") if p=="surpresa" else (p,); return q["nota"]+(0.45 if j(q) in p else 0.0)-(0 if boa(q) else 1.2)+pergunta(c,q)
for b in BLOCOS:
    if b[0][0] in "exy": continue
    C=[c for c in b[2] if c in E]; 
    if not C: continue
    best=None
    O={c:[q for q in E[c] if q["nm"]==M[c]] if c in M else sorted(E[c],key=lambda q:-base(c,q))[:5] for c in C}
    D=[{i:(base(C[0],q),[i]) for i,q in enumerate(O[C[0]])}]
    for a,c in zip(C[:-1],C[1:]):
        N={}
        for i,q in enumerate(O[c]):
            r=[]
            for k,(s,cam) in D[-1].items():
                u=O[a][k]; x=0
                if QUEM.get(a)!=QUEM.get(c): x=0.30 if j(u)!=j(q) else 0
                if u["nm"]==q["nm"] and QUEM.get(a)==QUEM.get(c): x+=0.10
                r.append((s+x,cam))
            s,cam=max(r,key=lambda z:z[0]); N[i]=(s+base(c,q),cam+[i])
        D.append(N)
    s,cam=max(D[-1].values(),key=lambda z:z[0])
    for c,i in zip(C,cam): F[c]=O[c][i]["nm"]; T.append((b[0],c,O[c][i],E[c][0]))
if "grava" in sys.argv: json.dump(F,open(W+"forca.json","w"),indent=0)
for b,c,q,m in T:
    ruim=not boa(q)
    print("*" if ruim else " ",b,c.ljust(14),(j(q)+("=" if j(q)==COMO.get(c) else "")).ljust(11),q["nm"].split("_")[-1],"%5.2f"%q["nota"],"med %.1f pior %.1f %s[%.1f]"%(q["med"],q["pior"],q["fraca"][0],q["fraca"][1]),"r",q["ritmo"],"%.1fs ok%.2f"%(q["dur"],q["ok"]),("P%+.1f "%pergunta(c,q) if SB.get(c+"@"+q["nm"]) else "")+"" if q is m else "(melhor nota %.2f %s)"%(m["nota"],j(m)),"|",q["ouviu"])
print(len(F),"falas;",sum(not boa(q) for _,_,q,_ in T),"fracas")
