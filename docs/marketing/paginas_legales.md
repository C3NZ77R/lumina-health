# Páginas legales de Lumina Health (Shopify)

> **Nota:** esto es una plantilla. No reemplaza la revisión de un abogado. Antes de publicar, un abogado debe revisar el texto completo y llenar o confirmar cada `[FALTA: ...]`.

## Qué se verificó y qué no

Intenté leer las normas en funcionpublica.gov.co, sic.gov.co, secretariasenado.gov.co y suin-juriscol.gov.co. Los sitios con el texto completo fallaron (certificado no verificable o sin respuesta), así que la verificación salió de los resultados de búsqueda en esos dominios oficiales y de una página de la SIC que sí abrió. En el texto, lo no verificado lleva la marca **(verificar con abogado)**.

Verificado contra fuentes oficiales:

- Ley 1480 de 2011, art. 47: retracto de 5 días hábiles contados desde la entrega del bien; devolución del dinero en máximo 30 días calendario desde que se ejerce el derecho; entre las excepciones están los bienes perecederos y los bienes de uso personal. Fuente: resultado de búsqueda sobre el texto de Función Pública (norma_pdf.php?i=44306) y conceptos de la SIC.
- SIC, boletín jurídico "Derecho al retracto en bienes de uso personal y la prohibición de las ventas atadas" (sedeelectronica.sic.gov.co, publicado el 3 de septiembre de 2026): los bienes de uso personal son los "destinados exclusivamente al cuidado, salubridad o higiene individual", por ejemplo cosméticos, y no admiten retracto en ventas a distancia. Si un bien tiene fallas de calidad, aplica la garantía legal. Según la SIC, si un producto concreto es de uso personal se decide caso por caso.
- Ley 1581 de 2012, art. 14: consultas en máximo 10 días hábiles desde su recibo, prorrogables hasta 5 días hábiles con aviso al titular. Art. 15: reclamos en máximo 15 días hábiles desde el día siguiente a su recibo, prorrogables hasta 8 días hábiles con aviso motivado; si el reclamo está incompleto se pide completarlo en 5 días, y si pasan 2 meses sin respuesta se entiende desistido; el titular solo puede acudir a la SIC después de agotar el trámite ante el responsable. Fuente: resultados de búsqueda en secretariasenado.gov.co y sic.gov.co.
- Decreto 1377 de 2013, art. 13: la política debe constar en medio físico o electrónico, en lenguaje claro y sencillo, e incluir por lo menos nombre o razón social, domicilio, dirección, correo y teléfono del responsable, y la fecha de entrada en vigencia y el período de vigencia de la base de datos. Fuente: resultado de búsqueda sobre funcionpublica.gov.co (norma.php?i=53646). El resultado también mencionaba la naturaleza jurídica del responsable, la naturaleza de los datos, el tipo de tratamiento y los riesgos potenciales; no pude leer esos numerales completos.

Sin verificar (están marcados en el texto): quién paga el transporte en el retracto, el art. 50 de la Ley 1480 (obligaciones del comercio electrónico), los arts. 7 y 8 de la Ley 1480 (garantía y su término), la lista exacta de derechos del art. 8 de la Ley 1581, los demás numerales del art. 13 del Decreto 1377 y su compilación en el Decreto 1074 de 2015.

Decisión de negocio que conviene revisar con el abogado: la plantilla acepta el retracto en productos **sellados y sin abrir**, aunque la SIC permite exceptuar los bienes de uso personal y los perecederos. Para una tienda contraentrega que apenas arranca, eso genera confianza. Si prefieren aplicar la excepción, hay que cambiar la sección 2 de esa página.

---

## 1. Política de envíos

```html
<p><strong>Pagas cuando te llega · Envío a toda Colombia</strong></p>

<p><strong>Cobertura</strong></p>
<p>Enviamos a todo el territorio colombiano donde llegan nuestras transportadoras aliadas. Si tu municipio no tiene cobertura, te avisamos antes de despachar y no se te cobra nada.</p>

<p><strong>Pago contraentrega</strong></p>
<ul>
<li>Pagas el pedido cuando lo recibes, directamente a la transportadora.</li>
<li>Medios de pago al recibir: [FALTA: efectivo y otros medios que acepte la transportadora].</li>
<li>Antes de despachar te confirmamos el pedido por [FALTA: WhatsApp, llamada o correo] con el total a pagar.</li>
</ul>

<p><strong>Tiempos de entrega</strong></p>
<ul>
<li>Ciudades principales: [FALTA: días hábiles por ciudad].</li>
<li>Otras ciudades y municipios: [FALTA: días hábiles].</li>
<li>Zonas rurales o de difícil acceso: [FALTA: días hábiles].</li>
</ul>
<p>Los tiempos se cuentan en días hábiles desde la confirmación del pedido. Pueden cambiar por causas ajenas a nosotros, como paros, cierres de vías o clima. Si hay un retraso, te avisamos.</p>

<p><strong>Costo del envío</strong></p>
<p>[FALTA: costo del envío, o condición de envío gratis]. El valor del envío se muestra antes de confirmar la compra y se suma al total que pagas al recibir.</p>

<p><strong>Al recibir tu pedido</strong></p>
<ul>
<li>Revisa que el paquete llegue cerrado y en buen estado antes de pagar.</li>
<li>Si el paquete llega abierto o dañado, déjalo anotado con la transportadora y escríbenos en las siguientes [FALTA: horas o días] a [FALTA: correo o WhatsApp].</li>
<li>Si no estás, la transportadora intentará la entrega [FALTA: número de intentos] veces antes de devolver el pedido.</li>
</ul>

<p><strong>Pedidos rechazados</strong></p>
<p>[FALTA: qué pasa si el cliente no recibe o rechaza un pedido ya despachado sin una causa justificada].</p>

<p><strong>Contacto</strong></p>
<p>[FALTA: razón social], NIT [FALTA: NIT]. Correo: [FALTA: correo]. Teléfono / WhatsApp: [FALTA: teléfono].</p>
```

---

## 2. Cambios y devoluciones

```html
<p>Esta política se rige por el Estatuto del Consumidor (Ley 1480 de 2011). Ninguna parte de ella limita los derechos que esa ley te da.</p>

<p><strong>1. Derecho de retracto (te arrepentiste de la compra)</strong></p>
<p>Como compraste a distancia, puedes retractarte dentro de los 5 días hábiles siguientes a la entrega del producto (Ley 1480 de 2011, art. 47).</p>
<ul>
<li>Escríbenos dentro de ese plazo a [FALTA: correo] o [FALTA: WhatsApp] con tu número de pedido.</li>
<li>Devuelve el producto en las mismas condiciones en que lo recibiste: sellado, sin abrir y en su empaque original.</li>
<li>Los costos de transporte de la devolución los asumes tú (verificar con abogado).</li>
<li>Te devolvemos el dinero pagado en un plazo máximo de 30 días calendario desde que ejerces el retracto, por [FALTA: medio de devolución, por ejemplo transferencia a la cuenta que nos indiques].</li>
</ul>

<p><strong>2. Productos que no admiten retracto</strong></p>
<p>La ley exceptúa del retracto, entre otros, los bienes perecederos y los bienes de uso personal (Ley 1480 de 2011, art. 47). Por higiene y seguridad, no recibimos productos abiertos, usados o con el sello roto. Por ejemplo, un frasco de suplemento con el sello de seguridad abierto o un cosmético ya aplicado. Lo anterior no afecta tu derecho a la garantía.</p>

<p><strong>3. Garantía</strong></p>
<p>Todos los productos tienen garantía legal de calidad, idoneidad y seguridad (Ley 1480 de 2011, arts. 7 y siguientes, verificar con abogado). Aplica, por ejemplo, si el producto llega vencido, con el sello de seguridad roto, dañado, o si no corresponde a lo que pediste.</p>
<ul>
<li>Escríbenos a [FALTA: correo] o [FALTA: WhatsApp] dentro de [FALTA: plazo para reportar] con tu número de pedido y fotos del producto, del lote y de la fecha de vencimiento.</li>
<li>Si la garantía procede, según el caso te cambiamos el producto por uno igual o te devolvemos el dinero. Nosotros asumimos el transporte.</li>
<li>Respondemos tu solicitud en máximo [FALTA: días hábiles] (verificar con abogado el término legal).</li>
</ul>

<p><strong>4. Cambios por otro producto</strong></p>
<p>[FALTA: decidir si aceptan cambios voluntarios por otro producto en artículos sellados y bajo qué condiciones].</p>

<p><strong>5. Contacto</strong></p>
<p>[FALTA: razón social], NIT [FALTA: NIT], [FALTA: dirección]. Correo: [FALTA: correo]. Teléfono / WhatsApp: [FALTA: teléfono]. Horario de atención: [FALTA: horario].</p>
<p>Si no quedas satisfecho con nuestra respuesta, puedes acudir a la Superintendencia de Industria y Comercio (www.sic.gov.co).</p>
```

---

## 3. Términos y condiciones

```html
<p><strong>1. Quiénes somos</strong></p>
<p>Esta tienda en línea es operada por [FALTA: razón social], NIT [FALTA: NIT], con domicilio en [FALTA: dirección y ciudad]. Correo: [FALTA: correo]. Teléfono / WhatsApp: [FALTA: teléfono]. En estos términos, "Lumina Health", "nosotros" y "la tienda" se refieren a esa empresa.</p>

<p><strong>2. Aceptación</strong></p>
<p>Al comprar en [FALTA: dominio de la tienda] aceptas estos términos, la Política de envíos, la Política de cambios y devoluciones y la Política de tratamiento de datos personales. Para comprar debes ser mayor de edad.</p>

<p><strong>3. Productos</strong></p>
<ul>
<li>Vendemos suplementos dietarios, productos naturales, alimentos y cosméticos. Cada ficha indica su presentación, su modo de uso cuando está disponible y su registro o notificación sanitaria INVIMA.</li>
<li>Los suplementos dietarios no son medicamentos y no reemplazan una alimentación equilibrada. Si estás en embarazo o lactancia, tomas medicamentos o tienes una condición de salud, consulta a un profesional de la salud antes de consumirlos.</li>
<li>Las imágenes son de referencia. El empaque puede cambiar según el lote del fabricante.</li>
<li>Todos los productos están sujetos a disponibilidad. Si un producto se agota después de tu pedido, te avisamos y no se te cobra.</li>
</ul>

<p><strong>4. Precios</strong></p>
<ul>
<li>Los precios están en pesos colombianos (COP) e incluyen [FALTA: confirmar si incluyen IVA].</li>
<li>El costo del envío se muestra antes de confirmar la compra.</li>
<li>El precio que pagas es el que aparece al momento de hacer tu pedido. Si hay un error evidente en un precio publicado, te contactamos antes de despachar para que decidas si sigues con la compra.</li>
</ul>

<p><strong>5. Cómo se hace una compra</strong></p>
<ol>
<li>Eliges tus productos y llenas tus datos de entrega.</li>
<li>Antes de confirmar, ves el resumen del pedido con productos, cantidades, precio total y costo de envío.</li>
<li>Te enviamos la confirmación del pedido por [FALTA: correo, WhatsApp o ambos].</li>
<li>Pagas al recibir (contraentrega).</li>
</ol>
<p>Las condiciones de información y confirmación en ventas por comercio electrónico están en el art. 50 de la Ley 1480 de 2011 (verificar con abogado).</p>

<p><strong>6. Envíos, retracto y garantía</strong></p>
<p>Se rigen por nuestra Política de envíos y nuestra Política de cambios y devoluciones, que cumplen el Estatuto del Consumidor (Ley 1480 de 2011).</p>

<p><strong>7. Uso del sitio</strong></p>
<p>Te comprometes a dar datos reales al comprar. Podemos cancelar pedidos con datos falsos o incompletos, o que muestren un uso abusivo del pago contraentrega, y te avisaremos si eso pasa.</p>

<p><strong>8. Propiedad intelectual</strong></p>
<p>Los textos, fotos propias, logos y el diseño del sitio pertenecen a [FALTA: razón social] o se usan con autorización. Las marcas de los productos pertenecen a sus fabricantes.</p>

<p><strong>9. Peticiones, quejas y reclamos</strong></p>
<p>Escríbenos a [FALTA: correo] o [FALTA: WhatsApp]. Respondemos en máximo [FALTA: días hábiles] (verificar con abogado el término legal). Si no quedas satisfecho, puedes acudir a la Superintendencia de Industria y Comercio.</p>

<p><strong>10. Datos personales</strong></p>
<p>Tratamos tus datos según nuestra Política de tratamiento de datos personales.</p>

<p><strong>11. Ley aplicable y cambios a estos términos</strong></p>
<p>Estos términos se rigen por las leyes de la República de Colombia. Podemos actualizarlos; la versión vigente es la publicada en esta página y aplica a los pedidos hechos después de su publicación.</p>
<p>Última actualización: [FALTA: fecha].</p>
```

---

## 4. Política de tratamiento de datos personales

```html
<p>Esta política se expide en cumplimiento de la Ley 1581 de 2012 y del Decreto 1377 de 2013 (hoy compilado en el Decreto 1074 de 2015, verificar con abogado).</p>

<p><strong>1. Responsable del tratamiento</strong></p>
<ul>
<li>Razón social: [FALTA: razón social]</li>
<li>Naturaleza jurídica: [FALTA: tipo de sociedad o persona natural comerciante]</li>
<li>NIT: [FALTA: NIT]</li>
<li>Domicilio y dirección: [FALTA: dirección y ciudad]</li>
<li>Correo: [FALTA: correo]</li>
<li>Teléfono: [FALTA: teléfono]</li>
</ul>

<p><strong>2. Qué datos recogemos</strong></p>
<p>Nombre, cédula [FALTA: confirmar si la piden], teléfono, correo, dirección de entrega, ciudad, historial de pedidos y los mensajes que nos envías. También datos de navegación de la tienda (cookies y herramientas de análisis y publicidad como [FALTA: Shopify, Meta Pixel u otras que usen]).</p>
<p>No pedimos datos sensibles. No usamos los productos que compras para sacar conclusiones sobre tu salud (verificar con abogado si el historial de compras de suplementos requiere un tratamiento especial).</p>

<p><strong>3. Para qué usamos tus datos (finalidades)</strong></p>
<ul>
<li>Procesar, confirmar, despachar y entregar tus pedidos, incluido compartir nombre, teléfono y dirección con la transportadora.</li>
<li>Contactarte por teléfono, WhatsApp o correo sobre tu pedido, cambios, devoluciones y garantías.</li>
<li>Atender tus peticiones, quejas y reclamos.</li>
<li>Cumplir obligaciones legales, contables y tributarias.</li>
<li>Enviarte ofertas y novedades, solo si nos das tu autorización para eso. Puedes retirarla cuando quieras.</li>
<li>Medir y mejorar la tienda y nuestros anuncios.</li>
</ul>

<p><strong>4. Tipo de tratamiento</strong></p>
<p>Recolectamos, almacenamos, usamos, circulamos y, cuando ya no se necesitan, suprimimos tus datos. Se guardan en [FALTA: Shopify y demás plataformas donde se guardan los datos]. Algunos de esos proveedores pueden guardar la información fuera de Colombia (verificar con abogado los requisitos de transferencia y transmisión internacional).</p>

<p><strong>5. Tus derechos como titular</strong></p>
<p>Según la Ley 1581 de 2012 (art. 8, verificar con abogado), puedes:</p>
<ul>
<li>Conocer, actualizar y rectificar tus datos personales.</li>
<li>Pedir prueba de la autorización que nos diste.</li>
<li>Saber, si lo pides, qué uso le hemos dado a tus datos.</li>
<li>Presentar quejas ante la Superintendencia de Industria y Comercio por infracciones a la ley, después de agotar el trámite de consulta o reclamo ante nosotros.</li>
<li>Revocar la autorización o pedir que suprimamos tus datos, cuando no exista un deber legal o contractual de conservarlos.</li>
<li>Acceder gratis a tus datos personales.</li>
</ul>

<p><strong>6. Cómo hacer consultas y reclamos</strong></p>
<p>Área responsable: [FALTA: nombre del área o persona encargada]. Canal: [FALTA: correo para datos personales]. Escribe tu nombre, cédula, datos de contacto y lo que pides.</p>
<ul>
<li><strong>Consultas</strong> (conocer tus datos o cómo se usan): respondemos en máximo 10 días hábiles desde que la recibimos. Si no podemos en ese plazo, te avisamos el motivo y te respondemos en máximo 5 días hábiles más (Ley 1581 de 2012, art. 14).</li>
<li><strong>Reclamos</strong> (corregir, actualizar, suprimir datos o revocar la autorización): respondemos en máximo 15 días hábiles desde el día siguiente a su recibo. Si no podemos en ese plazo, te avisamos el motivo y te respondemos en máximo 8 días hábiles más. Si al reclamo le falta información, te la pedimos dentro de los 5 días siguientes; si pasan 2 meses sin que la envíes, se entiende que desististe (Ley 1581 de 2012, art. 15).</li>
</ul>
<p>Puedes acudir a la Superintendencia de Industria y Comercio después de agotar este trámite con nosotros.</p>

<p><strong>7. Autorización</strong></p>
<p>Al dejarnos tus datos en la tienda y marcar la casilla de aceptación, nos autorizas a tratarlos para las finalidades de esta política. [FALTA: confirmar que el checkout tenga una casilla de autorización y otra aparte para recibir publicidad].</p>

<p><strong>8. Seguridad</strong></p>
<p>Aplicamos medidas razonables para proteger tus datos contra pérdida, acceso no autorizado o uso indebido. Solo el personal que los necesita para tu pedido tiene acceso a ellos.</p>

<p><strong>9. Vigencia</strong></p>
<p>Esta política rige desde [FALTA: fecha de entrada en vigencia]. Tus datos se conservan mientras dure la relación comercial y el tiempo adicional que exijan las normas contables y tributarias: [FALTA: período de vigencia de la base de datos]. Si cambiamos esta política, publicaremos la nueva versión en esta página.</p>
```
