# CLAUDE.md

## Sesiones en paralelo: no pisarse el trabajo

Varias sesiones de Claude pueden trabajar a la vez en este proyecto. Para que no se choquen:

1. **Cada sesión en su propio worktree y rama.** Nunca trabajes directo en `main`. Al empezar:
   `git fetch origin && git worktree add ../<proyecto>-<tema> -b claude/<tema> origin/main`
   y trabaja solo dentro de esa carpeta.
2. **Mira quién más está trabajando.** Antes de tocar código, revisa `git worktree list`,
   `git branch -a` y los pull requests abiertos, y qué archivos cambia cada uno
   (`git diff --stat origin/main...<rama>`). Si otra rama ya toca lo mismo, avisa y elige otra
   parte, o espera.
3. **Quédate en tu parte.** Cambia solo los archivos de tu tarea. Si necesitas tocar algo que
   otra sesión está cambiando, avísalo en vez de editarlo a la vez.
4. **Archivos compartidos con cuidado.** Antes de editar archivos que todos tocan (por ejemplo
   `decisiones.md`, `changelog.md`, `package.json`, migraciones), trae lo último de `main`
   (`git fetch origin && git rebase origin/main`) y haz el cambio pequeño y al final.
5. **Al terminar, deja tu rama lista para juntar.** Rebase sobre `origin/main`, corre las
   pruebas y resuelve los conflictos con cuidado, conservando el trabajo de las dos partes;
   nunca borres código ajeno para que el merge pase, y nunca uses `--force` sobre `main`.
   Sube la rama y abre un pull request para que Miguel lo revise. No lo fusiones tú.
6. **Máximo 3 agentes en paralelo por sesión.** Si lanzas subagentes, que sean 3 a la vez como
   mucho, cada uno con su parte clara y sin repartirse los mismos archivos.
7. **No borres nada de otros.** No elimines ramas, worktrees ni archivos que no creaste tú en
   esta sesión sin que Miguel lo pida.

## Reglas de marca (Zenda / Lumina Health)

Directriz de Miguel (21 dic 2026): ser versátiles. Cada pieza, ficha o página muestra solo lo
que ese producto realmente tiene.

1. **INVIMA no es general.** No todos los productos tienen registro INVIMA; hay productos que se
   venden sin él. Nunca digas «todos nuestros productos tienen INVIMA» ni pongas el sello, la
   palabra o un número de registro en la tienda, la bio, los anuncios o los textos de forma
   general. Menciona un registro solo en el producto que lo tiene verificado en
   `catalogo/invima.csv` (estado `con`), con su número exacto.
2. **La tabla de ingredientes o de suplemento no es obligatoria.** No todos los productos la
   tienen. Muéstrala solo cuando exista una real del producto exacto (etiqueta o fuente del
   fabricante). Si no hay, no la pongas, no la inventes y no dejes el espacio vacío.
3. **Nada fijo para todos.** Plantillas, secciones y sellos se adaptan a cada producto: si un dato
   no aplica (registro, tabla, leyenda, beneficios), se quita en esa pieza en vez de forzarlo.
