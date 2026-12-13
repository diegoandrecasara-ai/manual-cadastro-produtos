"""Vidas Passadas - etapa 1: junta parte 1 + parte 2 e corta os espacos (silencios >= 0,3 s), em quadros inteiros."""
import wave, json, subprocess, sys, os
import numpy as np

D = sys.argv[1]; OUT = sys.argv[2]; FPS = 30
SR = 16000; WIN = 0.02
PRE, POST, MINGAP = float(os.environ.get('PRE', 0.08)), float(os.environ.get('POST', 0.14)), 0.25

def energy(wav):
    w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    n = int(WIN * SR); k = len(a) // n
    return 20 * np.log10(np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(1)) + 1)

E = {p: energy(f"{D}/{p}.wav") for p in ("p1", "p2", "p3")}

def voiced(p, t0, t1):
    e = E[p]; floor = np.percentile(e, 10); thr = floor + 14
    i0, i1 = int(t0 / WIN), min(len(e), int(t1 / WIN))
    on = e[i0:i1] > thr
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
    return [[max(t0, a - PRE), min(t1, b + POST)] for a, b in merged]

# ordem do roteiro (tempos em cada parte)
plan = [("p1", 0.0, 137.0, 0.0),    # gancho ... "como se o tempo nunca tivesse passado"
        ("p2", 3.5, 11.6, 0.0),     # "Porem, mais uma vez ... aconteca" (regravado: "permitem")
        ("p1", 148.8, 177.2, 0.9),  # "E e isso que o filme ensina" ... "Quantas mulheres ... esse amor?" + respiro antes do alivio
        ("p2", 12.7, 33.3, 0.0),    # alivio: "Mas viver ... prontas para viver esse amor."
        ("p3", 6.72, 14.7, 0.0),     # do video Cartas para Julieta (p3 = 140 s em diante, ajustado): "Eu sou Elisandra Girardi, terapeuta ha mais de 8 anos e trago historias como essa para voce olhar para o amor de outro jeito."
        ("p2", 40.5, 48.6, 0.0),    # "Eu vou continuar trazendo dicas ... para um relacionamento."
        ("p2", 34.0, 39.2, 0.5)]    # "E se voce tambem acredita e deseja viver isso, me segue por aqui." (fecha o video)
parts = []
for p, t0, t1, tail in plan:
    iv = voiced(p, t0, t1)
    iv = [x for x in iv if x[1] - x[0] >= 0.45]          # sem fragmentos curtos sem fala (movimento, respiracao)
    first = True
    for a, b in iv:
        if not first and a <= parts[-1][2]: parts[-1][2] = max(parts[-1][2], b)
        else: parts.append([p, a, b])
        first = False
    parts[-1][2] = min(parts[-1][2] + tail, t1)

parts = [[p, round(a * FPS) / FPS, round(b * FPS) / FPS] for p, a, b in parts]
os.makedirs(f"{D}/cut", exist_ok=True)
with open(f"{D}/cut/list.txt", "w") as lst:
    for i, (p, a, b) in enumerate(parts):
        nfr = int(round((b - a) * FPS)); fn = f"{D}/cut/c{i:03d}.mov"
        if os.environ.get("ONLY_PLAN"): lst.write(f"file 'c{i:03d}.mov'\n"); continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.6f}", "-i", f"{D}/{p}_cfr.mov", "-frames:v", str(nfr),
                        "-af", f"apad=whole_dur={nfr / FPS:.6f}", "-t", f"{nfr / FPS:.6f}",
                        "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-threads", "3",
                        "-c:a", "pcm_s16le", "-ar", "48000", fn], check=True)
        lst.write(f"file 'c{i:03d}.mov'\n")
if not os.environ.get("ONLY_PLAN"): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/cut/list.txt",
                "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-threads", "3", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", OUT], check=True)
json.dump(parts, open(f"{D}/cut/parts.json", "w"))
tot = sum(b - a for _, a, b in parts)
print("trechos", len(parts), "duracao", round(tot, 2), "s")
