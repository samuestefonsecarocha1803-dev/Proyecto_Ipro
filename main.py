import os

import pygame

from interfaz import ANCHO_VENTANA, ALTO_VENTANA
from menus import (pantalla_inicio, pantalla_registro, pantalla_login, menu_jugador,
                   pantalla_nivel, pantalla_lineas)
from juego import jugar_historia, jugar_infinito
from puntajes import lineas_ranking, lineas_historial


RUTA_MUSICA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio", "musica_fondo.wav")


def iniciar_musica():
    try:
        pygame.mixer.init()
        pygame.mixer.music.load(RUTA_MUSICA)
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
    except (pygame.error, FileNotFoundError):
        print("No se pudo reproducir la música de fondo.")


def sesion(app, usuario):
    alias = usuario["alias"]
    mensaje = None
    while True:
        opcion = menu_jugador(app, alias, mensaje)
        mensaje = None

        if opcion == "salir":
            return "salir"
        elif opcion == "cerrar":
            return None
        elif opcion == "historia":
            nivel = pantalla_nivel(app, alias)
            if nivel == "salir":
                return "salir"
            if nivel is not None:
                puntaje = jugar_historia(app["pantalla"], app["juego"], app["reloj"], alias, nivel)
                mensaje = "Última partida: " + str(puntaje) + " puntos"
        elif opcion == "infinito":
            puntaje = jugar_infinito(app["pantalla"], app["juego"], app["reloj"], alias)
            mensaje = "Última partida: " + str(puntaje) + " puntos"
        elif opcion == "ranking":
            if pantalla_lineas(app, "Ranking", lineas_ranking()) == "salir":
                return "salir"
        elif opcion == "historial":
            if pantalla_lineas(app, "Historial de " + alias, lineas_historial(alias)) == "salir":
                return "salir"


def main():
    pygame.init()
    pygame.display.set_caption("Pac-Man - IPRO 66")
    iniciar_musica()
    app = {
        "pantalla": pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA)),
        "reloj": pygame.time.Clock(),
        "titulo": pygame.font.SysFont("arial", 44, bold=True),
        "normal": pygame.font.SysFont("arial", 22, bold=True),
        "chica": pygame.font.SysFont("arial", 16),
        "juego": pygame.font.SysFont("arial", 22, bold=True),
    }

    while True:
        accion = pantalla_inicio(app)
        if accion == "salir":
            break
        elif accion == "registro":
            if pantalla_registro(app) == "salir":
                break
        elif accion == "login":
            usuario = pantalla_login(app)
            if usuario == "salir":
                break
            if usuario is not None:
                if sesion(app, usuario) == "salir":
                    break
    pygame.quit()


if __name__ == "__main__":
    main()
