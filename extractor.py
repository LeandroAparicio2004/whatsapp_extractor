# extractor.py
# ─────────────────────────────────────────────────────────────
# Versión actualizada: las imágenes dañadas se muestran igual
# en la galería, marcadas con un indicador visual de advertencia.
# ─────────────────────────────────────────────────────────────

import zipfile
import io
import os

from utils import (
    crear_carpetas,
    renombrar_con_fecha,
    obtener_extension,
    EXTENSIONES_IMAGEN,
    EXTENSIONES_VIDEO,
    EXTENSIONES_THUMB,
)


def procesar_zip(contenido_zip: bytes, carpeta_base: str) -> dict:
    """
    Extrae todos los archivos multimedia del ZIP.
    Las imágenes dañadas ya NO se separan: se guardan en imagenes/
    igual que las válidas, pero se registran en 'dañadas' para
    mostrar un badge de advertencia en la galería.
    """
    rutas = crear_carpetas(carpeta_base)

    stats = {
        "imagenes": [],   # Todas las imágenes (válidas + dañadas)
        "dañadas":  [],   # Solo las dañadas (para mostrar badge ⚠️)
        "videos":   [],
        "thumbs":   [],
        "revisar":  [],
        "omitidos": 0,
    }

    with zipfile.ZipFile(io.BytesIO(contenido_zip), "r") as zf:

        for item in zf.infolist():
            nombre_base = os.path.basename(item.filename)
            if not nombre_base:
                continue

            ext          = obtener_extension(nombre_base)
            nuevo_nombre = renombrar_con_fecha(nombre_base)

            # ── Imágenes ──────────────────────────────────────
            if ext in EXTENSIONES_IMAGEN:
                destino = os.path.join(rutas["imagenes"], nuevo_nombre)
                exito   = _guardar_archivo(zf, item, destino)

                if exito:
                    # Verificamos si está dañada, pero la guardamos IGUAL
                    if not _verificar_imagen(destino):
                        stats["dañadas"].append(destino)
                    stats["imagenes"].append(destino)
                else:
                    # No se pudo leer en absoluto: va a para_revisar
                    stats["revisar"].append(nuevo_nombre)

            # ── Videos ───────────────────────────────────────
            elif ext in EXTENSIONES_VIDEO:
                destino = os.path.join(rutas["videos"], nuevo_nombre)
                if _guardar_archivo(zf, item, destino):
                    stats["videos"].append(destino)
                else:
                    stats["omitidos"] += 1

            # ── Miniaturas ────────────────────────────────────
            elif ext in EXTENSIONES_THUMB:
                destino = os.path.join(rutas["thumbs"], nuevo_nombre + ".jpg")
                if _guardar_archivo(zf, item, destino):
                    stats["thumbs"].append(destino)

            else:
                stats["omitidos"] += 1

    return stats, rutas


def _guardar_archivo(zf: zipfile.ZipFile, item: zipfile.ZipInfo, destino: str) -> bool:
    """
    Guarda el archivo del ZIP en disco.
    Intenta dos métodos antes de rendirse, para maximizar recuperación.
    """
    try:
        datos = zf.read(item.filename)
        with open(destino, "wb") as f:
            f.write(datos)
        return True
    except Exception:
        # Segundo intento con zf.open() (más tolerante con ZIPs dañados)
        try:
            with zf.open(item) as src, open(destino, "wb") as dst:
                dst.write(src.read())
            return True
        except Exception:
            return False


def _verificar_imagen(ruta: str) -> bool:
    """
    Verifica la cabecera de la imagen con Pillow.
    Devuelve False si está dañada, sin lanzar excepciones.
    """
    try:
        from PIL import Image, UnidentifiedImageError
        with Image.open(ruta) as img:
            img.verify()
        return True
    except Exception:
        return False