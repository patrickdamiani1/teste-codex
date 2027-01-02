import json,os,sys,glob
sys.path[:0]=["/home/user/teste-codex/episodio/tools","/home/user/teste-codex/episodio/src"]; import confere_falas as C
O={}
for p in glob.glob(sys.argv[1]+"/c_*.json"): O.update(json.load(open(p)))
T=json.load(open("/dev/shm/ep10/textos.json")); print(len(O),"escutadas"); 
for k,v in sorted(O.items()):
    c=k.split("@")[0]; W=v["ouviu"].split(); ok,ex,P=C.compara(T[c],[(w,1.0) for w in W]); pr={w[0]:w[2] for w in v["palavras"]}; f=[(w,a,pr.get(w,0)) for w,a,_ in P if a<0.8 or pr.get(w,1)<0.25]
    if ok<0.995 or ex>0 or (len(sys.argv)>2 and f): print(k.ljust(10), round(ok,2), "+%d"%ex, "|", T[c], "=>", v["ouviu"], "|", f)
