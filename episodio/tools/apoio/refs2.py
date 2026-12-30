"""corta os exemplos de cada jeito de falar (tempos em build/minha7/cortes.json) das gravações limpas para build/minha7/ref2"""
import os; os.makedirs("build/minha7/ref2", exist_ok=True)
import json, sys, os, numpy as np; sys.path.insert(0,"tools"); import limpa_fundo as LF
C=json.load(open("build/minha7/cortes.json")); R={}
for n,L in C.items():
    o=[]
    for f,a,b in L:
        if f not in R: R[f]=LF.le("build/minha7/limpa/"+f)
        x=R[f][max(0,int((a-0.025)*48000)):int((b-0.025)*48000)].copy(); k=int(0.02*48000); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); o.append(x)
        if len(L)>1: o.append(np.zeros(int(0.12*48000)))
    x=np.concatenate(o); LF.grava(f"build/minha7/ref2/{n}.wav", x*(0.7/np.abs(x).max()))
