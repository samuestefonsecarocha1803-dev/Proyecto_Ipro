import pygame

from interfaz import NEGRO, AZUL, BLANCO, AMARILLO, ROSADO, ANCHO_VENTANA
from usuarios import registrar_usuario, verificar_credenciales, MAX_INTENTOS
from puntajes import lineas_ranking, lineas_historial, intentos_nivel

GRIS = (45, 45, 90)
ROJO_MSG = (255, 100, 100)
VERDE_MSG = (100, 230, 130)
MAX_TEXTO = 40


def rect_boton(i, y0=170, paso=62):
    return pygame.Rect((ANCHO_VENTANA - 320) // 2, y0 + i * paso, 320, 46)


def texto_centrado(app, texto, y, fuente="normal", color=BLANCO):
    imagen = app[fuente].render(texto, True, color)
    app["pantalla"].blit(imagen, imagen.get_rect(center=(ANCHO_VENTANA // 2, y)))


def dibujar_boton(app, rect, texto):
    encima = rect.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(app["pantalla"], AZUL if encima else GRIS, rect, border_radius=10)
    pygame.draw.rect(app["pantalla"], AMARILLO if encima else BLANCO, rect, 2, border_radius=10)
    imagen = app["normal"].render(texto, True, BLANCO)
    app["pantalla"].blit(imagen, imagen.get_rect(center=rect.center))


def dibujar_campo(app, rect, etiqueta, campo, seleccionado):
    pantalla = app["pantalla"]
    etiqueta_img = app["chica"].render(etiqueta, True, AMARILLO)
    pantalla.blit(etiqueta_img, (rect.x, rect.y - 22))
    pygame.draw.rect(pantalla, GRIS, rect, border_radius=6)
    pygame.draw.rect(pantalla, AMARILLO if seleccionado else BLANCO, rect, 2, border_radius=6)
    texto = "*" * len(campo["texto"]) if campo["oculto"] else campo["texto"]
    if seleccionado:
        texto += "_"
    pantalla.blit(app["normal"].render(texto, True, BLANCO), (rect.x + 8, rect.y + 7))


def escribir_en_campo(campo, evento):
    if evento.key == pygame.K_BACKSPACE:
        campo["texto"] = campo["texto"][:-1]
    elif evento.unicode != "" and evento.unicode.isprintable() and len(campo["texto"]) < MAX_TEXTO:
        campo["texto"] += evento.unicode


def fondo(app, titulo):
    app["pantalla"].fill(NEGRO)
    texto_centrado(app, titulo, 70, "titulo", AMARILLO)


def mensaje_abajo(app, mensaje, y=470):
    if mensaje is not None:
        texto, color = mensaje
        texto_centrado(app, texto, y, "chica", color)


def pantalla_inicio(app):
    opciones = [("Registrar nuevo usuario", "registro"), ("Iniciar sesión", "login"), ("Salir", "salir")]
    while True:
        app["reloj"].tick(30)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "salir"
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i in range(len(opciones)):
                    if rect_boton(i).collidepoint(e.pos):
                        return opciones[i][1]
        fondo(app, "PAC-MAN")
        texto_centrado(app, "Proyecto Final IPRO - Grupo 66", 110, "chica")
        for i in range(len(opciones)):
            dibujar_boton(app, rect_boton(i), opciones[i][0])
        pygame.display.flip()


def pantalla_registro(app):
    campos = [
        {"etiqueta": "Correo electrónico", "texto": "", "oculto": False},
        {"etiqueta": "Alias (saldrá en el ranking)", "texto": "", "oculto": False},
        {"etiqueta": "Contraseña (mínimo 6 caracteres)", "texto": "", "oculto": True},
    ]
    rects = [pygame.Rect(104, 170 + i * 75, 400, 38) for i in range(3)]
    boton_registrar = pygame.Rect(104, 400, 190, 44)
    boton_volver = pygame.Rect(314, 400, 190, 44)
    seleccionado = 0
    mensaje = None

    while True:
        app["reloj"].tick(30)
        enviar = False
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "salir"
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i in range(3):
                    if rects[i].collidepoint(e.pos):
                        seleccionado = i
                if boton_registrar.collidepoint(e.pos):
                    enviar = True
                if boton_volver.collidepoint(e.pos):
                    return "volver"
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return "volver"
                elif e.key == pygame.K_TAB:
                    seleccionado = (seleccionado + 1) % 3
                elif e.key == pygame.K_RETURN:
                    if seleccionado < 2:
                        seleccionado += 1
                    else:
                        enviar = True
                else:
                    escribir_en_campo(campos[seleccionado], e)

        if enviar:
            ok, texto = registrar_usuario(campos[0]["texto"], campos[1]["texto"], campos[2]["texto"])
            mensaje = (texto, VERDE_MSG if ok else ROJO_MSG)
            if ok:
                fondo(app, "Registro de usuario")
                mensaje_abajo(app, mensaje, 300)
                pygame.display.flip()
                pygame.time.wait(1500)
                return "volver"

        fondo(app, "Registro de usuario")
        for i in range(3):
            dibujar_campo(app, rects[i], campos[i]["etiqueta"], campos[i], i == seleccionado)
        dibujar_boton(app, boton_registrar, "Registrar")
        dibujar_boton(app, boton_volver, "Volver")
        mensaje_abajo(app, mensaje, 475)
        pygame.display.flip()


def pantalla_login(app):
    campos = [
        {"etiqueta": "Correo o alias", "texto": "", "oculto": False},
        {"etiqueta": "Contraseña", "texto": "", "oculto": True},
    ]
    rects = [pygame.Rect(104, 190 + i * 85, 400, 38) for i in range(2)]
    boton_entrar = pygame.Rect(104, 390, 190, 44)
    boton_volver = pygame.Rect(314, 390, 190, 44)
    seleccionado = 0
    intentos = 0
    mensaje = None

    while True:
        app["reloj"].tick(30)
        enviar = False
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "salir"
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i in range(2):
                    if rects[i].collidepoint(e.pos):
                        seleccionado = i
                if boton_entrar.collidepoint(e.pos):
                    enviar = True
                if boton_volver.collidepoint(e.pos):
                    return None
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return None
                elif e.key == pygame.K_TAB:
                    seleccionado = (seleccionado + 1) % 2
                elif e.key == pygame.K_RETURN:
                    if seleccionado == 0:
                        seleccionado = 1
                    else:
                        enviar = True
                else:
                    escribir_en_campo(campos[seleccionado], e)

        if enviar:
            usuario = verificar_credenciales(campos[0]["texto"], campos[1]["texto"])
            if usuario is not None:
                return usuario
            intentos += 1
            campos[1]["texto"] = ""
            if intentos >= MAX_INTENTOS:
                fondo(app, "Iniciar sesión")
                texto_centrado(app, "Superaste el máximo de intentos.", 270, "normal", ROJO_MSG)
                texto_centrado(app, "Volviendo al menú principal...", 305, "chica")
                pygame.display.flip()
                pygame.time.wait(2200)
                return None
            mensaje = ("Datos incorrectos. Te quedan " + str(MAX_INTENTOS - intentos) + " intento(s).", ROJO_MSG)

        fondo(app, "Iniciar sesión")
        for i in range(2):
            dibujar_campo(app, rects[i], campos[i]["etiqueta"], campos[i], i == seleccionado)
        dibujar_boton(app, boton_entrar, "Entrar")
        dibujar_boton(app, boton_volver, "Volver")
        mensaje_abajo(app, mensaje, 475)
        pygame.display.flip()


def menu_jugador(app, alias, mensaje=None):
    opciones = [("Modo historia (5 niveles)", "historia"), ("Modo infinito", "infinito"),
                ("Ranking", "ranking"), ("Mi historial", "historial"), ("Cerrar sesión", "cerrar")]
    while True:
        app["reloj"].tick(30)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "salir"
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i in range(len(opciones)):
                    if rect_boton(i, 120, 58).collidepoint(e.pos):
                        return opciones[i][1]
        fondo(app, "PAC-MAN")
        texto_centrado(app, "Jugador: " + alias, 105, "chica", AMARILLO)
        for i in range(len(opciones)):
            dibujar_boton(app, rect_boton(i, 130, 58), opciones[i][0])
        mensaje_abajo(app, mensaje and (mensaje, VERDE_MSG), 480)
        pygame.display.flip()


def pantalla_nivel(app, alias):
    while True:
        app["reloj"].tick(30)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "salir"
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return None
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i in range(5):
                    if rect_boton(i, 120, 52).collidepoint(e.pos):
                        return i + 1
                if rect_boton(5, 120, 52).collidepoint(e.pos):
                    return None
        fondo(app, "Elige el nivel inicial")
        for i in range(5):
            veces = intentos_nivel(alias, i + 1)
            dibujar_boton(app, rect_boton(i, 120, 52), "Nivel " + str(i + 1) + "  (jugado " + str(veces) + ")")
        dibujar_boton(app, rect_boton(5, 120, 52), "Volver")
        pygame.display.flip()


def pantalla_lineas(app, titulo, lineas):
    boton = pygame.Rect((ANCHO_VENTANA - 200) // 2, 455, 200, 42)
    while True:
        app["reloj"].tick(30)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "salir"
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                return None
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and boton.collidepoint(e.pos):
                return None
        fondo(app, titulo)
        y = 125
        for linea in lineas:
            app["pantalla"].blit(app["chica"].render(linea, True, BLANCO), (24, y))
            y += 22
        dibujar_boton(app, boton, "Volver")
        pygame.display.flip()
