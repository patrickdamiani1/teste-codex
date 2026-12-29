"""procura rosto cortado na borda do quadro (só a pontinha aparecendo) e cabeça cortada em cima com o pé aparecendo, sem desenhar nada: python tools/borda8.py [planos...]   (ambiente bpy, a partir de episodio/)"""
import sys, math, os
os.environ["LP_NUM_THREADS"]="1"; sys.path.insert(0,"blender")
import numpy as np, diretor as D, glob, importlib, types
from diretor import *
for f in sorted(glob.glob("blender/cenas8_*.py")): importlib.import_module(os.path.basename(f)[:-3])
NADA=types.SimpleNamespace()
class FalsoP:
    W,H,ss=1920,1080,2; cen={}; imgs={}
    def __getattr__(s,n): return lambda *a,**k: NADA
class FalsoF:
    P=FalsoP(); at={}; multi={}; img2={}
    def figura(s,n): return n
REG=[]
def cab(k,o,gira,z,incl=None,inclina=0.0,sobe=0.0,piv=(0,0,0),r=1.0,quem=""):
    c=A(0,0,z+sobe); 
    if inclina: q0=A(0,0,1.45+sobe); m=A([1,0,0],[0,math.cos(inclina),-math.sin(inclina)],[0,math.sin(inclina),math.cos(inclina)]); c=(c-q0)@m.T+q0
    M=giro(gira); o=np.asarray(o,float)
    if incl: R=giro(0,incl[0],incl[1]); o=o+k*(M@(A(*piv)-R@A(*piv))); M=M@R
    REG.append((quem,o+k*(M@c),k*r,gira))
def pessoa(s,nome,o,gira=0.0,e="neutro",be=0,bd=0,pernas=None,ficha=None,k=None,sobe=0.0,inclina=0.0,incl=None,piv=(0,0,0),**kw):
    fi=E.FICHAS.get(ficha or nome); k=k or (KV if nome.startswith("voce") else KM if nome.startswith("mae") else KC if fi["tipo"]=="crianca" else KA); ex(e); pose(be); pose(bd)
    cab(k,o,gira,4.74 if nome.startswith("voce") else 5.22 if nome.startswith("mae") else (4.45 if fi["tipo"]=="crianca" else 5.1),incl,inclina,sobe,piv,quem=nome); return NADA
def bicho(s,tipo,o,gira=0.0,e="neutro",incl=None,**kw): cab(KB,o,gira,2.2,incl,r=0.8,quem=tipo); return NADA
def estrela(s,o,gira=0.0,*a,k=KS,**kw): REG.append(("estrela",np.asarray(o,float),k*1.5,gira)); return NADA
def figurante(s,nome,ficha,o,gira,fase,fun,som=0.5,k=None,L=None): fi=E.FICHAS[ficha]; cab(k or KC,o,gira,4.45 if fi["tipo"]=="crianca" else 5.1,quem="~"+nome); return NADA
def ator(s,*a,**k): 
    class X:
        def __getattr__(q,n): return lambda *a,**k: NADA
    return X()
Q=D.Quadro; Q.pessoa,Q.bicho,Q.estrela,Q.figurante,Q.ator=pessoa,bicho,estrela,figurante,ator
for n in ("obj","placa","brilho","faiscas","sombra","anel","chuva","letra","abertura","clarao","escuro","iris","linhas"):
    setattr(Q,n,lambda s,*a,**k: NADA)
def proj(cam,p):
    c,a,ab,rol=cam; f=uni(a-c); r=uni(np.cross(f,(0,0,1))); u=np.cross(r,f); d=p-c; z=d@f; t=math.tan(math.radians(ab/2)); w=math.radians(rol); x,y=(d@r)/(z*t),(d@u)/(z*t); return x*math.cos(w)+y*math.sin(w), -x*math.sin(w)+y*math.cos(w), z, 1/(max(z,1e-3)*t)
yy,xx=np.mgrid[-1:1:41j,-1:1:41j]; DI=(xx**2+yy**2)<=1; XX,YY=xx[DI],yy[DI]
nomes=sys.argv[1:] or list(D.CENA); ruim={}; err=[]; topo={}
for n in nomes:
    p=D.PLANO[n]; N=p["q1"]-p["q0"]
    for q in range(p["q0"],p["q1"],6):
        REG.clear(); s=Q(FalsoF(),p,q)
        try: D.CENA[n](s)
        except Exception as x: err.append((n,q-p["q0"],repr(x)[:90])); break
        if s.camera is None: continue
        for quem,c,r,g in REG:
            x,y,z,e=proj(s.camera,c)
            if z<0.15: continue
            R=r*e; asp=9/16; ct=(y+R-asp)/(2*R); ch=proj(s.camera,A(c[0],c[1],0.0)); (topo.setdefault((n,quem),[]).append(((q-p["q0"])/30,round(ct,3),round(R,2))) if ct>0.004 and ct<0.6 and abs(x)<1 and ch[2]>0.15 and ch[1]>-asp and not quem.startswith('~') else None); v=float(((np.abs(x+XX*R)<=1)&(np.abs(y+YY*R)<=asp)).mean()); lado=float((np.abs(x+XX*R)<=1).mean())
            if 0.02<lado<0.72 and v>0.015 and R>0.045: ruim.setdefault((n,quem),[]).append(((q-p["q0"])/30,round(lado,2),round(R,2),"E" if x<0 else "D"))
print("erros:",err[:12],len(err)); 
for (n,quem),L in sorted(ruim.items(),key=lambda k:D.PLANO[k[0][0]]["q0"]): 
    N=(D.PLANO[n]["q1"]-D.PLANO[n]["q0"])/30; print(f"{n:5s} {quem:12s} {len(L)*0.2:4.1f}s de {N:4.1f}s  lado {L[0][3]}  aparece {min(l[1] for l in L):.2f}-{max(l[1] for l in L):.2f}  raio {L[0][2]:.2f}  de {L[0][0]:.1f} a {L[-1][0]:.1f}")

print("cabeça cortada em cima com o chão aparecendo:")
for (n,quem),L in sorted(topo.items(),key=lambda k:D.PLANO[k[0][0]]["q0"]): print(f"{n:5s} {quem:12s} {len(L)*0.2:4.1f}s de {(D.PLANO[n]['q1']-D.PLANO[n]['q0'])/30:4.1f}s  corta até {max(l[1] for l in L)*100:.0f}% da cabeça  raio {max(l[2] for l in L):.2f}  de {L[0][0]:.1f} a {L[-1][0]:.1f}")
