# Fichas Shopify: 6 héroes y 5 combos

Fuentes: `catalogo/productos.csv`, `catalogo/invima.csv`, `catalogo/fichas/<código>.json` y `shopify/productos_shopify.csv` (cuerpo actual de cada producto). Todo lo que no estaba en esas fuentes va como `[FALTA: ...]`. Cuando la fuente no trae el modo de uso, el bloque "Cómo se toma" se omite y queda un comentario HTML (no se ve en la tienda).

Cada bloque HTML va en el campo "Descripción" del producto (vista de código `<>` del editor de Shopify).

Notas antes de pegar:

- **Pie de página.** "Suplemento dietario. No es un medicamento." solo se usa tal cual en los productos que son suplemento dietario según la fuente. Face Lift (SIS078), Radiant Skin (SIS046) y la crema Lissia (LIS124) son cosméticos; Bisgly (JQN101) y el té matcha (FRE247) son productos alimenticios; la valeriana Funat (FUN038) es un fitoterapéutico, o sea un medicamento según su propia etiqueta. Ponerles "suplemento dietario" sería falso, así que su pie dice lo que son.
- **SIS078 y SIS046** están hoy con tipo "Vitaminas y suplementos" en `shopify/productos_shopify.csv`; son cosméticos.
- **Combo Niños sanos:** según la fuente, Milivit (FRE219) es "para personas a partir de los 12 años". El nombre del combo promete algo que uno de sus dos productos no cumple para niños pequeños. Además "sanos" se lee como promesa de salud. Nombre alterno sugerido: "Gomitas en familia".
- **Combo Rutina de noche:** la valeriana es un medicamento fitoterapéutico de venta libre; su etiqueta trae advertencias que deben quedar visibles (van en la ficha). Pautar ese combo en Meta puede tener restricciones adicionales.

---

## Héroes

### 1. Colágeno Pept 1500mg H.America x60 (HTY109)

- Handle: `colageno-pept-1500mg-h-america-x60-sg-hty109`
- **SEO title:** Colágeno Péptidos 1500 mg + Vitamina C x60 Healthy America
- **SEO description:** Péptidos de colágeno con vitamina C en 60 cápsulas blandas de Healthy America. Pagas cuando te llega y enviamos a toda Colombia.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Péptidos de colágeno (fuente porcina) con vitamina C, en cápsulas blandas de Healthy America. Cada porción de 2 cápsulas aporta 1.500 mg de péptidos de colágeno y 140 mg de vitamina C. Complementa tu alimentación como parte de tu rutina diaria.</p>
<p><strong>Cómo se toma</strong></p>
<ul>
<li>Solo adultos: 2 cápsulas blandas al día con la comida principal.</li>
<li>No lo tomes dentro de la hora siguiente a un medicamento.</li>
<li>No excedas la porción recomendada. No se recomienda en embarazo ni lactancia.</li>
</ul>
<p><strong>Presentación</strong></p>
<p>Frasco por 60 cápsulas blandas (30 porciones). Marca: Healthy America.</p>
<p><strong>Registro sanitario INVIMA</strong></p>
<p>[FALTA: número de registro sanitario INVIMA]</p>
<p>Suplemento dietario. No es un medicamento.</p>
```

### 2. Face Lift Hialurónico N.Systems x60 (SIS078)

- Handle: `face-lift-hialuronico-n-systems-x60-cap-sis078`
- **SEO title:** Face Lift Ácido Hialurónico y Goji x60 Natural Systems
- **SEO description:** Crema facial humectante con ácido hialurónico y goji en 60 perlas monodosis. Pagas cuando te llega y enviamos a toda Colombia.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Crema humectante facial con ácido hialurónico y extracto de goji, en perlas monodosis (twist caps) de Millenium Natural Systems. Cada perla trae lo justo para una aplicación. Según el fabricante, suaviza el aspecto de las líneas de expresión y mejora la textura de la piel.</p>
<p><strong>Cómo se usa</strong></p>
<ul>
<li>Corta la punta de la perla y vacía el contenido en la yema de los dedos.</li>
<li>Aplícalo en el rostro con masajes circulares suaves hasta que se absorba. No requiere enjuague.</li>
<li>Solo uso externo. Evita el contacto con los ojos y suspende el uso si notas irritación.</li>
</ul>
<p><strong>Presentación</strong></p>
<p>Frasco por 60 twist caps (aplicaciones individuales). Marca: Millenium Natural Systems.</p>
<p><strong>Registro sanitario INVIMA</strong></p>
<p>Notificación sanitaria obligatoria NSOC93341-19CO (cosmético). Titular: Natural Systems International S.A.S.</p>
<p>Producto cosmético de uso externo. No es un medicamento.</p>
```

### 3. Max For Men H.America x60 (HTY052)

- Handle: `max-for-men-h-america-x-60-tab-hty052`
- **SEO title:** Max For Men Multivitamínico x60 Tabletas Healthy America
- **SEO description:** Vitaminas, minerales y extractos vegetales para hombres adultos, 60 tabletas Healthy America. Pagas al recibir. Envío a toda Colombia.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Multivitamínico en tabletas para hombres adultos, de Healthy America. Reúne vitaminas A, C, D3, E, K y del complejo B, minerales como zinc, selenio y magnesio, y extractos vegetales como té verde y licopeno. Una tableta al día que complementa tu alimentación.</p>
<p><strong>Cómo se toma</strong></p>
<ul>
<li>Solo adultos: 1 tableta al día con alimentos.</li>
<li>No lo tomes dentro de la hora siguiente a un medicamento. No excedas la porción recomendada.</li>
<li>Contiene vitamina K: no lo consumas si tomas anticoagulantes. No se recomienda en embarazo ni lactancia.</li>
</ul>
<p><strong>Presentación</strong></p>
<p>60 tabletas (60 días a 1 tableta diaria). Marca: Healthy America.</p>
<p><strong>Registro sanitario INVIMA</strong></p>
<p>[FALTA: número de registro sanitario INVIMA. Locatel publica SD2013-0002695, pero no aparece en los datos abiertos del INVIMA; confirmar con la etiqueta]</p>
<p>Suplemento dietario. No es un medicamento.</p>
```

### 4. Bisgly Magnesio Polvo 300 g Jaquin (JQN101)

- Handle: `bisgly-magnesio-polvo-300-g-jaquin-jqn101`
- **SEO title:** Bisglicinato de Magnesio Bisgly Polvo 300 g Jaquin
- **SEO description:** Bisglicinato de magnesio en polvo sabor piña con vitamina C, 300 g (30 porciones). Pagas cuando te llega. Envío a toda Colombia.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Bisgly es bisglicinato de magnesio en polvo sabor piña, de Jaquin de Francia: magnesio unido al aminoácido glicina, con vitamina C, mango, papaya y piña. Cada porción de 10 g aporta 309 mg de magnesio y 84 mg de vitamina C, según la información nutricional del envase. Complementa tu alimentación como parte de tu rutina diaria.</p>
<!-- FALTA: modo de preparación y de consumo; la fuente no lo trae -->
<p><strong>Presentación</strong></p>
<p>Envase por 300 g (30 porciones de 10 g), sabor piña. Marca: Jaquin de Francia.</p>
<p><strong>Registro sanitario INVIMA</strong></p>
<p>[FALTA: número de registro sanitario INVIMA]</p>
<p>Producto alimenticio. No es un medicamento.</p>
```

### 5. Melatonina 10mg+B6 Nat. Systems x100 (SIS036)

- Handle: `melatonina-10mg-b6-nat-systems-x100-sis036`
- **SEO title:** Melatonina 10 mg + Vitamina B6 x100 Natural Systems
- **SEO description:** Melatonina 10 mg con vitamina B6 en 100 cápsulas blandas de Millenium Natural Systems. Pagas cuando te llega. Envío a toda Colombia.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Melatonina 10 mg con vitamina B6 (3 mg) en cápsulas blandas, de Millenium Natural Systems. Una cápsula en la noche, como parte de tu rutina antes de dormir.</p>
<p><strong>Cómo se toma</strong></p>
<ul>
<li>Adultos: 1 cápsula blanda al día, preferiblemente en la noche, o como te indique un profesional de la salud.</li>
<li>No excedas la porción diaria recomendada.</li>
</ul>
<p><strong>Presentación</strong></p>
<p>Frasco por 100 cápsulas blandas. Marca: Millenium Natural Systems.</p>
<p><strong>Registro sanitario INVIMA</strong></p>
<p>[FALTA: número de registro sanitario INVIMA]</p>
<p>Suplemento dietario. No es un medicamento. [FALTA: confirmar en la etiqueta que su categoría es suplemento dietario]</p>
```

### 6. Vit E 400 Selenio H.America x60 (HTY100)

- Handle: `vit-e-400-selenio-h-america-x-60-sof-hty100`
- **SEO title:** Vitamina E 400 UI con Selenio x60 Healthy America
- **SEO description:** Vitamina E 400 UI con selenio en 60 cápsulas blandas de Healthy America, registro INVIMA SD2024-0002048-R1. Pagas cuando te llega.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Vitamina E 400 UI (como D-alfa tocoferol acetato) con selenio 50 mcg por cápsula blanda, de Healthy America. Dos nutrientes que complementan tu alimentación como parte de tu rutina diaria.</p>
<p><strong>Cómo se toma</strong></p>
<ul>
<li>Solo adultos: 3 cápsulas blandas al día con las comidas principales, según la etiqueta.</li>
<li>No lo tomes dentro de la hora siguiente a un medicamento. No excedas la porción recomendada.</li>
<li>No se recomienda en embarazo ni lactancia. Contiene aceite de soya.</li>
</ul>
<p><strong>Presentación</strong></p>
<p>Frasco por 60 cápsulas blandas (20 días a 3 cápsulas diarias). Marca: Healthy America.</p>
<p><strong>Registro sanitario INVIMA</strong></p>
<p>SD2024-0002048-R1. Titular: Healthy America Colombia S.A.S.</p>
<p>Suplemento dietario. No es un medicamento.</p>
```

---

## Combos (crear cada uno como producto nuevo)

En Shopify: "Precio" = precio del combo; "Precio de comparación" = precio tachado (suma de los sueltos a precio actual de la tienda). Sumas revisadas contra `shopify/productos_shopify.csv`.

### Combo 1. Regalo de belleza

- **Título:** Kit Regalo de Belleza: Colágeno + Sérum Vitamina C + Crema Hialurónica
- Handle sugerido: `kit-regalo-de-belleza`
- **Precio:** 169.900 · **Precio tachado:** 208.700 (HTY109 83.900 + SIS046 77.900 + LIS124 46.900). Ahorro: 38.800.
- **SEO title:** Kit Regalo de Belleza: Colágeno, Sérum Vit C y Crema
- **SEO description:** Colágeno con vitamina C, sérum facial de vitamina C al 20 % y crema corporal con ácido hialurónico en un solo kit. Pagas cuando te llega.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Tres productos para regalar o para tu propia rutina de cuidado, por menos de lo que cuestan por separado (ahorras $38.800):</p>
<ul>
<li><strong>Colágeno Péptidos 1500 mg con vitamina C, Healthy America:</strong> suplemento en cápsulas blandas que complementa tu alimentación.</li>
<li><strong>Radiant Skin Vit C, Millenium Natural Systems:</strong> sérum facial con vitamina C al 20 % en cápsulas de una sola aplicación.</li>
<li><strong>Crema con Ácido Hialurónico, Lissia:</strong> crema corporal con ácido hialurónico, aceite de almendras, manteca de karité y pantenol.</li>
</ul>
<p><strong>Cómo se usa</strong></p>
<ul>
<li><strong>Colágeno:</strong> solo adultos, 2 cápsulas blandas al día con la comida principal. No lo tomes dentro de la hora siguiente a un medicamento. No se recomienda en embarazo ni lactancia.</li>
<li><strong>Sérum Vit C:</strong> gira o perfora la cápsula, aplica el contenido sobre el rostro limpio y seco y masajea hasta que se absorba. Mejor en la noche. Solo uso externo.</li>
<li><strong>Crema Lissia:</strong> [FALTA: modo de uso; la fuente no lo trae]</li>
</ul>
<p><strong>Presentación</strong></p>
<ul>
<li>Colágeno: frasco por 60 cápsulas blandas (30 porciones).</li>
<li>Sérum Vit C: frasco por 30 twist caps.</li>
<li>Crema Lissia: envase por 410 ml.</li>
</ul>
<p><strong>Registro sanitario INVIMA</strong></p>
<ul>
<li>Colágeno: [FALTA: número de registro sanitario INVIMA]</li>
<li>Sérum Vit C: notificación sanitaria obligatoria NSOC79494-17CO (cosmético).</li>
<li>Crema Lissia: [FALTA: notificación sanitaria INVIMA]</li>
</ul>
<p>El colágeno es un suplemento dietario. No es un medicamento. El sérum y la crema son cosméticos de uso externo.</p>
```

### Combo 2. Energía de enero

- **Título:** Kit Energía de Enero: Energyton + Magnesio Bisgly + Té Matcha
- Handle sugerido: `kit-energia-de-enero`
- **Precio:** 179.900 · **Precio tachado:** 221.700 (HTY030 70.900 + JQN101 74.900 + FRE247 75.900). Ahorro: 41.800.
- **SEO title:** Kit Energía de Enero: Energyton, Magnesio y Té Matcha
- **SEO description:** Multivitamínico Energyton, bisglicinato de magnesio Bisgly y té matcha sabor lulo en un kit para arrancar el año. Pagas cuando te llega.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Tres productos para arrancar el año con una rutina nueva, por menos de lo que cuestan por separado (ahorras $41.800):</p>
<ul>
<li><strong>Energyton, Healthy America:</strong> multivitamínico con minerales en cápsulas blandas que complementa tu alimentación.</li>
<li><strong>Bisgly, Jaquin de Francia:</strong> bisglicinato de magnesio en polvo sabor piña, con vitamina C. Cada porción de 10 g aporta 309 mg de magnesio.</li>
<li><strong>Té Matcha sabor lulo, Natural Freshly:</strong> té matcha en polvo para preparar frío o caliente.</li>
</ul>
<p><strong>Cómo se toma</strong></p>
<ul>
<li><strong>Energyton:</strong> solo adultos, 2 cápsulas blandas al día con los alimentos. No lo tomes en la primera hora después de un medicamento. No se recomienda en embarazo ni lactancia. Lee las advertencias de la etiqueta.</li>
<li><strong>Bisgly:</strong> [FALTA: modo de preparación y de consumo; la fuente no lo trae]</li>
<li><strong>Té Matcha:</strong> prepáralo según las indicaciones del empaque. Se puede tomar frío o caliente.</li>
</ul>
<p><strong>Presentación</strong></p>
<ul>
<li>Energyton: 30 cápsulas blandas (15 días a 2 cápsulas diarias).</li>
<li>Bisgly: envase por 300 g (30 porciones de 10 g), sabor piña.</li>
<li>Té Matcha: envase por 200 g en polvo, sabor lulo.</li>
</ul>
<p><strong>Registro sanitario INVIMA</strong></p>
<ul>
<li>Energyton: [FALTA: número de registro sanitario INVIMA]</li>
<li>Bisgly: [FALTA: número de registro sanitario INVIMA]</li>
<li>Té Matcha: RSA-0021572-2022 (alimento). Titular: Laboratorios Natural Freshly Infabo S.A.S.</li>
</ul>
<p>Energyton es un suplemento dietario. No es un medicamento. Bisgly y el té matcha son productos alimenticios.</p>
```

### Combo 3. Rutina de noche

- **Título:** Kit Rutina de Noche: Melatonina 10 mg + Valeriana Gotas
- Handle sugerido: `kit-rutina-de-noche`
- **Precio:** 99.900 · **Precio tachado:** 128.800 (SIS036 79.900 + FUN038 48.900). Ahorro: 28.900.
- **SEO title:** Kit Rutina de Noche: Melatonina 10 mg y Valeriana Funat
- **SEO description:** Melatonina 10 mg con vitamina B6 de Natural Systems y valeriana en gotas de Funat, en un kit para tu rutina de la noche. Pagas al recibir.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Dos productos para tu rutina de la noche, por menos de lo que cuestan por separado (ahorras $28.900):</p>
<ul>
<li><strong>Melatonina 10 mg + Vitamina B6, Millenium Natural Systems:</strong> cápsulas blandas con melatonina 10 mg y vitamina B6 3 mg.</li>
<li><strong>Valeriana en gotas, Laboratorios Funat:</strong> producto fitoterapéutico en solución oral. Cada mL contiene 200 mg de polvo de raíz de valeriana (Valeriana officinalis L.).</li>
</ul>
<p><strong>Cómo se toma</strong></p>
<ul>
<li><strong>Melatonina:</strong> adultos, 1 cápsula blanda al día, preferiblemente en la noche, o como te indique un profesional de la salud. No excedas la porción diaria.</li>
<li><strong>Valeriana:</strong> adultos, 20 gotas 3 veces al día. No la uses en embarazo, lactancia ni en menores de 3 años; de 3 a 12 años, solo con supervisión médica. No la uses por más de dos meses seguidos ni si necesitas mantenerte alerta. No excedas la dosis indicada.</li>
</ul>
<p><strong>Presentación</strong></p>
<ul>
<li>Melatonina: frasco por 100 cápsulas blandas.</li>
<li>Valeriana: frasco gotero por 60 mL.</li>
</ul>
<p><strong>Registro sanitario INVIMA</strong></p>
<ul>
<li>Melatonina: [FALTA: número de registro sanitario INVIMA]</li>
<li>Valeriana: PFT2021-0002795 (fitoterapéutico). Titular: Laboratorios Funat S.A.S.</li>
</ul>
<p>La melatonina es un suplemento dietario [FALTA: confirmar categoría en la etiqueta]. No es un medicamento. La valeriana Funat es un producto fitoterapéutico: lee las indicaciones y contraindicaciones de su etiqueta antes de usarla.</p>
```

### Combo 4. Para él

- **Título:** Kit Para Él: Max For Men + Energyton
- Handle sugerido: `kit-para-el`
- **Precio:** 134.900 · **Precio tachado:** 160.800 (HTY052 89.900 + HTY030 70.900). Ahorro: 25.900.
- **SEO title:** Kit Para Él: Max For Men y Energyton de Healthy America
- **SEO description:** Dos multivitamínicos de Healthy America, Max For Men en tabletas y Energyton en cápsulas blandas, en un kit para él. Pagas al recibir.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Dos suplementos de Healthy America para regalarle a él, por menos de lo que cuestan por separado (ahorras $25.900):</p>
<ul>
<li><strong>Max For Men:</strong> multivitamínico en tabletas para hombres adultos con vitaminas, minerales y extractos vegetales como té verde y licopeno.</li>
<li><strong>Energyton:</strong> multivitamínico con minerales en cápsulas blandas.</li>
</ul>
<p><strong>Cómo se toma</strong></p>
<ul>
<li><strong>Max For Men:</strong> solo adultos, 1 tableta al día con alimentos. Contiene vitamina K: no lo consumas si tomas anticoagulantes.</li>
<li><strong>Energyton:</strong> solo adultos, 2 cápsulas blandas al día con los alimentos. Lee las advertencias de la etiqueta.</li>
<li>No los tomes dentro de la hora siguiente a un medicamento. No excedas la porción recomendada de cada uno.</li>
</ul>
<p><strong>Presentación</strong></p>
<ul>
<li>Max For Men: 60 tabletas.</li>
<li>Energyton: 30 cápsulas blandas.</li>
</ul>
<p><strong>Registro sanitario INVIMA</strong></p>
<ul>
<li>Max For Men: [FALTA: número de registro sanitario INVIMA]</li>
<li>Energyton: [FALTA: número de registro sanitario INVIMA]</li>
</ul>
<p>Suplemento dietario. No es un medicamento.</p>
```

### Combo 5. Niños sanos

Ver la nota del inicio: Milivit es para mayores de 12 años según la fuente. Antes de publicar, confirmar con la etiqueta física la edad mínima de los dos productos.

- **Título:** Kit Niños Sanos: Vitaton Kids + Milivit Calcio y D3 (alterno sugerido: "Kit Gomitas en Familia")
- Handle sugerido: `kit-ninos-sanos`
- **Precio:** 99.900 · **Precio tachado:** 129.800 (HTY101 66.900 + FRE219 62.900). Ahorro: 29.900.
- **SEO title:** Kit Gomitas: Vitaton Kids y Milivit Calcio + Vitamina D3
- **SEO description:** Gomas Vitaton Kids de Healthy America y gomas Milivit con calcio y vitamina D3 de Natural Freshly en un solo kit. Pagas cuando te llega.

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>
<p><strong>Qué es</strong></p>
<p>Dos productos en gomitas, por menos de lo que cuestan por separado (ahorras $29.900):</p>
<ul>
<li><strong>Vitaton Kids, Healthy America:</strong> gomas masticables con forma de osito, en sabores fresa, naranja, piña y uva. Aportan vitaminas A, C, B6, B12, D y E, biotina, ácido fólico, ácido pantoténico, inositol, luteína, yodo y zinc.</li>
<li><strong>Milivit Calcio + Vitamina D3, Natural Freshly:</strong> gomas con calcio y vitamina D3.</li>
</ul>
<p><strong>Cómo se toma</strong></p>
<ul>
<li><strong>Vitaton Kids:</strong> [FALTA: porción diaria y edad mínima según la etiqueta]</li>
<li><strong>Milivit:</strong> 2 gomas al día, como complemento de una alimentación equilibrada. Para personas a partir de los 12 años.</li>
<li>Guarda Vitaton Kids fuera del alcance de los niños, como indica su etiqueta.</li>
</ul>
<p><strong>Presentación</strong></p>
<ul>
<li>Vitaton Kids: frasco por 60 gomas.</li>
<li>Milivit: empaque por 50 gomas (25 días a 2 gomas diarias).</li>
</ul>
<p><strong>Registro sanitario INVIMA</strong></p>
<ul>
<li>Vitaton Kids: SD2026-0002962. Titular: Healthy America Colombia S.A.S.</li>
<li>Milivit: [FALTA: número de registro sanitario INVIMA]</li>
</ul>
<p>Vitaton Kids es un suplemento dietario. No es un medicamento. Milivit: [FALTA: categoría sanitaria según la etiqueta].</p>
```
