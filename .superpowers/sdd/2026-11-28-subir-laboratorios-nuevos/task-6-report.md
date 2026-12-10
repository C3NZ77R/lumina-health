# Task 6 (pasos 1 y 2)
- Respaldos: catalogo/respaldos/catalogos.py.antes_T6, catalogo/respaldos/catalogos.json.antes_T6.
- Prueba nueva: tests/test_catalogos.py (bajar_fuente simulado; SALIDA/FUENTES/TIENDAS a directorio temporal). Escrita antes del código (fallaba por el parámetro inexistente).
- scripts/catalogos.py: bajar(lista=None, prefijos=None); con prefijos solo VTEX y Falabella de esas marcas (sin Shopify/Woo fijos ni tiendas.json); CLI `bajar [lista] --prefijos A,B`.
- Suite: 9 tests, solo falla test_cada_prefijo_en_cada_tabla (conocida).
- Salida de `bajar --prefijos LIS,HRB,LED,EDV,PRO` (publicaciones / con 3+ fotos): LIS 3/0, HRB 0/0, LED 7/3, EDV 5/0, PRO 24/4. Sin 429 reportados. Los demás prefijos conservan lo previo.
- Pasos 3-5 no realizados (de otro agente). BITACORA.md no anotada.
