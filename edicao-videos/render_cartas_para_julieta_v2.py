import json, subprocess, sys, statistics as st
import cv2, numpy as np

D = sys.argv[1]  # julieta dir
OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
segs = json.load(open(f"{D}/raw/transcript.json"))
faces = json.load(open(f"{D}/raw/faces.json"))

# ---- stills (source crops x0,y0,x1,y1) ----
ls = sorted(open(f"{D}/stills/list.txt").read().split())
def S(i): return f"{D}/stills/img/{ls[i]}"
STILL = {
    "s13": (S(13), (0, 20, 821, 780)),
    "s0c": (S(0), (60, 0, 1226, 1080)),
    "s0s": (S(0), (470, 0, 1077, 1080)),
    "s16": (S(16), (270, 600, 1955, 2160)),
    "s3":  (S(3), (0, 60, 820, 960)),
    "s6":  (S(6), (156, 0, 1844, 3000)),
    "s1":  (S(1), (1110, 520, 2104, 1440)),
    "s18c": (S(18), (50, 0, 580, 490)),
    "s18s": (S(18), (502, 0, 1280, 720)),
    "s4":  (S(4), (0, 0, 790, 732)),
    "s2":  (S(2), (760, 180, 1280, 720)),
}
_img = {}
def img(k):
    if k not in _img:
        p, c = STILL[k]; im = cv2.imread(p); _img[k] = im[c[1]:c[3], c[0]:c[2]].copy()
    return _img[k]

def kenburns(k, tw, th, p, mode):
    """p in [0,1]. zoom: 1.0->1.07 centered. pan: 93% window right->left."""
    im = img(k); h, w = im.shape[:2]
    # fit crop to target aspect (cover)
    ta = tw / th
    if w / h > ta: cw, ch = h * ta, h
    else: cw, ch = w, w / ta
    if mode == "zoom":
        z = 1 + 0.07 * p; ww, hh = cw / z, ch / z
        cx, cy = w / 2, h / 2
    else:
        ww, hh = cw * 0.93, ch * 0.93
        cy = h / 2
        span = (w - ww) if w > ww else 0
        cx = w / 2 + (span / 2 if span else cw * 0.035) * (1 - 2 * p)
    s = tw / ww
    M = np.float32([[s, 0, -(cx - ww / 2) * s], [0, s, -(cy - hh / 2) * s]])
    return cv2.warpAffine(im, M, (tw, th), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# ---- plan (segment index -> list of (from_time_or_None, plane, still, motion)) ----
plan = {0: [(None, "A", "s13", "zoom")],
        1: [(None, "A", "s0c", "zoom"), (5.6, "B", None, None)],
        2: [(None, "A", "s16", "pan")],
        3: [(None, "A", "s3", "pan")],
        8: [(None, "C", "s6", "zoom")],
        9: [(None, "A", "s1", "zoom")],
        10: [(None, "A", "s18c", "zoom"), (46.96, "A", "s0c", "pan")],
        11: [(None, "C", "s0s", "pan")],
        12: [(None, "A", "s18s", "zoom")],
        13: [(None, "A", "s4", "pan")],
        24: [(None, "A", "s2", "pan")],
        25: [(None, "A", "s16", "zoom")],
        30: [(None, "A", "s0c", "zoom")],
        32: [(None, "A", "s1", "zoom")], 33: [(None, "A", "s1", "zoom", "cont")]}

# ---- keep intervals in raw time ----
PRE, POST = 0.12, 0.22
iv = []
for i, s in enumerate(segs):
    a, b = max(0, s["s"] - PRE), s["e"] + POST
    if iv and a <= iv[-1][1]: iv[-1][1] = max(iv[-1][1], b); iv[-1][2].append(i)
    else: iv.append([a, b, [i]])
# raw -> out mapping
outstart = []; t = 0
for a, b, _ in iv: outstart.append(t); t += b - a
TOTAL = t
def r2o(r):
    for (a, b, _), o in zip(iv, outstart):
        if a <= r <= b: return o + r - a
        if r < a: return o
    return TOTAL

# ---- shots in output time ----
events = []  # (out_time, plane, still, motion)
for i, s in enumerate(segs):
    for item in plan.get(i, [(None, "B", None, None)]):
        tt = s["s"] if item[0] is None else item[0]
        events.append((r2o(max(0, tt - 0.05)), item[1], item[2], item[3], len(item) > 4))
shots = []
for e in events:
    if shots and shots[-1]["plane"] == e[1] and shots[-1]["still"] == e[2] and (e[4] or e[1] == "B"):
        continue
    shots.append({"t": e[0], "plane": e[1], "still": e[2], "motion": e[3]})
shots[0]["t"] = 0
# L-cut: picture changes 0.2 s after the audio of the new phrase starts
for sh, prev in zip(shots[1:], shots):
    if sh["plane"] != prev["plane"] or sh["still"] != prev["still"]:
        sh["t"] += 0.2
for a, b in zip(shots, shots[1:] + [{"t": TOTAL}]): a["end"] = b["t"]

# ---- face leveling per shot (raw-time medians) ----
def o2r(o):
    for (a, b, _), os_ in zip(iv, outstart):
        if o < os_ + (b - a): return a + max(0, o - os_)
    return iv[-1][1]
def face_for(t0, t1):
    r0, r1 = o2r(t0), o2r(t1)
    fs = [f for f in faces if r0 - 0.5 <= f[0] <= r1 + 0.5 and 450 < f[2] < 800]
    if len(fs) < 2: fs = [f for f in faces if 450 < f[2] < 800]
    top = st.median(f[2] for f in fs); bot = st.median(f[3] for f in fs); cx = st.median(f[1] for f in fs)
    return cx, top + 0.40 * (bot - top)  # eye line

WALL = np.array([160, 164, 157], np.uint8)
EYE_B, EYE_A = 0.355 * H, 0.60 * H
TOPH, FADE0, FADE1 = 960, 960, 961
alpha = np.ones((TOPH, 1), np.float32)
alpha[FADE0:FADE1, 0] = np.linspace(1, 0, FADE1 - FADE0)
alpha = alpha[:, :, None]

bidx = 0
for sh in shots:
    sh["cx"], sh["eye"] = face_for(sh["t"], sh["end"])
    if sh["plane"] == "B":
        sh["base"] = 1.22; bidx += 1

def frame_B(f, sh, p):
    s = sh["base"] * (1 + min(0.05, 0.0025 * (sh["end"] - sh["t"])) * p)
    cx, ey = sh["cx"], sh["eye"]
    tx = W / 2 - cx * s; ty = EYE_B - ey * s
    tx = min(0, max(W - W * s, tx)); ty = min(0, max(H - H * s, ty))
    M = np.float32([[s, 0, tx], [0, s, ty]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR)

import onnxruntime as ort
SESS = ort.InferenceSession(sys.argv[3], providers=["CPUExecutionProvider"])
_prev = {"a": None, "n": -9}
def matte(f, n):
    x = cv2.resize(f, (512, 896))[:, :, ::-1].astype(np.float32) / 255
    a = SESS.run(None, {"input": ((x - 0.5) / 0.5).transpose(2, 0, 1)[None]})[0][0, 0]
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    if _prev["a"] is not None and _prev["n"] == n - 1:
        a = 0.6 * a + 0.4 * _prev["a"]   # temporal smoothing, avoids edge flicker
    _prev["a"], _prev["n"] = a, n
    return a

def frame_A(f, sh, p, n):
    cx, ey = sh["cx"], sh["eye"]
    M = np.float32([[1, 0, W / 2 - cx], [0, 1, EYE_A - ey]])
    her = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=WALL.tolist())
    al = cv2.warpAffine(matte(f, n), M, (W, H))[:, :, None]
    canvas = her.copy()                                   # layer 1: full video (wall below the film)
    canvas[:TOPH] = kenburns(sh["still"], W, TOPH, p, sh["motion"])  # layer 2: film on top half
    return (her * al + canvas * (1 - al)).astype(np.uint8)  # layer 3: Elisandra cut out, in front

def frame_C(sh, p):
    return kenburns(sh["still"], W, H, p, sh["motion"])

# ---- decode trimmed source frames sequentially ----
LIMIT = float(sys.argv[4])
cap = cv2.VideoCapture(f"{D}/talk.mp4")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", f"{D}/talk.mp4", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-threads", "3",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-t", str(LIMIT), "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
n = 0; si = 0; boards = []
# A-shot continuation (seg 32-33 share one shot already merged)
while True:
    ok, f = cap.read()
    if not ok or n >= LIMIT * FPS: break
    t = n / FPS
    while si + 1 < len(shots) and t >= shots[si + 1]["t"]: si += 1
    sh = shots[si]; p = (t - sh["t"]) / max(0.01, sh["end"] - sh["t"]); p = min(1, max(0, p))
    out = frame_B(f, sh, p) if sh["plane"] == "B" else frame_A(f, sh, p, n) if sh["plane"] == "A" else frame_C(sh, p)
    if n == int((sh["t"] + sh["end"]) / 2 * FPS): boards.append(cv2.resize(out, (270, 480)))
    enc.stdin.write(out.tobytes()); n += 1
enc.stdin.close(); enc.wait()

# ---- prancha: one frame per shot with time, plane and phrase ----
def phrase_at(o):
    r = o2r(o)
    for s in segs:
        if s["s"] - 0.3 <= r <= s["e"] + 0.3: return s["t"].strip()
    return ""
from PIL import Image, ImageDraw, ImageFont
F1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
tiles = []
for sh, b in zip([x for x in shots if x['t'] < LIMIT], boards):
    tile = np.full((600, 270, 3), 255, np.uint8); tile[:480] = b
    im = Image.fromarray(tile[:, :, ::-1]); d = ImageDraw.Draw(im)
    lab = {"A": "TELA DIVIDIDA", "B": "ELA SOZINHA", "C": "IMAGEM CHEIA"}[sh["plane"]]
    m, sec = divmod(sh["t"], 60)
    d.text((6, 486), f"{int(m)}:{sec:04.1f}  {lab}", font=F1, fill=(170, 0, 0))
    words = phrase_at(sh["t"] + 0.3).split(); line = ""; y = 508
    for w_ in words:
        if d.textlength(line + w_, font=F2) > 256: d.text((6, y), line, font=F2, fill=(40, 40, 40)); y += 16; line = ""
        line += w_ + " "
    d.text((6, y), line, font=F2, fill=(40, 40, 40))
    tiles.append(np.array(im)[:, :, ::-1].copy())
cols = 8
while len(tiles) % cols: tiles.append(np.full((600, 270, 3), 255, np.uint8))
rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
cv2.imwrite(OUT.replace(".mp4", "_prancha.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
json.dump([{k: v for k, v in s.items()} for s in shots], open(OUT.replace(".mp4", "_shots.json"), "w"), indent=1, default=float)
print("total", round(TOTAL, 2), "shots", len(shots), "frames", n,
      "A/C share", round(sum(s["end"] - s["t"] for s in shots if s["plane"] != "B") / TOTAL, 2))
