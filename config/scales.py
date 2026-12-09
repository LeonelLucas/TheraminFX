

CLASSES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
INTERVALOS = {
    ("Maior", "Pentatônica"): (0, 2, 4, 7, 9),
    ("Menor", "Pentatônica"): (0, 3, 5, 7, 10),
    ("Maior", "Diatônica"): (0, 2, 4, 5, 7, 9, 11),
    ("Menor", "Diatônica"): (0, 2, 3, 5, 7, 8, 10),
}

MODOS_GREGOS = {
    1: ("Jônio", (0,2,4,5,7,9,11)),
    2: ("Dórico", (0,2,3,5,7,9,10)),
    3: ("Frígio", (0,1,3,5,7,8,10)),
    4: ("Lídio", (0,2,4,6,7,9,11)),
    5: ("Mixolídio", (0,2,4,5,7,9,10)),
    6: ("Eólio", (0,2,3,5,7,8,10)),
    7: ("Lócrio", (0,1,3,5,6,8,10)),
}
GRUPOS_GREGOS = {"Maior": (1,4,5), "Menor": (2,3,6,7)}

def gerar_escala(tonica, modo, tipo, grego=None):
    base = 48 + CLASSES.index(tonica)
    intervalos = MODOS_GREGOS[grego][1] if tipo == "Grega" else INTERVALOS[modo, tipo]
    return tuple(base + oitava + i for oitava in (0, 12) for i in intervalos) + (base + 24,)
