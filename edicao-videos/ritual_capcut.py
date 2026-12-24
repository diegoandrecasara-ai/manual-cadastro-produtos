"""Aplica no ritual (v4) o estilo da edicao do Diego no CapCut (aprendido no Bridget video 1):
flash branco nas trocas de tela com som de flash/clique alternados, zoom lento com ela sozinha, preto e branco na frase de dor,
legendas brancas minusculas com sombra, e a musica dele (intro calma, entrada no 1o flash, troca de tom no final)."""
import json, subprocess, numpy as np, cv2, scipy.io.wavfile as wf, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = "/home/user/manual-cadastro-produtos/videos-finais/Bridget Jones - video 2 ritual - tela com artes v4.mp4"
OUT = "ritual_capcut.mp4"; W, H, FPS = 1080, 1920, 30
# --- linha do tempo da v4 (cortes medidos) ---
SOLO = [(7.833, 10.2), (21.233, 24.733), (63.767, 87.6)]
SOLO_CUTS = [65.9, 70.467, 72.367, 80.033, 83.1]          # cortes internos: zoom recomeca
FLASH = [7.833, 10.2, 21.233, 24.733, 63.767, 72.367, 80.033]   # trocas de tela com flash
SFX_ORDER = ["clique", "flash"]                          # alternados, como no video 1
BW = (0, 0)   # preto e branco so em close dela sozinha falando de crenca negativa (regra do Diego); no ritual nao ha esse close
TONE = 63.767                                            # troca de tom da musica ("Acredite no poder dela")
def in_solo(t): return any(a <= t < b for a, b in SOLO)
def zoom_start(t):
    starts = [a for a, b in SOLO if a <= t < b] + [c for c in SOLO_CUTS if c <= t]
    return max(starts) if starts else None
def flash_a(t):
    a = 0.0
    for c in FLASH:
        if c - 0.33 <= t < c - 0.10: x = (t - (c - 0.33)) / 0.23; a = max(a, x * x * (3 - 2 * x))
        elif c - 0.10 <= t < c + 0.03: a = 1.0
        elif c + 0.03 <= t < c + 0.36: x = 1 - (t - (c + 0.03)) / 0.33; a = max(a, x * x * (3 - 2 * x))
    return a
# --- legendas ---
words = [w for s in json.load(open("rit_words.json")) for w in s["w"]]
FIX = {"bridget": "Bridget", "jones": "Jones", "deus": "Deus", "elisandra": "Elisandra", "girardi": "Girardi", "oito": "8"}
def clean(w):
    w = re.sub(r"[.,?!;:]", "", w.strip()).lower(); return FIX.get(w, w)
CHUNKS = """um ritual de virada|para você atrair um novo amor|a Bridget Jones só encontrou o dela|quando fez um acordo consigo mesma|e hoje eu vou te ensinar|a fazer o seu|você está cansada de sofrer por amor|e não quer mais passar|um ano inteiro repetindo a mesma história|talvez para esse amor chegar|o que está faltando|seja um novo acordo com você mesma|então vem comigo|que eu vou te dar o passo a passo desse ritual|pegue um papel e caneta|e escreva uma carta para você mesma|comece falando de você|quem é você|quais são os seus valores|depois escreva sobre o amor|que deseja viver|quais qualidades e valores|que é essencial que essa pessoa tenha|como você quer ser tratada|e o que não aceita mais|assine essa carta|como um compromisso com você|peça ajuda a Deus|ao universo à força da vida|como você preferir|para que esse decreto se realize|no ano que vem|se os velhos padrões aparecerem|releia essa carta|ela é um lembrete de quem você é|e do que merece viver|acredite no poder dela|e se você tem uma amiga|que também merece começar o ano|com esse novo acordo|mande esse vídeo para ela|me segue por aqui|eu vou continuar trazendo dicas|para você atrair uma alma gêmea|disponível para um relacionamento|eu sou Elisandra Girardi|terapeuta há mais de 8 anos|e trago histórias como essa|para você olhar para o amor de outro jeito""".split("|")
chunks, k = [], 0
for c in CHUNKS:
    n = len(c.split()); ws = words[k:k + n]
    assert [clean(w[2]) for w in ws] == c.split(), (c, [clean(w[2]) for w in ws])
    chunks.append([ws[0][0], ws[-1][1], c]); k += n
assert k == len(words)
for k in range(len(chunks)):
    nxt = chunks[k + 1][0] if k + 1 < len(chunks) else chunks[k][1] + 0.4
    chunks[k][1] = min(nxt, chunks[k][1] + 0.35)
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 57)
def wrap(txt, maxw=760):
    out, line = [], ""
    for w in txt.split():
        t = (line + " " + w).strip()
        if FONT.getlength(t) > maxw and line: out.append(line); line = w
        else: line = t
    out.append(line)
    if len(out) > 1:  # duas linhas equilibradas
        ws = txt.split(); best = min(range(1, len(ws)), key=lambda k: max(FONT.getlength(" ".join(ws[:k])), FONT.getlength(" ".join(ws[k:]))))
        out = [" ".join(ws[:best]), " ".join(ws[best:])]
    return out
cache = {}
def sub_img(txt, cy):
    key = (txt, cy)
    if key in cache: return cache[key]
    lines = wrap(txt); pitch = 62; img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh); y0 = cy - pitch * len(lines) / 2
    for k, ln in enumerate(lines):
        x = (W - FONT.getlength(ln)) / 2; y = y0 + k * pitch
        ds.text((x + 1, y + 3), ln, font=FONT, fill=(0, 0, 0, 200)); d.text((x, y), ln, font=FONT, fill=(255, 255, 255, 255))
    sh = sh.filter(ImageFilter.GaussianBlur(4)); comp = Image.alpha_composite(sh, img)
    arr = np.asarray(comp).astype(np.float32); ys = np.where(arr[..., 3].max(1) > 0)[0]
    cache[key] = (ys.min(), ys.max() + 1, arr[ys.min():ys.max() + 1, :, :3], arr[ys.min():ys.max() + 1, :, 3:] / 255.0)
    return cache[key]
def chunk_at(t):
    for a, b, txt in chunks:
        if a <= t < b: return txt
# --- video ---
rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=W * H * 6)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "ritual_mix.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", OUT], stdin=subprocess.PIPE)
def build_audio():
    sr, mus = wf.read("music_clean.wav"); n_out = int(87.6 * sr)
    voice = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    voice = np.frombuffer(voice, np.float32).reshape(-1, 2)[:n_out]; out = np.zeros((n_out, 2), np.float32); out[:len(voice)] += voice * 0.843
    t = np.arange(n_out) / sr
    def take(off): idx = np.clip(((t + off) * sr).astype(int), 0, len(mus) - 1); return mus[idx]
    A, B = take(10.17 - 7.833), take(106.267 - TONE)
    x = np.clip((t - (TONE - 0.30)) / 0.15, 0, 1)[:, None]; m = A * (1 - x) + B * x
    m *= np.clip((87.5 - t) / 2.0, 0, 1)[:, None]; out += m
    for k, c in enumerate(FLASH):
        kind = SFX_ORDER[k % 2]; _, s = wf.read(f"sfx_{kind}.wav"); st = int((c - (0.28 if kind == "flash" else 0.32)) * sr)
        out[st:st + len(s)] += s[:max(0, n_out - st)]
    pk = np.abs(out).max(); print("pico do audio", round(float(pk), 3))
    if pk > 0.98: out *= 0.98 / pk
    wf.write("ritual_mix.wav", sr, out)
build_audio()
i = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    zs = zoom_start(t)
    if zs is not None:
        z = min(1.18, 1 + 0.045 * (t - zs))
        if z > 1.001:
            M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]); f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    f = f.astype(np.float32)
    if BW[0] <= t < BW[1]:
        g = (f @ np.float32([0.114, 0.587, 0.299]))[..., None]; f = np.repeat(np.clip((g - 128) * 1.08 + 118, 0, 255), 3, 2)
    txt = chunk_at(t)
    if txt:
        y0, y1, rgb, al = sub_img(txt, 1500 if in_solo(t) else 875); f[y0:y1] = f[y0:y1] * (1 - al) + rgb * al
    a = flash_a(t)
    if a > 0:
        bl = cv2.GaussianBlur(f, (0, 0), 2 + 16 * a); bl = np.clip(bl * (1 + 1.2 * a), 0, 255); f = bl * (1 - a ** 1.4) + 255 * a ** 1.4
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); i += 1
enc.stdin.close(); enc.wait(); print("quadros", i)
json.dump(chunks, open("ritual_legendas.json", "w"), ensure_ascii=False, indent=0)
