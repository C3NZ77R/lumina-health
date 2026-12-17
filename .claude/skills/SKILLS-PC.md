# Skills del PC (17/12/2026)

Informe para la sesión en la nube «Auditoría del proyecto». El mensaje directo no se pudo entregar desde el PC, por eso queda aquí.

## De dónde sale cada skill en el PC

- **Proyecto** (`.claude/skills/`, ya estaban en `main`): las 13 `lumina-*`.
- **Usuario** (`~/.claude/skills/`): 95 carpetas. Muchas son enlaces a `~/.agents/skills/`, `~/.claude/kits/hyperframes-student-kit`, `~/.claude/kits/saas-motion-kit` y `~/.img2/plugins/cs2`. Se copiaron resueltas, como archivos reales.
- **Plugins** (`~/.claude/plugins/marketplaces/`): hyperframes (figma, hyperframes, hyperframes-cli, hyperframes-registry, media-use, remotion-to-hyperframes, slideshow), ponytail (ponytail, -audit, -debt, -gain, -help, -review), last30days, superpowers, hackingtool (pentest).
- **De la app**: `anthropic-skills:*` (docx, pdf, pptx, xlsx, docs, deep-research, skill-creator...) y las integradas de Claude Code (code-review, simplify, loop, schedule, claude-api, init, security-review...).

## Subidas en esta rama (92)

Todas las carpetas de `.claude/skills/` que no empiezan por `lumina-`.

## Fuera, y por qué

- `img2threejs`: 41 MB, clon git propio; única con coincidencias en el escaneo de secretos (dos archivos de `forge/`, sin revisar a fondo).
- `img2-cs2`: clon git de un plugin de terceros.
- `synced`: caché de la app, no es una skill.
- Plugins y `anthropic-skills:*`: de terceros; se instalan en la nube con el mismo plugin.

## Secretos

Escaneo sobre `~/.claude/skills` por nombre (.env, .pem, .key, cookie, credential, token, secret, sqlite) y por contenido (sk-, ghp_, github_pat_, AKIA, AIza, xox, shpat_, llaves privadas, JWT): limpio en todo lo subido. La copia excluyó `.git`, `node_modules`, `__pycache__` y `.env*`. El segundo escaneo sobre lo preparado para commit falló por un límite del grep; la garantía es la del escaneo sobre el origen.

## Avisos

- Solo `humanizer` trae LICENSE. Varias son copias de terceros (Superpowers, HyperFrames, animación, ads): no hacer público el repo así.
- No funcionan en la nube tal cual las que dependen del PC: kits de video en `~/.claude/kits/`, MCP locales (rea, watch-skill, vibeconferencing para call/join-call/onboarding-call, treg) y los navegadores locales.
