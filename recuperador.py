# recuperador.py
# ─────────────────────────────────────────────────────────────
# Funciones de recuperación:
#   1. Verificar si una imagen está dañada (Pillow).
#   2. Buscar archivos multimedia en la caché de WhatsApp Desktop.
# ─────────────────────────────────────────────────────────────

import os
import shutil
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from utils import EXTENSIONES_IMAGEN, EXTENSIONES_VIDEO

# Ruta típica de la caché de WhatsApp Desktop en Windows.
# WhatsApp guarda copias temporales aquí aunque el mensaje diga "archivo perdido".
RUTA_CACHE_WHATSAPP = os.path.expandvars(
    r"%AppData%\Local\Packages"
    r"\5319275A.WhatsAppDesktop_cv1g1gvanyjgm"
    r"\LocalState\shared\transfers"
)

# Rutas adicionales donde WhatsApp puede guardar archivos en Windows
RUTAS_ALTERNATIVAS_CACHE = [
    os.path.expandvars(r"%AppData%\WhatsApp\Media"),
    os.path.expandvars(r"%UserProfile%\Documents\WhatsApp\Media"),
    os.path.expandvars(r"%UserProfile%\Downloads"),  # descarga manual
]


def verificar_imagen(ruta: str) -> bool:
    """
    Intenta abrir y verificar la cabecera de una imagen con Pillow.
    - verify() revisa la integridad sin cargar todos los píxeles (más rápido).
    - Devuelve True si la imagen es válida, False si está dañada o no es imagen.
    """
    try:
        with Image.open(ruta) as img:
            img.verify()   # Lanza excepción si la cabecera está corrupta
        return True
    except (UnidentifiedImageError, Exception):
        return False


def buscar_en_cache(carpeta_destino: str) -> list:
    """
    Recorre la caché de WhatsApp Desktop y las rutas alternativas buscando
    imágenes y videos que no están en el ZIP exportado.

    Copia los archivos encontrados a 'carpeta_destino'.
    Devuelve la lista de rutas de los archivos copiados.
    """
    os.makedirs(carpeta_destino, exist_ok=True)
    encontrados = []

    # Juntamos la ruta principal con las alternativas
    todas_las_rutas = [RUTA_CACHE_WHATSAPP] + RUTAS_ALTERNATIVAS_CACHE

    for ruta_base in todas_las_rutas:
        if not os.path.exists(ruta_base):
            continue  # Esta ruta no existe en este equipo, pasamos a la siguiente

        # Recorremos recursivamente cada carpeta de caché
        for raiz, _, archivos in os.walk(ruta_base):
            for archivo in archivos:
                ext = Path(archivo).suffix.lower()
                if ext in EXTENSIONES_IMAGEN | EXTENSIONES_VIDEO:
                    origen  = os.path.join(raiz, archivo)
                    destino = os.path.join(carpeta_destino, archivo)

                    # Evitamos sobreescribir si ya existe un archivo con ese nombre
                    if os.path.exists(destino):
                        nombre_sin_ext = Path(archivo).stem
                        ext_archivo    = Path(archivo).suffix
                        destino = os.path.join(
                            carpeta_destino,
                            f"{nombre_sin_ext}_cache{ext_archivo}"
                        )

                    try:
                        shutil.copy2(origen, destino)
                        encontrados.append(destino)
                    except PermissionError:
                        # El archivo puede estar en uso por WhatsApp
                        pass
                    except Exception:
                        pass

    return encontrados