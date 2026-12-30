import json, sys, os, numpy as np; sys.path.insert(0,"tools"); import limpa_fundo as LF
C=json.load(open("build/minha7/cortes.json")); R={}
for n,L in C.items():
    o=[]
    for f,a,b in L:
        if f not in R: R[f]=LF.le("build/minha7/limpa/"+f)
        x=R[f][max(0,int((a-0.025)*48000)):int((b-0.025)*48000)].copy(); k=int(0.02*48000); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); o.append(x)
        if len(L)>1: o.append(np.zeros(int(0.12*48000)))
    x=np.concatenate(o); LF.grava(f"build/minha7/ref2/{n}.wav", x*(0.7/np.abs(x).max()))
p1="Volta o filme! Hoje de manhã, você ainda estava bem sequinho. Tem o seu Tonico, que pula num pé só desde que perdeu um chinelo no mar. Tem a dona Flora, que não sorri desde que a dentadura dela caiu na água. E tem você. O único da vila que não sabe nadar."
p3="Otávio, meu amigo. Eu não esqueci de você. Todo dia, às cinco, eu jogo o seu pão com queijo. Sem casca, do jeitinho que você gosta. Me espera. Eu vou dar um jeito de te achar."
json.dump([["p1",p1,"engracado",2.0,10,1],["p1",p1,"engracado",2.0,10,2],["p1",p1,"dia",2.0,10,1],["p1",p1,"dia",2.0,10,2],["p1",p1,"canal2",2.0,10,1],["p3",p3,"carinho",2.0,10,1],["p3",p3,"carinho",2.0,10,2],["p3",p3,"triste",2.0,10,1]],open("build/ep9/tp/t.json","w"),ensure_ascii=False)
