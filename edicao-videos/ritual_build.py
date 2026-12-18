"""Gera as cartelas animadas do ritual (1080x990), junta num 'trailer' e escreve o plano para o render_tela."""
import sys, subprocess, json, numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-manual-cadastro-produtos/f819f2ba-9b8f-574c-964f-c0e09d946823/scratchpad")
import ritual_cards as rc
B = "/tmp/claude-0/-home-user-manual-cadastro-produtos/f819f2ba-9b8f-574c-964f-c0e09d946823/scratchpad/bridget2"
SHOTS = [  # (chave da frase, inicio, fim da fala no corte, cartela)
    ("Um ritual de virada", 0.0, 3.4, lambda t: rc.card_abertura(t)),
    ("Pegue um papel", 24.8, 28.54, lambda t: rc.card_passo(t, 1, "Escreva uma carta para você mesma")),
    ("Comece falando", 28.54, 33.16, lambda t: rc.card_carta(t, "Quem eu sou", ["Sou leal, gentil e verdadeira.", "Valorizo a família e a fé."])),
    ("Depois, escreva", 33.16, 40.42, lambda t: rc.card_carta(t, "O amor que eu quero viver", ["Um homem maduro e disponível.", "Honesto, leal e carinhoso.", "Que respeite a minha história."])),
    ("Como voce quer", 40.42, 44.0, lambda t: rc.card_carta(t, "O que eu não aceito mais", ["Migalhas de atenção.", "Quem some e volta.", "Homem indisponível."], riscar=True, speed=34)),
    ("Assine essa carta", 44.0, 47.54, lambda t: rc.card_carta(t, "Meu compromisso", ["Eu escolho a mim mesma."], speed=30, assinatura="Com amor, eu")),
    ("Peca ajuda", 47.54, 55.02, lambda t: rc.card_fecho(t, "Está feito.", "que se realize no ano que vem")),
    ("Se os velhos", 55.02, 64.1, lambda t: rc.card_passo(t, 0, "Releia a sua carta", label="SEMPRE QUE PRECISAR", sub="Ela lembra quem você é e o que merece viver.")),
]
CONT = ["Quem e voce", "Quais sao os seus", "Quais qualidades", "Para que esse decreto", "Ela e um lembrete"]
plan, t = [], 0.0
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x990", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", f"{B}/cartelas.mp4"], stdin=subprocess.PIPE)
for key, a, b, fn in SHOTS:
    n = int(round((b - a + 1.0) * 30))
    for i in range(n): enc.stdin.write(np.asarray(fn(i / 30).convert("RGB")).tobytes())
    plan.append((key, [(round(t, 3), round(t + n / 30 - 0.05, 3), 0.5)])); t += n / 30
enc.stdin.close(); enc.wait()
plan += [(k, None) for k in CONT]
open(f"{B}/ritual_plan.py", "w").write("PLAN = " + repr(plan) + "\n")
print(plan)
