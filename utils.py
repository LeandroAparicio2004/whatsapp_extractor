# utils.py
# ─────────────────────────────────────────────────────────────
# Funciones de utilidad: manejo de fechas, nombres y carpetas.
# ─────────────────────────────────────────────────────────────

import os
import re
from pathlib import Path
from datetime import datetime

# ── Extensiones reconocidas ───────────────────────────────────
EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png", ".webp"}
EXTENSIONES_VIDEO  = {".mp4", ".mov", ".avi", ".mkv"}
EXTENSIONES_THUMB  = {".thumb", ".thumbnail"}

# ── Carpetas de salida (relativas a la base de trabajo) ───────
CARPETA_IMAGENES = "extraidos/imagenes"
CARPETA_VIDEOS   = "extraidos/videos"
CARPETA_THUMBS   = "extraidos/miniaturas"
CARPETA_REVISAR  = "extraidos/para_revisar"
CARPETA_CACHE    = "extraidos/desde_cache"


def crear_carpetas(base: str) -> dict:
    """
    Crea la estructura completa de carpetas de salida.
    Recibe la ruta base (ej. carpeta temporal) y
    devuelve un dict con las rutas absolutas de cada subcarpeta.
    """
    rutas = {
        "imagenes": os.path.join(base, CARPETA_IMAGENES),
        "videos":   os.path.join(base, CARPETA_VIDEOS),
        "thumbs":   os.path.join(base, CARPETA_THUMBS),
        "revisar":  os.path.join(base, CARPETA_REVISAR),
        "cache":    os.path.join(base, CARPETA_CACHE),
    }
    for ruta in rutas.values():
        os.makedirs(ruta, exist_ok=True)
    return rutas


def extraer_fecha_del_nombre(nombre: str) -> str:
    """
    Busca un patrón de 8 dígitos (YYYYMMDD) en el nombre del archivo.
    WhatsApp usa nombres como: IMG-20231025-WA0001.jpg
    Devuelve 'YYYY-MM-DD' si lo encuentra, o cadena vacía si no.
    """
    patron = re.search(r"(\d{8})", nombre)
    if patron:
        try:
            fecha = datetime.strptime(patron.group(1), "%Y%m%d")
            return fecha.strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""


def renombrar_con_fecha(nombre_original: str) -> str:
    """
    Agrega el prefijo de fecha al nombre si se detecta un timestamp.
    Ejemplo: 'IMG-20231025-WA0001.jpg' → '2023-10-25_IMG-20231025-WA0001.jpg'
    Si no hay fecha, devuelve el nombre sin cambios.
    """
    fecha = extraer_fecha_del_nombre(nombre_original)
    if fecha:
        return f"{fecha}_{nombre_original}"
    return nombre_original


def obtener_extension(nombre: str) -> str:
    """Devuelve la extensión en minúsculas. Ej: '.JPG' → '.jpg'"""
    return Path(nombre).suffix.lower()