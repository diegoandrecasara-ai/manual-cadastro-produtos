import cv2,json,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
d=sys.argv[1]; sc=json.load(open(f"{d}/clean_scenes.json")); cap=cv2.VideoCapture(f"{d}/trailer_cfr.mp4")
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",14)
tiles=[]
for i,(a,b) in enumerate(sc):
    cap.set(cv2.CAP_PROP_POS_FRAMES,int((a+b)/2*30)); ok,f=cap.read()
    im=Image.fromarray(cv2.resize(f,(300,160))[:,:,::-1]); dr=ImageDraw.Draw(im); dr.rectangle([0,0,130,17],fill=(0,0,0)); dr.text((3,1),f"#{i} {a:.1f}-{b:.1f}",font=F,fill=(255,255,0)); tiles.append(np.array(im))
per=36
for h in range(0,len(tiles),per):
    t=tiles[h:h+per]
    while len(t)%6: t.append(np.zeros_like(t[0]))
    Image.fromarray(np.vstack([np.hstack(t[i:i+6]) for i in range(0,len(t),6)])).save(f"{d}/scenes_big_{h//per}.jpg",quality=86)
print(len(tiles))
