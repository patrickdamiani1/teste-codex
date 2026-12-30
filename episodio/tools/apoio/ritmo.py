"""compara o jeito de falar: velocidade, pausas e quanto a voz sobe e desce"""
import subprocess, sys, json, numpy as np, parselmouth
def L(p,sr=16000): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def mede(x,sil,sr=16000):
    s=parselmouth.Sound(x,sr); f=s.to_pitch_ac(0.01,90,voicing_threshold=0.55,pitch_ceiling=500).selected_array['frequency']; f=f[f>0]; st=12*np.log2(f/np.median(f))
    n=len(x)//160; e=20*np.log10(np.sqrt((x[:n*160].reshape(n,160)**2).mean(1))+1e-6); fala=e>np.percentile(e,95)-28
    return dict(dur=round(len(x)/sr,2),tom=round(float(np.median(f))),varia_st=round(float(st.std()),2),faixa_st=round(float(np.percentile(st,95)-np.percentile(st,5)),1),silabas_s=round(sil/(fala.sum()/100),2),pausa=round(1-fala.mean(),2),energia_dp=round(float(e[fala].std()),1))
if __name__=='__main__':
    import re
    V=lambda t: len(re.findall(r'[aeiouáéíóúâêôãõà]+',t.lower()))
    man=json.load(open('build/voz_ep08_previa/manifest.json')); tot=[]
    for k,f in man.items():
        q,t=k.split('|'); x=L('build/voz_ep08_previa/'+f); print(q,mede(x,V(t)),t)
        if q=='narr': tot.append((x,V(t)))
    print('NARRADOR prévia ',mede(np.concatenate([x for x,_ in tot]),sum(s for _,s in tot)))
