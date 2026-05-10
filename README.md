# 📱 WhatsApp Media Extractor

Herramienta web para extraer y recuperar fotos, videos y miniaturas desde un archivo `.zip` exportado de WhatsApp.

Construida con Python y Streamlit.

---

## ¿Qué hace?

- Extrae imágenes, videos y miniaturas del ZIP exportado desde WhatsApp
- Detecta y muestra imágenes dañadas marcándolas con ⚠️
- Busca archivos en la caché de WhatsApp Desktop (Windows)
- Organiza todo en carpetas y permite descargar el resultado en un ZIP

---

## Carpetas de salida

| Carpeta | Contenido |
|---|---|
| `imagenes/` | Todas las fotos (.jpg, .png, .webp) |
| `videos/` | Videos (.mp4, .mov, etc.) |
| `miniaturas/` | Archivos `.thumb` convertidos a .jpg |
| `para_revisar/` | Archivos que no se pudieron leer |
| `desde_cache/` | Archivos encontrados en caché de WhatsApp Desktop |

---

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python -m streamlit run app.py
```

Para aumentar el límite de archivos a subir (recomendado para ZIPs grandes):

```bash
python -m streamlit run app.py --server.maxUploadSize 2048
```

---

Tecnologías utilizadas
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-11557C?style=for-the-badge&logo=Python&logoColor=white)

---

## Autor

**Leandro Aparicio** — [GitHub](https://github.com/LeandroAparicio2004) · [Portafolio](https://leandroaparicioportafolio.vercel.app)
