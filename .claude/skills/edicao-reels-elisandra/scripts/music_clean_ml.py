"""Musica sem a voz: separacao por IA (UVR-MDX-NET-Inst_HQ_3, audio-separator) no audio do CapCut -> music_sfx_ml.wav;
aqui so tira os efeitos sonoros embutidos (subtrai o modelo alinhado de cada som)."""
import numpy as np, scipy.io.wavfile as wf
sr,res=wf.read("music_sfx_ml.wav"); res=res.astype(np.float32).copy()
for name,pre,ts in [("sfx_flash.wav",0.05,[14.067,30.794,55.614,72.054,106.027,118.093,124.373,131.127]),
                    ("sfx_clique.wav",0.2,[9.829,20.702,35.162,66.082,83.856,108.062,127.635,137.569])]:
    _,T=wf.read(name); L=len(T)
    for t in ts:
        best=None
        for d in range(-200,201):
            i0=int((t-pre)*sr)+d; seg=res[i0:i0+L]; g=(seg*T).sum()/(T*T).sum(); e=((seg-g*T)**2).sum()
            if best is None or e<best[0]: best=(e,d,g)
        e,d,g=best; i0=int((t-pre)*sr)+d; res[i0:i0+L]-=g*T; print(name,t,round(float(g),2))
wf.write("music_clean.wav",sr,res)
