"""Cartas para Julieta v3: trailer clips on top (layered split screen), close continuous framing alone,
framing measured from Diego's approved Comer Rezar Amar edit, breath kept before the alivio (music change point)."""
import json, subprocess, sys, os, statistics as st
import cv2, numpy as np, onnxruntime as ort

D, OUT, MODNET = sys.argv[1], sys.argv[2], sys.argv[3]
LIMIT = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
TRAILER = f"{D}/trailer/trailer_cfr.mp4"
W, H, FPS = 1080, 1920, 30
segs = json.load(open(f"{D}/raw/transcript.json"))
faces = json.load(open(f"{D}/raw/faces.json"))

# ---------- plan: segment -> list of (word_time_or_None, plane, clips) ; clips = [(t0, t1, cx_fraction)] in trailer time
T = lambda m, s: m * 60 + s
plan = {  # trailer_cfr.mp4 times (30 fps); each range checked frame by frame: no black, logo, title card or fade
    0: [(None, "A", [(0.22, 0.8, .45), (30.35, 31.8, .55), (18.75, 19.55, .42)])],          # noiva, se sentindo sozinha
    2: [(None, "A", [(4.25, 4.95, .5), (5.9, 6.3, .5), (6.5, 7.15, .5), (8.05, 9.0, .5), (79.4, 81.05, .3)])],  # Verona ... ele so falava de trabalho
    3: [(None, "A", [(81.28, 82.72, .62), (28.3, 30.1, .58), (36.85, 38.0, .45)])],          # escutava sem ouvir
    8: [(None, "A", [(17.4, 18.55, .4), (19.85, 21.4, .5), (22.6, 24.6, .45)])],              # encontrou a carta
    9: [(None, "A", [(26.38, 27.5, .5), (104.45, 105.15, .45), (67.85, 68.55, .5), (70.55, 71.05, .5)])],  # a mulher que fugiu do amor
    10: [(None, "A", [(58.95, 60.65, .5), (60.85, 61.45, .5)]), (46.96, "A", [(41.05, 42.4, .45)])],  # a busca / Charlie
    11: [(None, "A", [(42.65, 43.8, .45), (44.0, 44.75, .5), (94.1, 94.75, .62), (48.65, 50.0, .6)])],  # com ele, algo novo
    12: [(None, "A", [(101.65, 102.38, .45), (102.55, 102.95, .32), (45.7, 46.5, .42), (123.43, 124.2, .4), (121.4, 122.25, .5), (99.95, 100.6, .5)])],
    13: [(None, "A", [(112.0, 113.3, .5), (71.95, 73.5, .4), (73.55, 75.1, .5)])],           # sonhos / se sentia vista
    24: [(None, "A", [(9.2, 10.0, .62), (0.22, 0.8, .45), (79.6, 80.5, .3), (10.2, 10.8, .5)])],              # o noivo
    25: [(None, "A", [(0.85, 1.65, .32), (11.0, 11.7, .5), (11.85, 12.25, .45), (12.4, 13.4, .5), (28.3, 29.3, .58)])],  # a vida do noivo: na cozinha dele, sozinha em Verona                                # a vida que ela queria
    30: [(None, "A", [(84.92, 85.6, .5), (50.22, 51.18, .5), (116.55, 117.0, .5), (119.5, 120.1, .5), (112.0, 112.9, .5), (129.55, 130.8, .72)])],  # alivio
    32: [(None, "A", [(107.4, 108.55, .42)])],                                               # a mulher da carta
    33: [(None, "A", [(106.4, 107.2, .45), (109.8, 110.9, .5), (126.0, 126.8, .45)])],      # 50 anos depois
}
ALIVIO = 30           # music changes from tense to light here (Diego's pattern)

# ---------- keep intervals (raw time); keep a breath before the alivio for the music change
PRE, POST = 0.12, 0.22
iv = []
for i, s in enumerate(segs):
    a, b = max(0, s["s"] - PRE), s["e"] + POST
    if i == ALIVIO - 1: b = min(segs[ALIVIO]["s"] - 0.05, s["e"] + 0.9)
    if i == len(segs) - 1: b = s["e"] + 0.9          # let the last word finish
    if iv and a <= iv[-1][1]: iv[-1][1] = max(iv[-1][1], b)
    else: iv.append([a, b])
INNER_CUTS = [(149.95, 150.3)]   # silence after "terapeuta ha mais de 8 anos" (Diego, v6)
for c0, c1 in INNER_CUTS:
    out_iv = []
    for a, b in iv:
        if a < c0 and c1 < b: out_iv += [[a, c0], [c1, b]]
        else: out_iv.append([a, b])
    iv = out_iv
iv = [[round(a * FPS) / FPS, round(b * FPS) / FPS] for a, b in iv]   # whole frames: audio and video same length
outstart, t = [], 0
for a, b in iv: outstart.append(t); t += b - a
TOTAL = t
def r2o(r):
    for (a, b), o in zip(iv, outstart):
        if a <= r <= b: return o + r - a
        if r < a: return o
    return TOTAL
def o2r(o):
    for (a, b), os_ in zip(iv, outstart):
        if o < os_ + (b - a): return a + max(0, o - os_)
    return iv[-1][1]

# ---------- shots
ev = []
for i, s in enumerate(segs):
    for item in plan.get(i, [(None, "B", None)]):
        tt = s["s"] if item[0] is None else item[0]
        ev.append({"t": round(r2o(max(0, tt - 0.1)) * FPS) / FPS, "plane": item[1], "clips": item[2], "seg": i})
shots = []
for e in ev:
    if shots and e["plane"] == "B" and shots[-1]["plane"] == "B" and (e["seg"] != ALIVIO):
        continue                                   # consecutive phrases alone = one continuous shot
    shots.append(e)
shots[0]["t"] = 0
# a layout change lands on the same frame as the nearby jump cut (removed pause), never a few frames apart
for sh in shots[1:]:
    near = [o for o in outstart if abs(o - sh["t"]) <= 0.35]
    if near: sh["t"] = min(near, key=lambda o: abs(o - sh["t"]))
for a, b in zip(shots, shots[1:] + [{"t": TOTAL}]): a["end"] = b["t"]
alivio_t = r2o(segs[ALIVIO]["s"])

def face_for(t0, t1):
    r0, r1 = o2r(t0), o2r(t1)
    fs = [f for f in faces if r0 - 0.5 <= f[0] <= r1 + 0.5 and 450 < f[2] < 800] or [f for f in faces if 450 < f[2] < 800]
    top, bot, cx = st.median(f[2] for f in fs), st.median(f[3] for f in fs), st.median(f[1] for f in fs)
    return cx, top + 0.40 * (bot - top)
for sh in shots:
    sh["cx"], sh["eye"] = face_for(sh["t"], sh["end"])
    if sh["plane"] == "B":
        late = sh["t"] >= alivio_t - 0.5
        sh["s0"], sh["eyeline"] = (1.48, 0.33) if late else (1.35, 0.29)

# ---------- trailer clips -> 1080x960 frame lists (cropped around cx, 30 fps)
TOPH = 990
os.makedirs(f"{D}/clips", exist_ok=True)
_cache = {}
def clip_frames(c):
    key = c
    if key in _cache: return _cache[key]
    t0, t1, cx = c
    fn = f"{D}/clips/c_{t0:.2f}_{t1:.2f}_{cx:.2f}.mp4"
    if not os.path.exists(fn):
        sc_w = int(round(1168 * TOPH / 476 / 2) * 2)  # trailer_cfr keeps 1168x476
        x = int(min(max(0, cx * sc_w - W / 2), sc_w - W))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", TRAILER, "-t", f"{t1-t0:.3f}",
                        "-vf", f"fps={FPS},scale={sc_w}:{TOPH}:flags=lanczos,crop={W}:{TOPH}:{x}:0,unsharp=5:5:0.6",
                        "-an", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", fn], check=True)
    cap = cv2.VideoCapture(fn); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    _cache.clear(); _cache[key] = fr          # keep only one clip in memory
    return fr

def film_at(sh, tt):
    """frame of the film for output time tt inside shot sh; clips share the slot proportionally, slowed to >=0.65x, else hold."""
    clips = sh["clips"]; dur = sh["end"] - sh["t"]
    lens = [c[1] - c[0] for c in clips]; tot = sum(lens)
    slots = [dur * l / tot for l in lens]
    x = tt - sh["t"]
    for c, l, sl in zip(clips, lens, slots):
        if x < sl or c is clips[-1]:
            rate = min(1.0, max(0.7, l / max(sl, 1e-3)))
            fr = clip_frames(c)
            return fr[min(len(fr) - 1, int(x * rate * FPS))]
        x -= sl

if os.environ.get("CHECK_ONLY"):
    for sh in shots:
        if sh["plane"] != "A": continue
        dur = sh["end"] - sh["t"]; tot = sum(c[1] - c[0] for c in sh["clips"])
        print(f"{sh['t']:6.1f}s dur {dur:4.1f}  clips {tot:4.1f}  hold {max(0, dur - tot / 0.75):3.1f}s")
        for c in sh["clips"]:
            fr = clip_frames(c); lum = [f.mean() for f in fr]
            bad = [i for i, l in enumerate(lum) if l < 25 or l > 215]
            if bad: print("   PROBLEMA", c, "quadros", bad[:5], "lum", [round(lum[i]) for i in bad[:5]])
    sys.exit()
# ---------- matte
SESS = ort.InferenceSession(MODNET, providers=["CPUExecutionProvider"])
_prev = {"a": None, "n": -9}
def matte(f, n):
    x = cv2.resize(f, (512, 896))[:, :, ::-1].astype(np.float32) / 255
    a = SESS.run(None, {"input": ((x - 0.5) / 0.5).transpose(2, 0, 1)[None]})[0][0, 0]
    a = cv2.resize(a, (W, H))
    if _prev["a"] is not None and _prev["n"] == n - 1: a = 0.6 * a + 0.4 * _prev["a"]
    _prev["a"], _prev["n"] = a, n
    return a

WALL = [160, 164, 157]
FEATHER_PX = int(os.environ.get("FEATHER_PX", 240))
_f = np.ones(TOPH, np.float32)
_x = np.linspace(0, 1, FEATHER_PX); _f[TOPH - FEATHER_PX:] = 1 - _x * _x * (3 - 2 * _x)   # smoothstep fade over the last FEATHER_PX rows
FEATHER = _f[:, None, None]
def frame_B(f, sh, p):
    s = sh["s0"] * (1 + min(0.05, 0.0025 * (sh["end"] - sh["t"])) * p)
    tx = min(0, max(W - W * s, W / 2 - sh["cx"] * s)); ty = min(0, max(H - H * s, sh["eyeline"] * H - sh["eye"] * s))
    return cv2.warpAffine(f, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_LINEAR)

def frame_A(f, sh, tt, n):
    s = 1.14
    M = np.float32([[s, 0, W / 2 - sh["cx"] * s], [0, s, 0.68 * H - sh["eye"] * s]])
    her = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=WALL)
    al = cv2.warpAffine(matte(f, n), M, (W, H))[:, :, None]
    canvas = her.astype(np.float32)
    canvas[:TOPH] = film_at(sh, tt) * FEATHER + canvas[:TOPH] * (1 - FEATHER)   # soft edge, like CapCut's mask feather
    return (her * al + canvas * (1 - al)).astype(np.uint8)

# ---------- talk track (reuse cut parts if intervals unchanged)
os.makedirs(f"{D}/parts4", exist_ok=True)
with open(f"{D}/parts4/list.txt", "w") as lst:
    for i, (a, b) in enumerate(iv):
        fn = f"{D}/parts4/p{i:03d}.mov"; nfr = int(round((b - a) * FPS))
        if not os.path.exists(fn):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/raw/raw_cfr.mov", "-filter_complex",
                            f"[0:v]trim=start_frame={int(round(a * FPS))}:end_frame={int(round(a * FPS)) + nfr},setpts=PTS-STARTPTS[v];"
                            f"[0:a]atrim=start={a:.6f}:end={a + nfr / FPS:.6f},asetpts=PTS-STARTPTS,apad=whole_dur={nfr / FPS:.6f}[a]",
                            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-threads", "2",
                            "-c:a", "pcm_s16le", "-ar", "48000", fn], check=True)
        lst.write(f"file 'p{i:03d}.mov'\n")
if not os.environ.get("PRANCHA_ONLY"): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/parts4/list.txt", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", f"{D}/talk4.mp4"], check=True)

if os.environ.get("PRANCHA_ONLY"):
    boards = {}; vc = cv2.VideoCapture(OUT)
    for si, sh in enumerate(shots):
        vc.set(1, int((sh["t"] + sh["end"]) / 2 * FPS)); ok, fr = vc.read()
        if ok: boards[si] = cv2.resize(fr, (270, 480))
else:
    TEST = {int(x) for x in os.environ.get("TEST_FRAMES", "").split(",") if x}
    cap = cv2.VideoCapture(f"{D}/talk4.mp4")
    enc = None if TEST else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{D}/talk4.mp4", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-threads", "3",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", "-t", str(min(LIMIT, TOTAL)), "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    n = si = 0; boards = {}
    while True:
        ok, f = cap.read()
        if not ok or n >= min(LIMIT, TOTAL) * FPS - 1: break
        if TEST and n > max(TEST): break
        tt = n / FPS
        while si + 1 < len(shots) and tt >= shots[si + 1]["t"]: si += 1
        sh = shots[si]; p = min(1, max(0, (tt - sh["t"]) / max(0.01, sh["end"] - sh["t"])))
        if TEST:
            if n in TEST and sh["plane"] == "A": cv2.imwrite(f"{D}/frames/test_{n}.jpg", frame_A(f, sh, tt, n))
            n += 1; continue
        out = frame_B(f, sh, p) if sh["plane"] == "B" else frame_A(f, sh, tt, n)
        if n == int((sh["t"] + sh["end"]) / 2 * FPS): boards[si] = cv2.resize(out, (270, 480))
        enc.stdin.write(out.tobytes()); n += 1
    if TEST: sys.exit()
    enc.stdin.close(); enc.wait()

# ---------- prancha
from PIL import Image, ImageDraw, ImageFont
F1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
def phrase_at(o):
    r = o2r(o)
    for s in segs:
        if s["s"] - 0.3 <= r <= s["e"] + 0.3: return s["t"].strip()
    return ""
tiles = []
for si, b in sorted(boards.items()):
    sh = shots[si]
    tile = np.full((600, 270, 3), 255, np.uint8); tile[:480] = b
    im = Image.fromarray(tile[:, :, ::-1]); d = ImageDraw.Draw(im)
    m, sec = divmod(sh["t"], 60)
    lab = "TELA DIVIDIDA" if sh["plane"] == "A" else "ELA SOZINHA"
    mus = "  ♪ leve" if sh["t"] >= alivio_t - 0.5 else "  ♪ tensa"
    d.text((6, 486), f"{int(m)}:{sec:04.1f} {lab}{mus}", font=F1, fill=(170, 0, 0))
    line, y = "", 508
    for w_ in phrase_at(sh["t"] + 0.3).split():
        if d.textlength(line + w_, font=F2) > 256: d.text((6, y), line, font=F2, fill=(40, 40, 40)); y += 16; line = ""
        line += w_ + " "
    d.text((6, y), line, font=F2, fill=(40, 40, 40))
    tiles.append(np.array(im)[:, :, ::-1].copy())
cols = 8
while len(tiles) % cols: tiles.append(np.full((600, 270, 3), 255, np.uint8))
cv2.imwrite(OUT.replace(".mp4", "_prancha.jpg"), np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
m, sec = divmod(alivio_t, 60)
print("total", round(TOTAL, 2), "shots", len(shots), "alivio (troca de musica) em", f"{int(m)}:{sec:04.1f}",
      "split share", round(sum(s["end"] - s["t"] for s in shots if s["plane"] == "A") / TOTAL, 2))
