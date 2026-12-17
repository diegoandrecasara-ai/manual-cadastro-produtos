# Bridget Jones video 1: frases em tela dividida -> trechos das gravacoes de tela (ref, inicio, fim, centro x do recorte)
# tempos locais de cada gravacao; o offset no film.mp4 (todas juntas) vem de film/offsets.json
import json, os
OFF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bridget/film/offsets.json")))
def R(r, a, b, cx=.5): return (round(OFF[r] + a, 2), round(OFF[r] + b, 2), cx)
PLAN = [
    ("Ela estava cansada", [R("r0006", 26.3, 30.4, .70)]),                                   # sozinha no sofa bebendo (creditos ficam fora do recorte)
    ("Entao fez um acordo", [R("r0006", 32.8, 36.0, .70), R("r0006", 47.8, 51.0, .70)]),    # sofa, pensativa
    ("Mesmo assim, acabou", [R("r0033", 0.6, 1.9, .35), R("r0033", 4.4, 6.2, .40), R("r0033", 11.2, 12.6, .55)]),  # Daniel seduz e beija
    ("E quando viu estava", [R("r0017", 21.4, 23.2, .40), R("r0017", 28.0, 30.6, .45)]),    # e-mail do Daniel, ela olhando a tela
    ("A Bridget comecou o ano", [R("r0017", 92.2, 95.5, .5), R("r0017", 96.0, 101.5, .40)]),  # resolucao: achar um homem sensato (Tower Bridge)
    ("Encontrar um homem", None),
    ("So que ai apareceu", [R("r0000", 1.5, 4.8, .5), R("r0017", 80.0, 83.5, .42)]),        # Daniel
    ("Os sinais estavam", [R("r0017", 151.0, 157.0, .5)]),                                   # sonho do casamento
    ("A Bridget achava", [R("r0017", 111.4, 113.3, .5), R("r0017", 118.0, 120.3, .45), R("r0000", 24.2, 26.4, .5)]),  # blusa transparente, microfone
    ("Entao Mark", [R("r0025", 108.5, 112.0, .55), R("r0025", 116.5, 119.5, .60)]),         # Mark desce a escada
    ("eu gosto de voce", [R("r0025", 212.0, 215.3, .60)]),                                   # "I like you very much. Just as you are"
    ("Mas o Daniel", [R("r0000", 136.3, 141.0, .45)]),                                       # Daniel de novo
    ("So que agora ela", [R("r0031a", 9.4, 11.7, .45), R("r0017", 102.0, 108.5, .40)]),     # ela confiante, decidida na rua
    ("Entao deu um basta", None),
    ("E e ai que tudo muda", [R("r0032", 44.4, 46.3, .65)]),                                 # Mark volta na neve
    ("Ela se permite", [R("r0032", 47.45, 49.9, .42)]),
    ("Um homem que fecha", [R("r0034b", 7.3, 10.3, .62), R("r0031a", 12.6, 14.6, .5)]),
    ("Ele era a alma", [R("r0034b", 24.0, 28.0, .55)]),
    ("Mas ela so conseguiu", [R("r0034b", 39.0, 43.0, .5)]),
]
