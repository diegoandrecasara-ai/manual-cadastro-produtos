"""Ritual v2: monta o 'trailer' da parte de cima (1080x990) e o plano para o render_tela.
Inicio novo (v3): CENA 1 = reserva/Virada cena1 -> CENA 15 -> (Elisandra) -> CENA 3 -> CENA 4. Do 'Pegue um papel' em diante reaproveita as cartelas aprovadas da v1."""
import sys, subprocess, json, numpy as np
S = "/tmp/claude-0/-home-user-manual-cadastro-produtos/f819f2ba-9b8f-574c-964f-c0e09d946823/scratchpad"
sys.path.insert(0, S)
import ritual_cards as rc
B = f"{S}/bridget2"; FILM = f"{S}/bridget/film2/film.mp4"; SC_W, TOPH, W = 2338, 990, 1080
OFF = json.load(open(f"{S}/bridget/film2/offsets.json"))
def film(c, a, b, cx=.5, z=1.0): return ("film", OFF[c] + a, OFF[c] + b, cx, z, FILM)
VIRADA = f"{B}/reserva/virada_norm.mp4"  # Drive: reserva/Virada cena1.mp4 (normalizado 2338x990)
HEAD = [  # (chave da frase, cartela ou cena)
    ("Um ritual de virada", ("film", 8.85, 11.85, .47, .8, VIRADA)),   # CENA 1: Bridget corre na neve ate o Mark (o amor chegando)
    ("A Brigitte Jones", film("c15", 15.0, 19.8, .5, .62)),       # CENA 15 (beijo, menos zoom)
    ("Voce esta cansada", film("c03", 0.1, 5.75, .5)),            # CENA 3
    ("Talvez pra esse amor", film("c04", 0.1, 5.3, .5)),          # CENA 4
]
V1_TAIL_FROM = 4.4  # na cartelas_v1.mp4, o 'Pegue um papel' comeca em 4.4 s
V1_PLAN = eval(open(f"{B}/ritual_plan_v1.py").read().split("=", 1)[1])
def film_cmd(t0, t1, cx, z, src, out):
    x = int(min(max(0, cx * SC_W - W / 2), SC_W - W))
    if z >= 1: fc = ["-vf", f"fps=30,scale={SC_W}:{TOPH}:flags=lanczos,crop={W}:{TOPH}:{x}:0,unsharp=5:5:0.5"]
    else:
        fw, fh = int(SC_W * z / 2) * 2, int(TOPH * z / 2) * 2; cw = min(W, fw); xz = int(min(max(0, cx * fw - cw / 2), fw - cw)); y0 = max(0, int((TOPH - 240 - fh) / 2))
        fc = ["-filter_complex", f"[0:v]fps=30,split[a][b];[a]scale={SC_W}:{TOPH},crop={W}:{TOPH}:{x}:0,gblur=sigma=28,eq=brightness=-0.07:saturation=0.85[bg];"
              f"[b]scale={fw}:{fh}:flags=lanczos,crop={cw}:{fh}:{xz}:0,unsharp=5:5:0.5[fg];[bg][fg]overlay={(W - cw) // 2}:{y0}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{t1 - t0:.3f}"] + fc + ["-an", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", out], check=True)
parts, plan, t = [], [], 0.0
for i, (key, sp) in enumerate(HEAD):
    out = f"{B}/head_{i}.mp4"
    if sp[0] == "card":
        n = int(round(sp[1] * 30))
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x990", "-r", "30", "-i", "-",
                                "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for k in range(n): enc.stdin.write(np.asarray(sp[2](k / 30).convert("RGB")).tobytes())
        enc.stdin.close(); enc.wait()
    else: film_cmd(*sp[1:], out)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True).stdout) / 30
    plan.append((key, [(round(t, 3), round(t + d - 0.05, 3), 0.5)])); parts.append(out); t += d
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(V1_TAIL_FROM), "-i", f"{B}/cartelas_v1.mp4", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", f"{B}/tail_v1.mp4"], check=True)
parts.append(f"{B}/tail_v1.mp4")
shift = t - V1_TAIL_FROM
for k, cl in V1_PLAN[1:]:
    plan.append((k, None if cl is None else [(round(a + shift, 3), round(b + shift, 3), cx) for a, b, cx in cl]))
open(f"{B}/concat.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/concat.txt", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", f"{B}/cartelas.mp4"], check=True)
open(f"{B}/ritual_plan.py", "w").write("PLAN = " + repr(plan) + "\n")
print(plan)
