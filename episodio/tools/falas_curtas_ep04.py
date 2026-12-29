# fala curta de cada personagem, tirada das melhores tomadas (palavras i..j da fala completa)
import json,glob,os,re,subprocess,unicodedata,difflib,shutil,hashlib,sys
import numpy as np
from faster_whisper import WhisperModel
W=WhisperModel("small",device="cpu",compute_type="int8")
n=lambda t:re.sub(r"[^a-z0-9 ]","",unicodedata.normalize("NFD",t.lower().replace("-","")).encode("ascii","ignore").decode()).strip()
SR=48000
def load(p,sr):
    r=subprocess.run(["ffmpeg","-nostdin","-v","error","-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True,check=True); return np.frombuffer(r.stdout,np.float32)
F="Feliz ano novo!"; T="Três! Dois! Um!"
Q=[ # personagem, texto novo, fala de origem, palavras, tomada (0=melhor, 1=segunda)
("narrador","E se você fosse um cachorro, na noite da virada?",None,None,0),
("joaozinho","Oi! Eu sou o Joãozinho!",None,None,0),
("sardinha","Hoje é a noite do barulho.","Aproveita, Joãozinho. Hoje é a noite do barulho.",(2,99),0),
("trovao","Que barulho?","Barulho? Que barulho?",(1,99),0),
("pipoca","Os fogos!","Os fogos, Trovão! Os fogos!",(3,99),0),
("lenta","Eu já estou em casa.",None,None,0),
("nilo","Vai começar o show!",None,None,0),
("cida","Três!",T,(0,1),0),("lara","Dois!",T,(1,2),0),("luciana","Um!",T,(2,3),0),
("tiao",F,None,None,0),("bia",F,F,(0,99),1),
("zebico","Salve-se quem puder!",None,None,0),
("joaozinho","Socorro!","Socorro! O céu está caindo!",(0,1),0),
("joaozinho","Tião... faz parar?",None,None,0),
("tiao","Calma, amigão. Eu estou aqui.",None,None,0)]
tom={}
def tomadas(txt):
    if txt in tom: return tom[txt]
    r=[]
    for d in sorted(glob.glob("build/mv/ep4[prv]/s*")):
        if not os.path.exists(d+"/semelhanca.json"): continue
        s=json.load(open(d+"/semelhanca.json"))
        for k,f in json.load(open(d+"/manifest.json")).items():
            if k.split("|",1)[1]!=txt or k not in s: continue
            ws=[w for g in W.transcribe(load(d+"/"+f,16000),language="pt",word_timestamps=True)[0] for w in g.words]
            t=n(" ".join(w.word.strip() for w in ws)); a=n(txt)
            if txt==T: a="3 2 1" if "3" in t else a
            r.append((min(difflib.SequenceMatcher(None,a.replace(" ",""),t.replace(" ","")).ratio(),.97),s[k],d+"/"+f,ws,t))
    r.sort(key=lambda z:(-round(z[0],2),-z[1])); tom[txt]=r; return r
V="build/voz_ep04_previa"; shutil.rmtree(V,ignore_errors=True); os.makedirs(V); man={}
for q,txt,org,idx,ord_ in Q:
    r=tomadas(org or txt); nt,sm,p,ws,t=r[min(ord_,len(r)-1)]
    x=load(p,SR); h=SR//100; e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x),h)])
    vale=lambda a,b:(int(a*100)+int(np.argmin(np.convolve(e,np.ones(4)/4,"same")[int(a*100):max(int(b*100),int(a*100)+1)])))/100
    i,j=idx or (0,99); j=min(j,len(ws))
    if len(ws)<=i: print("ERRO",q,txt,t); continue
    ini=0 if i==0 else vale(max(ws[i-1].start+.12,ws[i-1].end-.12),max(ws[i].start+.1,ws[i-1].end+.02))
    if j<len(ws): fim=vale(max(ws[j-1].start+.12,ws[j-1].end-.12),ws[j].start+.1)
    else:
        L=min(len(e),int((ws[-1].end+.35)*100)); fim=(np.where(e[:L]>np.percentile(e,95)*10**(-26/20))[0][-1]+8)/100
    if ini==0: ini=max(0,(np.where(e>np.percentile(e,95)*10**(-26/20))[0][0]-3)/100)
    y=x[int(ini*SR):int(fim*SR)].copy(); f=int(.012*SR); g=int(.04*SR); y[:f]*=np.linspace(0,1,f); y[-g:]*=np.linspace(1,0,g)
    v=np.abs(y)>np.abs(y).max()*.05; y*=min(.1/np.sqrt((y[v]**2).mean()),.89/np.abs(y).max())
    nome=f"{q}_{hashlib.sha1(txt.encode()).hexdigest()[:10]}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s16le",f"{V}/{nome}"],input=y.astype(np.float32).tobytes(),check=True)
    man[f"{q}|{txt}"]=nome; print(f"{nt:.2f} sem={sm:.2f} {len(y)/SR:.2f}s {q}|{txt}  <- {p[13:22]} «{t}» n={len(r)}",flush=True)
json.dump(man,open(V+"/manifest.json","w"),ensure_ascii=False,indent=1)
