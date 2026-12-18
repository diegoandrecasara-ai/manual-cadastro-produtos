import sys, subprocess, numpy as np, cv2, onnxruntime as ort
sys.path.insert(0, "/tmp/claude-0/-home-user-manual-cadastro-produtos/f819f2ba-9b8f-574c-964f-c0e09d946823/scratchpad")
import ritual_cards as rc
S = "/tmp/claude-0/-home-user-manual-cadastro-produtos/f819f2ba-9b8f-574c-964f-c0e09d946823/scratchpad"
SRC = f"{S}/bridget2/raw/ritual.mov"; OUT = f"{S}/ritual_arte"
W, H, TOPH, FP = 1080, 1920, 990, 240
SESS = ort.InferenceSession(f"{S}/models/modnet.onnx", providers=["CPUExecutionProvider"])
cc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
_f = np.ones(TOPH, np.float32); _x = np.linspace(0, 1, FP); _f[TOPH - FP:] = 1 - _x * _x * (3 - 2 * _x); FE = _f[:, None, None]
def grab(t):
    b = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"])
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
g = cv2.cvtColor(cv2.resize(grab(10), (540, 960)), cv2.COLOR_BGR2GRAY); x, y, w, h = max(cc.detectMultiScale(g, 1.1, 5, minSize=(100, 100)), key=lambda r: r[2] * r[3])
CX, EYE = (x + w / 2) * 2, (y + 0.4 * h) * 2
M = np.float32([[1, 0, W / 2 - CX], [0, 1, 0.68 * H - EYE]])
def matte(f):
    z = cv2.resize(f, (512, 896))[:, :, ::-1].astype(np.float32) / 255
    return cv2.resize(SESS.run(None, {"input": ((z - .5) / .5).transpose(2, 0, 1)[None]})[0][0, 0], (W, H))
def comp(f, card, al=None):
    her = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    a = cv2.warpAffine(matte(f) if al is None else al, M, (W, H))[:, :, None]
    top = cv2.cvtColor(np.array(card.convert("RGB")), cv2.COLOR_RGB2BGR).astype(np.float32)
    can = her.astype(np.float32); can[:TOPH] = top * FE + can[:TOPH] * (1 - FE)
    return (her * a + can * (1 - a)).astype(np.uint8)
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        cards = [("1_abertura", lambda t: rc.card_abertura(t), 2.0),
                 ("2_passo", lambda t: rc.card_passo(t, 1, "Escreva uma carta para você mesma"), 3.0),
                 ("3_carta", lambda t: rc.card_carta(t, "Quem eu sou", ["Sou leal, gentil e verdadeira.", "Valorizo a família e a fé.", "Mereço um amor tranquilo."]), 6.0),
                 ("4_nao_aceito", lambda t: rc.card_carta(t, "O que eu não aceito mais", ["Migalhas de atenção.", "Esperar mensagem de quem some.", "Homem indisponível."], riscar=True), 7.0),
                 ("5_fecho", lambda t: rc.card_fecho(t, "Está feito."), 2.5)]
        f = grab(45); al = matte(f); tiles = []
        for name, fn, t in cards:
            im = comp(f, fn(t), al); cv2.imwrite(f"{OUT}/{name}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 88]); tiles.append(cv2.resize(im, (360, 640)))
        cv2.imwrite(f"{OUT}/prancha.jpg", np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:   # amostra animada: 'Comece falando de voce' com a carta sendo escrita
        t0, dur = 41.6, 9.0
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0}", "-i", SRC, "-t", f"{dur}", "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-ss", f"{t0}", "-t", f"{dur}", "-i", SRC,
                                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", f"{OUT}/amostra_carta.mp4"], stdin=subprocess.PIPE)
        n = 0; prev = None
        while True:
            b = dec.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            f = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = n / 30
            card = rc.card_passo(t, 2, "Comece falando de você") if t < 2.2 else rc.card_carta(t - 2.2, "Quem eu sou", ["Sou leal, gentil e verdadeira.", "Valorizo a família e a fé.", "Mereço um amor tranquilo."])
            al = matte(f); al = al if prev is None else 0.6 * al + 0.4 * prev; prev = al
            enc.stdin.write(comp(f, card, al).tobytes()); n += 1
        enc.stdin.close(); enc.wait()
