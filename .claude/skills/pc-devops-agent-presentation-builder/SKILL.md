---
name: pc-devops-agent-presentation-builder
metadata:
  version: '1.0.0'
  last_modified: '2026-12-04'
  owner: axel.colamarino@procontacto.com.mx
description: "Arma la presentación animada de un agente de ProContacto, con el mismo formato que las del QA, el DevOps y el Implementador: portada con el isotipo vivo y el flujo del agente, láminas que imitan sus mensajes reales en Slack, tarjetas y la charla por mensaje directo, todo en un solo HTML de 1920x1080 que se publica en el gestor de artefactos. También une varias presentaciones en una maestra que pasa de un agente al siguiente con una transición. Sirve para cualquier agente, existente o nuevo, sin tocar código. Activar con \"armá la presentación del agente\", \"presentación de agentes\", \"quiero mostrar qué hace el agente X\", \"deck del agente\", \"presentación como la del QA\", \"uní las presentaciones de los agentes\", \"presentación maestra de agentes\". ES/EN.\n"
---

# pc-devops-agent-presentation-builder — Presentación de un agente

Hace la presentación de un agente con el mismo formato que las que ya están en el gestor
(«Agentes de ProContacto · Presentación completa»). Se describe el agente en un JSON y los scripts
arman el HTML: no hay que escribir HTML ni CSS.

**Quién lo usa:** cualquier persona que tenga que presentar un agente (Delivery, preventa, el equipo de agentes).
**Salida:** un artefacto HTML en el gestor, con link. Opcional: una maestra que une varios agentes.

⛔ **Tres reglas que no se saltean:**
1. Todo texto sale de lo que el agente **hace hoy** (su repo, su CLAUDE.md, sus mensajes reales en Slack). Nada inventado.
2. `references/ejemplo.json` es ficticio: se copia la **forma**, nunca el contenido (ver `references/especificacion.md`).
3. No se publica sin correr `verificar.cjs` en verde y sin el OK de la persona sobre las capturas.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `scripts/armar_deck.py` | JSON → HTML de la presentación de un agente |
| `scripts/armar_maestra.py` | Varias presentaciones → una maestra con transición |
| `scripts/verificar.cjs` | Recorre todas las láminas en un navegador, revisa errores y saca capturas |
| `references/especificacion.md` | Todos los campos del JSON, tipos de lámina y bloques |
| `references/ejemplo.json` | Ejemplo ficticio de la forma |
| `assets/` | Motor (CSS, JS), plantilla de la maestra, logos |

## Paso a paso

1. **Comprueba el gestor.** Llama a `listar_artefactos` con `buscar` = nombre del agente. Si el
   conector no responde, detente y pide que lo activen (ver «Publicación»).
2. **Pregunta lo mínimo** (una sola vez, todo junto):

   | Pregunta | Si no contestan |
   |---|---|
   | ¿Qué agente? | No se sigue |
   | ¿Presentación de un agente o maestra de varios? | Un agente |
   | ¿Tienen la imagen del isotipo? | Se dibuja uno con las iniciales |
   | ¿Qué color? | Uno de la tabla de paletas que no esté tomado |
   | ¿Quién aparece como la persona que le escribe? | «Persona del equipo» |

3. **Junta los hechos del agente.** En este orden, lo que exista:
   - su `CLAUDE.md` o README (qué recibe, qué hace, qué entrega, qué NO hace);
   - mensajes reales del agente en Slack (`slack_search_public_and_private` con su nombre): títulos,
     botones, chips y tablas que usa de verdad;
   - lo que atiende por mensaje directo (su menú de ayuda).
   Anota para cada texto de dónde salió. Lo que no encuentres, pregúntalo; no lo completes.
4. **Elige las láminas** (entre 3 y 6):

   | Lámina | Cuándo |
   |---|---|
   | `portada` | Siempre, primera. Flujo de 3 a 5 pasos: entrada → lo que hace → salida → a quién le pasa. |
   | `slack` | 1 o 2: los mensajes más importantes del agente (arranque, plan, veredicto, solicitud de aprobación). |
   | `tarjetas` | Si hay un «qué pasa después» o reglas que se entienden mejor sueltas. |
   | `dm` | Si atiende por mensaje directo. Última lámina. |

5. **Escribe el JSON** en la carpeta de trabajo (`especificacion.json`), siguiendo
   `references/especificacion.md`. Reglas de texto:
   - español neutro, frases cortas, sin jerga técnica en la portada;
   - un `pie` por lámina que diga de dónde sale lo mostrado («Veredicto publicado el …»);
   - marca con `"resaltar": true` de 2 a 4 bloques por lámina de Slack;
   - nombres, claves de Jira y horarios **reales** del agente (o claramente de ejemplo, como «AGENTS-1283»).
6. **Arma el HTML:**
   ```bash
   python3 scripts/armar_deck.py especificacion.json agente.html
   ```
   Si sale `ERROR en la especificación: …`, corrige ese campo y repite.
7. **Verifica:**
   ```bash
   node scripts/verificar.cjs agente.html capturas/
   ```
   | Resultado | Qué haces |
   |---|---|
   | `OK` sin avisos | Sigues |
   | `AVISO … se achica a N%` | Acorta textos de esa lámina o pártela en dos y vuelve al paso 6 |
   | `FALLA …` | Corrige y vuelve al paso 6. No publiques. |
   Si no hay Playwright: `npm i playwright && npx playwright install chromium`.
8. **Muestra las capturas** (`capturas/*.png`) y pide el OK. ⛔ Sin OK no se publica.
9. **Maestra (solo si la pidieron).** Ten cada presentación en HTML (las ya publicadas se bajan con
   `obtener_artefacto` y el `curl` que devuelve) y únelas en el orden pedido:
   ```bash
   python3 scripts/armar_maestra.py --titulo "Agentes de ProContacto" maestra.html qa.html devops.html nuevo.html
   node scripts/verificar.cjs maestra.html capturas-maestra/
   ```
   Solo sirve con presentaciones armadas con este skill (traen el puente `__deck`). La maestra
   publicada hoy («Agentes de ProContacto · Presentación completa») se arma igual: se baja, se le
   suma la nueva y se publica como versión nueva, nunca como un artefacto aparte.
10. **Publica** (sección siguiente) y escribe el link en el chat.

## Ejemplo de entrada y salida

Entrada: «Armá la presentación del Agente Analyst, color azul, que muestre la tarjeta de reunión y
lo que se le pide por privado».
Salida: `especificacion.json` con 4 láminas (`portada` con 4 pasos, `slack` con la tarjeta de
reunión, `slack` con un pedido libre, `dm` con 5 pedidos), `analyst.html`, `verificar.cjs` en OK,
4 capturas aprobadas y el link del gestor:
`Analyst · Presentación del agente · Presentación` → https://artifacts.procontacto.com.mx/a/…

## Publicación en el gestor (regla dura)

**Único por proyecto: no.** Una presentación por agente y una maestra; basta el anti-duplicado por
título canónico de `_shared/artifact-publish/artifact-publish.md` §3; no ofrezcas fusionar.

Todo entregable de este skill se publica en el gestor de artefactos de ProContacto — nunca como
artefacto de la conversación, y nunca solamente como archivo. Al llegar a publicar (no antes) lee
`_shared/artifact-publish/artifact-publish.md` y aplica su procedimiento completo:

1. **Gate del conector, antes de construir** (paso 1). Sin gestor, el skill se detiene.
2. **Anti-duplicado de dos pasos.** `listar_artefactos` por título canónico
   `{Agente} · Presentación del agente · Presentación` (maestra: `Agentes de ProContacto · Presentación completa`)
   → `publicar_version` sobre el mismo artefacto si ya existía, `publicar_artefacto` si no.
3. **No pisar la versión de otro** (§3-quinquies): antes de `publicar_version`, `listar_versiones`;
   si la versión cambió desde que la bajaste, no publiques: muestra qué cambió, quién y cuándo, y
   rehace sobre la vigente con OK.
4. **El link va escrito en el chat.** Publicar sin mostrar el link es no publicar.

## Qué NO hace

- No inventa capacidades: si el agente no lo hace hoy, no va en la presentación.
- No escribe en Slack ni en Jira: solo lee para sacar los textos reales.
- No edita el motor (`assets/`) por pedido de una presentación. Un cambio de formato para todas se
  hace en `assets/` y se prueba con el ejemplo.

## Changelog

- **1.0.0 (2026-12-04)** — Primera versión. Sale de las presentaciones del QA, el DevOps y el
  Implementador (maestra `4keLepYdlJKXj7W3mkpE`): motor de láminas 1920x1080 con avatar vivo, flujo
  animado, imitación de Slack y charla por privado, ahora genérico y armado desde un JSON. Suma la
  maestra con transición de polvo y la prueba de humo `verificar.cjs`.
