# Revisión Task 2 - imagenes.py

Spec: OK (con el ruling del 90 %). Calidad: Approved.

Verificado: 6 pruebas de tests/test_imagenes.py en verde. `armar` probado con 2 imágenes file:// (PNG transparente y JPEG con ruido leve) en /tmp/claude-1000/rev_img/: escribe X_1..3.jpg 1000x1000, armadas.json correcto (tipos real/fondo_rojo/fondo_amarillo, reales=1), fondo exacto ROJO/AMARILLO (±1 por JPEG), producto intacto.
Cumple: colores exactos, orden de relleno de `tres` idéntico al brief, sin IA (solo floodfill), fondo_liso 3 %/std<=12, rechazo por píxel central, 1000x1000.

Hallazgos (todos menores):
- L33 (Minor): umbral 90 % documentado en comentario; aceptado por ruling.
- L47/L52/L45 (Minor): las tuplas y el default de `next` se evalúan siempre (AMARILLO y VERDE se calculan aunque AMARILLO sirva; los dos acercamientos se recortan aunque no se usen). Solo coste, no resultado.
- L18/L27 (Minor): `fondo_liso`/`cambiar_fondo` hacen convert('RGB') sin componer sobre blanco, a diferencia de `contenido`/`cuadrar`; con PNG transparente el fondo "liso" es el RGB oculto bajo el alfa (probado: funciona con negro, pero un RGB oculto ruidoso daría None, no un resultado malo).
- L30 (Minor): thresh=24 en floodfill es suma de canales; con fondo JPEG ruidoso cerca de std 12 puede quedar moteado. Con ruido ±7 salió limpio.
- tests (Minor): no hay prueba de `armar` ni de file://; el reporte lo admite.
