"""Etapa 1 generica: junta gravacoes (fontes CFR) na ordem do plano e corta os espacos pela energia do audio, em quadros inteiros.
Uso: python3 -I cortar.py config.json saida.mp4
config: {"dir": pasta, "sources": {"p1": "p1_cfr.mov", ...}, "wavs": {"p1": "p1.wav", ...}, "plan": [[fonte, t0, t1, cauda], ...]}"""
import wave, json, subprocess, sys, os
import numpy as np
cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]; D = cfg["dir"]; FPS = 30
SR = 16000; WIN = 0.02; PRE, POST, MINGAP = 0.08, 0.14, 0.25

def energy(wav):
    w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    n = int(WIN * SR); k = len(a) // n
    return 20 * np.log10(np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(1)) + 1)
E = {p: energy(os.path.join(D, w)) for p, w in cfg["wavs"].items()}
DUR = {p: len(e) * WIN for p, e in E.items()}

def voiced(p, t0, t1):
    e = E[p]; thr = np.percentile(e, 10) + 14
    i0, i1 = int(t0 / WIN), min(len(e), int(t1 / WIN)); on = e[i0:i1] > thr
    chunks, s = [], None
    for i, v in enumerate(on):
        if v and s is None: s = i
        if not v and s is not None: chunks.append([s, i]); s = None
    if s is not None: chunks.append([s, len(on)])
    chunks = [[(i0 + a) * WIN, (i0 + b) * WIN] for a, b in chunks if (b - a) * WIN >= 0.06]
    merged = []
    for a, b in chunks:
        if merged and a - merged[-1][1] < MINGAP: merged[-1][1] = b
        else: merged.append([a, b])
    return [[max(t0, a - PRE), min(t1, b + POST)] for a, b in merged if b - a >= 0.2]

parts = []
for item in cfg["plan"]:
    p, t0, t1, tail = item[:4]; lead = item[4] if len(item) > 4 else 0.0   # lead: respiro antes da primeira fala da faixa
    t1 = min(t1, DUR[p]); iv = voiced(p, t0, t1); first = True
    if iv and lead: iv[0][0] = max(t0, iv[0][0] - lead)
    for a, b in iv:
        if not first and a <= parts[-1][2]: parts[-1][2] = max(parts[-1][2], b)
        else: parts.append([p, a, b])
        first = False
    parts[-1][2] = min(parts[-1][2] + tail, t1)
parts = [[p, round(a * FPS) / FPS, round(b * FPS) / FPS] for p, a, b in parts]
cut = os.path.join(D, "cut"); os.makedirs(cut, exist_ok=True)
json.dump(parts, open(os.path.join(cut, "parts.json"), "w"))
print("trechos", len(parts), "duracao", round(sum(b - a for _, a, b in parts), 2), "s")
if os.environ.get("ONLY_PLAN"): sys.exit()
with open(os.path.join(cut, "list.txt"), "w") as lst:
    for i, (p, a, b) in enumerate(parts):
        nfr = int(round((b - a) * FPS)); fn = os.path.join(cut, f"c{i:03d}.mov")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.6f}", "-i", os.path.join(D, cfg["sources"][p]), "-frames:v", str(nfr),
                        "-af", f"apad=whole_dur={nfr / FPS:.6f}", "-t", f"{nfr / FPS:.6f}", "-c:v", "libx264", "-crf", "10",
                        "-preset", "veryfast", "-threads", "3", "-c:a", "pcm_s16le", "-ar", "48000", fn], check=True)
        lst.write(f"file 'c{i:03d}.mov'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(cut, "list.txt"),
                "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-threads", "3", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", OUT], check=True)
