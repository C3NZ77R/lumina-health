# Competencia en tiendas: precios al 3/12 por la noche

Fuente: `catalogo/auditoria/mercado_ofertas.json` (5.474 precios de 45 tiendas, bajados el 3/12 a las 23:07) cruzado con `catalogo/productos.csv` por `scripts/mercado.py cruzar`. Los cruces falsos revisados a mano están en `catalogo/auditoria/mercado_descartes.json`. Precios de vitrina, sin envío.

## Qué se bajó

- 44 tiendas respondieron. Volvió healthy-america.com.co (0 → 208 precios).
- Error 429 otra vez: saludsemillas.com.co, artemisa.co, giravital.com y dopavita.com. Se cortaron a medias nutricioncali.com, naturistaacosta.com y biobazar.com.co. Para saludsemillas y las tres cortadas se conservó lo bajado a las 12:48 del mismo día (233 precios).
- Sin ningún precio: tiendasersaludable.com, botanitas.com y vindo.com.co.

## Cruces

- Antes de revisar: 694 productos con dato (176 con una sola tienda). Después: 675 (185 con una sola tienda, 490 con dos o más, 344 con tres o más).
- Se descartaron 1.034 enlaces en 133 productos. 26 productos quedaron sin dato: 24 porque todo lo que tenían era falso y 2 (FRE185, FRE223) porque Falabella ya no los muestra. 7 ganaron dato con la bajada nueva.
- El mínimo cambió en 47 productos: sube en 39 y baja en 8.
- Firmes: los 490 con dos tiendas o más. Los 185 de una sola tienda se leyeron uno por uno, pero no tienen segunda tienda que confirme el precio.
- Causas repetidas de cruce falso: jabones y esencias florales de Freshly emparejados entre sí (compartían «jabón barra» o «esencia floral»), Mega Lecithin con Omega 3, vitaminas C, D3 y E de distinta dosis o con zinc y K2, frascos de 50 con frascos de 100, Valepass con Valepass Forte, y kits, combos y ofertas 2x1 contra el producto suelto.

## Tiendas que más venden de lo nuestro

Productos nuestros que tiene cada una: hebevital.com.co 289, falabella.com.co 185, misnaturales.com 183, molinatural.com 148, naturistaacosta.com 137, locatelcolombia.com 113, jardinencantadopasto.com 100, drogueriaverdeynatural.com 100, estarbienonline.com 96, vidanut.com 86.

## La más barata por laboratorio

Veces que la tienda tiene el precio más bajo, sobre los productos de ese laboratorio que vende (solo productos con dos tiendas o más).

| Laboratorio | Productos con dato | La más barata | Segunda |
|---|---|---|---|
| Natural Freshly | 155 | misnaturales.com (37 de 51) | tiendaonline.puntoscolombia.com (14 de 18) |
| Healthy America | 109 | tiendaonline.puntoscolombia.com (13 de 23) | estarbienonline.com (13 de 52) |
| Natural Systems | 93 | misnaturales.com (40 de 41) | estarbienonline.com (6 de 19) |
| Funat | 58 | misnaturales.com (15 de 15) | tiendaonline.puntoscolombia.com (9 de 15) |
| Jaquin | 52 | misnaturales.com (29 de 35) | drogueriasanjorge.com (4 de 21) |
| Botanitas | 48 | misnaturales.com (13 de 13) | ecofarma.co (10 de 25) |
| Mineralin | 44 | misnaturales.com (25 de 28) | naturistaacosta.com (3 de 11) |
| Biopronat | 29 | naturistaacosta.com (9 de 21) | variedadesel47.co (4 de 7) |
| Naturfar | 24 | drogueriaverdeynatural.com (7 de 10) | naturfar.co (7 de 22) |
| Fitocol | 22 | drogueriaverdeynatural.com (9 de 13) | saludsemillas.com.co (3 de 8) |

NT Labs (19), Natural Medy (13), Edervit (4) y Ledmar (2) casi no tienen productos en dos tiendas: no hay comparación.

## Precios que parecen promoción

La bajada no trae el precio «antes», así que se cuenta como promoción el precio que está 20% o más por debajo de la mediana del mismo producto, en productos con tres tiendas o más: 111 de 1.735 precios. 70 son de misnaturales.com y 12 de tiendaonline.puntoscolombia.com. En misnaturales es más precio habitual que promoción: gana en casi todo lo que vende.

## Los 30 productos donde la tienda más barata queda más abajo de nuestro costo + 3.800

161 de los 660 productos con costo y dato tienen alguna tienda por debajo de costo + 3.800; en 31 la tienda vende por debajo del costo solo. De los 210 precios bajo esa línea, 105 son de misnaturales.com.

| # | Código | Producto | Costo + 3.800 | Tienda más barata | Precio | Diferencia | Tiendas |
|---|---|---|---|---|---|---|---|
| 1 | FIT028 | VITAGEL *400gr FITOCOL | 88.800 | drogueriaverdeynatural.com | 39.800 | −49.000 | 1 |
| 2 | FRE059 | DIGESTAR JALEA Fco X 300gr. | 54.800 | drogueriaverdeynatural.com | 38.700 | −16.100 | 7 |
| 3 | FUN050 | COLAGMIN X300 GR FUNAT | 53.800 | naturistaacosta.com | 43.000 | −10.800 | 4 |
| 4 | BIO022 | COLASTIV COLAGENO X800GR BIOPRO | 50.800 | naturistaacosta.com | 40.000 | −10.800 | 2 |
| 5 | FUN017 | CASTAÑO DE INDIAS *80tab FUNAT | 42.200 | misnaturales.com | 33.000 | −9.200 | 9 |
| 6 | FRE206 | COLAGENO MARINO FRESLY *500GR | 55.800 | falabella.com.co | 46.900 | −8.900 | 3 |
| 7 | SIS065 | OMEGA 3-6-9 X90 N.S | 50.300 | misnaturales.com | 41.800 | −8.500 | 4 |
| 8 | FUN012 | BRONQUINAT X240ML SIN AZUCAR | 25.500 | misnaturales.com | 17.000 | −8.500 | 7 |
| 9 | FUN038 | VALERIANA GOT X60ML FUNAT | 16.800 | misnaturales.com | 8.900 | −7.900 | 14 |
| 10 | FRE029 | CICATRIFORT CREMA X 80 gr | 35.800 | hebevital.com.co | 28.000 | −7.800 | 2 |
| 11 | SIS016 | CENTELLA ASIATICA 400MG X60 CAP N.S | 29.600 | misnaturales.com | 22.500 | −7.100 | 7 |
| 12 | SIS086 | L GLUTAMINA 1000MG X60 SOF N.S | 46.800 | misnaturales.com | 39.800 | −7.000 | 6 |
| 13 | FUN034 | SANGRE DRAGO GOT X60ML FUNAT | 24.800 | misnaturales.com | 18.000 | −6.800 | 13 |
| 14 | MRL053 | GEL ARNICA APITOXINA *120GR | 29.800 | misnaturales.com | 23.000 | −6.800 | 3 |
| 15 | BOT006 | LEVADURA CERVEZA BOTANIT X100 CAP | 16.500 | misnaturales.com | 10.000 | −6.500 | 6 |
| 16 | SIS073 | MELATONINA 3MG X60 SOF N.S | 28.300 | misnaturales.com | 22.100 | −6.200 | 3 |
| 17 | SIS029 | GINKGO BILOBA 60MG X60 SOF N.S | 30.100 | misnaturales.com | 24.100 | −6.000 | 5 |
| 18 | SIS088 | VITAMIN A PLUS VITAMIN E X100 SOF N.S | 34.800 | misnaturales.com | 29.000 | −5.800 | 2 |
| 19 | SIS095 | VITAMIN B12 + B6 X100 SOF N.S | 50.300 | misnaturales.com | 44.500 | −5.800 | 4 |
| 20 | FUN013 | CALENDULA GOT X60ML FUNAT | 16.800 | misnaturales.com | 11.000 | −5.800 | 7 |
| 21 | FUN032 | PURVEG X13GR | 11.800 | misnaturales.com | 6.000 | −5.800 | 3 |
| 22 | FUN010 | BIOTINA 900MCG PANTENOL X60SOF | 48.800 | misnaturales.com | 43.100 | −5.700 | 7 |
| 23 | BOT016 | COLAGENO BIOTINA BOTANIT X60 CAP | 28.300 | misnaturales.com | 23.000 | −5.300 | 6 |
| 24 | MRL052 | GEL ARNICA APITOXINA *60GR | 23.800 | misnaturales.com | 18.500 | −5.300 | 2 |
| 25 | BOT056 | CALENDULA CAPSULAS X100 BOTANITAS | 23.400 | misnaturales.com | 18.200 | −5.200 | 7 |
| 26 | FUN001 | ALCACHOFA COMPUESTA X100TAB | 27.100 | misnaturales.com | 22.000 | −5.100 | 9 |
| 27 | BOT018 | BOLDO RUIBARBO CASCARA GOTAS BOTANIT X60ML | 16.600 | misnaturales.com | 12.000 | −4.600 | 5 |
| 28 | BOT066 | JENGIBRE BOTANITAS JARABE X240ML | 19.500 | misnaturales.com | 15.000 | −4.500 | 6 |
| 29 | SIS110 | ST JOHNS WORT 300MG X60 CAP N.S | 32.600 | misnaturales.com | 28.200 | −4.400 | 3 |
| 30 | BOT053 | CASTANO INDIAS BLISTER X30 SOF BOTANITAS | 33.300 | misnaturales.com | 29.000 | −4.300 | 2 |

Dudas en la tabla, sin resolver: FIT028 (la página es el mismo Vitagel de 400 g, pero a menos de la mitad del costo: precio viejo o error de la tienda), FUN012 (el título de la tienda dice «Jr»), FUN050 (la tienda lo llama «Bel Colagmin»), FRE206 (Falabella tiene dos colágenos marinos de 500 g, a 46.900 y 75.900) y FRE059 (un costo de 51.000 para la jalea de 300 g se ve alto frente a la fibra en tarro, 42.000).

## Sin comprobar

- Los cruces con puntaje completo de productos sin variantes y con precio por encima de costo + 3.800 no se leyeron uno por uno.
- Quedan dentro, con duda: SIS085 (Cardo Mariano 2D contra «Esencia Floral Cardo Mariano Boldo»), FRE034 y FRE035 (colágeno Freshly sin apellido contra «Complex», «Forte», «Resveratrol» y «Biotina»), BIO033, LED014, NTF001, HTY055.
- El descarte es por enlace. Si una tienda cambia el enlace o publica otra variante, el cruce falso vuelve a entrar en la siguiente bajada. El arreglo de fondo es en el emparejador (palabra propia obligatoria, sin parecido difuso entre MEGA y OMEGA).
- Mercado Libre, Farmatodo y Cruz Verde siguen fuera.
