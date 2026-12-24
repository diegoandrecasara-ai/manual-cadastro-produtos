"""Leva a edicao do Diego no CapCut (feita sobre uma versao antiga, mesmo tempo quadro a quadro) para a versao corrigida.
Nos quadros em que o filme mudou: a parte do filme vem da versao nova, ajustada (ganho/deslocamento por canal) para ficar com o
mesmo brilho/cor do quadro do CapCut (cobre filtro, fade e flash); as legendas do CapCut sao recortadas e postas por cima.
O resto do quadro, e todos os outros quadros, ficam exatamente como no CapCut. O audio e o do CapCut.
uso: capcut_transfer.py capcut.mp4 antiga.mp4 nova.mp4 saida.mp4"""
import sys, subprocess, numpy as np, cv2
cap, old, new, out = sys.argv[1:5]; W, H = 1080, 1920; N = W * H * 3; FILM = 1010; BAND = (760, 1010)
def reader(p, scale=False):
    vf = f"scale={W}:{H}:flags=lanczos" if scale else "null"
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=N * 2)
rc, ro, rn = reader(cap, True), reader(old), reader(new)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", cap,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", out], stdin=subprocess.PIPE)
yy = np.arange(FILM)[:, None]; i = changed = 0; fits = []; kept = []
fade = np.clip((FILM - yy) / 40.0, 0, 1)[..., None]      # junta suave com a parte de baixo (identica nas duas versoes)
while True:
    bc, bo, bn = rc.stdout.read(N), ro.stdout.read(N), rn.stdout.read(N)
    if len(bc) < N or len(bo) < N or len(bn) < N: break
    c = np.frombuffer(bc, np.uint8).reshape(H, W, 3).copy(); o = np.frombuffer(bo, np.uint8).reshape(H, W, 3).astype(np.float32); n = np.frombuffer(bn, np.uint8).reshape(H, W, 3).astype(np.float32)
    if np.abs(n[:FILM] - o[:FILM]).mean() > 2.0:
        changed += 1
        cf = c[:FILM].astype(np.float32); of = o[:FILM]; nf = n[:FILM]
        sel = np.ones((FILM, W), bool); sel[BAND[0]:BAND[1]] = False; sel = sel[::4, ::4]
        res = np.empty_like(nf); model_o = np.empty_like(of); gains = []
        for ch in range(3):
            x = of[::4, ::4, ch][sel]; y = cf[::4, ::4, ch][sel]
            a, b = np.polyfit(x, y, 1); gains.append(a); res[..., ch] = a * nf[..., ch] + b; model_o[..., ch] = a * of[..., ch] + b
        fits.append((i, round(float(a), 2), round(float(b), 1)))
        d = np.abs(cf - model_o).max(2)
        if d[:BAND[0]].mean() > 10 or min(gains) < 0.7:                     # transicao do CapCut (zoom/blur/flash): o modelo nao vale, mantem o quadro dele
            kept.append(i); enc.stdin.write(c.tobytes()); i += 1; continue
        txt = np.zeros((FILM, W), np.uint8)
        txt[BAND[0]:BAND[1]] = (d[BAND[0]:BAND[1]] > 50).astype(np.uint8)
        txt = cv2.dilate(txt, np.ones((5, 5), np.uint8)); m = cv2.GaussianBlur(txt.astype(np.float32), (5, 5), 0)[..., None]
        newfilm = res * (1 - m) + cf * m
        c[:FILM] = np.clip(newfilm * fade + cf * (1 - fade), 0, 255).astype(np.uint8)
    enc.stdin.write(c.tobytes()); i += 1
enc.stdin.close(); enc.wait()
print("quadros", i, "alterados", changed, "mantidos (transicao)", kept); print("ajustes fora do normal:", [f for f in fits if abs(f[1] - 1) > 0.15 or abs(f[2]) > 20][:30])
