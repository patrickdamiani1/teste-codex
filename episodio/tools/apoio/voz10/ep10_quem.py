"""a voz das falas novas é a do dono do canal?  cb: python ep10_quem.py"""
import sys, glob, re, os, numpy as np, torch, warnings, json; warnings.filterwarnings("ignore")
fonte=open("build/confere_voz.py").read().split("def L(p)")[0]; exec(fonte.replace("torch.set_num_threads(4)","torch.set_num_threads(1)")); sys.path[:0]=["tools","src"]; import limpa_fundo as LF
def fala(x):
    k=320; e=20*np.log10(np.sqrt((x[:len(x)//k*k].reshape(-1,k)**2).mean(1))+1e-7); q=np.convolve(e>np.percentile(e,95)-28,np.ones(9),'same')>0; return x[:len(x)//k*k].reshape(-1,k)[q].ravel()
def E(x):
    with torch.inference_mode(): e=m.inference([torch.from_numpy(x.astype(np.float32).copy())])[0].float().numpy()
    return e/np.linalg.norm(e)
def pc(x,s=4.0):
    n=int(s*16000); return [E(x[i:i+n]) for i in range(0,max(1,len(x)-n//2),n)]
V="/dev/shm/ep10/v/"; T=json.load(open("/dev/shm/ep10/textos.json")); sys.path.insert(0,"/dev/shm/ep10/src")
real=[]; 
for k in range(1,8): real+=[(k,e) for e in pc(fala(LF.le(f"build/minha7/limpa/r{k}.wav",16000))[:16000*24])]
R=np.array([e for _,e in real]); g=np.array([k for k,_ in real]); s=R@R.T; print("você com você (gravações diferentes): %.2f"%s[g[:,None]!=g[None]].mean(), "| 5%% mais baixo %.2f"%np.percentile([np.sort(s[i][g!=g[i]])[-8:].mean() for i in range(len(g))],5))
nota=lambda e: float(np.sort(R@e)[-8:].mean())
def bloco(pasta,nomes,rot):
    o=[]; b=[]; q=[]
    for c in nomes:
        x=fala(LF.le(f"{pasta}/{c}.wav",16000)); o.append(x); q.append(c)
        if sum(map(len,o))>4.0*16000: b.append((nota(E(np.concatenate(o))),"+".join(q))); o=[]; q=[]
    v=[n for n,_ in b]; print(rot,"média %.2f  menor %.2f"%(np.mean(v),min(v)),"| mais longe:",sorted(b)[:4])
bloco(V,[c for c in T if os.path.exists(V+c+".wav")],"EP10 com você:"); bloco("build/voz_ep09",sorted(f[:-4] for f in os.listdir("build/voz_ep09") if f.endswith(".wav"))[:90],"EP09 aprovado com você:"); 
if os.path.exists("build/voz_nova/toi.wav"): t=pc(fala(LF.le("build/voz_nova/toi.wav",16000))[:16000*24]); print("outra pessoa com você: %.2f"%np.mean([nota(e) for e in t]))
