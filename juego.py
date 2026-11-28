import os

import pygame

from laberinto import cargar_nivel, buscar_simbolo, contar_puntos
from personajes import (crear_jugador, pedir_direccion, elegir_destino_jugador, llegar,
                        invertir_jugador, reiniciar_jugador, actualizar_visual, distancia_visual,
                        crear_fantasmas, reiniciar_fantasma, mover_fantasma, mandar_a_casa,
                        ARRIBA, ABAJO, IZQUIERDA, DERECHA)
from puntajes import (recoger, puntos_fantasma, registrar_nivel, registrar_infinito,
                      PUNTOS_FRUTA, VIDA_EXTRA)
from interfaz import (TAM, ALTO_BARRA, NEGRO, dibujar_laberinto, dibujar_jugador,
                      dibujar_fantasma, dibujar_fruta, dibujar_barra, mostrar_mensaje)

CARPETA = os.path.dirname(os.path.abspath(__file__))
MS_JUGADOR = 150
TOTAL_NIVELES = 5
VIDAS_INICIALES = 3


NIVELES = [
    {"fantasmas": 2, "ms_fantasma": 240, "susto": 8, "factor_espera": 1.0, "fruta": False},
    {"fantasmas": 3, "ms_fantasma": 200, "susto": 7, "factor_espera": 0.85, "fruta": False},
    {"fantasmas": 4, "ms_fantasma": 175, "susto": 6, "factor_espera": 0.7, "fruta": True},
    {"fantasmas": 4, "ms_fantasma": 155, "susto": 5, "factor_espera": 0.55, "fruta": True},
    {"fantasmas": 4, "ms_fantasma": 135, "susto": 4, "factor_espera": 0.4, "fruta": True},
]


def _hay_colision(f, jugador, ancho):
    return f["estado"] != "casa" and distancia_visual(f, jugador, ancho) < 0.7


def _actualizar_visuales(jugador, fantasmas, acum_jugador, ancho, ms_fantasma):
    actualizar_visual(jugador, acum_jugador / MS_JUGADOR, ancho)
    for f in fantasmas:
        limite = ms_fantasma * 1.6 if f["estado"] == "asustado" else ms_fantasma
        actualizar_visual(f, f["acumulado"] / limite, ancho)


def jugar_nivel(pantalla, fuente, reloj, alias, numero, estado):
    indice = (numero - 1) % TOTAL_NIVELES
    vuelta = (numero - 1) // TOTAL_NIVELES
    config = NIVELES[indice]
    ms_fantasma = max(80, int(config["ms_fantasma"] * (0.92 ** vuelta)))
    susto_total = max(3, config["susto"] - vuelta) * 1000

    mapa = cargar_nivel(os.path.join(CARPETA, "niveles", "nivel" + str(indice + 1) + ".txt"))
    if mapa == []:
        return {"resultado": "abandonado", "puntaje": 0, "tiempo": 0}

    inicio = buscar_simbolo(mapa, "P")
    mapa[inicio[0]][inicio[1]] = " "
    espera_casa = max(3000, int(6000 * config["factor_espera"]))

    jugador = crear_jugador(inicio[0], inicio[1])
    fantasmas = crear_fantasmas(mapa, config["fantasmas"], config["factor_espera"])
    blinky = fantasmas[0]

    columnas = len(mapa[0])
    ancho = columnas * TAM
    alto = len(mapa) * TAM + ALTO_BARRA

    teclas = {
        pygame.K_UP: ARRIBA, pygame.K_w: ARRIBA,
        pygame.K_DOWN: ABAJO, pygame.K_s: ABAJO,
        pygame.K_LEFT: IZQUIERDA, pygame.K_a: IZQUIERDA,
        pygame.K_RIGHT: DERECHA, pygame.K_d: DERECHA,
    }

    puntaje_inicial = estado["puntaje"]
    tiempo_nivel = 0
    acum_jugador = 0
    susto_ms = 0
    racha = 0
    comidos = 0
    fruta = None
    fruta_salio = False
    pausado = False
    mensaje = ["Nivel " + str(numero), "¡Prepárate!"]
    pausa_ms = 1500
    resultado = None

    while resultado is None:
        dt = min(reloj.tick(60), 50)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                resultado = "abandonado"
                pygame.event.post(pygame.event.Event(pygame.QUIT))
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    resultado = "abandonado"
                elif evento.key == pygame.K_p:
                    pausado = not pausado
                elif evento.key in teclas:
                    nueva = teclas[evento.key]
                    pedir_direccion(jugador, nueva)
                    if (nueva[0] == -jugador["direccion"][0] and nueva[1] == -jugador["direccion"][1]
                            and nueva != (0, 0) and pausa_ms <= 0 and not pausado):
                        if invertir_jugador(jugador):
                            acum_jugador = MS_JUGADOR - acum_jugador
        if resultado is not None:
            break

        if pausado:
            mostrar_actual = ["PAUSA", "Pulsa P para continuar"]
        elif pausa_ms > 0:
            pausa_ms -= dt
            mostrar_actual = mensaje
        else:
            mostrar_actual = None
            tiempo_nivel += dt

            if susto_ms > 0:
                susto_ms -= dt
                if susto_ms <= 0:
                    for f in fantasmas:
                        if f["estado"] == "asustado":
                            f["estado"] = "normal"

            if config["fruta"] and not fruta_salio and comidos >= 50:
                fruta = {"fila": inicio[0], "col": inicio[1], "ms": 10000}
                fruta_salio = True
            if fruta is not None:
                fruta["ms"] -= dt
                if fruta["ms"] <= 0:
                    fruta = None

            perdio_vida = False

            if jugador["destino"] is None:
                elegir_destino_jugador(mapa, jugador)
                acum_jugador = 0
            if jugador["destino"] is not None:
                acum_jugador += dt
            if jugador["destino"] is not None and acum_jugador >= MS_JUGADOR:
                acum_jugador -= MS_JUGADOR
                llegar(jugador)
                puntos, tipo = recoger(mapa, jugador)
                estado["puntaje"] += puntos
                if tipo is not None:
                    comidos += 1
                if tipo == "bola":
                    susto_ms = susto_total
                    racha = 0
                    for f in fantasmas:
                        if f["estado"] == "normal":
                            f["estado"] = "asustado"
                if fruta is not None and fruta["fila"] == jugador["fila"] and fruta["col"] == jugador["col"]:
                    estado["puntaje"] += PUNTOS_FRUTA
                    fruta = None
                elegir_destino_jugador(mapa, jugador)
                if jugador["destino"] is None:
                    acum_jugador = 0

            for f in fantasmas:
                if f["estado"] == "casa" and f["espera"] > 0:
                    f["espera"] -= dt
                    f["acumulado"] = 0
                    f["destino"] = None
                    continue
                if f["destino"] is None:
                    mover_fantasma(mapa, f, jugador, blinky)
                    f["acumulado"] = 0
                f["acumulado"] += dt
                limite = ms_fantasma * 1.6 if f["estado"] == "asustado" else ms_fantasma
                if f["acumulado"] >= limite:
                    f["acumulado"] -= limite
                    mover_fantasma(mapa, f, jugador, blinky)

            _actualizar_visuales(jugador, fantasmas, acum_jugador, columnas, ms_fantasma)

            for f in fantasmas:
                if _hay_colision(f, jugador, columnas):
                    if f["estado"] == "asustado":
                        estado["puntaje"] += puntos_fantasma(racha)
                        racha += 1
                        mandar_a_casa(mapa, f, espera_casa)
                    else:
                        perdio_vida = True

            if estado["puntaje"] >= VIDA_EXTRA and not estado["vida_extra"]:
                estado["vida_extra"] = True
                estado["vidas"] += 1

            if perdio_vida:
                estado["vidas"] -= 1
                if estado["vidas"] <= 0:
                    resultado = "perdido"
                else:
                    reiniciar_jugador(jugador, inicio[0], inicio[1])
                    for f in fantasmas:
                        reiniciar_fantasma(f)
                    susto_ms = 0
                    acum_jugador = 0
                    _actualizar_visuales(jugador, fantasmas, acum_jugador, columnas, ms_fantasma)
                    mensaje = ["¡Perdiste una vida!", "Te quedan " + str(estado["vidas"])]
                    pausa_ms = 1500
            elif contar_puntos(mapa) == 0:
                resultado = "completado"

        _actualizar_visuales(jugador, fantasmas, acum_jugador, columnas, ms_fantasma)
        pantalla.fill(NEGRO)
        dibujar_laberinto(pantalla, mapa)
        if fruta is not None:
            dibujar_fruta(pantalla, fruta)
        dibujar_jugador(pantalla, jugador)
        for f in fantasmas:
            dibujar_fantasma(pantalla, f, susto_ms)
        dibujar_barra(pantalla, fuente, alias, estado["puntaje"], estado["vidas"], numero, ancho)
        if mostrar_actual is not None:
            mostrar_mensaje(pantalla, fuente, mostrar_actual, ancho, alto)
        pygame.display.flip()

    return {"resultado": resultado, "puntaje": estado["puntaje"] - puntaje_inicial,
            "tiempo": tiempo_nivel / 1000}


def _pantalla_final(pantalla, fuente, lineas, ms=2500):
    ancho, alto = pantalla.get_size()
    mostrar_mensaje(pantalla, fuente, lineas, ancho, alto)
    pygame.display.flip()
    pygame.time.wait(ms)


def jugar_historia(pantalla, fuente, reloj, alias, nivel_inicial):
    estado = {"vidas": VIDAS_INICIALES, "puntaje": 0, "vida_extra": False}

    numero = nivel_inicial
    gano_todo = False
    while numero <= TOTAL_NIVELES:
        res = jugar_nivel(pantalla, fuente, reloj, alias, numero, estado)
        if res["resultado"] == "abandonado":
            break

        cuenta = registrar_nivel(alias, numero, res["puntaje"], res["tiempo"], res["resultado"])
        nota = "Cuenta para el ranking" if cuenta else "Repetición: no cuenta para el ranking"
        if res["resultado"] == "perdido":
            _pantalla_final(pantalla, fuente, ["GAME OVER", "Puntaje: " + str(estado["puntaje"]), nota])
            break
        _pantalla_final(pantalla, fuente, ["¡Nivel " + str(numero) + " completado!", nota])
        numero += 1
        gano_todo = numero > TOTAL_NIVELES

    if gano_todo:
        _pantalla_final(pantalla, fuente, ["¡GANASTE EL JUEGO!", "Puntaje total: " + str(estado["puntaje"])], 3000)
    return estado["puntaje"]


def jugar_infinito(pantalla, fuente, reloj, alias):
    estado = {"vidas": VIDAS_INICIALES, "puntaje": 0, "vida_extra": False}

    numero = 1
    superados = 0
    tiempo_total = 0
    while True:
        res = jugar_nivel(pantalla, fuente, reloj, alias, numero, estado)
        tiempo_total += res["tiempo"]
        if res["resultado"] == "completado":
            superados += 1
            numero += 1
            continue
        if res["resultado"] == "perdido":
            _pantalla_final(pantalla, fuente, ["GAME OVER", "Puntaje: " + str(estado["puntaje"]),
                                               "Niveles superados: " + str(superados)])
        break

    registrar_infinito(alias, estado["puntaje"], superados, tiempo_total)
    return estado["puntaje"]
