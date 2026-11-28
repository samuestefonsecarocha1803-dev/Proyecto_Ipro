# Pac-Man - Proyecto Final IPRO (Grupo 66)
Videojuego estilo Pac-Man hecho en Python con Pygame.
Integrantes: Cristian Riaño y Samuel Fonseca. Docente: Zuly Valentina Vargas.
# <img width="646" height="582" alt="image" src="https://github.com/user-attachments/assets/fe21d5cb-50c5-454d-8da8-357a3409f584" />

# Cómo ejecutarlo
Instalar Python 3 y la librería gráfica: `pip install pygame`
Desde esta carpeta: `python main.py`
Todo se maneja desde la ventana con el mouse: registrarse, iniciar sesión (máximo 3 intentos), elegir modo de juego, ver el ranking y el historial.
En los formularios, Tab cambia de campo y Enter avanza o envía.
# Controles
Flechas o W, A, S, D: mover a Pac-Man
P: pausar / continuar
Esc: salir de la partida
# Música
La música de fondo suena todo el tiempo (menús y juego) y se repite en bucle. Está en `audio/musica_fondo.wav`; para cambiarla basta reemplazar ese archivo por otro con el mismo nombre.
# Reglas
3 vidas por partida. Punto = 10, bola especial = 50, fruta = 100 (desde el nivel 3).
Con la bola especial los fantasmas se asustan: comerlos da 200, 400, 800 y 1600 seguidos.
Vida extra al llegar a 10.000 puntos (una vez por partida).
Modo historia: 5 niveles. Modo infinito: los niveles se repiten cada vez más rápido.
Ranking: solo el primer intento de cada nivel (modo historia) cuenta; las repeticiones quedan en el historial.
# Fantasmas
Blinky (rojo): persigue directo al jugador.
Pinky (rosado): intenta cortarle el camino.
Inky (azul): mezcla la posición del jugador con la de Blinky.
Clyde (naranja): persigue de lejos y se aleja cuando está cerca.
# Archivos
`main.py`: abre la ventana y controla el recorrido entre pantallas.
`menus.py`: pantallas de inicio, registro, inicio de sesión, menú del jugador, ranking e historial.
`usuarios.py`: lógica de registro e inicio de sesión (contraseña cifrada, correo válido).
`laberinto.py`: carga y consulta del laberinto (`niveles/nivel1.txt` ... `nivel5.txt`).
`personajes.py`: movimiento del jugador y de los fantasmas.
`puntajes.py`: puntos, historial y ranking (`datos/partidas.json`).
`interfaz.py`: dibujo en pantalla.
`audio/musica_fondo.wav`: música de fondo.
`juego.py`: ciclo principal, niveles, vidas y modos de juego.
# Editar niveles
Cada nivel es un archivo de texto: `#` pared, `.` punto, `o` bola especial, `-` puerta de la casa
de los fantasmas, `P` inicio del jugador, `G` centro de la casa. Todas las filas deben medir lo mismo.
# Web
Pagina web con una introducción a nuestro proyecto
https://code-carnival-showcase.lovable.app/
