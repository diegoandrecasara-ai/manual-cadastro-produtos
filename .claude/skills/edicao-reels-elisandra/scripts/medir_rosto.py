import cv2,sys,json
cap=cv2.VideoCapture(sys.argv[1]); fps=cap.get(5); n=int(cap.get(7))
cc=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
res=[]
for i in range(0,n,15):
    cap.set(1,i); ok,f=cap.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2GRAY)
    fs=cc.detectMultiScale(g,1.1,5,minSize=(100,100))
    if len(fs):
        x,y,w,h=max(fs,key=lambda r:r[2]*r[3]); res.append([float(i/fps),float((x+w/2)*2),float(y*2),float((y+h)*2),float(w*2)])
json.dump(res,open(sys.argv[2],"w"))
import statistics as st
print(len(res), "cx",st.median(r[1] for r in res),"top",st.median(r[2] for r in res),"bot",st.median(r[3] for r in res),"w",st.median(r[4] for r in res))
print("top range",min(r[2] for r in res),max(r[2] for r in res),"cx range",min(r[1] for r in res),max(r[1] for r in res))
