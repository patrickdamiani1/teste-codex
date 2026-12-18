"""Gera narrações e falas com XTTS v2, usando clipes brasileiros (ref/*.wav) como referência de voz.
Uso: COQUI_TOS_AGREED=1 python vozes_xtts.py [episodio...]
Cada personagem: (clipe de referência, velocidade, tom)."""
import os,sys,json,glob,subprocess,random,numpy as np,soundfile as sf,torch
from TTS.api import TTS
VOZ={'narr_m':('pm_alex',.95,1.0),'narr_f':('pf_dora',.95,1.0),
 'leo':('pm_santa',1.0,1.08),'velho':('pm_santa',.9,.92),'bia':('pf_dora',1.0,1.1),'davi':('pm_alex',1.0,.95),
 'cida':('pf_dora',.95,.92),'tico':('pf_dora',1.02,1.24),'raimundo':('pm_santa',.95,.88),'lucia':('pf_dora',1.0,.96),
 'mae':('pf_dora',.97,1.0),'lua':('pf_dora',.9,1.06),'nuvem':('pf_dora',.95,1.14),
 'pipoca':('pf_dora',1.05,1.2),'neta':('pf_dora',1.05,1.28),'pombo':('pm_santa',1.02,1.16),'coruja':('pf_dora',.95,1.1),
 'morcego':('pm_alex',1.02,1.24),'peixe':('pm_alex',1.02,1.16),'polvo':('pm_santa',.92,.86)}
FIX=[('“','"'),('”','"'),('?!','!'),('…','...'),('Ôôô','Ôô'),('alguééém','alguém'),('enooorme','enorme'),('Uhuuu','Uhuu')]
FX="silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,highpass=f=70,lowpass=f=11000,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=120:makeup=2,aecho=0.9:0.7:28|46:0.08|0.05,loudnorm=I=-16:TP=-1.5:LRA=9,adelay=180,apad=pad_dur=0.25"
M=os.path.dirname(os.path.abspath(__file__));E=os.path.dirname(M)
torch.manual_seed(7);tts=TTS('tts_models/multilingual/multi-dataset/xtts_v2')
def fix(t):
    for a,b in FIX:t=t.replace(a,b)
    return t.strip()
ONLY=set(filter(None,os.environ.get('ONLY','').split(',')))
def make(text,who,path):
    if ONLY and os.path.basename(path)[:-4] not in ONLY:return
    ref,sp,pt=VOZ[who];w=path[:-4]+'.wav';t=fix(text);best=None
    for k in range(4):  # refaz se a duração não bate com o tamanho do texto (ruído ou fala cortada)
        torch.manual_seed(7+k*31);tts.tts_to_file(text=t,speaker_wav=f'{M}/ref/ref-{ref}.wav',language='pt',file_path=w,speed=sp,temperature=.7,split_sentences=True)
        a,sr=sf.read(w);cps=len(t)/max(len(a)/sr,.1);err=abs(cps-12.5)
        if best is None or err<best[0]:best=(err,a)
        if 9<=cps<=17:break
    a=best[1];sf.write(w,a,sr)
    af=(f"asetrate={int(sr*pt)},aresample={sr},atempo={1/pt:.4f}," if pt!=1 else '')+FX
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af',af,'-ar','44100','-ac','1','-b:a','64k',path],check=True);os.remove(w)
for ep in sys.argv[1:] or ['ultima-pessoa','lua','sorvete']:
    D=f'{E}/{ep}/audio/';os.makedirs(D,exist_ok=True)
    for i,s in enumerate(json.load(open(f'{E}/{ep}/roteiro.json'))['roteiro']):
        n=(s['h']+' ... '+s['n']) if i==0 else s['n']
        for vk in 'mf':make(n,'narr_'+vk,f'{D}{vk}-{i}.mp3')
        for j,l in enumerate(s.get('L',[])):make(l['t'],l['who'],f'{D}l-{i}-{j}.mp3')
        print(ep,i,flush=True)
    print(ep,'ok',flush=True)
