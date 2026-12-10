# Verificación de los 3 videos (28/11/2026)

## Entregables

| Orden | Video | Duración | Volumen | Pico |
|---|---|---|---|---|
| 1 | `final/v3-anuncio.mp4` | 27,3 s | −14,2 LUFS | −2,9 dBTP |
| 2 | `final/v1-bodega.mp4` | 28,3 s | −14,4 LUFS | −2,6 dBTP |
| 3 | `final/v2-empaque.mp4` | 45,4 s | −14,4 LUFS | −2,3 dBTP |

Formato: 1080×1920, 30 fps, H.264 y AAC 48 kHz. Cada video tiene su portada en `final/<video>-portada.jpg`.

## Qué se comprobó

- **Números e ID.** `verificar.py datos` exige 315 244 3105, 314 843 7455, 300 446 8536 y 106996. Además se leyó dígito por dígito el cierre renderizado de los tres videos y el panel de contacto del anuncio.
- **Formato, duración, sincronía y audio.** `verificar.py bases` y `verificar.py salida <video>` pasan en los tres. Revisan tamaño, fps, códecs, duración, que el audio dure lo mismo que el video, volumen entre −15 y −13 LUFS y pico ≤ −2 dBTP. También comparan la imagen final con la base y vuelven a transcribir el audio para confirmar que siguen la primera y la última palabra del subtítulo.
- **Privacidad (bodega).** Se revisó a 10 cuadros por segundo sobre el video final y una revisión independiente lo repitió. No se leen nombres, direcciones ni ciudades en las cajas, ni números de orden en la pantalla de Dropi.
- **Cortes.** Ningún corte cae dentro de una palabra.
- **Cuadros negros.** No hay ninguno.
- **Revisión independiente del código.** No encontró errores críticos. El único punto importante, verificar el nuevo camino del audio, quedó resuelto con el render y la verificación finales.

## Subtítulos ocultos o corregidos

- **Empaque:** sin subtítulo a los 27,3 s ("Yo,") y entre 31,8 y 34,8 s, porque la transcripción no era fiable. "Vinergy" se corrigió a "Binergy" y "bodera" a "bodega".
- **Bodega:** sin subtítulo a los 21,7 s, donde Whisper entendió "haciendo".
- **Anuncio:** "3 .500" se corrigió a "3.500" y "ID en bodega" a "ID de bodega".

## No verificado

- Nadie ha escuchado los cortes de oído ni ha visto los videos en un celular.
- La marca del multivitamínico se dejó como "Binergy". En el frasco se lee "…NERGY", así que no está confirmada.
- En la bodega, algunas caras salen difuminadas un instante durante los paneos rápidos, junto a las cajas.

## Detalles menores pendientes (no afectan lo publicado)

- En la bodega, dos subtítulos siguen en pantalla 0,1 s después de un corte.
- Algunas comprobaciones automáticas son más débiles de lo ideal. Lo que no cubren se revisó a mano: cortes redondeados a cuadro, correcciones que ya no coinciden con la transcripción, cifras del cierre e inicio de los archivos en 0.

## Cómo volver a generarlos

```bash
python3 videos/armar.py v3-anuncio        # base + render, unos 3-4 min
python3 videos/verificar.py datos
python3 videos/verificar.py bases
uv run --offline --no-project --with faster-whisper python videos/verificar.py salida v3-anuncio
```

Los textos y tiempos están en `datos/<video>.json`, y los números y el ID en `datos/marca.json`. Los procesos pesados corren con un tope de memoria (1,2 GB), porque un render sin límite reinició el equipo una vez.
