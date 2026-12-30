"""limpa as 7 gravações (tira só o zumbido e o chiado do quarto) e mede cada frase"""
import subprocess, numpy as np, json, os, sys
N=['19','20','21','23','27','28','29']
for i,n in enumerate(N):
    s=f'build/minha7/g{n}.m4a'; d=f'build/minha7/r{i+1}.wav'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',s,'-af','highpass=f=70,afftdn=nr=12:nf=-58:tn=1,volume=0dB','-ac','1','-ar','48000','-c:a','pcm_s24le',d],check=True)
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',s,'-f','f32le','-ar','48000','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
    a,b=x[:,0].astype(float),x[:,1].astype(float); y=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',d,'-f','f32le','-ar','48000','-'],capture_output=True).stdout,np.float32).astype(float); e=lambda z:np.percentile(20*np.log10(np.sqrt((z[:len(z)//480*480].reshape(-1,480)**2).mean(1))+1e-7),[5,95]).round(1)
    print(f'r{i+1}: canais iguais? correlação {np.corrcoef(a,b)[0,1]:.3f}; antes fundo/fala {e(a)}, depois {e(y)}')
