---
name: lumina-videos
description: Usar cuando hay que editar, montar o proponer videos de Lumina Health (TikTok, Reels, anuncios, videos de bodega o empaque, videos con IA), escribir guiones UGC, o cuando un render pesado amenaza con colgar el equipo.
---

# Videos de Lumina Health

## Qué quiere el dueño

- **Todo el contenido nuevo es UGC**: creadores reales mostrando el producto (probando por primera vez, unboxing, rutina, reseña, GRWM). Nada educativo ni explicativo. Formatos, ritmo (corte cada 0,7–1,8 s, producto en mano en los primeros 2 s, título desde el segundo 0) y guiones en `docs/marketing/manual_ugc.md`, `plan_ugc_30_dias.md` y `guiones_y_anuncios.md`.
- **Estilo natural**: pantalla completa 9:16, subtítulos simples tipo TikTok, sin destellos, sacudidas, contadores, marcos ni sonidos añadidos; color y voz con corrección leve. Rechazó dos veces videos «planos» y luego «demasiado forzados».
- **Un solo video de muestra** y esperar su visto bueno antes de hacer los demás.
- Videos con IA: solo de apoyo y **etiquetados** como IA.
- Cierre legal según tipo de producto (ver `lumina-invima-legal`); en guiones, revisar si el producto es cosmético o medicamento antes de cerrar con «suplemento dietario».

## Herramientas del proyecto

```bash
python3 videos/rapido.py <slug>       # versión natural: una pasada de ffmpeg, subtítulos simples, cierre 2,5 s con ID y números
python3 videos/armar.py <slug>        # versión con HyperFrames (más elaborada), 3-4 min
python3 videos/verificar.py datos     # números y ID de datos/marca.json
python3 videos/verificar.py bases
uv run --offline --no-project --with faster-whisper python videos/verificar.py salida <slug>
python3 scripts/video_ia_montar.py spec.json   # video IA: subtítulos, etiqueta de IA y cartón final con leyenda
```

- Fuente: `videos/fuente/<slug>.mp4`. Textos y tiempos: `videos/datos/<slug>.json` (`keep` = tramos a conservar en segundos del original, `gancho`, `beats`, `cola`; copiar uno existente como molde). Números de contacto e ID de bodega: `videos/datos/marca.json`.
- **Transcripción por palabra obligatoria**: `videos/datos/<slug>.words.json` = `{"text", "audio_duration_secs", "words": [{"text", "start", "end", "p"}]}`. Ningún script la genera; hacerla con faster-whisper local y `word_timestamps=True` (mismo Python que en `lumina-whatsapp-web`).
- Video nuevo: `armar.py` y `verificar.py` solo conocen los slugs de `SLUGS` (en `armar.py`) y `DURACION` (en `verificar.py`). Añadir el slug ahí antes de usarlos. `rapido.py` no lo exige.
- Salidas: `rapido.py` → `videos/final/natural-<slug>.mp4` (1080×1920); `armar.py` → `videos/final/<slug>.mp4` (render a 1080×1440). `verificar.py salida <slug>` solo sirve para la salida de `armar.py` (pide `videos/build/<slug>/base.mp4`); el natural se revisa con ffprobe/ebur128 a mano. Intermedios en `videos/build/` (ignorado por git).
- `spec.json` de `video_ia_montar.py`: `{"entrada", "salida", "subs": [[ini, fin, "texto"]], "cierre", "leyenda", "cola"}`.
- Para ediciones completas de cabeza parlante existen los skills globales `short-form-edit`, `cut-silences` y `edit-video`; respetar igual el estilo natural de arriba.

## Antes de entregar

- Volumen **−12 a −9 LUFS**, pico ≤ **−1 dBTP** (lo que exige `verificar.py`; a −14 el dueño la oía muy suave; `videos/VERIFICACION.md` tiene el valor viejo). 30 fps, H.264 + AAC 48 kHz (`aac_coder fast`; el de por defecto mete chasquidos).
- Leer dígito por dígito los números del cierre renderizado.
- **Privacidad** en videos de bodega: revisar a 10 fps que no se lean nombres, direcciones ni números de orden en cajas o pantallas de Dropi.
- Ningún corte dentro de una palabra; sin cuadros negros.
- Corregir nombres que Whisper entiende mal (ej. «Vinergy» → «Binergy», «bodera» → «bodega»); si la transcripción no es fiable en un tramo, quitar el subtítulo de ese tramo.

## Memoria (5,7 GB de RAM)

Los renders pesados van con tope: `systemd-run --user --scope -p MemoryMax=1200M -p MemorySwapMax=300M nice -n 10 <comando>` (así lo hace `armar.py`). Un render sin límite reinició el equipo.
