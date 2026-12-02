"""Mapa de cenas limpas de um trailer (ou cena de filme) para escolher trechos sem preto, clarao, logo ou cartao.
Uso: python3 -I mapa_cenas_trailer.py trailer.mp4 pasta_saida
1) converte para 30 fps fixo (gravacao de tela tem taxa variavel), 2) detecta cortes e luminancia,
3) salva clean_scenes.json e clean_scenes.jpg (inicio, meio e fim de cada cena com o tempo)."""
import cv2, json, sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
cfr = f"{out}/trailer_cfr.mp4"
if not os.path.exists(cfr):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "fps=30", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-an", cfr], check=True)
cap = cv2.VideoCapture(cfr); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(cv2.resize(f, (146, 60)))
lum = np.array([f.mean() for f in fr])
diff = np.array([99] + [np.abs(fr[i].astype(np.float32) - fr[i - 1]).mean() for i in range(1, len(fr))])
cuts = [0] + [i for i in range(1, len(fr)) if diff[i] > 20] + [len(fr)]
scenes = []
for a, b in zip(cuts, cuts[1:]):
    good = [i for i in range(a, b) if 25 < lum[i] < 215]
    if len(good) < 12: continue
    runs, s, p = [], good[0], good[0]
    for i in good[1:]:
        if i != p + 1: runs.append((s, p)); s = i
        p = i
    runs.append((s, p)); s, e = max(runs, key=lambda r: r[1] - r[0])
    if e - s >= 12: scenes.append((round((s + 2) / 30, 2), round((e - 1) / 30, 2)))
json.dump(scenes, open(f"{out}/clean_scenes.json", "w"))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
cap = cv2.VideoCapture(cfr); tiles = []
for i, (a, b) in enumerate(scenes):
    row = []
    for t in (a, (a + b) / 2, b):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * 30)); ok, f = cap.read(); row.append(cv2.resize(f, (117, 48)))
    im = Image.fromarray(np.hstack(row)[:, :, ::-1]); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 140, 13], fill=(0, 0, 0)); d.text((2, 0), f"#{i} {a:.2f}-{b:.2f}", font=F, fill=(255, 255, 0))
    tiles.append(np.array(im))
while len(tiles) % 5: tiles.append(np.zeros_like(tiles[0]))
Image.fromarray(np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)])).save(f"{out}/clean_scenes.jpg", quality=88)
print(len(scenes), "cenas limpas")
