# Recompra por WhatsApp (14 dic 2026)

Secuencia de mensajes para quien ya compró en la tienda. Se manda a mano desde WhatsApp Business con respuestas rápidas; no hay automatización montada. Cuando haya pedidos reales se decide si vale la pena una herramienta.

Reglas:
- Solo a quien compró y dejó su número en el pedido. Si responde «no más», se saca de la lista ese día.
- Nada de «cura», «trata», «previene» ni promesas de resultado. No se pregunta por síntomas ni por salud.
- Un mensaje por momento. Si no responde, no se insiste.

| Momento | Respuesta rápida | Mensaje |
|---|---|---|
| Al entrar el pedido | `/confirmar` | Hola, {nombre}. Recibimos tu pedido de Lumina Health: {productos}. Total a pagar al recibir: {total}. ¿Confirmas la dirección {direccion}? |
| Al despachar | `/enviado` | {nombre}, tu pedido ya salió con {transportadora}. Guía: {guia}. Pagas al recibir. |
| 2 días después de la entrega | `/llego` | Hola, {nombre}. ¿Te llegó todo bien y completo? Si algo vino mal, cuéntame por aquí y lo resolvemos. |
| 7 días después de la entrega | `/resena` | {nombre}, ¿nos regalas una foto o un comentario del producto? Nos ayuda mucho y lo publicamos solo si nos das permiso. |
| Cuando se le acaba (ver tabla abajo) | `/recompra` | Hola, {nombre}. Según la presentación, tu {producto} debe estar por terminarse. ¿Te separo otro? Mismo precio, pago al recibir. |
| Si compró 2 veces | `/combo` | {nombre}, ya van dos pedidos, gracias. Si llevas {producto} junto con {complemento} te sale en combo a {precio_combo}. ¿Te lo armo? |

## Cuándo escribir la recompra

Se calcula con la presentación del producto y la porción de la etiqueta, y se escribe 5 días antes de que se acabe.

| Presentación | Escribir al día |
|---|---|
| 30 cápsulas o softgels, 1 al día | 25 |
| 60 cápsulas, 2 al día | 25 |
| 60 cápsulas, 1 al día | 55 |
| 100 softgels, 1 al día | 95 |
| Polvo, jarabe o gotas | Según las porciones que diga la etiqueta |
| Cosmético (shampoo, crema, jabón) | 30 |

Los 30 días de cosméticos son una estimación mía, sin datos de uso real. Se ajusta cuando haya clientes que cuenten cuánto les dura.

## Hoja de seguimiento

Una hoja de cálculo con estas columnas: fecha del pedido, nombre, teléfono, producto, presentación, fecha de entrega, fecha de recompra calculada, mensaje enviado (sí/no), respondió, recompró, pidió no más mensajes.

## Lo que falta

- La tienda sigue con contraseña y no hay pedidos, así que nada de esto se ha probado.
- Datos personales: quien deja su teléfono para un pedido no ha autorizado mensajes de mercadeo. La casilla de autorización en el checkout y el texto de la política de datos están pendientes en `docs/marketing/paginas_legales.md`, que sigue con campos `[FALTA]`.
