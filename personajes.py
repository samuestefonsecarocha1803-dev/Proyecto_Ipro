import random

from laberinto import es_pared, es_pared_fantasma, buscar_simbolo

ARRIBA = (-1, 0)
ABAJO = (1, 0)
IZQUIERDA = (0, -1)
DERECHA = (0, 1)
QUIETO = (0, 0)

DIRECCIONES = [ARRIBA, IZQUIERDA, ABAJO, DERECHA]

ESPERAS = {"Blinky": 0, "Pinky": 4000, "Inky": 8000, "Clyde": 12000}
ORDEN_FANTASMAS = ["Blinky", "Pinky", "Inky", "Clyde"]


def crear_jugador(fila, col):
    return {
        "fila": fila,
        "col": col,
        "direccion": QUIETO,
        "pedida": QUIETO,
        "destino": None,
        "vf": float(fila),
        "vc": float(col),
    }


def pedir_direccion(jugador, direccion):
    jugador["pedida"] = direccion


def _casilla_siguiente(mapa, fila, col, direccion):
    return fila + direccion[0], (col + direccion[1]) % len(mapa[0])


def _se_puede_mover(mapa, jugador, direccion):
    nf, nc = _casilla_siguiente(mapa, jugador["fila"], jugador["col"], direccion)
    return not es_pared(mapa, nf, nc)


def elegir_destino_jugador(mapa, jugador):
    if jugador["pedida"] != QUIETO and _se_puede_mover(mapa, jugador, jugador["pedida"]):
        jugador["direccion"] = jugador["pedida"]

    direccion = jugador["direccion"]
    if direccion != QUIETO and _se_puede_mover(mapa, jugador, direccion):
        jugador["destino"] = _casilla_siguiente(mapa, jugador["fila"], jugador["col"], direccion)
    else:
        jugador["destino"] = None


def llegar(entidad):
    if entidad["destino"] is not None:
        entidad["fila"], entidad["col"] = entidad["destino"]
        entidad["destino"] = None


def invertir_jugador(jugador):
    if jugador["destino"] is None:
        return False
    actual = (jugador["fila"], jugador["col"])
    jugador["fila"], jugador["col"] = jugador["destino"]
    jugador["destino"] = actual
    jugador["direccion"] = (-jugador["direccion"][0], -jugador["direccion"][1])
    return True


def reiniciar_jugador(jugador, fila, col):
    jugador["fila"] = fila
    jugador["col"] = col
    jugador["direccion"] = QUIETO
    jugador["pedida"] = QUIETO
    jugador["destino"] = None
    jugador["vf"] = float(fila)
    jugador["vc"] = float(col)


def actualizar_visual(entidad, avance, ancho):
    fila, col = entidad["fila"], entidad["col"]
    destino = entidad["destino"]
    if destino is None:
        entidad["vf"], entidad["vc"] = float(fila), float(col)
        return
    df = destino[0] - fila
    dc = destino[1] - col
    if dc > ancho / 2:
        dc -= ancho
    elif dc < -ancho / 2:
        dc += ancho
    avance = min(max(avance, 0.0), 1.0)
    entidad["vf"] = fila + df * avance
    entidad["vc"] = col + dc * avance


def distancia_visual(a, b, ancho):
    dc = abs(a["vc"] - b["vc"]) % ancho
    dc = min(dc, ancho - dc)
    df = a["vf"] - b["vf"]
    return (dc * dc + df * df) ** 0.5


def crear_fantasma(nombre, fila, col, estado, espera):
    return {
        "nombre": nombre,
        "fila": fila,
        "col": col,
        "inicio": (fila, col),
        "estado_inicial": estado,
        "espera_inicial": espera,
        "direccion": IZQUIERDA if estado == "normal" else ARRIBA,
        "estado": estado,
        "espera": espera,
        "acumulado": 0,
        "destino": None,
        "vf": float(fila),
        "vc": float(col),
    }


def crear_fantasmas(mapa, cantidad, factor_espera):
    puerta = buscar_simbolo(mapa, "-")
    centro = buscar_simbolo(mapa, "G")
    fila_salida = puerta[0] - 1
    col = puerta[1]
    posiciones = {
        "Blinky": (fila_salida, col, "normal"),
        "Pinky": (centro[0], col, "casa"),
        "Inky": (centro[0], col - 1, "casa"),
        "Clyde": (centro[0], col + 1, "casa"),
    }
    lista = []
    for nombre in ORDEN_FANTASMAS[:cantidad]:
        fila, c, estado = posiciones[nombre]
        lista.append(crear_fantasma(nombre, fila, c, estado, int(ESPERAS[nombre] * factor_espera)))
    return lista


def reiniciar_fantasma(fantasma):
    fantasma["fila"], fantasma["col"] = fantasma["inicio"]
    fantasma["estado"] = fantasma["estado_inicial"]
    fantasma["espera"] = fantasma["espera_inicial"]
    fantasma["direccion"] = IZQUIERDA if fantasma["estado"] == "normal" else ARRIBA
    fantasma["acumulado"] = 0
    fantasma["destino"] = None
    fantasma["vf"] = float(fantasma["fila"])
    fantasma["vc"] = float(fantasma["col"])


def mandar_a_casa(mapa, fantasma, espera):
    centro = buscar_simbolo(mapa, "G")
    fantasma["fila"], fantasma["col"] = centro
    fantasma["estado"] = "casa"
    fantasma["espera"] = espera
    fantasma["direccion"] = ARRIBA
    fantasma["acumulado"] = 0
    fantasma["destino"] = None
    fantasma["vf"] = float(centro[0])
    fantasma["vc"] = float(centro[1])


def _objetivo(mapa, fantasma, jugador, blinky):
    pf, pc = jugador["fila"], jugador["col"]
    df, dc = jugador["direccion"]
    nombre = fantasma["nombre"]

    if nombre == "Blinky":
        return (pf, pc)
    if nombre == "Pinky":
        return (pf + 4 * df, pc + 4 * dc)
    if nombre == "Inky":
        pivote_f, pivote_c = pf + 2 * df, pc + 2 * dc
        return (2 * pivote_f - blinky["fila"], 2 * pivote_c - blinky["col"])
    distancia = (fantasma["fila"] - pf) ** 2 + (fantasma["col"] - pc) ** 2
    if distancia > 64:
        return (pf, pc)
    return (len(mapa) - 2, 1)


def mover_fantasma(mapa, fantasma, jugador, blinky):
    ancho = len(mapa[0])
    puerta = buscar_simbolo(mapa, "-")
    col_casa = puerta[1]
    fila_salida = puerta[0] - 1

    llegar(fantasma)

    if fantasma["estado"] == "casa" and fantasma["fila"] == fila_salida:
        fantasma["estado"] = "normal"
        fantasma["direccion"] = random.choice([IZQUIERDA, DERECHA])

    if fantasma["estado"] == "casa":
        if fantasma["espera"] > 0:
            fantasma["destino"] = None
            return
        fila, col = fantasma["fila"], fantasma["col"]
        if col < col_casa:
            fantasma["destino"] = (fila, col + 1)
        elif col > col_casa:
            fantasma["destino"] = (fila, col - 1)
        else:
            fantasma["destino"] = (fila - 1, col)
        return

    contraria = (-fantasma["direccion"][0], -fantasma["direccion"][1])
    opciones = []
    for d in DIRECCIONES:
        nf = fantasma["fila"] + d[0]
        nc = (fantasma["col"] + d[1]) % ancho
        if d != contraria and not es_pared_fantasma(mapa, nf, nc):
            opciones.append(d)
    if opciones == []:
        opciones = [contraria]

    if fantasma["estado"] == "asustado":
        elegida = random.choice(opciones)
    else:
        obj_f, obj_c = _objetivo(mapa, fantasma, jugador, blinky)
        elegida = opciones[0]
        mejor = None
        for d in opciones:
            nf = fantasma["fila"] + d[0]
            nc = (fantasma["col"] + d[1]) % ancho
            distancia = (nf - obj_f) ** 2 + (nc - obj_c) ** 2
            if mejor is None or distancia < mejor:
                mejor = distancia
                elegida = d

    fantasma["direccion"] = elegida
    fantasma["destino"] = (fantasma["fila"] + elegida[0], (fantasma["col"] + elegida[1]) % ancho)
