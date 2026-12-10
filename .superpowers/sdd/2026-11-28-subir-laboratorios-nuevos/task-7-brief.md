# Revisión de fotos candidatas (Tarea 7) — reglas

Proyecto: /home/camilo/Escritorio/lumina health. Productos naturistas/cosméticos que se venden en Dropi Colombia.
Hojas: `catalogo/listas_nuevas/candidatas/NNN.jpg`. Cada hoja trae hasta 4 productos: una línea `CODIGO | BODEGA: <nombre de la lista de la bodega> | <marca>` y debajo las fotos numeradas en rojo (1, 2, 3…).
Índice: `catalogo/listas_nuevas/candidatas/indice.json` → `candidatas[codigo][n-1]` = `{"url", "pagina"}` de la foto número n.

Apruebas una foto para un código SOLO si es una fotografía real del MISMO producto del nombre de bodega:
- misma marca, mismo producto/línea (p. ej. «Cebolla» no es «Ancestral Cebolla & Romero»), misma presentación y contenido neto (425 ml ≠ 850 ml ≠ 730 ml), y en tintes/sabores el tono o sabor exacto del código (1-1, 8-1, vainilla…).
- si en la miniatura no se lee el contenido o el tono, ábrela grande: descarga `url` con `curl -sL -m 30 -o /tmp/claude-1000/fotos_rev/<codigo>_<n>.img '<url>'` y mírala con Read. Si aun así no se puede confirmar, va fuera («no se lee contenido/tono»).
- FUERA: logos, banners, carteles de tienda, collages o varios productos juntos, otra presentación u otro tamaño, otro tono/sabor, imágenes redibujadas, renders con señales de IA, y lo que no se lea.
- Si la foto es del producto correcto pero NO hay forma de saber el tamaño (no aparece en ninguna parte), va fuera.
No inventes nada. Ante la duda, fuera.

Salida: un JSON `{codigo: {"ok": [n,...], "fuera": [[n, "motivo corto"], ...]}}` con TODOS los códigos de tus hojas (también los que quedan sin ninguna ok). Solo escribes tu archivo de salida. No uses subagentes.
