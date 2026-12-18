"""Padrao visual 'Ritual - Jornada do Amor': cartelas animadas para a parte de cima (1080x990) da tela dividida.
Paleta do painel da Jornada do Amor; Cormorant Garamond (titulos) + Dancing Script (escrita a mao)."""
import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = "/tmp/claude-0/-home-user-manual-cadastro-produtos/f819f2ba-9b8f-574c-964f-c0e09d946823/scratchpad/fonts"
def F(name, size):
    p = {"serif": "fontsource-cormorant-garamond-5.1.0/files/cormorant-garamond-latin-600-normal.woff",
         "serif_i": "fontsource-cormorant-garamond-5.1.0/files/cormorant-garamond-latin-500-italic.woff",
         "serif_b": "fontsource-cormorant-garamond-5.1.0/files/cormorant-garamond-latin-700-normal.woff",
         "hand": "fontsource-dancing-script-5.1.0/files/dancing-script-latin-700-normal.woff"}[name]
    return ImageFont.truetype(f"{FD}/{p}", size)
DEEP, DEEP2, ROSE, ROSE_SOFT, CREAM, PAPER, GOLD, INK = "#173f55", "#315f73", "#b9786f", "#f0ddd8", "#f4eee5", "#fffdfa", "#b69261", "#20353e"
W, H = 1080, 990
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)

def paper_bg(seed=1):
    rng = np.random.default_rng(seed); base = np.array(hexrgb(CREAM), np.float32)
    n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    n = np.array(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) - 128
    yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.10 * (((xx - W / 2) / W) ** 2 + ((yy - H * .4) / H) ** 2) * 2
    img = (base[None, None] + n[..., None] * 0.18) * vig[..., None]
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))

def deep_bg(t=0, seed=3):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a, b = np.array(hexrgb(DEEP), np.float32), np.array(hexrgb(DEEP2), np.float32)
    g = ((yy / H) * 0.7 + (xx / W) * 0.3)[..., None]
    img = Image.fromarray((a * (1 - g) + b * g).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(seed)
    for i in range(90):                                   # brilhos dourados suaves (piscam com o tempo)
        x, y, r = rng.uniform(0, W), rng.uniform(0, H * .8), rng.uniform(1, 3.2); ph = rng.uniform(0, 6.28)
        al = int(60 + 150 * (0.5 + 0.5 * math.sin(t * 2.2 + ph)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=hexrgb(GOLD) + (al,))
    return img

def ctext(d, y, txt, font, fill, spacing=0, alpha=255):
    """texto centralizado; alpha<255 desenha numa camada transparente (o Pillow ignora o alfa do texto ao desenhar direto)"""
    if alpha <= 0: return
    col = fill if isinstance(fill, tuple) else hexrgb(fill)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    if spacing:
        ws = [ld.textlength(c, font=font) + spacing for c in txt]; x = (W - sum(ws) + spacing) / 2
        for c, w in zip(txt, ws): ld.text((x, y), c, font=font, fill=col[:3] + (255,)); x += w
    else:
        w = ld.textlength(txt, font=font); ld.text(((W - w) / 2, y), txt, font=font, fill=col[:3] + (255,))
    if alpha < 255:
        a = np.asarray(lay.getchannel("A"), np.float32) * (alpha / 255); lay.putalpha(Image.fromarray(a.astype(np.uint8)))
    im = d._image; im.paste(lay, (0, 0), lay)

def card_abertura(t):
    img = deep_bg(t); d = ImageDraw.Draw(img, "RGBA"); a = lambda t0: int(255 * ease((t - t0) / 0.6))
    ctext(d, 170, "JORNADA DO AMOR", F("serif_b", 40), hexrgb(GOLD), spacing=9, alpha=a(0.0))
    ctext(d, 255, "Ritual de", F("serif_i", 92), hexrgb(CREAM), alpha=a(0.3))
    ctext(d, 345, "Virada", F("serif_b", 190), hexrgb(CREAM), alpha=a(0.5))
    L = 380 * ease((t - 0.9) / 0.8); d.line([(W / 2 - L / 2, 585), (W / 2 + L / 2, 585)], fill=hexrgb(GOLD) + (255,), width=3)
    ctext(d, 610, "para atrair o novo amor", F("serif_i", 74), hexrgb(ROSE_SOFT), alpha=a(1.2))
    return img

def card_passo(t, n, titulo, icone="carta", label=None, sub=None):
    img = paper_bg(n); d = ImageDraw.Draw(img, "RGBA"); a = lambda t0: int(255 * ease((t - t0) / 0.5))
    ctext(d, 120, label or f"PASSO {n}", F("serif_b", 50), hexrgb(GOLD), spacing=10, alpha=a(0))
    d.line([(W / 2 - 60, 182), (W / 2 + 60, 182)], fill=hexrgb(GOLD) + (a(0.1),), width=2)
    f = F("serif_b", 94); lines, cur = [], ""
    for w in titulo.split():
        if d.textlength(cur + " " + w, font=f) > 900: lines.append(cur.strip()); cur = ""
        cur += " " + w
    lines.append(cur.strip())
    for i, l in enumerate(lines): ctext(d, 210 + i * 100, l, f, hexrgb(DEEP), alpha=a(0.25 + 0.15 * i))
    y0 = 225 + len(lines) * 100 + 20; k = ease((t - 0.6) / 1.2)
    if icone == "carta":                                   # folha + caneta desenhadas em traco rose
        x0 = W / 2 - 120; d.rounded_rectangle([x0, y0, x0 + 240, y0 + 300], 10, outline=hexrgb(ROSE) + (int(255 * k),), width=4)
        for i in range(5):
            L = 170 * ease((t - 0.8 - i * 0.18) / 0.5); d.line([(x0 + 35, y0 + 60 + i * 45), (x0 + 35 + L, y0 + 60 + i * 45)], fill=hexrgb(ROSE) + (180,), width=3)
        if sub: y0 += 0
        px, py = x0 + 205 + 30 * math.sin(t * 3), y0 + 230; d.line([(px, py), (px + 90, py - 150)], fill=hexrgb(GOLD) + (int(255 * k),), width=10)
    if sub:
        al = int(255 * ease((t - 3.0) / 0.7))
        if al > 0:
            ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov); od.rounded_rectangle([80, y0 - 10, W - 80, y0 + 300], 18, fill=hexrgb(CREAM) + (al,))
            fs = F("serif_i", 66); ls, cur = [], ""
            for w in sub.split():
                if od.textlength(cur + " " + w, font=fs) > 860: ls.append(cur.strip()); cur = ""
                cur += " " + w
            ls.append(cur.strip())
            for i, l in enumerate(ls): od.text(((W - od.textlength(l, font=fs)) / 2, y0 + 40 + i * 80), l, font=fs, fill=hexrgb(DEEP2) + (al,))
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img

def card_carta(t, cabec, linhas, riscar=False, speed=22.0, assinatura=None):
    """carta escrita a mao, linha a linha (efeito de escrita)."""
    img = paper_bg(7); d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([90, 70, W - 90, 760], 14, fill=hexrgb(PAPER) + (255,), outline=hexrgb(GOLD) + (120,), width=2)
    for i in range(5): d.line([(130, 300 + i * 105), (W - 130, 300 + i * 105)], fill=hexrgb(ROSE_SOFT) + (255,), width=2)
    d.text((140, 96), cabec, font=F("serif_b", 72), fill=hexrgb(DEEP)); d.line([(140, 186), (140 + d.textlength(cabec, font=F("serif_b", 72)), 186)], fill=hexrgb(GOLD) + (200,), width=2)
    fh = F("hand", 68); tt = t - 0.4
    for i, l in enumerate(linhas):
        n = int(max(0, tt) * speed); tt -= len(l) / speed + 0.25
        if n <= 0: break
        s = l[:n]; y = 222 + i * 105
        d.text((150, y), s, font=fh, fill=hexrgb(DEEP))
        if riscar and n >= len(l):
            k = ease((-tt) / 0.4) if tt < 0 else 1; wl = d.textlength(l, font=fh)
            d.line([(145, y + 46), (145 + (wl + 10) * k, y + 42)], fill=hexrgb(ROSE) + (255,), width=6)
    if assinatura and tt > 0:
        fa = F("hand", 96); n = int(tt * 14); s = assinatura[:n]
        d.text((W - 160 - d.textlength(assinatura, font=fa), 560), s, font=fa, fill=hexrgb(ROSE))
        if n >= len(assinatura): d.line([(W - 170 - d.textlength(assinatura, font=fa), 680), (W - 150, 676)], fill=hexrgb(GOLD) + (220,), width=3)
    return img

def card_fecho(t, frase="Está feito.", sub=None):
    img = deep_bg(t, 5); d = ImageDraw.Draw(img, "RGBA"); k = ease(t / 0.8)
    cx, cy = W / 2, 330                                  # envelope com selo de cera
    d.rectangle([cx - 230, cy - 140, cx + 230, cy + 140], fill=hexrgb(CREAM) + (int(255 * k),))
    d.line([(cx - 230, cy - 140), (cx, cy + 20), (cx + 230, cy - 140)], fill=hexrgb(GOLD) + (int(255 * k),), width=4)
    r = 48 * ease((t - 0.6) / 0.4); d.ellipse([cx - r, cy + 20 - r, cx + r, cy + 20 + r], fill=hexrgb(ROSE) + (255,))
    if r > 30: d.text((cx - 14, cy - 8), "♥", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40), fill=hexrgb(ROSE_SOFT))
    ctext(d, 530, frase, F("serif_b", 116), hexrgb(CREAM), alpha=int(255 * ease((t - 1.0) / 0.6)))
    if sub: ctext(d, 670, sub, F("serif_i", 66), hexrgb(ROSE_SOFT), alpha=int(255 * ease((t - 2.2) / 0.7)))
    return img

# ---------- abertura "universo": estrelas girando, luzes douradas e rose em espiral formando um coracao (o amor chegando) ----------
_UNI = {}
def _uni_setup():
    if _UNI: return _UNI
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a, b = np.array(hexrgb("#0d2433"), np.float32), np.array(hexrgb(DEEP), np.float32)
    g = ((yy / H) * 0.8 + (xx / W) * 0.2)[..., None]; base = a * (1 - g) + b * g
    def blob(cx, cy, r, col, k):  # nebulosa suave
        m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None]; return m * np.array(hexrgb(col), np.float32) * k
    _UNI["bg"] = base + blob(300, 250, 260, ROSE, .22) + blob(820, 480, 300, GOLD, .14) + blob(540, 330, 200, ROSE_SOFT, .08)
    n = 260; _UNI["stars"] = np.c_[rng.uniform(0, 2 * np.pi, n), rng.uniform(40, 900, n), rng.uniform(.6, 2.6, n), rng.uniform(0, 6.28, n)]
    m = 620; s = rng.uniform(0, 2 * np.pi, m)
    hx = 16 * np.sin(s) ** 3; hy = -(13 * np.cos(s) - 5 * np.cos(2 * s) - 2 * np.cos(3 * s) - np.cos(4 * s))
    j = rng.normal(0, .35, (m, 2)); hx, hy = (hx + j[:, 0]) * 12.5, (hy + j[:, 1]) * 12.5
    _UNI["p"] = dict(rt=np.hypot(hx, hy), at=np.arctan2(hy, hx), r0=rng.uniform(650, 1150, m), spin=rng.uniform(2.2, 4.2, m) * rng.choice([1, 1, 1, -1], m),
                     t0=rng.uniform(0.0, 1.1, m), dur=rng.uniform(1.0, 1.6, m), sz=rng.uniform(1.6, 3.6, m), gold=rng.random(m) < .6)
    return _UNI

def card_universo(t, cx=540, cy=300):
    u = _uni_setup(); img = Image.fromarray(u["bg"].clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    for an, r, sz, ph in u["stars"]:                           # o universo girando devagar
        a = an + t * 0.06; x, y = cx + r * math.cos(a), cy + r * math.sin(a) * .8
        al = int(70 + 160 * (0.5 + 0.5 * math.sin(t * 2.6 + ph))); d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(255, 246, 228, al))
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    p = u["p"]; beat = 1 + 0.045 * max(0., math.sin(2 * math.pi * 1.25 * max(0., t - 2.2))) ** 4
    for k in range(4, -1, -1):                                 # rastro: 4 posicoes anteriores + atual
        tt = t - k * 0.045
        q = np.clip((tt - p["t0"]) / p["dur"], 0, 1); e = q * q * (3 - 2 * q); w = (1 - e)
        r = p["rt"] * beat + (p["r0"] - p["rt"]) * w ** 1.3; a = p["at"] + p["spin"] * w ** 2
        xs, ys = cx + r * np.cos(a), cy + r * np.sin(a); vis = tt > p["t0"] - 0.6
        fade = 1 - k / 5
        for i in np.nonzero(vis)[0]:
            col = hexrgb(GOLD) if p["gold"][i] else hexrgb("#e6a89c")
            if e[i] >= 1: col = tuple(min(255, int(c * 1.15)) for c in col)
            sz = p["sz"][i] * (0.6 + 0.4 * fade); c2 = tuple(int(c * fade) for c in col)
            gd.ellipse([xs[i] - sz, ys[i] - sz, xs[i] + sz, ys[i] + sz], fill=c2)
    ga = np.asarray(glow, np.float32); bl = np.asarray(glow.filter(ImageFilter.GaussianBlur(9)), np.float32)
    core = ease((t - 1.9) / 0.9)                                # brilho que acende dentro do coracao
    yy, xx = _UNI.setdefault("grid", np.mgrid[0:H, 0:W].astype(np.float32))
    halo = np.exp(-(((xx - cx) ** 2 + ((yy - cy + 20) * 1.15) ** 2) / (2 * (150 * beat) ** 2)))[..., None] * np.array(hexrgb("#f3b8a8"), np.float32) * 0.55 * core
    out = np.asarray(img, np.float32); out = 255 - (255 - out) * (255 - np.clip(ga + bl * 2.2 + halo, 0, 255)) / 255   # screen
    img = Image.fromarray(out.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    al = lambda t0: int(255 * ease((t - t0) / 0.6))
    ctext(d, 52, "JORNADA DO AMOR", F("serif_b", 38), hexrgb(GOLD), spacing=9, alpha=al(0.2))
    ctext(d, 548, "Ritual de Virada", F("serif_b", 118), hexrgb(CREAM), alpha=al(1.7))
    ctext(d, 686, "para atrair o novo amor", F("serif_i", 62), hexrgb(ROSE_SOFT), alpha=al(2.2))
    return img
