"""mostra, para cada tomada escutada às cegas, a nota e o que foi ouvido"""
import json,glob,sys
W="/dev/shm/ep10/"; O={}
for p in glob.glob(W+"out/c_*.json"): O.update(json.load(open(p)))
E=json.load(open(W+"v/escolha.json")); SB=json.load(open(W+"sobe.json")); F=json.load(open(W+"forca.json"))
for k in sorted(O):
    c=k.split("@")[0]; nm=k[len(c)+1:]; q=next((q for q in E.get(c,[]) if q["nm"]==nm),None)
    print("→" if F.get(c)==nm else " ",k.replace("_2.0_10_",":").ljust(30), (("%.2f med %.1f pior %.1f %s[%.1f]"%(q["nota"],q["med"],q["pior"],q["fraca"][0],q["fraca"][1])) if q else "-").ljust(40), "|", O[k]["ouviu"], "|", [(x[0][-16:],x[1],x[2]) for x in SB.get(k,[])] or "")
