"""olha um cenário de vários lados: ve_cen.py NOME SAIDA.jpg "x,y,z;ax,ay,az;abre" ..."""
import os, sys, math; os.environ.setdefault("LP_NUM_THREADS","2"); sys.path[:0]=["blender","src"]
import numpy as np, cv2, mar9
nome, sai = sys.argv[1:3]; P=mar9.PalcoMar(960,1); o=[]
for q in sys.argv[3:]:
    p,a,ab=q.split(";"); p,a=[tuple(map(float,x.split(","))) for x in (p,a)]
    im=P.quadro(nome,(p,a,float(ab),0.0),[],mar=dict(t=7.0)); o.append(im[...,::-1].copy())
while len(o)%2: o.append(np.zeros_like(o[0]))
cv2.imwrite(sai,np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]),[1,88])
