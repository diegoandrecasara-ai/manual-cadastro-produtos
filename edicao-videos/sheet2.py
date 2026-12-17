import sys, subprocess, numpy as np, cv2
# uso: sheet2.py video t0 t1 step out.jpg
v,t0,t1,st,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
tiles=[]; t=t0
while t<=t1+1e-6:
    b=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",v,"-frames:v","1","-vf","scale=300:-2","-f","rawvideo","-pix_fmt","bgr24","-"])
    h=len(b)//(300*3); f=np.frombuffer(b,np.uint8).reshape(h,300,3).copy()
    cv2.putText(f,f"{t:.1f}",(4,18),cv2.FONT_HERSHEY_SIMPLEX,0.55,(0,255,255),2); tiles.append(f); t+=st
while len(tiles)%6: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out,np.vstack([np.hstack(tiles[i:i+6]) for i in range(0,len(tiles),6)]),[cv2.IMWRITE_JPEG_QUALITY,80])
