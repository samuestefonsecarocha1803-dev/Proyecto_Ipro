import hashlib
import json
import os
import re
import secrets

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA, "datos", "usuarios.json")
MAX_INTENTOS = 3


def cargar_usuarios():
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print("El archivo de usuarios está dañado. Se empezará con una lista vacía.")
        return []


def guardar_usuarios(lista):
    os.makedirs(os.path.dirname(ARCHIVO), exist_ok=True)
    with open(ARCHIVO, "w", encoding="utf-8") as archivo:
        json.dump(lista, archivo, indent=2, ensure_ascii=False)


def correo_valido(correo):
    patron = r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$"
    return re.match(patron, correo) is not None


def cifrar(contrasena, sal):
    return hashlib.sha256((sal + contrasena).encode("utf-8")).hexdigest()


def buscar_usuario(lista, dato):
    dato = dato.strip().lower()
    for usuario in lista:
        if usuario["correo"].lower() == dato or usuario["alias"].lower() == dato:
            return usuario
    return None


def registrar_usuario(correo, alias, contrasena):
    correo = correo.strip()
    alias = alias.strip()
    lista = cargar_usuarios()

    if not correo_valido(correo):
        return False, "El correo no es válido."
    if buscar_usuario(lista, correo) is not None:
        return False, "Ese correo ya está registrado."
    if alias == "":
        return False, "El alias no puede estar vacío."
    if buscar_usuario(lista, alias) is not None:
        return False, "Ese alias ya está en uso."
    if len(contrasena) < 6:
        return False, "La contraseña debe tener mínimo 6 caracteres."

    sal = secrets.token_hex(8)
    lista.append({
        "correo": correo,
        "alias": alias,
        "sal": sal,
        "contrasena": cifrar(contrasena, sal),
    })
    guardar_usuarios(lista)
    return True, "¡Registro exitoso! Ya puedes iniciar sesión."


def verificar_credenciales(dato, contrasena):
    usuario = buscar_usuario(cargar_usuarios(), dato)
    if usuario is not None and usuario["contrasena"] == cifrar(contrasena, usuario["sal"]):
        return usuario
    return None
