# Especificación de una presentación de agente (`especificacion.json`)

⛔ `references/ejemplo.json` es un **ejemplo ficticio**: muestra la forma, no el contenido. No copies
de ahí textos, nombres, claves de Jira, horarios ni pasos. Todo sale de lo que hace el agente real.
Antes de publicar, busca en el HTML final las palabras «Ejemplo», «EJ-101» y «Persona del equipo»:
si aparece alguna que no elegiste vos, quedó un resto del ejemplo.

## Campos de primer nivel

| Campo | Obligatorio | Qué es |
|---|---|---|
| `agente` | sí | Nombre que va en el título grande. Ej. «Agente QA». |
| `nombre_slack` | no | Cómo aparece en Slack (ej. «QA Agent»). Si falta, se usa `agente`. |
| `descripcion` | sí | 1 o 2 oraciones: qué recibe, qué hace, qué entrega. Va en la portada. |
| `paleta` | no | Nombre (`turquesa`, `ambar`, `violeta`, `azul`, `rojo`, `verde`, `rosa`, `dorado`) o un color `#RRGGBB`. Todos los colores salen de ahí. Por defecto `turquesa`. |
| `avatar` | no | Ruta a la imagen del isotipo (png, jpg, webp o svg), relativa al JSON. Sin imagen se dibuja uno con las iniciales. |
| `persona` | no | `{"nombre": "...", "avatar": "ruta"}`: quien le escribe al agente en los ejemplos. |
| `ceja` | no | Texto chico sobre el título. Por defecto «ProContacto · Agentes». |
| `titulo` | no | Título de la pestaña. Por defecto «{agente} · ProContacto». |
| `laminas` | sí | Lista de láminas. La primera es siempre `portada`. |

Paletas de los agentes existentes: QA = `turquesa`, DevOps = `ambar`, Implementador = `violeta`.
Un agente nuevo usa una que no esté tomada.

## Tipos de lámina

| `tipo` | Para qué | Campos |
|---|---|---|
| `portada` | Qué es el agente y su flujo | `pasos` (2 a 6), `retorno` (opcional), `pie` |
| `slack` | Cómo se ve un mensaje real del agente | `ceja`, `titulo`, `mensajes`, `pie`, `avatar_en_lamina` (por defecto true) |
| `tarjetas` | Pasos o reglas sueltas en tarjetas | `ceja`, `titulo`, `columnas` (1 a 4), `tarjetas`, `pie` |
| `dm` | Qué se le puede pedir por mensaje directo | `ceja`, `titulo`, `pregunta`, `intro`, `pedidos`, `cierre`, `hora`, `pie` |

### `portada.pasos[]`

| Campo | Qué es |
|---|---|
| `etiqueta` | Palabra en mayúsculas: Entrada, Diseño, Ejecución, Veredicto… |
| `titulo` | 1 a 3 palabras. |
| `texto` | Una oración. |
| `logo` / `logos` | `jira`, `slack`, `bitbucket` o ruta a una imagen (por ejemplo, el avatar de otro agente). Hasta 2. |
| `destacado` | `true` en el paso central del agente (uno solo). |

`retorno`: `{"texto": "...", "desde": 4, "hasta": 2}` dibuja un lazo punteado entre dos pasos (números
de paso, base 1). Sirve para «tras un arreglo vuelve a probar», «si piden cambios rehace el plan».

### `slack.mensajes[]`

`{"autor": "agente" | "persona" | "<otro nombre>", "hora": "10:07", "bloques": [...]}`

| Bloque `tipo` | Campos | Se ve como |
|---|---|---|
| `texto` | `texto` | Párrafo normal |
| `titulo` | `texto` | Título en negrita grande |
| `nota` | `texto` | Línea gris chica (pie de mensaje, «⏱ tarda 20 min») |
| `chips` | `chips`: `[["texto", "color"], ...]` | Etiquetas de color |
| `tabla` | `columnas`, `anchos` (uno por columna), `filas` | Tabla de Slack |
| `botones` | `botones`: `[["texto", "primario" \| "peligro" \| "normal"], ...]` | Botones |
| `desplegable` | `titulo`, `texto`, `abierto` | Sección que se abre |
| `respuestas` | `n` | «N respuestas» del hilo |

Colores de chip: `verde`, `rojo`, `amarillo`, `azul`, `celeste`, `gris`, `violeta`.
Cualquier bloque con `"resaltar": true` es uno de los que el avatar mira e ilumina, de a uno cada
5 segundos. Marca 2 a 4 por lámina: lo que querés que el público mire.

### Marcas dentro de un texto

| Escribís | Sale |
|---|---|
| `**palabra**` | negrita |
| `` `texto` `` | código |
| `@[Nombre]` | mención de Slack |
| `[[AGENTS-123]]` | enlace azul subrayado |
| `{verde:PASS}` | chip de color dentro de una línea o celda |

### `dm.pedidos[]`

`{"titulo": "Testear una historia", "ejemplo": "revisá AGENTS-1283", "detalle": "Qué hace el agente."}`
Van de 3 a 7. El mensaje de la persona (`pregunta`) y la respuesta entran animados, como en Slack.

## Errores que corta el armador

El script sale con `ERROR en la especificación: …` y no escribe nada si: falta `agente`,
`descripcion` o `laminas`; la primera lámina no es `portada`; la portada tiene menos de 2 o más de 6
pasos; el `retorno` apunta a un paso que no existe; un color de chip, un estilo de botón o un tipo
de bloque no existe; una fila de tabla no tiene una celda por columna; una imagen no existe.
