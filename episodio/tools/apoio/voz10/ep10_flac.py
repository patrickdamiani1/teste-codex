"""confere os arquivos entregues: nomes, formato, folga antes e depois, volume, estalo nas pontas.  cb: python ep10_flac.py PASTA_DOS_ZIPS"""
import sys, io, zipfile, glob, json, numpy as np, soundfile as sf
T=json.load(open("/dev/shm/ep10/textos.json")); N={}; 
for z in sorted(glob.glob(sys.argv[1]+"/*.zip")):
    with zipfile.ZipFile(z) as Z:
        assert Z.testzip() is None; print(z.split("/")[-1], len(Z.namelist()), "arquivos", round(__import__("os").path.getsize(z)/1e6,2), "MB")
        for n in Z.namelist(): assert n.endswith(".flac") and "/" not in n; N[n[:-5]]=Z.read(n)
print("faltam:",sorted(set(T)-set(N)),"a mais:",sorted(set(N)-set(T))); R=[]; ruim=[]
for c,b in N.items():
    i=sf.info(io.BytesIO(b)); x,sr=sf.read(io.BytesIO(b)); 
    if (i.samplerate,i.channels,i.subtype)!=(48000,1,"PCM_16"): ruim.append((c,i.samplerate,i.channels,i.subtype))
    k=240; e=20*np.log10(np.sqrt((x[:len(x)//k*k].reshape(-1,k)**2).mean(1))+1e-7); alto=np.percentile(e,95); v=np.where(e>alto-38)[0]; a=v[0]*k/sr; d=(len(x)-(v[-1]+1)*k)/sr; f=x[:len(x)//k*k].reshape(-1,k)[e>alto-25]; R.append((c,len(x)/sr,round(a,3),round(d,3),round(20*np.log10(np.sqrt((f**2).mean())),1),round(float(np.abs(x).max()),3),round(float(max(np.abs(x[:5]).max(),np.abs(x[-5:]).max())),4)))
print("formato errado:",ruim); A=np.array([r[1:] for r in R],float)
print("total %.0f s; folga antes %.3f–%.3f (meio %.3f); depois %.3f–%.3f (meio %.3f); volume %.1f a %.1f dB (meio %.1f); pico maior %.2f; ponta %.4f"%(A[:,0].sum(),A[:,1].min(),A[:,1].max(),np.median(A[:,1]),A[:,2].min(),A[:,2].max(),np.median(A[:,2]),A[:,3].min(),A[:,3].max(),np.median(A[:,3]),A[:,4].max(),A[:,5].max()))
for r in R:
    if r[2]<0.03 or r[2]>0.16 or r[3]<0.05 or r[3]>0.35 or abs(r[4]-np.median(A[:,3]))>6 or r[5]>0.985 or r[6]>0.01: print("olhar:",r)
