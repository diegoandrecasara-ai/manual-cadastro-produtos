import numpy as np, scipy.io.wavfile as wf, scipy.signal as ss
sr,res=wf.read("music_sfx_ml.wav")
b,a=ss.butter(4,2000/(sr/2),'high'); hp=ss.filtfilt(b,a,res,axis=0).mean(1)
def align(ts):
    out=[]
    ref=hp[int((ts[0]-0.02)*sr):int((ts[0]+0.15)*sr)]
    for t in ts:
        best=None
        for d in range(-int(0.01*sr),int(0.01*sr)):
            s=hp[int((t-0.02)*sr)+d:int((t-0.02)*sr)+d+len(ref)]; c=np.dot(s,ref)/np.linalg.norm(s)
            if best is None or c>best[0]: best=(c,d)
        out.append(t+best[1]/sr)
    return out
def template(ts,pre,post,name):
    ts=align(ts); L=int((pre+post)*sr)
    segs=np.stack([res[int((t-pre)*sr):int((t-pre)*sr)+L] for t in ts]); avg=segs.mean(0)
    noise=np.stack([res[int((t-pre-0.9)*sr):int((t-pre-0.9)*sr)+L] for t in ts])
    out=[]
    for ch in range(2):
        f,_,A=ss.stft(avg[:,ch],sr,nperseg=1024)
        nm=np.mean([np.abs(ss.stft(n[:,ch],sr,nperseg=1024)[2]).mean(1) for n in noise],0)[:,None]/np.sqrt(len(ts))*1.8
        G=np.maximum(0.05,1-nm/np.maximum(np.abs(A),1e-9))
        _,x=ss.istft(A*G,sr,nperseg=1024); out.append(x[:L])
    x=np.stack(out,1); fade=np.ones(L); n=int(0.005*sr); fade[:n]=np.linspace(0,1,n); m=int(0.06*sr); fade[-m:]=np.linspace(1,0,m); x*=fade[:,None]
    wf.write(name,sr,x.astype(np.float32)); print(name,"pico",round(float(np.abs(x).max()),3),[round(t,3) for t in ts])
template([14.067,30.794,55.614,72.054,106.027,118.094,124.374,131.127],0.05,0.6,"sfx_flash.wav")
template([9.829,20.702,35.162,66.082,83.855,108.062,127.635,137.569],0.2,0.45,"sfx_clique.wav")
