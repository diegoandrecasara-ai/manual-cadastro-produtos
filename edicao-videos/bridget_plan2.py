# Bridget Jones video 1 v2: cenas da pasta "Lisa fez os cortes", no mapa de cenas do Diego (CENA n por frase)
import json, os
OFF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bridget/film2/offsets.json")))
def R(c, a, b, cx=.5, z=1.0):
    t = (round(OFF[c] + a, 2), round(OFF[c] + b, 2), cx)
    return t if z >= 1 else t + (z,)
PLAN = [
    ("Ela estava cansada", [R("c01", 0.2, 4.4, .72)]),                         # CENA 1
    ("Entao fez um acordo", [R("c02", 0.3, 6.8, .5)]),                        # CENA 2
    ("Que recado", [R("c03", 0.1, 5.15, .5)]),                                # CENA 3
    ("A Bridget comecou o ano", [R("c04", 0.1, 7.1, .5), R("c04", 7.15, 8.6, .63)]),  # CENA 4: close final com a cabeca inteira
    ("Encontrar um homem", None),
    ("So que ai apareceu", [R("c05", 0.1, 2.6, .5), R("c05", 3.62, 4.5, .5)]),  # CENA 5: sem o plano curto do escritorio (troca picada)                         # CENA 5
    ("Os sinais estavam", [R("c06", 0.1, 2.75, .5)]),                         # CENA 6
    ("mas mesmo assim", [R("c07", 3.4, 6.1, .5)]),                            # CENA 7
    ("Ate descobrir", [R("c08", 9.6, 11.35, .5), R("c08", 13.15, 14.5, .5)]),  # CENA 8
    ("A Bridget achava", [R("c09", 33.0, 39.2, .5)]),                         # CENA 9
    ("Entao Mark", [R("c10", 2.15, 6.05, .72)]),                               # CENA 10
    ("se declara", [R("c11", 14.8, 19.98, .5)]),                              # CENA 11
    ("eu gosto de voce", None),
    ("Mas o Daniel", [R("c12", 0.1, 2.4, .64), R("c12", 2.4, 4.7, .23)]),                               # CENA 12
    ("So que agora ela", [R("c13", 0.1, 8.4, .40)]),                           # CENA 13
    ("Entao deu um basta", None),
    ("Ela se permite", [R("coo", 17.5, 20.1, .5)]),                           # CENA 14 (arquivo "oo")
    ("Um homem que fecha", [R("c15", 0.1, 2.7, .42), R("c15", 16.4, 17.6, .63), R("c15", 22.8, 25.0, .43)]),  # CENA 15
    ("Ele era a alma", None),
]
