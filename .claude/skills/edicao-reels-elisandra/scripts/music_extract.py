"""Separa musica+efeitos do audio do CapCut subtraindo a voz conhecida (versao base), com mascara para tirar o vazamento da voz,
e remove os efeitos sonoros (subtraindo o modelo de cada som)."""
import numpy as np, scipy.signal as ss, scipy.io.wavfile as wf
sr=44100
mix=np.fromfile("mix.raw",np.float32).reshape(-1,2); v=np.roll(np.fromfile("voice.raw",np.float32),-3)
n=min(len(mix),len(v)); mix=mix[:n]; v=v[:n]
NP,NO=4096,3072
_,_,V=ss.stft(v,sr,nperseg=NP,noverlap=NO); out=[]; gains=[]
for ch in range(2):
    _,_,M=ss.stft(mix[:,ch],sr,nperseg=NP,noverlap=NO); R=np.empty_like(M); HV=np.empty_like(M); Wn=128
    for a0 in range(0,M.shape[1],Wn//2):
        b0=min(M.shape[1],a0+Wn); sl=slice(max(0,a0-Wn//2),min(M.shape[1],b0+Wn//2))
        H=(M[:,sl]*V[:,sl].conj()).sum(1)/((np.abs(V[:,sl])**2).sum(1)+1e-9)
        HV[:,a0:b0]=H[:,None]*V[:,a0:b0]; R[:,a0:b0]=M[:,a0:b0]-HV[:,a0:b0]
    mask=np.abs(R)**2/(np.abs(R)**2+1.0*np.abs(HV)**2+1e-12)
    _,r=ss.istft(R*mask,sr,nperseg=NP,noverlap=NO); out.append(r[:n])
    gains.append(np.sqrt((np.abs(HV)**2).sum()/(np.abs(V)**2).sum()))
res=np.stack(out,1).astype(np.float32)
print("ganho da voz no mix do Diego (L,R):",[round(float(g),3) for g in gains])
# remover efeitos: subtrai o modelo alinhado (minimos quadrados)
b,a=ss.butter(4,2000/(sr/2),'high')
for name,pre,ts in [("sfx_flash.wav",0.05,[14.067,30.794,55.614,72.054,106.027,118.093,124.373,131.127]),
                    ("sfx_clique.wav",0.2,[9.829,20.702,35.162,66.082,83.856,108.062,127.635,137.569])]:
    _,T=wf.read(name); L=len(T)
    for t in ts:
        best=None
        for d in range(-200,201):
            i0=int((t-pre)*sr)+d; seg=res[i0:i0+L]
            g=(seg*T).sum()/(T*T).sum(); e=((seg-g*T)**2).sum()
            if best is None or e<best[0]: best=(e,d,g)
        e,d,g=best; i0=int((t-pre)*sr)+d
        before=np.abs(ss.filtfilt(b,a,res[i0:i0+L,0])).mean()
        res[i0:i0+L]-=g*T
        after=np.abs(ss.filtfilt(b,a,res[i0:i0+L,0])).mean()
        print(name,t,"ganho",round(float(g),2),"agudos antes/depois",round(float(before),4),round(float(after),4))
wf.write("music_clean.wav",sr,res)
