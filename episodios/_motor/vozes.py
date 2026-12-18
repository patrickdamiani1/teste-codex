"""Gera as narrações e falas de cada episódio a partir de roteiro.json.
Uso: python vozes.py <modelo kokoro.onnx> <voices.bin> [episodio...]
Cada personagem tem voz base, velocidade e tom (pitch)."""
import re,os,sys,json,random,subprocess,glob,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
VOZ={ # personagem: (voz kokoro, velocidade, tom)
 'narr_m':('pm_alex',.86,1.0),'narr_f':('pf_dora',.86,1.02),'mae':('pf_dora',.92,1.0),'lua':('pf_dora',.84,1.08),
 'leo':('pm_santa',.95,1.08),'velho':('pm_santa',.88,.92),'bia':('pf_dora',.96,1.1),'davi':('pm_alex',1.0,.93),
 'cida':('pf_dora',.94,.9),'tico':('pf_dora',.97,1.26),'raimundo':('pm_santa',.92,.86),'lucia':('pf_dora',1.0,.95),
 'nuvem':('pf_dora',.9,1.16),'pipoca':('pf_dora',.98,1.22),'neta':('pf_dora',1.1,1.3),'pombo':('pm_santa',.98,1.18),'coruja':('pf_dora',.92,1.12),
 'morcego':('pm_alex',.98,1.26),'peixe':('pm_alex',1.0,1.18),'polvo':('pm_santa',.88,.84)}
FIX=[('Voyager','Vóiajer'),('“','"'),('”','"'),('lunes','lúnes'),('Léo','Léu'),('Pru-pru','Prru, prru'),('Ôôô','Ôô'),('alguééém','alguém'),('enooorme','enorme'),('Au au','Áu, áu'),('Au!','Áu!'),('Glub, glub','Glúb, glúb'),('Uh, uh','Úh, úh'),('Ha ha ha','Rá rá rá'),('Nhac','Nhéc'),('Uhuuu','Uhúú'),('Brrr','Brrrr'),('plof','plóf'),('Plof','Plóf'),('tec, tec, tec','téc, téc, téc'),('plim','plím'),('Lúcia','Lúcia'),('tá ','tá '),('?!','?'),('Seu Valdir','Seu Valdír'),(' pra ',' prá '),(' pro ',' prú '),(' pras ',' prás ')]
FX="highpass=f=70,lowpass=f=11000,equalizer=f=200:t=q:w=1:g=2.5,equalizer=f=3000:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,aecho=0.9:0.7:28|46:0.10|0.06,loudnorm=I=-16:TP=-1.5:LRA=9"
k=Kokoro(sys.argv[1],sys.argv[2])
def pause(s):s=s.rstrip();return .22 if s.endswith(',') else .95 if s.endswith(('…','...')) else .62 if s.endswith('?') else .5 if s.endswith('!') else .48
def say(text,v,base,rng):
    for a,b in FIX:text=text.replace(a,b)
    out=[]
    for p in [p for p in re.split(r'(?<=[.!?…])\s+',text.strip()) if p]:
        a,sr=k.create(p.replace('…','...'),voice=v,speed=base*rng.uniform(.94,1.05)*(1.06 if p.endswith('!') else .96 if len(p)<28 else 1),lang='pt-br')
        out+=[a,np.zeros(int(sr*pause(p)),dtype=a.dtype)]
    return out[:-1],sr
def write(chunks,sr,path,pitch=1.0):
    z=np.zeros(int(sr*.2),dtype=chunks[0].dtype);w=path[:-4]+'.wav'
    sf.write(w,np.concatenate([z]+chunks+[z]),sr)
    af=(f"asetrate={int(sr*pitch)},aresample={sr},atempo={1/pitch:.4f}," if pitch!=1 else '')+FX
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af',af,'-ar','44100','-ac','1','-b:a','64k',path],check=True);os.remove(w)
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for ep in sys.argv[3:] or ['ultima-pessoa','lua','sorvete']:
    D=f'{E}/{ep}/audio/';os.makedirs(D,exist_ok=True)
    for f in glob.glob(D+'*.mp3'):os.remove(f)
    for i,s in enumerate(json.load(open(f'{E}/{ep}/roteiro.json'))['roteiro']):
        for vk in 'mf':
            v,sp,pt=VOZ['narr_'+vk];rng=random.Random(f'{ep}{i}{vk}')
            a2,sr=say(s['n'],v,sp,rng)
            if i==0:a1,_=say(s['h'],v,sp,rng);a2=a1+[np.zeros(int(sr*.75),dtype=a1[0].dtype)]+a2
            write(a2,sr,f'{D}{vk}-{i}.mp3')
        for j,l in enumerate(s.get('L',[])):
            v,sp,pt=VOZ[l['who']];a,sr=say(l['t'],v,sp,random.Random(f'{ep}{i}l{j}'))
            write(a,sr,f'{D}l-{i}-{j}.mp3',pt)
    print(ep,'ok',flush=True)
