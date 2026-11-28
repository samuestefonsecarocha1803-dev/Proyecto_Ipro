import math

import pygame

from personajes import ARRIBA, ABAJO, IZQUIERDA, DERECHA

TAM = 32
ALTO_BARRA = 40
ANCHO_VENTANA = 19 * TAM
ALTO_VENTANA = 15 * TAM + ALTO_BARRA
COLUMNAS = 19

NEGRO = (0, 0, 0)
AZUL = (33, 33, 222)
BLANCO = (255, 255, 255)
AMARILLO = (255, 221, 0)
PUNTO = (255, 200, 160)
ROSADO = (255, 184, 255)
ROJO = (230, 30, 30)
VERDE = (40, 180, 60)
AZUL_SUSTO = (40, 60, 255)
COLORES_FANTASMAS = {
    "Blinky": (255, 0, 0),
    "Pinky": (255, 184, 255),
    "Inky": (0, 255, 255),
    "Clyde": (255, 184, 82),
}


def dibujar_laberinto(pantalla, mapa):
    for f in range(len(mapa)):
        for c in range(len(mapa[f])):
            x = c * TAM
            y = f * TAM + ALTO_BARRA
            casilla = mapa[f][c]
            if casilla == "#":
                pygame.draw.rect(pantalla, AZUL, (x + 1, y + 1, TAM - 2, TAM - 2), border_radius=6)
            elif casilla == "-":
                pygame.draw.rect(pantalla, ROSADO, (x, y + TAM // 2 - 2, TAM, 4))
            elif casilla == ".":
                pygame.draw.circle(pantalla, PUNTO, (x + TAM // 2, y + TAM // 2), 3)
            elif casilla == "o":
                pygame.draw.circle(pantalla, PUNTO, (x + TAM // 2, y + TAM // 2), 8)


def _centro(entidad):
    x = int((entidad["vc"] % COLUMNAS) * TAM + TAM / 2)
    y = int(entidad["vf"] * TAM + TAM / 2 + ALTO_BARRA)
    return x, y


def dibujar_jugador(pantalla, jugador):
    cx, cy = _centro(jugador)
    r = TAM // 2 - 3
    pygame.draw.circle(pantalla, AMARILLO, (cx, cy), r)

    d = jugador["direccion"]
    if d == (0, 0):
        d = DERECHA
    angulo = math.atan2(d[0], d[1])
    if jugador["destino"] is not None:
        abertura = abs(math.sin(pygame.time.get_ticks() / 90.0)) * 0.55 + 0.05
    else:
        abertura = 0.3
    largo = r * 1.25
    p1 = (cx + largo * math.cos(angulo - abertura), cy + largo * math.sin(angulo - abertura))
    p2 = (cx + largo * math.cos(angulo + abertura), cy + largo * math.sin(angulo + abertura))
    pygame.draw.polygon(pantalla, NEGRO, [(cx, cy), p1, p2])


def dibujar_fantasma(pantalla, fantasma, susto_restante):
    cx, cy = _centro(fantasma)
    r = TAM // 2 - 3

    if fantasma["estado"] == "asustado":
        color = AZUL_SUSTO
        if susto_restante < 2000 and (susto_restante // 250) % 2 == 0:
            color = BLANCO
    else:
        color = COLORES_FANTASMAS[fantasma["nombre"]]

    pygame.draw.circle(pantalla, color, (cx, cy - 2), r)
    pygame.draw.rect(pantalla, color, (cx - r, cy - 2, 2 * r, r + 2))
    pygame.draw.circle(pantalla, BLANCO, (cx - 5, cy - 4), 4)
    pygame.draw.circle(pantalla, BLANCO, (cx + 5, cy - 4), 4)
    pygame.draw.circle(pantalla, NEGRO, (cx - 5, cy - 4), 2)
    pygame.draw.circle(pantalla, NEGRO, (cx + 5, cy - 4), 2)


def dibujar_fruta(pantalla, fruta):
    cx = fruta["col"] * TAM + TAM // 2
    cy = fruta["fila"] * TAM + TAM // 2 + ALTO_BARRA
    pygame.draw.circle(pantalla, ROJO, (cx, cy + 2), 8)
    pygame.draw.line(pantalla, VERDE, (cx, cy - 6), (cx + 5, cy - 11), 3)


def dibujar_barra(pantalla, fuente, alias, puntaje, vidas, nivel, ancho):
    pygame.draw.rect(pantalla, NEGRO, (0, 0, ancho, ALTO_BARRA))
    texto = fuente.render(alias + "   Puntos: " + str(puntaje) + "   Vidas: " + str(vidas)
                          + "   Nivel: " + str(nivel), True, BLANCO)
    pantalla.blit(texto, (10, 8))


def mostrar_mensaje(pantalla, fuente, lineas, ancho, alto):
    if isinstance(lineas, str):
        lineas = [lineas]
    y = alto // 2 - (len(lineas) * 30) // 2
    for linea in lineas:
        texto = fuente.render(linea, True, AMARILLO)
        rect = texto.get_rect(center=(ancho // 2, y + 15))
        pygame.draw.rect(pantalla, NEGRO, rect.inflate(30, 10))
        pantalla.blit(texto, rect)
        y += 30
