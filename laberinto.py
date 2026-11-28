def cargar_nivel(ruta):
    mapa = []
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.rstrip("\n")
                if linea != "":
                    mapa.append(list(linea))
    except FileNotFoundError:
        print("No se encontró el archivo del nivel:", ruta)
        return []

    ancho = max(len(fila) for fila in mapa)
    for fila in mapa:
        while len(fila) < ancho:
            fila.append(" ")
    return mapa


def es_pared(mapa, fila, col):
    if fila < 0 or fila >= len(mapa):
        return True
    return mapa[fila][col] == "#" or mapa[fila][col] == "-"


def es_pared_fantasma(mapa, fila, col):
    return es_pared(mapa, fila, col)


def buscar_simbolo(mapa, simbolo):
    for f in range(len(mapa)):
        for c in range(len(mapa[f])):
            if mapa[f][c] == simbolo:
                return (f, c)
    return None


def contar_puntos(mapa):
    total = 0
    for fila in mapa:
        for casilla in fila:
            if casilla == "." or casilla == "o":
                total += 1
    return total
