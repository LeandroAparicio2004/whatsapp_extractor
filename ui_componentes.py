# ui_componentes.py
# ─────────────────────────────────────────────────────────────
# Componentes reutilizables de la interfaz Streamlit:
# galería de imágenes, tarjetas de estadísticas, avisos, etc.
# ─────────────────────────────────────────────────────────────

import os
import streamlit as st
from PIL import Image, ImageFile, UnidentifiedImageError

from utils import extraer_fecha_del_nombre

# Permite cargar imágenes truncadas/incompletas
ImageFile.LOAD_TRUNCATED_IMAGES = True


def inyectar_estilos():
    """Inyecta CSS personalizado con estética inspirada en WhatsApp."""
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,600;0,700;1,400&family=Space+Mono:wght@400;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .wa-titulo {
            font-size: 2.2rem;
            font-weight: 700;
            color: #00a884;
            letter-spacing: -1.5px;
            line-height: 1.1;
        }
        .wa-subtitulo {
            font-family: 'Space Mono', monospace;
            font-size: 0.85rem;
            color: #8696a0;
            margin-top: -4px;
        }

        .stat-card {
            background: #f0f2f5;
            border-radius: 14px;
            padding: 1.1rem 0.8rem;
            text-align: center;
            border-left: 5px solid #00a884;
            transition: transform 0.15s ease;
        }
        .stat-card:hover { transform: translateY(-2px); }
        .stat-numero {
            font-size: 2.2rem;
            font-weight: 700;
            color: #00a884;
            line-height: 1;
        }
        .stat-label {
            font-size: 0.75rem;
            color: #8696a0;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            margin-top: 4px;
        }

        .aviso-dañado {
            background: #fff8e1;
            border-left: 5px solid #ffb300;
            padding: 0.9rem 1.1rem;
            border-radius: 10px;
            font-size: 0.9rem;
            margin: 0.8rem 0;
        }
        .aviso-cache {
            background: #e8f5e9;
            border-left: 5px solid #43a047;
            padding: 0.9rem 1.1rem;
            border-radius: 10px;
            font-size: 0.9rem;
            margin: 0.8rem 0;
        }

        .placeholder-dañado {
            background: #2d2d2d;
            border: 2px dashed #ffb300;
            border-radius: 10px;
            padding: 1.2rem 0.5rem;
            text-align: center;
            color: #ffb300;
            font-size: 0.78rem;
            min-height: 120px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 4px;
        }
    </style>
    """, unsafe_allow_html=True)


def mostrar_encabezado():
    """Renderiza el título y subtítulo de la aplicación."""
    st.markdown('<p class="wa-titulo">📱 WhatsApp Media Extractor</p>', unsafe_allow_html=True)
    st.markdown('<p class="wa-subtitulo">extrae · recupera · organiza tus fotos y videos</p>', unsafe_allow_html=True)
    st.divider()


def mostrar_estadisticas(stats: dict, n_cache: int):
    """
    Muestra 5 tarjetas con contadores de resultados.
    stats   : diccionario devuelto por procesar_zip()
    n_cache : cantidad de archivos encontrados en la caché
    """
    cols = st.columns(5)
    datos = [
        ("🖼️ Imágenes",    len(stats["imagenes"])),
        ("🎬 Videos",       len(stats["videos"])),
        ("🔍 Miniaturas",   len(stats["thumbs"])),
        ("⚠️ Para revisar", len(stats["revisar"])),
        ("💾 Desde caché",  n_cache),
    ]
    for col, (label, numero) in zip(cols, datos):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-numero">{numero}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)
    st.write("")  # Espaciado


def mostrar_aviso_dañados(n: int):
    """Muestra aviso amarillo indicando cuántas imágenes están dañadas pero visibles."""
    if n > 0:
        st.markdown(f"""
        <div class="aviso-dañado">
            ⚠️ <strong>{n} imagen(es) con cabecera dañada</strong> se muestran igual en la galería
            marcadas con ⚠️. Puede que se vean distorsionadas o cortadas. Están guardadas
            también en <code>para_revisar/</code> por si querés recuperarlas manualmente
            con <strong>IrfanView</strong> o <strong>PhotoRec</strong>.
        </div>
        """, unsafe_allow_html=True)


def mostrar_aviso_cache(n: int):
    """Muestra aviso verde si se encontraron archivos en la caché de Windows."""
    if n > 0:
        st.markdown(f"""
        <div class="aviso-cache">
            💾 Se encontraron <strong>{n} archivo(s)</strong> en la caché de
            WhatsApp Desktop y fueron copiados a <code>desde_cache/</code>.
        </div>
        """, unsafe_allow_html=True)


def mostrar_galeria(rutas: list, dañadas: list = None, columnas: int = 4):
    """
    Galería de imágenes. Muestra TODAS las imágenes incluyendo las dañadas.
    Las dañadas se intentan renderizar con LOAD_TRUNCATED_IMAGES=True
    y si aun así fallan, muestran un placeholder con el nombre del archivo.

    rutas   : lista de rutas locales de todas las imágenes
    dañadas : lista de rutas de imágenes con cabecera corrupta (opcional)
    columnas: cuántas imágenes por fila
    """
    if not rutas:
        st.info("No se encontraron imágenes en esta categoría.")
        return

    # Convertimos a set para búsqueda O(1)
    dañadas_set = set(dañadas) if dañadas else set()

    # Dividimos en filas de N columnas
    filas = [rutas[i:i+columnas] for i in range(0, len(rutas), columnas)]

    for fila in filas:
        cols = st.columns(columnas)
        for col, ruta in zip(cols, fila):
            with col:
                nombre    = os.path.basename(ruta)
                fecha     = extraer_fecha_del_nombre(nombre)
                es_dañada = ruta in dañadas_set

                # Armamos el caption según si está dañada o no
                if es_dañada:
                    caption = f"⚠️ {fecha or nombre[:18]}"
                elif fecha:
                    caption = f"📅 {fecha}"
                else:
                    caption = nombre[:22]

                try:
                    # LOAD_TRUNCATED_IMAGES=True (seteado globalmente arriba)
                    # permite mostrar imágenes cortadas o con datos faltantes
                    img = Image.open(ruta)
                    st.image(img, caption=caption, use_container_width=True)

                except Exception:
                    # Si ni con LOAD_TRUNCATED se puede renderizar,
                    # mostramos un placeholder con el nombre del archivo
                    st.markdown(f"""
                    <div class="placeholder-dañado">
                        🖼️<br>
                        <strong>No renderizable</strong><br>
                        <small>{nombre[:24]}</small><br>
                        <small>⚠️ Muy dañada</small>
                    </div>
                    """, unsafe_allow_html=True)


def mostrar_lista_videos(rutas: list):
    """Muestra un expander con la lista de videos extraídos."""
    if not rutas:
        return
    with st.expander(f"🎬 Videos encontrados ({len(rutas)})"):
        for ruta in rutas:
            nombre = os.path.basename(ruta)
            fecha  = extraer_fecha_del_nombre(nombre)
            linea  = f"📅 {fecha} — {nombre}" if fecha else f"• {nombre}"
            st.write(linea)


def mostrar_instrucciones():
    """Panel de instrucciones cuando aún no se ha subido ningún archivo."""
    st.info(
        "**¿Cómo exportar tu chat de WhatsApp?**\n\n"
        "1. Abre el chat en WhatsApp (móvil)\n"
        "2. Toca ⋮ → *Más* → *Exportar chat*\n"
        "3. Elige **Con archivos multimedia**\n"
        "4. Envíate el `.zip` por email o Google Drive y descárgalo en la PC\n"
        "5. Sube ese `.zip` aquí arriba ↑"
    )
    with st.expander("ℹ️ ¿Qué hace cada carpeta de salida?"):
        st.markdown("""
        | Carpeta | Contenido |
        |---|---|
        | `imagenes/` | Todas las fotos (.jpg, .png, .webp), válidas y dañadas |
        | `videos/` | Videos (.mp4, .mov, etc.) |
        | `miniaturas/` | Archivos `.thumb` convertidos a .jpg |
        | `para_revisar/` | Imágenes que no se pudieron leer en absoluto |
        | `desde_cache/` | Archivos encontrados en la caché de WhatsApp Desktop |
        """)