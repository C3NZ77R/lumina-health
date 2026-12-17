---
name: lumina-whatsapp-web
description: Usar cuando hay que mandar fotos, álbumes, PDFs o mensajes por WhatsApp Web desde el Brave de Lumina Health, leer un chat (Juan, Ossa, grupo Logística Lumina Health), o escuchar y transcribir notas de voz de WhatsApp.
---

# WhatsApp Web (Brave + Claude in Chrome)

WhatsApp Web tiene sesión en Brave; la extensión de Claude aparece como «Browser 1» (`navigator.brave` da falso, pero es Brave). El navegador integrado de la app **no sirve**: WhatsApp lo rechaza con «actualiza Chrome».

Mandar un mensaje es actuar en nombre del usuario: confirmar destinatario y contenido salvo que el pedido ya los diga.

## Abrir el chat correcto

`find` por el nombre y clic por `ref`, nunca por coordenadas (la lista se corre cuando entra un mensaje). Antes de enviar, mirar qué hay ya en el chat: el dueño a veces manda parte por su cuenta.

## Mandar fotos sin el selector nativo

1. Dejar los archivos en un input oculto propio con `file_upload` (≤ 35 por llamada, < 10 MB).
2. Clic en Adjuntar → «Fotos y videos».
3. Pasar los archivos al input de WhatsApp con `DataTransfer` + evento `change`.
4. **Tandas de 5 fotos** (~6 MB; salen como álbum) y esperar el «Entregado» de cada tanda antes de la siguiente. 14 de una vez coincidió con que el equipo se colgara.
5. Contar lo entregado recorriendo el chat con scroll desde JS (las filas fuera de pantalla quedan vacías).

**16/12/2026:** el paso 2–3 ya no sirve. «Fotos y videos» no deja ningún input capturable y el único `input[type=file]` con `accept="image/*"` es el de **stickers** (la foto llega como sticker diminuto). Lo que funciona: con el chat abierto, `focus()` en `#main footer [contenteditable=true]` y despachar un `ClipboardEvent('paste')` con un `DataTransfer` que lleve los archivos del input propio; abre el editor de fotos con «Añade un comentario». No usar Escape para cerrar menús: cierra el chat.

## Mandar un PDF / documento

Parchar antes `HTMLInputElement.prototype.click` para que en inputs `type=file` guarde el input en vez de abrir el selector; clic en «Documento»; buscar el input `accept="*"` con `find` y usar `file_upload`; **restaurar** el `click` original.

## Notas de voz

- Bajar: clic derecho sobre la burbuja → `find` «menuitem Descargar» → clic por `ref` (cuidado: la barra de emojis encima del menú reacciona al mensaje). Queda en `~/Descargas/WhatsApp Ptt <fecha> at <hora>.ogg`.
- Si Brave bloquea la 2.ª descarga: grabar el monitor mientras suena, en segundo plano:
  `ffmpeg -f pulse -i alsa_output.pci-0000_03_00.6.analog-stereo.monitor -t <dur+4> -ac 1 -ar 16000 x.wav`
  y luego clic **real** (computer left_click) en play (el play por JS graba silencio). Notas seguidas se encadenan: una sola toma.
- Transcribir local (el audio no sale del equipo):

```bash
~/.local/share/uv/tools/watch-skill/bin/python -I -c '
import sys; from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
segs, _ = m.transcribe(sys.argv[1], language="es")
print(" ".join(s.text.strip() for s in segs))' archivo.ogg
```

  En notas de 2–3 s con jerga, decir qué parte es segura y cuál es lectura probable. Mover los audios al scratchpad y borrarlos al terminar.

## Si algo se corta

- PC reiniciado: la extensión queda desconectada (`list_connected_browsers` da `[]`); solo el usuario la reconecta desde el icono de Claude en Brave.
- Fotos que estaban subiendo al recargar WhatsApp quedan pegadas: mandarlas otra vez.
- Si el usuario corta una herramienta a mitad de envío: parar y revisar el chat antes de seguir.
- `pgrep -f` dentro de un until-loop se encuentra a sí mismo y cuelga.
