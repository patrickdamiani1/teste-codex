"""a gravação nova é de quem? compara com o áudio 9, com o narrador do TOI e com a gravação 8 (cb python)"""
import sys, glob, subprocess, numpy as np, torch, warnings; warnings.filterwarnings("ignore")
from chatterbox.models.s3gen.xvector import CAMPPlus
from safetensors.torch import load_file
torch.set_num_threads(4); f=[x for x in glob.glob('/root/.cache/huggingface/hub/**/*',recursive=True) if 's3gen' in x and x.endswith(('.safetensors','.pt'))]
st=load_file(f[0]) if f[0].endswith('safetensors') else torch.load(f[0],map_location='cpu',weights_only=True); st={k[len('speaker_encoder.'):]:v for k,v in st.items() if k.startswith('speaker_encoder.')}; m=CAMPPlus(memory_efficient=False); m.load_state_dict(st); m.eval()
def L(p): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def fala(x):                                  # só os pedaços com voz, um atrás do outro
    k=320; e=20*np.log10(np.sqrt((x[:len(x)//k*k].reshape(-1,k)**2).mean(1))+1e-7); q=np.convolve(e>np.percentile(e,95)-28,np.ones(9),'same')>0; return x[:len(x)//k*k].reshape(-1,k)[q].ravel()
def E(x):
    with torch.inference_mode(): e=m.inference([torch.from_numpy(x.copy())])[0].float().numpy()
    return e/np.linalg.norm(e)
def pedacos(p,s=6.0,mx=6):
    x=fala(L(p)); n=int(s*16000); return [E(x[i:i+n]) for i in range(0,max(1,len(x)-n//2),n)][:mx]
U='/root/.claude/uploads/741e44ff-b69d-59b7-ad1b-b86e6ee8ce70/'; G={'NOVA':sys.argv[1],'áudio 9':U+'55844fd5-Nova_Gravac_a_o_9.m4a','TOI':'build/voz_nova/toi.wav','gravação 8':U+'d4092e39-Nova_Gravac_a_o_8.m4a'}; V={k:pedacos(p) for k,p in G.items()}
for a,b in (('NOVA','NOVA'),('NOVA','áudio 9'),('NOVA','TOI'),('NOVA','gravação 8'),('áudio 9','áudio 9'),('áudio 9','TOI'),('áudio 9','gravação 8'),('TOI','TOI')):
    x=[float(p@q) for i,p in enumerate(V[a]) for j,q in enumerate(V[b]) if a!=b or j>i]; print('%-10s x %-10s média %.2f (%.2f a %.2f)'%(a,b,np.mean(x),min(x),max(x)) if x else f'{a} x {b}: curto demais')
