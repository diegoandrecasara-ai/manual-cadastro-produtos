"""Corrige uma palavra na legenda que o Diego queimou no CapCut, sem trocar a fonte dele:
recompõe o fundo (versão sem legenda, ajustada na cor do quadro), corta a palavra errada e recentraliza o resto da linha.
uso: fix_legenda.py entrada.mp4 base_sem_legenda.mp4 saida.mp4"""
import sys, subprocess, numpy as np, cv2
inp, base, out = sys.argv[1:4]; W, H = 1080, 1920; N = W * H * 3
# (quadro inicial, final, y0, y1, [(x0, x1, deslocamento)])  -- colunas fora dos trechos somem
EDITS = [(2538, 2642, 812, 881, [(0, 263, 15), (294, W, -16)]),      # "Marky um amigo..." -> "Mark um amigo..."
         (2706, 2747, 840, 920, [(346, W, -43)])]                    # "eu eu gosto de você" -> "eu gosto de você"
def rd(p): return subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=N * 2)
a, b = rd(inp), rd(base)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", inp,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", out], stdin=subprocess.PIPE)
i = 0
while True:
    x, y = a.stdout.read(N), b.stdout.read(N)
    if len(x) < N or len(y) < N: break
    c = np.frombuffer(x, np.uint8).reshape(H, W, 3).copy()
    for f0, f1, y0, y1, segs in EDITS:
        if not (f0 <= i < f1): continue
        o = np.frombuffer(y, np.uint8).reshape(H, W, 3).astype(np.float32)
        Y0, Y1 = 700, 1010; cf = c[Y0:Y1].astype(np.float32); of = o[Y0:Y1]
        sel = np.ones((Y1 - Y0, W), bool); sel[y0 - Y0 - 15:y1 - Y0 + 15] = False
        bg = np.empty_like(of)
        for ch in range(3):
            p = np.polyfit(of[..., ch][sel][::7], cf[..., ch][sel][::7], 1); bg[..., ch] = p[0] * of[..., ch] + p[1]
        d = np.abs(cf - bg).max(2); al = np.clip((d - 10) / 35, 0, 1); al[:y0 - Y0] = 0; al[y1 - Y0:] = 0
        if f0 == 2538: al[866 - Y0:y1 - Y0, 240:263] = 0     # rabinho do "y" que passa por baixo do "k"
        al = cv2.GaussianBlur(al, (3, 3), 0)[..., None]
        new = bg.copy(); band = slice(y0 - Y0, y1 - Y0)
        new[band] = bg[band]
        for x0, x1, dx in segs:
            src = slice(x0, x1); dst = slice(x0 + dx, x1 + dx)
            xa, xb = max(0, x0 + dx), min(W, x1 + dx); sa, sb = xa - dx, xb - dx
            A = al[band, sa:sb]; new[band, xa:xb] = new[band, xa:xb] * (1 - A) + cf[band, sa:sb] * A
        # fora da faixa da linha, mantém o quadro original
        out_band = cf.copy(); out_band[band] = new[band]
        c[Y0:Y1] = np.clip(out_band, 0, 255).astype(np.uint8)
    enc.stdin.write(c.tobytes()); i += 1
enc.stdin.close(); enc.wait(); print("quadros", i)
