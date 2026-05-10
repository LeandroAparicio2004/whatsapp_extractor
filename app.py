# app.py
# ─────────────────────────────────────────────────────────────
# Punto de entrada de la aplicación.
# Ejecutar con:
#   python -m streamlit run app.py --server.maxUploadSize 2048
# ─────────────────────────────────────────────────────────────

import io
import os
import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

import streamlit as st

from extractor import procesar_zip
from recuperador import buscar_en_cache
from ui_componentes import (
    inyectar_estilos,
    mostrar_encabezado,
    mostrar_estadisticas,
    mostrar_aviso_dañados,
    mostrar_aviso_cache,
    mostrar_galeria,
    mostrar_lista_videos,
    mostrar_instrucciones,
)


# ── Configuración de la página ────────────────────────────────
st.set_page_config(
    page_title="WhatsApp Media Extractor",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def comprimir_resultados(carpeta_extraidos: str) -> bytes:
    """
    Comprime toda la carpeta 'extraidos/' en un ZIP en memoria
    y lo devuelve como bytes para el botón de descarga de Streamlit.
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for raiz, _, archivos in os.walk(carpeta_extraidos):
            for archivo in archivos:
                ruta_completa = os.path.join(raiz, archivo)
                ruta_relativa = os.path.relpath(ruta_completa, carpeta_extraidos)
                zf.write(ruta_completa, ruta_relativa)
    buffer.seek(0)
    return buffer.read()


def main():
    # ── Estilos y encabezado ──────────────────────────────────
    inyectar_estilos()
    mostrar_encabezado()

    # ── Sección 1: Subida del archivo ─────────────────────────
    st.subheader("1 · Sube tu exportación de WhatsApp")
    archivo = st.file_uploader(
        "Arrastra o selecciona el archivo .zip exportado desde WhatsApp",
        type=["zip"],
        help="WhatsApp → chat → ⋮ → Más → Exportar chat → Con archivos multimedia",
    )

    # ── Sección 2: Opciones ───────────────────────────────────
    st.subheader("2 · Opciones de recuperación")
    col1, col2 = st.columns(2)
    with col1:
        buscar_cache = st.toggle(
            "💾 Buscar en caché de WhatsApp Desktop (Windows)",
            value=False,
            help="Busca archivos temporales en AppData que pueden haberse perdido",
        )
    with col2:
        incluir_thumbs = st.toggle(
            "🔍 Incluir miniaturas (.thumb)",
            value=True,
            help="Las miniaturas son versiones pequeñas de fotos que ya no están disponibles",
        )

    st.divider()

    # ── Botón principal ───────────────────────────────────────
    if archivo and st.button("🚀 Extraer archivos multimedia", type="primary", use_container_width=True):

        carpeta_temp = tempfile.mkdtemp(prefix="wa_ext_")

        # ── Paso 1: Procesar el ZIP ───────────────────────────
        with st.spinner("Procesando el archivo ZIP..."):
            contenido      = archivo.read()
            stats, rutas   = procesar_zip(contenido, carpeta_temp)

        # ── Paso 2: Buscar en caché (opcional) ────────────────
        archivos_cache = []
        if buscar_cache:
            with st.spinner("Buscando en caché de WhatsApp Desktop..."):
                archivos_cache = buscar_en_cache(rutas["cache"])
                # Agregamos imágenes de caché a la galería principal
                imagenes_cache = [
                    a for a in archivos_cache
                    if Path(a).suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
                ]
                stats["imagenes"] += imagenes_cache

        # ── Paso 3: Mostrar resultados ────────────────────────
        st.subheader("📊 Resultados")
        mostrar_estadisticas(stats, len(archivos_cache))
        mostrar_aviso_dañados(len(stats["dañadas"]))  # <-- usa stats["dañadas"]
        mostrar_aviso_cache(len(archivos_cache))

        st.divider()

        # ── Galería de imágenes ───────────────────────────────
        st.subheader(f"🖼️ Galería de imágenes ({len(stats['imagenes'])})")
        mostrar_galeria(stats["imagenes"], dañadas=stats["dañadas"])  # <-- pasa dañadas

        # ── Lista de videos ───────────────────────────────────
        mostrar_lista_videos(stats["videos"])

        # ── Miniaturas (si está activado) ─────────────────────
        if incluir_thumbs and stats["thumbs"]:
            with st.expander(f"🔍 Miniaturas recuperadas ({len(stats['thumbs'])})"):
                mostrar_galeria(stats["thumbs"], columnas=5)

        st.divider()

        # ── Descarga de todos los archivos ────────────────────
        st.subheader("⬇️ Descargar todo")
        with st.spinner("Preparando el archivo de descarga..."):
            carpeta_extraidos = os.path.join(carpeta_temp, "extraidos")
            zip_descarga      = comprimir_resultados(carpeta_extraidos)

        nombre_zip = f"whatsapp_extraidos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"

        st.download_button(
            label="📦 Descargar todos los archivos extraídos (.zip)",
            data=zip_descarga,
            file_name=nombre_zip,
            mime="application/zip",
            use_container_width=True,
            type="primary",
        )
        st.caption(
            "El ZIP contiene: "
            "`imagenes/` · `videos/` · `miniaturas/` · `para_revisar/` · `desde_cache/`"
        )

        # Limpieza de archivos temporales
        try:
            shutil.rmtree(carpeta_temp)
        except Exception:
            pass

    elif not archivo:
        mostrar_instrucciones()


# ── Punto de entrada ──────────────────────────────────────────
if __name__ == "__main__":
    main()