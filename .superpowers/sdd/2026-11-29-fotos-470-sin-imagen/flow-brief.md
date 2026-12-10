# Foto 2: fotomontaje con Google Flow a partir de la foto REAL del producto

Proyecto: /home/camilo/Escritorio/lumina health. Lista: `salida/fotos_v2/flow_trabajo.json` = `[{codigo, foto1, prompt}]`. Registro: `salida/fotos_v2/flow_hechos.txt` (`CODIGO<TAB>ok|error: motivo`); salta los ya ok.
Herramientas: ToolSearch "select:mcp__srz-google-flow-mcp__flow_upload_file,mcp__srz-google-flow-mcp__flow_generate_image". Flow corre en su propia ventana de Chrome; NO abras pestañas de navegador (Claude en Chrome) para nada.

Por código:
1. `flow_upload_file(filePath=foto1, name=codigo)`.
2. `flow_generate_image(prompt=prompt, aspect="1:1", count=2, model="2", outDir="/home/camilo/Escritorio/lumina health/salida/fotos_v2/flow")`.
3. Mira con Read la foto1 y las 2 generadas. Elige la que mejor respete el envase. RECHAZA una generada si: cambió la marca, el nombre o el contenido neto; inventó o deformó textos grandes de la etiqueta; cambió colores o forma del envase; agregó otro producto de marca; tiene personas, manos raras o texto encima. Pequeño desenfoque de la letra chica: aceptable.
4. Copia la elegida a `salida/fotos_v2/<CODIGO>_2.jpg` (Bash `cp`). Si las 2 se rechazan, reintenta UNA vez con el mismo prompt; si vuelve a fallar, anota error con el motivo.
5. Si Flow muestra límite, captcha o «actividad inusual», PARA y repórtalo (no insistas).
No uses subagentes. No toques otros archivos. Al final devuelve solo cuántos ok y error (con códigos).
