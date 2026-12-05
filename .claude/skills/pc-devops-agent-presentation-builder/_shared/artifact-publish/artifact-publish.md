<!-- ⚠️ AUTO-COPIADO desde _shared/artifact-publish/ por sync.sh — NO EDITAR ACÁ. Edita el canónico y vuelve a correr sync.sh. -->

# Publicar y compartir entregables — el link es el entregable

> **Qué es esto.** La política de ProContacto para compartir entregables: **por link de artefacto,
> no por archivo**. Canónico en `_shared/artifact-publish/`; propagado por `sync.sh`.

## El principio

**Se comparte un link, no un archivo.** Un PDF que sale por mail se congela en el momento en que se
mandó: no se sabe quién lo tiene, en qué versión, ni cómo avisarle que cambió. Un link muestra
siempre lo último, deja rastro de quién lo abrió y se corrige sin volver a mandar nada.

Por eso el **archivo es la excepción que hay que justificar**, no el default. Cuando alguien pide
"mandámelo en PDF", casi siempre lo que quiere es *que la otra persona lo pueda ver* — y eso el link
lo resuelve mejor.

### Cómo se conversa (no es un no, es un mejor)

Nunca niegues el archivo. Ofrece el link primero, con el motivo en una línea, y si igual lo quieren,
dáselo:

> *"Te paso el link: muestra siempre la última versión, así que si corregimos algo no hay que
> reenviar nada. Si igual necesitas el PDF para adjuntar, dime y te lo genero."*

Motivos que sí mueven la aguja, en el lenguaje del que escucha:

- **No se desactualiza.** Lo que el cliente abre hoy y lo que abre en dos semanas es lo vigente.
- **Se corrige sin reenviar.** Un número mal en un PDF ya mandado no tiene arreglo; en el link, sí.
- **Deja rastro.** Se sabe que se compartió y qué versión se estaba viendo.
- **No pesa.** No hay adjuntos de 20 MB rebotando en la casilla del cliente.

## Gate del conector (bloqueante, y va primero)

**Antes de construir nada, comprobá que el conector del gestor responde.** Una llamada a
`listar_artefactos` alcanza: es de sólo lectura, no escribe nada y es la misma que después necesita
el anti-duplicado.

**Si el conector no está disponible, el skill se detiene ahí.** No construye el entregable "por las
dudas", no lo deja como artefacto de la conversación, no ofrece mandar el archivo en su lugar y no
promete publicarlo después. Le pide a la persona que active el conector y espera.

> *"Necesito el conector del gestor de artefactos de ProContacto para poder entregarte esto, y ahora
> mismo no está disponible. Actívalo en los conectores de tu sesión y seguimos — sin él puedo armarlo
> pero no puedo entregártelo de forma que quede versionado y compartible, y prefiero no dejarte un
> archivo suelto que mañana esté viejo."*

**Por qué el gate va antes de construir y no antes de publicar.** Si el chequeo queda para el final,
el trabajo ya está hecho y aparece la tentación de salvarlo por izquierda: *"te lo dejo acá en la
conversación y después lo subimos"*. Ese "después" no existe — la conversación siguiente arranca sin
memoria y el entregable ya se perdió. Frenar antes de gastar el trabajo es lo que hace que la regla
se cumpla sola.

La única salida sin conector es **no producir el entregable**. Si la persona insiste, se le explica
qué pierde (versionado, link estable, trazabilidad, que el equipo encuentre el original) y la decisión
queda registrada en el chat, pero el skill no publica en ningún otro lado.

## El original es HTML, siempre — aunque el entregable final sea otro formato

**Todo entregable se construye como HTML y se publica en el gestor. El `.docx`, el `.xlsx`, el
`.pdf`, el `.pptx` o el texto plano se exportan *después*, desde el chat, a pedido.** No hay
entregables que "nacen" en otro formato.

Esto vale también para las piezas que históricamente salían directo en su formato final — el SOW,
el ADR, el caso de éxito, el diccionario de datos, el Atlas renderizado. El razonamiento es el mismo
que sostiene al motor de decks: **un solo original del que salen todos los formatos**.

| | El HTML publicado | El archivo exportado |
|---|---|---|
| Qué es | El entregable | Una copia, congelada en el momento en que se generó |
| Corregirlo | Nueva versión, misma URL, sin avisar a nadie | Hay que regenerarlo y reenviarlo |
| Quién lo encuentra | Cualquiera con el link, siempre lo último | Sólo quien lo tenga en su casilla |

**Cómo se ofrece el formato.** Una vez publicado, se muestra el link y se ofrece la exportación en el
chat, nunca dentro del artefacto (ver "Exportar exige haber publicado"). El pedido explícito de un
formato no reemplaza la publicación: se publica igual y después se exporta. Que alguien pida "pásamelo
en Word" es un pedido de *archivo*, no un permiso para saltear el original.

## Un solo destino: el gestor

**El entregable vive únicamente en el gestor de ProContacto.** No se publica como artefacto de la
conversación: no hay copia local, no hay dos versiones del mismo documento, no hay ambigüedad sobre
cuál es la real.

La secuencia es:

0. **Se comprueba el conector** (gate de arriba). Sin gestor no se arranca.
1. **Se construye y se verifica localmente** — sin publicar nada. La verificación del motor (tokens
   del DS, nada que desborde, cero errores de consola) corre acá.
2. **Recién cuando pasa la verificación, se publica** en el gestor — siempre precedido por la
   búsqueda anti-duplicado (`listar_artefactos` → `publicar_version` si ya existía, `publicar_artefacto`
   si no). Ese es el entregable.
3. **Se muestra el link en el chat** y se cierra con el widget. Sin eso el paso 2 es invisible.

   El link va **escrito en el texto** —un widget no se cita ni se busca en el historial— y además
   el mensaje **termina** con `assets/link-publicado.html` por `mcp__visualize__show_widget`.
   **Después de ese widget no va texto**: es lo último de la respuesta. Si tienes algo más que
   decir, va antes.
4. **Cada modificación es una versión nueva** sobre la misma URL (`publicar_version`, con un
   `message` que diga qué cambió). El link compartido nunca cambia. Antes de cada una, la versión
   vigente tiene que seguir siendo la que bajaste (§3-quinquies): si alguien publicó en el medio, no
   se publica.

**No se publican borradores.** Cada versión del gestor tiene que significar algo — un cambio real,
acordado — no un ajuste a mitad de camino. Si algo está por corregirse, corrígelo antes: el gestor
versiona, y esa v1 con un defecto queda en el historial para siempre.

## Cómo se garantiza (una regla escrita no alcanza)

Todo lo de arriba es una intención. Una intención se saltea sin querer: alcanza con que el usuario
pida "muéstramelo" y el skill renderice el HTML donde le quede más a mano. Lo que hace que el
entregable **llegue siempre** al gestor no es recordarlo, son cuatro barreras que lo vuelven el
camino más corto.

### 1 · No existe otro camino para mostrarlo

**Un entregable no se renderiza nunca como artefacto de la conversación.** No es una preferencia: es
que `publicar_artefacto` es *el paso de mostrar*. Si no se publica, no hay nada que ver.

Esto convierte la regla en una imposibilidad práctica en vez de un recordatorio. Los skills no
ofrecen "¿lo quieres acá o en el gestor?" — esa pregunta reabre la puerta que estamos cerrando.

> **La excepción son las pantallas de trabajo del chat.** No son entregables: van por
> `mcp__visualize__show_widget` y no se publican en ningún lado. Entran acá dos casos:
>
> 1. **Los widgets de interacción** del propio flujo — elegir carpeta, confirmar una escritura,
>    exportar, ajustar.
> 2. **Los paneles y tableros que el skill declara explícitamente que van por
>    `mcp__visualize__show_widget`.** Varios skills operativos lo dicen en su `description` o en sus
>    reglas duras (por ejemplo `pc-sales-sf-contract-signature-orchestrator`: *"Panel via
>    `mcp__visualize__show_widget` (nunca `create_artifact`)"*). **Esa instrucción manda**: el panel
>    se muestra en el chat y no pasa por el gestor. Un skill así no tiene que invocar esta política
>    ni pasar por `pc-meta-artifact-publisher` — y si alguien se lo sugiere en medio de la corrida,
>    lo correcto es seguir con el widget.
>
> **Cómo distinguirlos cuando el skill no lo dice.** Pregúntate para quién es y cuánto vive. Si es
> una vista del estado de HOY para que alguien decida algo ahora (pipeline, hallazgos, checklist de
> revisión), es pantalla de trabajo: se muere con la conversación y versionarla no significa nada.
> Si es algo que alguien va a volver a abrir, compartir o corregir más adelante (propuesta, SOW,
> wireframes, diagrama, documento, deck, informe), es entregable y va al gestor. Ante una duda real,
> pregúntale al usuario en una línea — no publiques un panel "por las dudas": ensucia el listado que
> usa el anti-duplicado del paso 3.

### 2 · Lo que el usuario quiere pasa por acá

Exportar a PDF, subir a Drive y compartir el link **exigen que el artefacto ya exista en el gestor**.
No hay que convencer a nadie: quien quiere el PDF publica, porque es el paso previo. La regla se
sostiene sola porque está montada sobre lo que la persona ya venía a buscar.

### 3 · Antes de publicar, buscar siempre (anti-duplicado)

**Éste es el agujero por donde se escapan las actualizaciones.** Una conversación nueva no sabe que
el entregable ya existe, lo publica de cero, y el link que el cliente tiene en el mail queda
congelado para siempre en la v1 sin que nadie se entere. No falla ruidosamente: falla en silencio.

Por eso **publicar es siempre un dos pasos**, nunca uno:

1. `listar_artefactos` y buscar por **título canónico** (ver abajo).
2. **¿Apareció?** → `publicar_version` con `id` y un `message` que diga qué cambió, después de
   comprobar que nadie publicó otra versión desde la que bajaste (§3-quinquies).
   **¿No apareció?** → `publicar_artefacto`, y anota el `id` que devuelve.

Nunca llames a `publicar_artefacto` sin haber corrido el paso 1, aunque estés seguro de que es nuevo.
El costo de buscar de más es una llamada; el de publicar duplicado es un cliente mirando una versión
vieja.

#### Título canónico (de esto depende que el paso 1 encuentre algo)

```
{Cliente} · {Entregable} · {Tipo}
```

Por ejemplo: `Tiendas del Sol · SOW CG Cloud · Documento`.

**Sin versión y sin fecha en el título.** Un título como `… - SOW CG Cloud - v1` rompe las dos cosas
a la vez: la búsqueda del paso 1 no matchea cuando toca la v2, y contradice el modelo —la versión
vive *adentro* del artefacto, con su historial, no en el nombre. Si ves un artefacto viejo con `v1`
en el título, corrígelo al publicar la versión siguiente.

### 3-ter · Único por proyecto, y qué hacer si ya hay más de uno

Buscar por título (§3) no alcanza: un título apenas distinto, o un artefacto «sin asignar» o sin
tipo, y la búsqueda no lo encuentra; se publica uno segundo y nadie lo nota. Para lo que **tiene que
ser uno solo por proyecto** (el RACI, el organigrama, el control de cambios, el pendientes del
cliente…) se agrega una búsqueda más ancha y una salida cuando ya hay más de uno.

**Primero, decide si el tuyo es único.** Cada skill productor lo declara en su sección de
publicación con la línea `Único por proyecto: sí` o `Único por proyecto: no`. Si tu skill no la
tiene, usa el valor por defecto de tu tipo en `tipos.json` (`porProyecto`: `uno` o `varios`); el del
skill manda sobre el del tipo, porque `informe`, `otro` y `deck` son demasiado genéricos para decidirlo.

| Tu artefacto es… | Qué haces |
|---|---|
| **Único por proyecto** (`sí` / `uno`) | Corre la búsqueda ancha de abajo y sigue lo que indique el conteo |
| **Puede haber varios** (`no` / `varios`: diagramas de proceso, minutas, órdenes de cambio…) | Basta el §3 (título canónico); no ofrezcas fusionar nada |
| **No sabes cuál es** | Trátalo como único, dilo en tu respuesta y pregunta; ofrecer una fusión que la persona rechaza cuesta menos que dejar un duplicado |

**La búsqueda ancha** (solo si es único):

1. `listar_artefactos` con `workspace` = el del proyecto (o `sin asignar` si el artefacto no es de un
   proyecto: es de un cliente, de una persona o interno) y `tipo` = el tuyo, **sin** filtrar por título.
2. `listar_artefactos` con `buscar` = el cliente y las palabras del entregable (acepta cualquier
   orden y no distingue acentos), **sin** filtrar workspace: así aparecen los «sin asignar» y los sin tipo.
3. Quédate con los que son claramente el mismo entregable del mismo proyecto. Descarta los dados de
   baja (`[BAJA]`), los del workspace «Ejemplos y plantillas», los que empiezan con `EJEMPLO` o
   `Plantilla`.
4. Cuenta lo que quedó y sigue la tabla:

| Conteo | Qué haces |
|---|---|
| **0** | `publicar_artefacto` |
| **1** | `publicar_version` sobre ese |
| **2 o más** | Es un duplicado: ofrece fusionar (abajo). Nunca publiques un tercero |

**Si hay más de uno, ofrece fusionar y archivar** — no lo dejes pasar ni lo resuelvas en silencio:

1. **Muéstralos en una tabla**: título, dueño, versión, vistas, workspace y carpeta, con quién está
   compartido (interno, público con contraseña o el cliente) y última actualización.
2. **Propón cuál queda** («el vigente»): el que el cliente ya tiene (público o compartido con él); si
   ninguno, el de más versiones; si empatan, el más reciente. La persona puede elegir otro.
3. **Arma la fusión sin publicar nada**: lo que el otro tiene y al vigente le falta, sección por
   sección. Si los dos dicen cosas distintas sobre un mismo dato, ese dato es un **pendiente que nombra
   los dos artefactos**: no elijas uno en silencio. Si el artefacto se arma desde datos (JSON), fusiona
   los datos de cada uno (con el `extraer` de su motor) y vuelve a armarlo; no mezcles HTML a mano.
4. **Muestra qué pasa y qué queda antes de pedir nada**: fusionar mueve contenido de un artefacto a
   otro, así que la persona ve lo que se suma, lo que queda como pendiente y cómo termina cada
   artefacto. Después **pide un solo OK**, con cuatro cosas dichas: cuál queda, qué se le suma, cuál
   se archiva y qué links dejan de abrir.
5. **Con el OK**: `publicar_version` sobre el vigente, con un `message` del estilo
   `Fusión con «{título}» ({id})`; comprueba con `obtener_artefacto` que quedó; recién después,
   `dar_de_baja_artefacto` de cada sobrante. **Solo sobre los sobrantes, nunca sobre el vigente**:
   antes de cada llamada compara el `id` con el del vigente.
6. **Informa**: el link del vigente, qué se archivó y cómo se deshace (`reactivar_artefacto`).

Cuidados que no se negocian:

- **Dar de baja apaga el link para todos** (responde 410). Si el sobrante lo tiene el cliente o está
  público, dilo en el OK del paso 4 y ofrece la alternativa: dejarlo y avisar al dueño.
- **Sin OK no se fusiona ni se archiva.** Si la persona no acepta la fusión, sigue con tu publicación
  normal sobre el vigente (con el OK de publicación que tu skill ya pide) y deja el aviso del
  duplicado escrito en tu respuesta, con el link de cada uno.
- **Sin permiso no se fuerza.** Solo puede versionar quien edita y dar de baja el dueño, un admin del
  workspace o un superadmin. Si el sobrante es de otra persona, nómbrala y deja la fusión como
  pendiente suyo. Si lo que no puedes editar es el **vigente** (el que ya tiene el cliente), no
  publiques nada sobre otro artefacto: nombra a su dueño, deja escritos los dos links y la fusión
  como pendiente de esa persona o de un admin del workspace.
- **Nunca fusiones proyectos distintos** aunque el título coincida. Ante la duda, pregunta.

### 3-quater · La zona del equipo de un portal con clientes reales (provisorio)

**Un portal es un solo artefacto.** Dos artefactos del mismo portal en el mismo workspace (uno «interno» y otro para el cliente) confunden la búsqueda y a quien trabaja con ellos: **no se crea una fuente interna aparte**
(si ya existe una, se da de baja con `dar_de_baja_artefacto`, que se puede reactivar). Se publica **el HTML completo**, el de `armar` sin `--publico`, y cada versión parte de ese mismo artefacto (`extraer`). **Antes de cada `publicar_version` rige §3-quinquies** (no pisar la versión de otro): se vuelve a consultar la versión y, si cambió, se muestra qué, quién y cuándo, y se rehace sobre la vigente con OK.

El portal de soporte lleva una zona que no es para el cliente (quién lleva cada ticket, Jira, las notas internas), entre los marcadores de zona del equipo. El gestor todavía **no** la quita del enlace externo (el PR #63 de
`procontacto-artifacts`, «Zonas del equipo», sigue abierto). Mientras tanto la oculta **el propio portal con un script** (`_shared/portal-engine/assets/portal-equipo.js`):

- **Cómo distingue al externo:** el gestor le fuerza el aislamiento (sandbox) al iframe de quien entra por el enlace externo, y su origen queda en `null`; el equipo lo ve con el origen del gestor. Un archivo abierto del disco cuenta como del equipo.
- **Ante la duda, se oculta:** la zona empieza oculta por CSS y solo se muestra si el script confirma que quien mira es del equipo. Si el script no corre, no se ve.
- **Para el externo, quita del DOM** la zona y sus bloques de datos.
- ⛔ **No protege nada.** Es un ocultamiento de pantalla: el HTML que recibe el navegador sigue llevando la zona, y quien abra «ver código fuente» o el inspector la lee. Ariel lo decidió así el 3-dic para los portales de
  clientes. **No pongas en la zona del equipo nada que no puedas dejar a la vista de quien tenga la contraseña.**
- **Se saca cuando el gestor corte las zonas en el servidor** (#63): el script y esta sección desaparecen, y el portal sigue siendo un solo artefacto.
- `armar --publico` (y `cortar`) siguen existiendo para quien quiera una vista sin la zona, pero **no son el camino de publicación**: lo que se publica es el HTML completo.

### 3-quinquies · No pisar la versión de otro

`publicar_version` no comprueba nada: suma la versión que le mandas sobre la que haya. Si entre que bajaste el artefacto y publicas alguien más publicó (otra persona, otra conversación, el
cliente desde el portal), tu versión parte de una vieja y **borra lo suyo sin aviso**: queda en el historial, pero el link muestra lo tuyo y nadie se entera. Vale para **todo** `publicar_version`:
el de un skill productor, el de un operador, el de una fusión (§3-ter), el de un portal (§3-quater).

1. **Al bajar, anota la versión base.** La que bajaste con `obtener_artefacto` (o la que te dio `listar_artefactos`, `vN/M`): el número de la **activa** y el de la **última** (`M`). Si
   partes de un artefacto que no bajaste en esta conversación (lo armaste de cero sobre uno existente), la base es la que había al empezar: anótala antes de construir.
2. **Justo antes de cada `publicar_version`, vuelve a consultarla** con `listar_versiones` (o `obtener_artefacto` sin `version`). Justo antes quiere decir después del OK de la persona y de la
   verificación local, sin nada en el medio: no sirve la consulta del principio de la conversación.
3. **¿La activa y la última siguen siendo las de la base?** → publica. Con lo que devuelve `publicar_version`, **la base pasa a ser tu versión**: así el paso siguiente de la misma corrida
   (una segunda corrección sobre la misma corrida) no se frena contra lo tuyo.
4. **¿Cambiaron?** → **no publiques.** Muéstrale a la persona, antes de pedir nada:
   - **quién** publicó cada versión nueva (`editor`), **cuándo** y con qué `message`;
   - **qué cambió** entre la base y la vigente: baja las dos (`obtener_artefacto` con `version`) y compáralas. Si el artefacto se arma desde datos, compara el JSON de su motor
     (`extraer`) campo por campo; si no, las secciones que difieren. No alcanza con el `message`.
   - **si choca con lo tuyo**: los datos que los dos tocaron.
5. **Rehaz tu cambio sobre la vigente**, nunca sobre la base: vuelve a bajarla, vuelve a aplicar lo tuyo (con el motor, los mismos comandos) y muestra el resultado. Donde los dos cambiaron el
   **mismo dato**, no elijas en silencio: pregunta cuál vale. Con el **OK** de la persona, la vigente pasa a ser la base y vuelves al paso 2.

Lo que no se hace:

- Publicar sobre la vigente lo que armaste sobre la base, aunque el cambio del otro «parezca chico».
- `volver_a_version` para deshacer lo del otro. Restaurar también es publicar: lleva el mismo chequeo.
- Seguir sin la consulta del paso 2 porque «nadie más lo toca». Los portales los toca el cliente; el espacio operativo, el equipo entero.

**Si el gestor no responde** en el paso 2, no publiques: dilo y deja el cambio armado para reintentar. **Si la persona no da el OK** del paso 5, no se publica nada y lo armado queda escrito en
la respuesta.

**Lo que queda abierto.** Entre la consulta del paso 2 y la publicación pasan segundos, y en esa ventana otro todavía puede publicar. La cierra el gestor cuando `publicar_version` acepte una
versión base y conteste con conflicto si cambió (T-0294). Cuando exista, se pasa siempre, y un conflicto se trata igual que el paso 4. La consulta del paso 2 se sigue haciendo: es la que le
muestra a la persona qué cambió antes de pedirle nada.

Los envíos del cliente desde un artefacto completable ya tienen esto en el gestor (`guardar` con `base`, §4-ter); esta regla es la del equipo que versiona el documento.

### 3-bis · Dónde se publica: el workspace del proyecto y la carpeta de su fase

La convención está escrita en `delivery/pc-delivery-sf-project-builder/references/gestor-workspace.md`:
**un workspace por proyecto** (su nombre es exactamente `Project__c.Name`) y **una carpeta por
fase**. Lo que faltaba es que el que publica la use: hasta hoy ningún productor pasaba `workspace`
ni `carpeta`, así que todo caía en «Sin asignar» y el PM no tenía forma de ver qué se generó para su
proyecto sin leer títulos.

Al llamar a `publicar_artefacto`:

- **`workspace`** = el nombre del proyecto. Si el entregable es de un proyecto y ese workspace no
  existe, **no se inventa**: se publica sin workspace y se avisa en el chat («no encontré el
  workspace de *X*; quedó en Sin asignar»). Crear workspaces es de un superadmin.
- **`carpeta`** = la que `tipos.json` (acá al lado) le asigna al tipo del `pc-artefacto`. Es el
  mismo vocabulario de §4-bis, como dato. Dos casos sin carpeta fija:
  - `atlas` va a la **raíz** del workspace: no se pasa `carpeta`.
  - `deck`, `informe` y `otro` no tienen fase propia: se pasa la de la fase en la que se está
    trabajando si es obvia (una presentación de kickoff → `01 · Sprint 0 – Diseño`), y si no, ninguna.
  - Un `cronograma` de Sprint 0 va a `01 · Sprint 0 – Diseño`; el de ejecución, a `02 · Gobierno`.
- La carpeta **no se crea al vuelo**: si no existe, el gestor falla y lista las que hay. Se publica
  sin carpeta y se avisa.
- `publicar_version` no lleva ubicación: la versión vive donde ya está el artefacto.

**El tipo no se pasa como parámetro**: el gestor lo lee del `<meta name="pc-artefacto">` del HTML
desde el PR que acompaña a éste en `procontacto-artifacts`, y con él filtra y agrupa por tipo de
documento. Por eso el meta de §4-bis **no puede quedar vacío al publicar**.

### 4 · El `id` tiene que sobrevivir a la conversación

El `id` se pierde al cerrar el chat, y la conversación que retome el entregable dentro de un mes
necesita encontrarlo. Va en dos lugares, siempre:

- **En el HTML**, dentro del comentario de trazabilidad (`__DECK_TRACE__` / `__DOC_TRACE__` /
  `__WF_TRACE__`): `gestor-id: {id}`. Viaja con el archivo y sobrevive a la copia de Drive.
- **En el registro** (`_shared/artifact-linkage/`): en Salesforce como
  `Project_Asset__c(Type__c='ProContactoArtifactId', Value__c=<el uuid en crudo>)` —el tipo existe
  justamente para esto—, o como issue `Artifact` en Jira. Es lo que hace que el entregable sea
  encontrable desde el deal o el proyecto, no sólo desde el chat donde nació.

  > `Value__c` va **sin** la URL: sólo el uuid de `https://artifacts.procontacto.com.mx/a/{uuid}`.
  > `Link__c` es fórmula y `Name` auto-number → nunca se escriben.
  >
  > Y **siempre con `Description__c`** (≤255): bajo `ProContactoArtifactId` entra cualquier
  > entregable —propuesta, ERD, informe, wireframes—, así que sin descripción dos assets de la misma
  > Opp son indistinguibles. Reusa el título canónico: `{Cliente} · {Entregable} · {Tipo}` ya dice de
  > qué documento se trata.

### 4-bis · El HTML dice qué tipo de documento es

El `gestor-id` del punto anterior vive en un comentario. Un comentario lo lee una persona;
un agente tiene que parsear texto para encontrarlo. Y el tipo de documento no está en ninguna
parte: hoy la única pista es el título, y los títulos varían.

Por eso, además del comentario, **en el `<head>` van dos `meta`**:

```html
<meta name="pc-artefacto" content="ddd">
<meta name="pc-gestor-id" content="7A3shoUZVaOj5F4D6L29">
```

Se leen con `document.querySelector('meta[name="pc-artefacto"]').content`, sin parsear nada.
El `gestor-id` es el mismo dato del comentario, no uno nuevo: el comentario se queda porque
sobrevive a la copia de Drive, donde el `head` puede perderse.

#### Los dos `meta` no se completan en el mismo momento

Es la confusión que dejó a dieciséis skills sin estamparlos. **Son dos datos con tiempos
distintos:**

- **`pc-artefacto` se sabe antes de publicar.** El tipo depende de qué documento estás armando, no
  del gestor. **Va lleno desde el primer armado, siempre.** No hay ningún caso en que corresponda
  dejarlo vacío: si el documento no entra en ningún tipo, va `otro` y se avisa.
- **`pc-gestor-id` sólo existe después de publicar.** Va `content=""` en el primer armado y se
  completa después, en el mismo paso en que se anota el `gestor-id` del trace: o con una versión
  inmediata sobre el `id` recién devuelto, o en la siguiente que se publique.

#### Cómo lo estampa tu skill

**Si usas un motor** (`doc-engine`, `deck-engine`, `wireframe-engine`, o el shell de diagramas),
ya está resuelto: el shell trae los dos `meta` y sólo hay que rellenar los tokens
(`__DOC_TIPO__`, `__DECK_TIPO__`, `__DIAGRAM_TIPO__` y sus `_GESTOR_ID_`).

**Si armas el HTML por tu cuenta**, los dos `meta` van **en el `<head>`, junto al `<title>`**, y
los escribes a mano:

```html
<meta name="pc-artefacto" content="ddd">
<meta name="pc-gestor-id" content="">
```

**Tu tipo no se elige en cada corrida**: está en la tabla de abajo, en la columna de quién lo
produce. Busca el nombre de tu skill ahí y usa esa clave. Si tu skill no figura, el tipo es `otro`
y hay que sumarlo a la tabla — no inventes una clave nueva en el HTML, porque el gestor filtra por
estos valores y una clave inventada hace que el artefacto no aparezca en ninguna vista.

> **Por qué importa más desde octubre de 2026:** el gestor **filtra y agrupa por este valor**. Un
> artefacto sin `pc-artefacto` no sale en la vista "qué se generó para este proyecto, por tipo" —
> existe, pero es invisible ahí.

#### El vocabulario de `pc-artefacto`

**La lista vive en `tipos.json`, acá al lado** — no en este documento. Ahí está cada clave con su
nombre, la carpeta de fase donde se publica (§3-bis), **si es único por proyecto** (`porProyecto`,
§3-ter) y **qué skills la producen**. El archivo viaja
en el bundle de los 23 productores, así que lo tienes a mano sin salir de tu skill.

```bash
# tu tipo, buscando tu skill en la columna de productores
python3 -c "import json;d=json.load(open('_shared/artifact-publish/tipos.json'));\
print([t['clave'] for t in d['tipos'] if 'TU-SKILL' in t['productores']])"
```

Son 22 claves. Las 16 de la ruta de artefactos de un proyecto (`sow-comercial`, `sow-refinado`,
`atlas`, `ddd`, `erd`, `as-is`, `to-be`, `estados`, `arquitectura`, `secuencia`, `cronograma`,
`interfaces`, `wireframes`, `adr`, `historias`, `permisos`) y 6 para lo que se publica fuera de
ella (`deck`, `propuesta`, `informe`, `caso-exito`, `plan-agente`, `otro`).

**Un valor que no esté en `tipos.json` no se inventa**: se usa `otro` y se avisa, así el
vocabulario crece a propósito y no por deriva.

⛔ **Y no copies la tabla acá.** Hasta el 19-oct-2026 este documento repetía la lista, y las dos
copias ya se habían desincronizado: a una le faltaban los productores de `informe`, a la otra los
de `deck` y `propuesta`. Es la misma falla que publicó links rotos durante meses — una lista
duplicada que nadie actualiza en los dos lados. `tipos.json` es el dato; esto es la doctrina.

> El gestor tiene su propio espejo en `app/tipos.py` (`procontacto-artifacts`), con un test que
> falla si las claves se desalinean. Ese par está protegido; **este documento no**, y por eso no
> repite la lista.

> **El tipo clasifica, no desempata.** Dos artefactos del mismo tipo para el mismo proyecto
> siguen siendo ambiguos: si hay un "Diccionario de Datos preliminar" y un "Diccionario de
> Datos · Cliente", el `meta` va a decir `ddd` en los dos. Eso no se arregla con metadatos, se
> arregla no creando el segundo: el anti-duplicado del punto 1 existe para que la corrección
> sea una **versión nueva sobre el mismo id**, no un artefacto aparte.

### 4-ter · Si el entregable es completable (y si recibe archivos)

Un entregable **completable** es el que completa quien lo recibe (un formulario, un relevamiento, un portal donde el cliente reporta): lo completado queda en el gestor, versionado,
y no en el navegador de quien lo llenó. Es la primera escritura que acepta el enlace público. La fuente de verdad es el gestor (`procontacto-artifacts`, `docs/completables-y-comentarios.md`,
«Artefactos completables» y «Archivos adjuntos»); lo de acá es lo que un skill tiene que cumplir al armar el HTML.

**Las dos marcas, en el `<head>`.** Valen **por estar**: el gestor no lee `content`, así que `content="0"` **no** las apaga. Para que un artefacto no sea completable, no se pone la marca.
`name` va como primer atributo y la marca tiene que estar en los primeros 64 KiB del HTML, arriba de cualquier `<style>` grande o fuente embebida.

| Marca | Cuándo | Qué hace |
|---|---|---|
| `<meta name="pc-completable" content="1">` | El artefacto se completa en el gestor | Sin ella el POST da 409. Con ella, el visor carga el puente de respuestas y quien lo publicó queda siguiendo lo que se guarda |
| `<meta name="pc-adjuntos" content="1">` | Además, el formulario recibe **archivos** | Sin ella la subida da 409. Exige `pc-completable`. Es opt-in por artefacto |

**El puente con el visor.** El artefacto nunca le habla a la API: le habla al visor con `postMessage`, y valida `event.source === parent`. Fuera del gestor no hay guardado ni subida: se degrada.

- **Leer lo guardado al cargar:** `JSON.parse(document.getElementById("pc-respuestas")?.textContent || "null")` → `{version, guardado, nombre, datos, adjuntos}`. Si no hay nada guardado, el nodo no existe.
- **Guardar:** `parent.postMessage({pc: "respuestas", accion: "guardar", datos, nombre, base}, "*")`; contesta `{accion: "resultado", ok, version, error, conflicto, actual}`. `base` es la versión de la que partiste:
  si alguien guardó en el medio vuelve `ok: false, conflicto: true` y **lo tuyo no se guardó**; se muestra el `error` tal cual y no se borra lo que la persona escribió. Cada `data-campo` es una
  clave en minúsculas (dígitos, `-` y `_`, hasta 64) y su valor es **texto, booleano, número, lista de textos o `null`**: nunca marcado.
- **Historial dentro del artefacto:** `{pc: "respuestas", accion: "historial"}` y `{pc: "respuestas", accion: "version", n}`.
- **Un envío por formulario (delta).** Cuando varias personas completan a la vez (un portal de tickets), cada formulario guarda **solo lo suyo** y reintenta una vez sobre la versión vigente si hay conflicto:
  así nadie pisa a nadie. Lo usan los portales del motor (`_shared/portal-engine`, «Los envíos del cliente»).

**Archivos adjuntos.** Con `pc-adjuntos`, cada campo de archivos va en un **contenedor** con `data-campo` y `data-pc-archivos` (no en el `<input type="file">`: a ése no se le puede asignar un valor).
Se suben **de a uno** por el visor: `parent.postMessage({pc: "respuestas", accion: "adjuntar", pedido, campo, nombre, datos: arrayBuffer}, "*", [arrayBuffer])`. El visor contesta
`{accion: "progreso", pedido, enviados, total}` mientras sube y al final `{accion: "adjunto", pedido, ok, adjunto: {ref, id, nombre, mime, bytes}, error}`. La `ref` (`pc-adj:<id>`) va a **la lista** del campo y se
guarda con `guardar` como cualquier valor; quitar un archivo es sacar su ref y guardar. Al cargar, `pc-respuestas.adjuntos` da `{id: {nombre, mime, bytes}}` de cada ref.

- **Topes del gestor:** 5 referencias por campo y 30 distintas por versión; 10 MiB por archivo; 200 MiB y 500 archivos por artefacto; 20 subidas por minuto por persona; el guardado entero, 256 KiB. El gestor
  rechaza por los bytes los tipos peligrosos (un SVG, Office con macros o con contraseña). **Sin antivirus.**
- **Lo que ve cada uno:** el artefacto y las lecturas públicas ven **nombre, tipo y tamaño** (nunca una URL, ni huella, ni ruta). Las rutas del equipo devuelven además la huella (`sha256`).
  **Bajar un archivo es de una persona del equipo**, desde «Ver respuestas»; el artefacto no ofrece bajar nada.
- ⛔ **Un skill no puede prometer que el agente «lee el PDF que subió el cliente».** El agente (`obtener_respuestas`) recibe solo la metadata de cada archivo. Lo que el skill guarda en su documento es
  esa metadata (`{ref, nombre, mime, bytes}`), y el texto dice que el archivo lo baja una persona del equipo. Nunca se guarda la `ref` como si fuera un link.

### 5 · El caso ad-hoc también tiene dueño

Las cuatro barreras de arriba viven **dentro de los skills productores**. Queda un hueco: un HTML
armado en una conversación que no invocó ninguno de ellos — un informe puntual, una tabla que
alguien pidió ver, un documento improvisado. Ahí no hay skill que lea esta política, y un skill no
puede activarse por *ausencia* de disparadores.

Ese hueco lo cierran dos piezas, en este orden:

- **El hook de `SessionStart` del grupo `router`** (`_hooks/router/session-start.sh`) inyecta la
  regla corta en cada sesión de la flota. Es lo único que corre siempre, sin que nadie lo invoque.
- **`pc-meta-artifact-publisher`** es el destino: recibe el HTML, lo envuelve como documento
  completo, corre el dos pasos, muestra el link y ofrece el gate de vinculación.

Si estás en un skill productor, no lo llames: ya tienes la política adentro.

### Checklist de cierre

Antes de dar el entregable por entregado:

- [ ] El conector del gestor se comprobó **antes de construir**, no al final.
- [ ] El original es **HTML**. Si el usuario pidió `.docx`/`.xlsx`/`.pdf`/texto, ese archivo se
      exportó **después** de publicar, y el HTML sigue siendo el entregable.
- [ ] Corrió `listar_artefactos` **antes** de publicar.
- [ ] Si el artefacto es único por proyecto (§3-ter): corrió la búsqueda ancha y, si había más de
      uno, **ofreció fusionar y archivar** en vez de publicar otro.
- [ ] Está en el gestor, y **no** hay una copia del mismo entregable como artefacto de conversación.
- [ ] El título es el canónico, sin `v1` ni fecha.
- [ ] Se publicó en el **workspace del proyecto** y en la **carpeta de su fase** (§3-bis), o se avisó por qué no.
- [ ] El `<meta name="pc-artefacto">` tiene un valor de `tipos.json`, no vacío.
- [ ] El link del gestor está **escrito en el chat** (publicar sin mostrar el link es no publicar).
- [ ] El `id` quedó en el trace del HTML y en el registro (`Project_Asset__c` / issue `Artifact`).
- [ ] El asset de SF tiene `Type__c='ProContactoArtifactId'`, `Value__c` = uuid en crudo y
      `Description__c` con qué documento es.
- [ ] Si hubo correcciones después de publicar, cada una es una `publicar_version` con su `message`.
- [ ] Antes de cada `publicar_version` se volvió a consultar la versión (§3-quinquies) y era la que se bajó; si no, se mostró qué cambió, quién y cuándo, y se rehízo sobre la vigente con OK.
- [ ] Si es un portal con clientes reales (§3-quater): es **un solo artefacto**, publicado completo; la zona del equipo la oculta `portal-equipo.js` para externos (provisorio, no protege nada), y no hay una «fuente interna» aparte.
- [ ] Si el entregable es completable (§4-ter): `pc-completable` está **solo si** se completa (nunca `content="0"`), arriba en el `<head>`; si recibe archivos, `pc-adjuntos` y el contenedor `data-pc-archivos`, y el texto no promete que el agente lee los archivos.

### Qué cambia respecto de publicar en Cowork

- **Un solo empaquetado.** El gestor **no tiene CSP** (verificado 4-ago-2026), así que la tipografía
  de marca va por `<link>` a Google Fonts en vez de embebida como data URI: **110 KB menos** por
  entregable. La versión con fuente embebida queda sólo para la copia offline de Drive.
- **Documento completo, siempre.** `<!DOCTYPE html>`, `<html>`, `<head>`, `<body>`. Los shells del
  motor son fragmentos pensados para el host de Cowork: hay que envolverlos.
- **Cuesta tokens.** El HTML viaja en línea, así que publicar un deck son unos 13k. Es la razón por
  la que no se publican borradores: no es sólo prolijidad, es costo real.

> **El artefacto de Cowork no desaparece del todo**: sigue siendo el canal de los **widgets** del
> chat y de vistas de trabajo efímeras. Lo que ya no hace es alojar entregables.

## Los dos destinos, y por qué no compiten

| | Gestor de ProContacto | Artefacto de Claude |
|---|---|---|
| URL | `https://artifacts.procontacto.com.mx/a/{id}` | `claude.ai/…/artifact/{uuid}` |
| Para qué | **Todos los entregables** | Sólo widgets del chat y vistas efímeras |
| Versionado | Sí — misma URL, historial, se puede volver atrás | No |
| Acceso | Google de ProContacto, o palabra clave para externos (ver abajo) | Privado del usuario |
| Trazabilidad | El `id` es el identificador del entregable | No sirve como registro |

**Regla:** **todo entregable va al gestor de ProContacto, y sólo ahí.**

## El modelo de acceso

Al abrir el link pueden pasar dos cosas, según quién sea:

- **Alguien de ProContacto** → entra con su cuenta de Google. Después el permiso puede ser de
  **lectura** o de **lectura y escritura**, o no tener permiso.
- **Alguien externo (el cliente)** → entra con la **palabra clave** que se le compartió aparte.

> ⚠️ **Estado real a 4-ago-2026: el camino del cliente todavía no funciona.** La pantalla de login
> ofrece **sólo Google, restringido a `@procontacto.com.mx`**, y **no tiene ningún campo para la
> palabra clave** — verificado publicando un artefacto con `password` y revisando el HTML servido: no
> hay un solo `<input>`. El parámetro se acepta y el artefacto queda privado, pero el externo no
> tiene cómo usarla.
>
> **Consecuencia para los skills:** con un cliente externo, **no prometas que el link le va a abrir**.
> Compártelo hacia adentro de ProContacto sin problema, y para afuera genera el archivo hasta que el
> ingreso por palabra clave esté disponible. Cuando lo esté, esta sección se actualiza y el archivo
> vuelve a ser la excepción también para clientes.

## Exportar exige haber publicado (regla dura)

**El botón de exportar a PDF o a cualquier otro formato sólo se ofrece una vez que el artefacto está
publicado en el gestor.** Sin excepción.

El motivo es de trazabilidad: un archivo generado desde algo que nunca se registró es un entregable
huérfano — no se sabe de qué versión salió ni con qué se corresponde. Publicar primero garantiza que
todo archivo que circula tiene un original identificable detrás.

En la práctica: si el usuario pide un formato antes de que exista el artefacto en el gestor,
publícalo primero (es un paso, no una pregunta) y después genera el archivo, mencionando el link.

## Los cinco widgets

Todos por `mcp__visualize__show_widget`, todos con su template en `assets/` — ninguno se improvisa.

| Widget | Cuándo | Qué hace |
|---|---|---|
| `link-publicado.html` | **cierra toda publicación** | muestra el link, la versión y la visibilidad; y los cuatro botones de abajo |
| `compartir-artefacto.html` | botón **Compartir** | pregunta con quién: persona de ProContacto (email + lectura/edición) o enlace público con contraseña |
| `ajustar-entregable.html` | botón **Ajustar** | pregunta qué ajustar, con opciones del tipo de entregable; marca las que tocan Salesforce |
| `exportar-artefacto.html` | botón **Exportar** | PDF, PowerPoint, imágenes o el HTML original. **Reemplaza** al viejo `exportar-deck.html` de la familia de presentaciones |
| `vincular-artefacto.html` | botón **Vincular** | propone a dónde vincularlo **con la evidencia** de por qué, y muestra el write exacto antes de escribir |

Los cinco comparten un lenguaje visual, y cada elemento significa lo mismo en todos:

- **tarjeta** (grilla de 230px) = abre una pantalla de elección · **texto chico** = acción inmediata
- **borde de acento** = la opción recomendada o sugerida
- **borde de advertencia** = tiene consecuencia fuera del entregable (toca Salesforce, sale de ProContacto)
- **borde punteado** = salida lateral, no es el camino principal
- lo que **no** es una opción se muestra en gris y **no** es clickeable (un estado, no un botón)

Reglas que valen para los cinco:

- **Compartir no decide por la persona.** `compartir_artefacto` (interno) y `publicar_artefacto_publico`
  (enlace con contraseña) exponen el entregable a audiencias distintas: se pregunta, no se asume.
- **Ajustar sube versión sobre la misma URL**, nunca crea un artefacto nuevo. Y las opciones que
  tocan Salesforce van marcadas: corregir sólo el HTML deja el entregable diciendo una cosa y el
  CRM otra.
- **Exportar exige haber publicado**, y no ofrece Google Slides: el conector de Drive no convierte
  binarios, así que un `.pptx` subido queda como archivo adjunto y no como presentación editable.
  Ofrecerlo sería prometer algo que no pasa.
- **Vincular llega con los candidatos resueltos.** Un selector vacío traslada el trabajo a la
  persona; una sugerencia sin evidencia hace que confirme a ciegas. Si no hay candidato, se dice
  y no se ofrece crearlo.

## Herramientas

| Qué | Herramienta |
|---|---|
| **Buscar antes de publicar (siempre)** | `listar_artefactos` — devuelve título, URL, `id`, dueño y versión activa de cada uno. Matchea por título canónico. |
| Publicar por primera vez | `publicar_artefacto` — `title`, `html` (documento completo), **`workspace` y `carpeta`** (ver §3-bis y `tipos.json`), y opcionales `password` y `expires_days`. `expires_days` va de 1 a 366: para que no venza, no se manda; para cambiar el vencimiento después de publicar está `cambiar_vencimiento_artefacto`. Devuelve URL e `id`. **Anota el `id`**. |
| Nueva versión, misma URL | `publicar_version` — `id`, `html`, `message` con el cambio. **No comprueba nada**: antes, el chequeo de §3-quinquies |
| Historial | `listar_versiones` — `id`; devuelve la activa y cada versión con su fecha, `editor` y `message`. Es la consulta de §3-quinquies |
| Leer lo que completó el cliente (§4-ter) | `listar_respuestas` — cada versión de las respuestas con su fecha, quién guardó y cuántos archivos; `obtener_respuestas` — `id` y `n`: los datos de esa versión y, de cada archivo, su **metadata** (nombre, tipo, tamaño y huella), **nunca los bytes**. El archivo lo baja una persona desde «Ver respuestas» |
| Volver atrás | `volver_a_version` |
| Baja / alta / borrado | `dar_de_baja_artefacto`, `reactivar_artefacto`, `borrar_artefacto` |

Notas de uso verificadas:

- **El HTML tiene que ser documento completo** (`<!DOCTYPE html>`, `<html>`, `<head>`, `<body>`).
  El shell de deck ya lo es; los demás shells del motor son *fragmentos* pensados para el host de
  Cowork y hay que envolverlos.
- **Nada que dependa del host.** Cowork le inyecta el motor de mermaid a sus artefactos; este
  gestor no. Lo que el entregable necesite, o va adentro, o sale de la lista de abajo — nunca de
  que el host lo provea.

  **El gestor sirve estos assets, y sólo estos.** La URL va **completa**, con el dominio, nunca
  `/shell/...` a secas: un artefacto se descarga, y al abrirlo como `file://` una ruta que arranca
  con `/` apunta a la raíz del disco — el asset no carga nunca y no hay ningún error, sólo una
  página rota.

  A cambio, **un entregable que use estos assets necesita internet para abrirse**. Antes, con todo
  inline, la descarga era autosuficiente. Se gana peso, caché compartida y poder arreglarle un bug
  a lo ya publicado; se pierde el offline. Si el entregable tiene que andar sin red, va todo inline
  y no usa esta lista.

  El pin de `/vendor/` es **exacto y congelado**: esa URL devuelve los mismos bytes en tres años.
  El de un shell es de versión **mayor** — `deck-1.js` sirve el último 1.x — justamente para poder
  corregirle un bug a un artefacto ya publicado sin regenerarlo. Lo congelado ahí es el contrato,
  no los bytes.

  | asset | para qué |
  |---|---|
  | **shell de diagrama** · `https://artifacts.procontacto.com.mx/shell/diagrama-1.js` | El visor: pan, zoom, minimapa, buscador, exportar y ayuda. Trae su propio motor de mermaid. Es el **93 %** del peso de un diagrama; lo tuyo es el `<pre class="mermaid">` más un `<style>html,body{background:#0B0C0E;color:#fff;margin:0}</style>` en el `<head>`, que evita el flash blanco mientras carga. |
  | **shell de deck** · `https://artifacts.procontacto.com.mx/shell/deck-1.js` | El visor de presentaciones: escenario fijo 16:9 con escalado, barra de control, índice con miniaturas, notas del orador, ayuda y modo impresión (un slide por página). Lo tuyo son las `<section class="slide">` de 1920×1080 y el CSS de tus slides; el chrome no se escribe. Las notas van en `data-notes` de cada sección. |
  | **mermaid** · `https://artifacts.procontacto.com.mx/vendor/mermaid-12.0.0.js` | El motor, sólo si necesitas renderizar un diagrama **dentro de otro entregable** (un documento con un diagrama embebido). Para un diagrama como entregable propio va el shell de arriba, que ya lo trae. Inicialízalo con `theme: "base"`: sin eso sale con otra paleta que el resto. |
  | **Open Sans** · `https://artifacts.procontacto.com.mx/vendor/open-sans-1.css` | La tipografía de marca. Un `<link rel="stylesheet">` a esa hoja reemplaza al de Google Fonts: mismo resultado, sin terceros en el entregable que abre un cliente, y una sola caché para todos. Es la fuente **variable** (pesos 300 a 800, romana e itálica), así que sirve para cualquier peso sin pedir nada más. |
  | **lucide** · `https://artifacts.procontacto.com.mx/vendor/lucide-1.47.0.js` | Iconos. Reemplaza `unpkg.com/lucide@latest`, que por definición cambia solo: un artefacto publicado con esa URL cambia de librería sin que nadie lo toque. Se usa igual (`lucide.createIcons()`). |

  **Úsalos cuando el entregable los necesite.** Un documento de texto no carga ninguno de los
  cinco; una nota corta tampoco necesita la tipografía.

  **Lo que no está en la lista no sale del gestor**: va inline, o de un CDN público con la versión
  **exacta** en la URL (nunca `@latest`, que cambia solo). No inventes URLs del gestor: una ruta
  que no existe se ve bien al publicar y es una página rota cuando alguien la abre. Sumar un asset a esta lista se
  decide en el repo del gestor, porque es ahí donde se asume el compromiso de servirlo para
  siempre.
- **Guarda el `id` apenas publicas.** Si se pierde, `listar_artefactos` lo recupera (devuelve título,
  URL, `id`, dueño y versión activa de cada artefacto) — verificado 7-ago-2026, después de haber
  fallado con error 500 el 4-ago. Aun así conviene anotarlo: el listado no dice de qué conversación
  salió cada uno.

## Versiones

Cada corrección del entregable es una **versión nueva sobre la misma URL** (`publicar_version`), con
un `message` que diga qué cambió. El link compartido nunca se rompe ni cambia. Cada versión parte de
la vigente, y si otro publicó en el medio, se frena (§3-quinquies).

Esto reemplaza la necesidad de re-subir archivos: quien tenga el link ve lo último sin que nadie le
avise. Es la razón principal por la que el link le gana al archivo.

## Relación con Drive y con el registro

- **Drive** (`_shared/drive-upload/`) sigue siendo el respaldo interno del original re-editable. El
  gestor es el canal para **compartir**; Drive es el archivo de la casa. No compiten.
- **El registro** (`_shared/artifact-linkage/`) engancha el entregable al deal o al proyecto. Con el
  gestor en juego, **lo que se registra es la URL del artefacto** —es la que sobrevive y versiona—,
  con el link de Drive como respaldo si además se subió. En Salesforce eso es un
  `Project_Asset__c` de `Type__c='ProContactoArtifactId'`, con el **uuid** en `Value__c`.
- **El uuid no cambia entre versiones.** `publicar_version` mantiene la misma URL, así que el asset
  registrado una vez sigue siendo válido para siempre: no hay que actualizarlo en cada corrección.
