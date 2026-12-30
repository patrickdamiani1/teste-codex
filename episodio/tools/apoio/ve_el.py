# folha de teste dos personagens novos: python build/ep9/ve_el.py SAIDA.jpg nome nome ...
import sys, math; sys.path[:0]=["blender","src"]
import previa9 as V9
from previa9 import *
import elenco9b as Y
import cv2
D.LUZ.setdefault("estudio",((-0.45,-0.60,0.66),(1,1,1)))
T={}
def t(f): T[f.__name__]=f; return f
def base(s,p=(0,-4.2,1.35),a=(0,0,0.85),abre=36): s.cam(p,a,abre)
@t
def otavio(s):
    base(s,(0.6,-6.4,1.9),(0,0,1.55),40); e=s.vida("otavio",D.ex("sorri"),"x"); s.obj("otavio",lambda B: Y.otavio(B,e,s.T),(0,0,1.9),giro(0),0.72)
@t
def otavio2(s):
    base(s,(-1.6,-5.2,2.2),(0,0,1.75),40); e=s.vida("otavio",D.ex("triste"),"x"); s.obj("otavio",lambda B: Y.otavio(B,e,s.T+2),(0,0,1.9),giro(-8),0.72)
@t
def otavio3(s):
    base(s,(0,-4.0,2.0),(0,0,1.95),40); e=s.vida("otavio",D.ex(("ri",dict(abre=0.25,boca_w=0.26))),"x"); s.obj("otavio",lambda B: Y.otavio(B,e,s.T+4),(0,0,1.9),giro(4),0.72)
@t
def bebe(s):
    base(s,(0,-3,1.0),(0,0,0.8),36); e=s.vida("otavio",D.ex("alegre"),"x"); s.obj("bebe",lambda B: Y.otavio(B,e,s.T,bebe=True),(0,0,0.9),giro(8),0.36)
@t
def beto(s):
    base(s,(0,-3,1.2),(0,0,1.1),40); s.obj("beto",lambda B: Y.beto(B,D.ex("firme"),0.0,s.T),(-0.55,0,1.1),giro(8),0.36); s.obj("beto2",lambda B: Y.beto(B,D.ex("alegre"),0.0,s.T,dente=1.0),(0.50,0,1.1),giro(-6),0.36)
def gente(n,e="sorri",bc="#F4F1FA",**k):
    def f(s):
        base(s); s.pessoa(n,(0,0,0),k.get("gira",10),e,k.get("be","solto"),k.get("bd","acena"),extra=Y.com_barba(bc) if bc else None)
    return f
T["nilo"]=gente("nilo"); T["nilo_jovem"]=gente("nilo_jovem","alegre","#6A4430"); T["tonico"]=gente("tonico","alegre",None); T["flora"]=gente("flora","sorri",None); T["padeiro"]=gente("padeiro","alegre",None)
@t
def flora2(s):
    base(s,(0,-2.4,1.6),(0,0,1.45),36); s.pessoa("flora",(0,0,0),4,"feliz","aberto","aberto",extra=lambda a,C,K: Y.dentes(a,K,-0.52,0.46,0.17))
@t
def caranguejo(s):
    base(s,(0,-3.4,1.0),(0,0,0.75),36); s.obj("car",lambda B: Y.caranguejo(B,D.ex("sorri"),s.T,corta=1.0),(0,0,0.62),giro(8),0.55)
@t
def caracol(s):
    base(s,(-1.2,-1.6,0.6),(0,0,0.2),34); s.obj("cara",lambda B: Y.caracol(B,D.ex("sorri"),s.T),(0,0,0),giro(-60),0.18)
@t
def baleia(s):
    base(s,(-4.5,-6.5,2.4),(0.4,0.6,1.3),46); s.obj("bal",lambda B: Y.baleia(B,D.ex("sorri"),s.T,s.T*2),(0,0,1.4),giro(-20),1.05)
@t
def lanterna(s):
    base(s,(0.3,-3.2,1.2),(0,0,1.1),40)
    def f(B): s.LL=Y.lanterna(B,D.ex("sorri"),s.T)[1]
    s.obj("lan",f,(0,0,1.0),giro(16),0.42)
@t
def galinha(s):
    base(s,(0,-2.6,0.9),(0,0,0.5),36); s.obj("gal",lambda B: Y.galinha(B,D.ex("neutro"),s.T),(0,0,0),giro(30),0.36)
@t
def coisas(s):
    base(s,(0,-3.0,1.9),(0,0,0.95),44); q=lambda o,k,M=np.eye(3): (lambda p: np.asarray(p,float)@M.T*k+A(*o)); s.mundo("coisas",lambda B: (Y.pao(B,q((-0.9,0,1.4),0.42,giro(0,-60,0))),Y.dentadura(B,q((-0.3,0,1.45),0.36),14),Y.garrafa(B,q((0.25,0,1.15),0.62)),Y.maca(B,q((0.75,0,1.45),0.34),True),Y.bola_praia(B,q((1.2,0,1.45),0.18)),Y.boia_pato(B,q((-0.75,0,0.75),0.48)),Y.chinelo(B,q((0.05,0,0.62),0.6,giro(20,-50,0)),solto=True),Y.carimbo(B,q((0.55,0,0.6),0.5)),Y.lupa(B,q((1.1,0,0.9),0.22))),3.0)
@t
def chuv(s):
    base(s); s.mundo("ch",lambda B: Y.chuveiro(B,s.T),4); s.ele((0,-0.44,0),0,"feliz","aberto","aberto",extra=lambda a,C,K: Y.boia_pato(a,lambda p: np.asarray(p,float)*1.45+A(0,0,1.75),t=s.T)); s.mundo("ag",lambda B: Y.agua_chuveiro(B,(0,-0.46,2.2),s.T),4)
W=int(__import__("os").environ.get("W","640")); nomes=sys.argv[2:] or list(T); D.PLANO={n:dict(id=n,cen="estudio",q0=30*i,q1=30*i+30) for i,n in enumerate(nomes)}; D.PLANOS=list(D.PLANO.values()); D.CENA.update(T); F=V9.Filme9(960,1); o=[]
for n in nomes:
    im=F.quadro(n,D.PLANO[n]["q0"]+7)[...,::-1]; im=cv2.resize(im,(W,W*9//16),interpolation=cv2.INTER_AREA).copy(); cv2.putText(im,n,(8,24),0,0.7,(0,0,0),3,cv2.LINE_AA); o.append(im)
while len(o)%3: o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]),[1,90])
