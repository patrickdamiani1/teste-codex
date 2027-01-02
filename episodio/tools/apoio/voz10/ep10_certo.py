"""para cada tomada: a chance de cada palavra do texto certo estar mesmo no som (o ouvinte recebe o texto certo e diz se bate).  python3 ep10_certo.py i/n codigo[@tomada] ..."""
import sys, json, glob, os, numpy as np
sys.path[:0]=["/home/user/teste-codex/episodio/src","/home/user/teste-codex/episodio/tools"]; import limpa_fundo as LF
from faster_whisper import WhisperModel; from faster_whisper.tokenizer import Tokenizer
W="/dev/shm/ep10/"; T=json.load(open(W+"textos.json")); i,n=map(int,sys.argv[1].split("/")); A=[]
for c in sys.argv[2:]: A+=sorted(glob.glob(f"{W}tc/{c if '@' in c else c+'@*'}.wav"))
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=1); tk=Tokenizer(m.hf_tokenizer,True,task="transcribe",language="pt")
for p in A[i::n]:
    k=os.path.basename(p)[:-4]; c=k.split("@")[0]; x=LF.le(p); x=np.concatenate([np.zeros(9600),x,np.zeros(14400)]); y=x[:len(x)//3*3].reshape(-1,3).mean(1).astype(np.float32); y*=0.1/(np.sqrt((y[np.abs(y)>0.01]**2).mean())+1e-9)
    f=m.feature_extractor(y); nf=f.shape[-1]; f=np.pad(f[:,:3000],((0,0),(0,max(0,3000-nf)))) ; e=m.encode(f.astype(np.float32)); t=tk.encode(" "+T[c])
    r=m.model.align(e,tk.sot_sequence,[t],min(nf,3000),median_filter_width=7)[0]; w,tt=tk.split_to_word_tokens(t+[tk.eot]); P=r.text_token_probs; j=0; L=[]
    for a,b in zip(w[:-1],tt[:-1]): q=P[j:j+len(b)]; j+=len(b); L.append((a.strip(),round(float(np.exp(np.mean(np.log(np.array(q)+1e-9)))),2))) 
    print(k.replace("_2.0_10_",":").ljust(30),"media %.2f"%np.exp(np.mean(np.log(np.array(P)+1e-9))),"|"," ".join(f"{a}[{b}]" for a,b in L if any(z.isalpha() for z in a)),flush=True)
