import json
import os
from datetime import datetime

PUNTOS_PUNTO = 10
PUNTOS_BOLA = 50
PUNTOS_FANTASMA = 200
PUNTOS_FRUTA = 100
VIDA_EXTRA = 10000

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA, "datos", "partidas.json")


def recoger(mapa, jugador):
    fila = jugador["fila"]
    col = jugador["col"]
    casilla = mapa[fila][col]

    if casilla == ".":
        mapa[fila][col] = " "
        return PUNTOS_PUNTO, "punto"
    if casilla == "o":
        mapa[fila][col] = " "
        return PUNTOS_BOLA, "bola"
    return 0, None


def puntos_fantasma(racha):
    return PUNTOS_FANTASMA * (2 ** racha)


def cargar_partidas():
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print("El archivo de partidas está dañado. Se empezará con una lista vacía.")
        return []


def guardar_partidas(lista):
    os.makedirs(os.path.dirname(ARCHIVO), exist_ok=True)
    with open(ARCHIVO, "w", encoding="utf-8") as archivo:
        json.dump(lista, archivo, indent=2, ensure_ascii=False)


def intentos_nivel(alias, nivel):
    total = 0
    for p in cargar_partidas():
        if p["alias"] == alias and p["tipo"] == "historia" and p["nivel"] == nivel:
            total += 1
    return total


def registrar_nivel(alias, nivel, puntaje, tiempo, resultado):
    cuenta = intentos_nivel(alias, nivel) == 0
    lista = cargar_partidas()
    lista.append({
        "alias": alias, "tipo": "historia", "nivel": nivel, "puntaje": puntaje,
        "tiempo": round(tiempo, 1), "resultado": resultado, "cuenta_ranking": cuenta,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    guardar_partidas(lista)
    return cuenta


def registrar_infinito(alias, puntaje, niveles, tiempo):
    lista = cargar_partidas()
    lista.append({
        "alias": alias, "tipo": "infinito", "nivel": niveles, "puntaje": puntaje,
        "tiempo": round(tiempo, 1), "resultado": "terminado", "cuenta_ranking": True,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    guardar_partidas(lista)


def lineas_ranking():
    partidas = cargar_partidas()
    lineas = ["Solo cuenta el primer intento de cada nivel (modo historia)", ""]
    for nivel in range(1, 6):
        validas = [p for p in partidas
                   if p["tipo"] == "historia" and p["nivel"] == nivel and p["cuenta_ranking"]]
        if validas == []:
            lineas.append("Nivel " + str(nivel) + ": sin resultados todavía")
            continue
        mejor = max(validas, key=lambda p: p["puntaje"])
        texto = "Nivel " + str(nivel) + ": mejor puntaje " + mejor["alias"] + " (" + str(mejor["puntaje"]) + ")"
        completados = [p for p in validas if p["resultado"] == "completado"]
        if completados != []:
            rapido = min(completados, key=lambda p: p["tiempo"])
            texto += " | menor tiempo " + rapido["alias"] + " (" + str(rapido["tiempo"]) + " s)"
        lineas.append(texto)

    lineas.append("")
    lineas.append("Modo infinito - Top 5")
    infinitos = [p for p in partidas if p["tipo"] == "infinito"]
    infinitos.sort(key=lambda p: p["puntaje"], reverse=True)
    if infinitos == []:
        lineas.append("Sin resultados todavía")
    for i, p in enumerate(infinitos[:5], start=1):
        lineas.append(str(i) + ". " + p["alias"] + " - " + str(p["puntaje"]) + " puntos (" + str(p["nivel"]) + " niveles)")
    return lineas


def lineas_historial(alias):
    mias = [p for p in cargar_partidas() if p["alias"] == alias]
    if mias == []:
        return ["Aún no has jugado."]
    mejor = max(mias[-5:], key=lambda p: p["puntaje"])
    lineas = ["Mejor resultado reciente: " + str(mejor["puntaje"]) + " puntos", "", "Últimas partidas:"]
    for p in mias[-8:][::-1]:
        if p["tipo"] == "historia":
            nota = "cuenta para ranking" if p["cuenta_ranking"] else "repetición"
            lineas.append(p["fecha"] + " | Nivel " + str(p["nivel"]) + " | " + p["resultado"] + " | "
                          + str(p["puntaje"]) + " pts | " + str(p["tiempo"]) + " s | " + nota)
        else:
            lineas.append(p["fecha"] + " | Infinito | " + str(p["puntaje"]) + " pts | "
                          + str(p["nivel"]) + " niveles | " + str(p["tiempo"]) + " s")
    return lineas
