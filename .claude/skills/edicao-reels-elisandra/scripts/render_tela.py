"""Vidas Passadas - etapa 2: tela dividida em camadas sobre o video ja cortado (etapa 1).
Uso: python3 -I render_tela.py config.json <saida.mp4> <modnet.onnx>   (CHECK_ONLY=1 so confere os trechos)
config: {"talk": video cortado, "trailer": trailer_cfr.mp4, "trailer_w": 1168, "trailer_h": 618, "plan": plano.py, "segs": e1.json,
         "faces": e1_faces.json, "parts": cut/parts.json, "clips": pasta de cache}"""
import json, subprocess, sys, os, statistics as st, unicodedata
import cv2, numpy as np
CFG = json.load(open(sys.argv[1])); OUT, MODNET = sys.argv[2], sys.argv[3]
import importlib.util
_sp = importlib.util.spec_from_file_location("plano", CFG["plan"]); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m); PLAN = _m.PLAN
TALK = CFG["talk"]; TRAILER = CFG["trailer"]
W, H, FPS = 1080, 1920, 30
TOPH = 990; FEATHER_PX = 240
segs = json.load(open(CFG["segs"]))
faces = json.load(open(CFG["faces"]))
parts = json.load(open(CFG["parts"]))
edits, t = [], 0
for _, a, b in parts: edits.append(t); t += b - a
TOTAL = t

def norm(x): return unicodedata.normalize("NFKD", x.lower()).encode("ascii", "ignore").decode().strip(" ,.")
keys = [(norm(k), c) for k, c in PLAN]

# ---------- shots: each phrase is A (film on top) or B (Elisandra full screen)
shots = []
for s in segs:
    txt = norm(s["t"]); match = next((c for k, c in keys if k in txt[:len(k) + 20]), "none")
    if match is None and shots and shots[-1]["plane"] == "A": continue        # continuation of the previous A shot
    plane = "B" if match == "none" else "A"
    if plane == "B" and shots and shots[-1]["plane"] == "B": continue          # phrases alone = one continuous shot
    t0 = max(0, s["s"] - 0.1)
    near = [e for e in edits if abs(e - t0) <= 0.35]
    if near: t0 = min(near, key=lambda e: abs(e - t0))                           # change on the same frame as the edit
    shots.append({"t": round(t0 * FPS) / FPS, "plane": plane, "clips": None if plane == "B" else match, "txt": s["t"].strip()})
shots[0]["t"] = 0
for a, b in zip(shots, shots[1:] + [{"t": TOTAL}]): a["end"] = b["t"]

# esticar cada trecho ate o fim limpo da propria cena quando os trechos nao cobrem a fala (sem congelar)
SCENES = json.load(open(CFG["scenes"])) if CFG.get("scenes") else []
def scene_of(t):
    return next((sc for sc in SCENES if sc[0] - 0.05 <= t <= sc[1] + 0.05), None)
for sh in shots:
    if sh["plane"] != "A": continue
    dur = sh["end"] - sh["t"]; need = dur * 0.75
    clips = [list(c) for c in sh["clips"]]
    if sum(c[1] - c[0] for c in clips) < need:
        for c in clips:
            sc = scene_of(c[0])
            if sc: c[0], c[1] = max(sc[0], min(c[0], sc[0] + 0.0)), max(c[1], sc[1] - 0.05)
    sh["clips"] = [tuple(round(x, 2) for x in c) for c in clips]

def face_for(t0, t1):
    fs = [f for f in faces if t0 - 0.5 <= f[0] <= t1 + 0.5 and 400 < f[2] < 900] or [f for f in faces if 400 < f[2] < 900]
    top, bot, cx = st.median(f[2] for f in fs), st.median(f[3] for f in fs), st.median(f[1] for f in fs)
    return cx, top + 0.40 * (bot - top)
for sh in shots: sh["cx"], sh["eye"] = face_for(sh["t"], sh["end"])

# ---------- trailer clips
os.makedirs(CFG["clips"], exist_ok=True); _cache = {}
SC_W = int(round(CFG.get("trailer_w", 1168) * TOPH / CFG["trailer_h"] / 2) * 2)
def make_clip(src, t0, t1, cx, z, fn, sc_w):
    """recorte 1080x990 do filme; z<1 = menos zoom (filme menor, laterais com a propria cena desfocada)"""
    x = int(min(max(0, cx * sc_w - W / 2), sc_w - W))
    eq = CFG.get("bright_eq", "") if (t0 >= CFG.get("bright_from", 1e9) or any(a <= t0 < b for a, b in CFG.get("bright_ranges", []))) else ""
    if z >= 1:
        cmd = ["-vf", f"fps={FPS},scale={sc_w}:{TOPH}:flags=lanczos,crop={W}:{TOPH}:{x}:0,unsharp=5:5:0.5" + eq]
    else:
        fw, fh = int(sc_w * z / 2) * 2, int(TOPH * z / 2) * 2; cw = min(W, fw); xz = int(min(max(0, cx * fw - cw / 2), fw - cw))
        cmd = ["-filter_complex", f"[0:v]fps={FPS},split[a][b];[a]scale={sc_w}:{TOPH},crop={W}:{TOPH}:{x}:0,gblur=sigma=30[bg];"
               f"[b]scale={fw}:{fh}:flags=lanczos,crop={cw}:{fh}:{xz}:0,unsharp=5:5:0.5{eq},format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*min(1,Y/110)'[fg];"
               f"[bg][fg]overlay={(W - cw) // 2}:{TOPH - fh},format=yuv420p"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{t1 - t0:.3f}"] + cmd + ["-an", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", fn], check=True)
def clip_frames(c):
    if c in _cache: return _cache[c]
    t0, t1, cx = c[:3]; z = c[3] if len(c) > 3 else 1.0
    fn = os.path.join(CFG["clips"], f"c_{t0:.2f}_{t1:.2f}_{cx:.2f}_{z:.2f}.mp4")
    if not os.path.exists(fn): make_clip(TRAILER, t0, t1, cx, z, fn, SC_W)
    cap = cv2.VideoCapture(fn); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    _cache.clear(); _cache[c] = fr
    return fr
def film_at(sh, tt):
    clips = sh["clips"]; dur = sh["end"] - sh["t"]; lens = [c[1] - c[0] for c in clips]; tot = sum(lens)
    x = tt - sh["t"]
    for c, l in zip(clips, lens):
        sl = dur * l / tot
        if x < sl or c is clips[-1]:
            rate = min(1.0, max(0.7, l / max(sl, 1e-3))); fr = clip_frames(c)
            return fr[min(len(fr) - 1, int(x * rate * FPS))]
        x -= sl

if os.environ.get("CHECK_ONLY"):
    for sh in shots:
        dur = sh["end"] - sh["t"]
        if sh["plane"] == "A":
            tot = sum(c[1] - c[0] for c in sh["clips"])
            bad = [c for c in sh["clips"] for f in clip_frames(c) if f.mean() < 25 or f.mean() > 215]
            print(f"{sh['t']:6.1f}s A dur {dur:4.1f} clips {tot:4.1f} hold {max(0, dur - tot / 0.7):3.1f}  {'PROBLEMA ' + str(set(bad)) if bad else ''} | {sh['txt'][:60]}")
        else: print(f"{sh['t']:6.1f}s B dur {dur:4.1f} | {sh['txt'][:60]}")
    sys.exit()

import onnxruntime as ort
SESS = ort.InferenceSession(MODNET, providers=["CPUExecutionProvider"]); _prev = {"a": None, "n": -9}
def matte(f, n):
    x = cv2.resize(f, (512, 896))[:, :, ::-1].astype(np.float32) / 255
    a = cv2.resize(SESS.run(None, {"input": ((x - 0.5) / 0.5).transpose(2, 0, 1)[None]})[0][0, 0], (W, H))
    if _prev["a"] is not None and _prev["n"] == n - 1: a = 0.6 * a + 0.4 * _prev["a"]
    _prev["a"], _prev["n"] = a, n
    return a
WALL = [160, 164, 157]
_f = np.ones(TOPH, np.float32); _x = np.linspace(0, 1, FEATHER_PX); _f[TOPH - FEATHER_PX:] = 1 - _x * _x * (3 - 2 * _x)
FEATHER = _f[:, None, None]
S_B, EYE_B = 1.17, 0.29          # Elisandra inteira: rosto do mesmo tamanho de Cartas para Julieta, sem zoom (o Diego faz os zooms)
S_A, EYE_A = 1.0, 0.68
def frame_B(f, sh):
    s = S_B; tx = min(0, max(W - W * s, W / 2 - sh["cx"] * s)); ty = min(0, max(H - H * s, EYE_B * H - sh["eye"] * s))
    return cv2.warpAffine(f, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_LINEAR)
def frame_A(f, sh, tt, n):
    M = np.float32([[S_A, 0, W / 2 - sh["cx"] * S_A], [0, S_A, EYE_A * H - sh["eye"] * S_A]])
    her = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=WALL)
    al = cv2.warpAffine(matte(f, n), M, (W, H))[:, :, None]
    canvas = her.astype(np.float32); canvas[:TOPH] = film_at(sh, tt) * FEATHER + canvas[:TOPH] * (1 - FEATHER)
    return (her * al + canvas * (1 - al)).astype(np.uint8)

cap = cv2.VideoCapture(TALK)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", TALK, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-threads", "3",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
n = si = 0; boards = {}
NF = int(round(TOTAL * FPS))
while n < NF:
    ok, f = cap.read()
    if not ok: break
    tt = n / FPS
    while si + 1 < len(shots) and tt >= shots[si + 1]["t"]: si += 1
    sh = shots[si]
    out = frame_B(f, sh) if sh["plane"] == "B" else frame_A(f, sh, tt, n)
    if n == int((sh["t"] + sh["end"]) / 2 * FPS): boards[si] = cv2.resize(out, (270, 480))
    enc.stdin.write(out.tobytes()); n += 1
enc.stdin.close(); enc.wait()

from PIL import Image, ImageDraw, ImageFont
F1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15); F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
tiles = []
for si, b in sorted(boards.items()):
    sh = shots[si]; tile = np.full((600, 270, 3), 255, np.uint8); tile[:480] = b
    im = Image.fromarray(tile[:, :, ::-1]); d = ImageDraw.Draw(im); m, sec = divmod(sh["t"], 60)
    d.text((6, 486), f"{int(m)}:{sec:04.1f} {'TELA DIVIDIDA' if sh['plane'] == 'A' else 'ELA INTEIRA'}", font=F1, fill=(170, 0, 0))
    line, y = "", 508
    for w_ in sh["txt"].split():
        if d.textlength(line + w_, font=F2) > 256: d.text((6, y), line, font=F2, fill=(40, 40, 40)); y += 16; line = ""
        line += w_ + " "
    d.text((6, y), line, font=F2, fill=(40, 40, 40)); tiles.append(np.array(im)[:, :, ::-1].copy())
while len(tiles) % 8: tiles.append(np.full((600, 270, 3), 255, np.uint8))
cv2.imwrite(OUT.replace(".mp4", "_prancha.jpg"), np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
print("total", round(TOTAL, 2), "planos", len(shots), "tela dividida", round(sum(s["end"] - s["t"] for s in shots if s["plane"] == "A") / TOTAL, 2))
