import sys,cv2,numpy as np,importlib.util,json
from PIL import Image,ImageDraw,ImageFont
cfg=json.load(open(sys.argv[1])); out=sys.argv[2]
sp=importlib.util.spec_from_file_location("p",cfg["plan"]); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",11)
cap=cv2.VideoCapture(cfg["trailer"]); cw=1080/(cfg.get("trailer_w",1168)*990/cfg["trailer_h"]); W=96; Hh=52; rows=[]; maxc=0
for key,clips in m.PLAN:
    if not clips: continue
    tiles=[]
    for a,b,cx in clips:
        for t in (a+0.03,(a+b)/2,b-0.05):
            cap.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*30))); ok,f=cap.read()
            f=cv2.resize(f,(W,Hh)); x0=int(max(0,min(1-cw,cx-cw/2))*W); cv2.rectangle(f,(x0,0),(x0+int(cw*W),Hh-1),(0,255,255),1)
            im=Image.fromarray(f[:,:,::-1]); ImageDraw.Draw(im).text((2,1),f"{t:.1f}",font=F,fill=(255,255,0)); tiles.append(np.array(im))
    lab=Image.fromarray(np.full((Hh,130,3),255,np.uint8)); ImageDraw.Draw(lab).text((2,18),key[:18],font=F,fill=(0,0,0))
    rows.append(np.hstack([np.array(lab)]+tiles)); maxc=max(maxc,rows[-1].shape[1])
Image.fromarray(np.vstack([np.pad(r,((0,2),(0,maxc-r.shape[1]),(0,0))) for r in rows])).save(out,quality=85)
