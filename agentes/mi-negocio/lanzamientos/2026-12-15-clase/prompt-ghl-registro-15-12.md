# Prompt para el Claude conectado a GHL · registros de la clase del 15/12

Copiá todo lo que está debajo de la línea y pegalo en la sesión de Claude que maneja GHL (subcuenta de Génesis).

---

Necesito que dejes GHL listo para recibir los registros de la clase del **martes 15/12/2026, 18 hs (Argentina)**. Los anuncios ya están corriendo, así que ya pueden estar entrando registros: **lo más urgente es el paso 2**.

## Reglas

1. **Paso 0 primero:** auditá y mandame el resumen **antes de cambiar nada**.
2. Todo workflow nuevo queda en **borrador**. No publiques ni actives nada sin mi OK. La única excepción es el paso 2 (la separación del 15/12 en el workflow del webhook), y aun así mostrame el cambio y esperá mi OK antes de publicarlo.
3. **No mandes mensajes ni mails a ningún contacto** y no agregues contactos a workflows a mano.
4. **No rompas lo de lanzamientos anteriores** (17/11, 24/10, 19/10, evergreen): sus workflows, tags y campos siguen como están.
5. Prefijo de todo lo nuevo: **`cl15`**. Carpeta de workflows: **«Clase 15-12»**.
6. Si GHL no coincide con lo que te describo (un menú con otro nombre, un campo que ya existe con otro nombre, una opción que no está), **frená y preguntame**.
7. Zona horaria: Argentina (America/Argentina/Buenos_Aires).

## Contexto: qué cambió

Para el 15/12 hay **dos landings, una por avatar**, y cada una hace **una pregunta distinta** al final del registro:

| | Landing **Lite** (B2C) | Landing **OS** (B2B) |
|---|---|---|
| URL | applygenesis.com/lite | applygenesis.com/os |
| Avatar | Arranca de cero o vende sin estabilidad | Ya vende con su marca y quiere escalar |
| Oferta | Genesis Lite | Genesis OS |
| Versiones del titular | a1, a2, a3 | b1, b2, b3 |
| Pregunta | `ahorro`: «¿Cuánto tenés ahorrado hoy, en dólares, para arrancar tu ecommerce de químicos?» | `inversion_meta`: «¿Cuánto estás invirtiendo en Meta por día?» (la de siempre) |

**Lo que cambia para GHL:** los registros de Lite **ya no traen `inversion_meta`**, traen `ahorro`. Y todos los registros traen datos nuevos: `launch_id`, `landing`, `segmento`, `variant` y `califica`.

**El webhook es el mismo de siempre.** La landing manda cada registro (por POST, JSON) a la misma URL de webhook entrante de GHL que se usó para el 17/11. No cambió la URL. Por eso los registros del 15/12 **ya están entrando al mismo workflow** que tenía el 17/11.

### El JSON que llega al webhook

Los campos son estos (no hay otros):

| Campo | Valores |
|---|---|
| `nombre` | Texto (solo el nombre) |
| `email` | Email |
| `telefono` | Con código de país, ej. `+54 9 11 2345 6789` |
| `launch_id` | `clase-15-12` (siempre, para este lanzamiento) |
| `landing` | `lite` o `os` |
| `segmento` | `b2c` o `b2b` |
| `variant` | `a1`, `a2`, `a3` (Lite) · `b1`, `b2`, `b3` (OS) |
| `califica` | `Sí` o `No` |
| `ahorro` | Solo en Lite. Uno de: `Más de USD 3.000` · `Entre USD 1.000 y 3.000` · `Entre USD 500 y 1.000` · `Menos de USD 500` · `No tengo ahorros` |
| `inversion_meta` | Solo en OS. Uno de: `0, todavía no tengo marca` · `Menos de 100 dólares` · `De 100 a 200 dólares` · `De 200 a 500 dólares` · `De 500 a 1.000 dólares` · `Más de 1.000 dólares` |
| `tracking` | Objeto con lo que traiga el link: `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `fbclid`, `ad_id`, `sl` (pueden faltar todos) y `ab` (= la versión, igual que `variant`) |

Reglas con las que la landing calcula `segmento` y `califica`:

- **Lite:** `segmento` siempre `b2c`. `califica = Sí` solo con «Más de USD 3.000» o «Entre USD 1.000 y 3.000».
- **OS:** «0, todavía no tengo marca» y «Menos de 100 dólares» → `segmento = b2c`, `califica = No`. Las otras cuatro → `segmento = b2b`, `califica = Sí`.

Ejemplo Lite:

```json
{"nombre":"Prueba","email":"prueba-lite@example.com","telefono":"+54 9 11 2345 6789","tracking":{"utm_source":"fb","utm_campaign":"ADQUISICION | ABO | 15/12 | B2C","ab":"a2"},"launch_id":"clase-15-12","landing":"lite","segmento":"b2c","ahorro":"Entre USD 1.000 y 3.000","variant":"a2","califica":"Sí"}
```

Ejemplo OS:

```json
{"nombre":"Prueba","email":"prueba-os@example.com","telefono":"+54 9 11 2345 6789","tracking":{"utm_source":"fb","utm_campaign":"ADQUISICION | ABO | 15/12 | B2B","ab":"b3"},"launch_id":"clase-15-12","landing":"os","segmento":"b2b","inversion_meta":"De 100 a 200 dólares","variant":"b3","califica":"Sí"}
```

## Paso 0 · Auditoría (sin cambiar nada)

Mandame un resumen corto con:

1. **El workflow del webhook entrante** que recibe los registros de la landing (el que ponía el tag `optin-17-11`): nombre, estado, qué hace paso por paso (crear/actualizar contacto, qué campos mapea, qué tags pone, a qué workflows manda), y si filtra por algo. Mostrame los últimos registros que recibió (si GHL deja verlos) y fijate si ya entró alguno con `launch_id = clase-15-12`.
2. **Qué pasa hoy con un registro del 15/12** al entrar: ¿le pone `optin-17-11` y lo mete en la nutrición del 17/11? ¿Un registro de Lite deja vacío o pisa el campo de inversión en Meta?
3. **Campos personalizados del contacto** que ya existen para esto (inversión en Meta, califica, UTM, versión, lanzamiento, etc.), con su nombre y tipo.
4. **Tags** que ya existen con `15-12`, `cl15`, `b2c`, `b2b`, `lite` u `os`.
5. **Workflows** que ya existan para el 15/12 (nutrición, recordatorios, día de la clase), y qué tag los dispara.
6. **Pipelines / oportunidades** del SDR: cuáles hay, y si el workflow del webhook crea oportunidades hoy.
7. Todo lo que dependa de `inversion_meta` o de «califica» (filtros, condiciones If/Else, smart lists, asignación al SDR), porque **en Lite ya no viene `inversion_meta`**.
8. Qué cambiarías del plan de abajo.

## Paso 1 · Campos personalizados del contacto

Crealos solo si no existen (si ya hay uno equivalente, usá ese y avisame):

| Campo | Tipo | Valores |
|---|---|---|
| Lanzamiento | Texto | `clase-15-12` |
| Landing | Desplegable | `lite`, `os` |
| Segmento | Desplegable | `b2c`, `b2b` |
| Versión de landing | Texto | `a1` … `b3` |
| Ahorro para arrancar | Desplegable | las 5 respuestas de `ahorro`, tal cual |
| Inversión en Meta | (el que ya existe) | las 6 respuestas, tal cual |
| Califica | Desplegable | `Sí`, `No` |
| UTM source / medium / campaign / content / term, Ad ID | Texto | si ya existen, reusalos |

Las opciones de los desplegables tienen que ser **exactamente** los textos del JSON (con tildes, puntos y mayúsculas), si no el mapeo falla. Si no estás seguro, usá campos de texto.

## Paso 2 · Separar el 15/12 en el workflow del webhook (urgente)

Que cada registro con `launch_id = clase-15-12` vaya **solo** por el camino del 15/12, y que lo demás siga como hoy.

1. En el workflow del webhook, después de crear/actualizar el contacto, un **If/Else por `launch_id`**:
   - **`clase-15-12`** → rama nueva del 15/12 (abajo).
   - **Cualquier otro valor o vacío** → lo que hace hoy, sin tocarlo.
2. **Mapeo en la rama del 15/12:** `nombre` → Nombre, `email` → Email, `telefono` → Teléfono, y los campos del paso 1 (`launch_id`, `landing`, `segmento`, `variant`, `califica`, `ahorro`, `inversion_meta`, y de `tracking`: `utm_*` y `ad_id`).
   - **No pises datos con vacío:** un registro de Lite no trae `inversion_meta` y uno de OS no trae `ahorro`. Si el contacto ya existía (por ejemplo se registró al 17/11), su inversión en Meta anterior **no se tiene que borrar**. Si GHL escribe el campo vacío cuando falta, mapeá cada uno con una condición («si el valor existe»).
   - Si el contacto ya existe, se actualiza (no se duplica). Se busca por email y por teléfono.
3. **Tags de la rama del 15/12:**
   - `optin-15-12` (todos). **Este es el disparador de los workflows del 15/12.** No le pongas `optin-17-11`.
   - `cl15-lite` o `cl15-os`, según `landing`.
   - `cl15-b2c` o `cl15-b2b`, según `segmento`.
   - `cl15-califica` o `cl15-no-califica`, según `califica`.
   - `cl15-a1` … `cl15-b3`, según `variant` (para comparar versiones; si preferís solo el campo, decime).
4. Si en el paso 0 ves que **ya entraron registros del 15/12 con el tag del 17/11** o metidos en workflows del 17/11: **no los saques todavía**. Pasame la lista y lo decidimos.

## Paso 3 · Lo que depende de «califica» o de la inversión

- Todo filtro, condición o lista que hoy use **«invierte 100 USD/día o más»** para decidir algo (prioridad del SDR, oportunidad, rama de mensajes) tiene que pasar a usar **`Califica`** y **`Segmento`**, que ya vienen calculados para las dos landings. Hacelo **solo para el 15/12** (no cambies los del 17/11) y en borrador.
- **Un B2C no es un lead «malo»:** es el público de Genesis Lite. `cl15-no-califica` no significa sacarlo de la nutrición. Todos los registrados reciben la nutrición y los recordatorios de la clase.
- Si el SDR trabaja con un pipeline: proponeme (no lo armes todavía) cómo separar B2C y B2B, por ejemplo una oportunidad con el segmento como dato o dos etapas/pipelines. Decime qué hay y qué recomendás.

## Paso 4 · Workflows del 15/12 (en borrador)

- Si ya hay workflows del 15/12 (nutrición, recordatorios, día de la clase), confirmá que su disparador sea el tag **`optin-15-12`** y no `optin-17-11`, y que no haya un workflow del 17/11 que también lo agarre.
- Si no existen, **no los armes ahora**: avisame y te paso los textos aparte.
- Fecha y hora de la clase: **martes 15/12/2026, 18:00 (Argentina)**.
- El grupo de WhatsApp es **el mismo que el del 17/11** (no hay que cambiar el link).
- Si algún mensaje lleva el link a la página de aplicación (`applygenesis.com/aplication`), que tenga los datos del contacto en el link: `?email={{contact.email}}&telefono={{contact.phone}}` (la página los toma de ahí).

## Paso 5 · Prueba

Cuando termines los pasos 1 a 3, avisame y hago **un registro de prueba por landing** desde la landing real (yo los hago, vos no mandes nada). Después revisá en cada contacto de prueba:

- Que tenga bien cargados Lanzamiento, Landing, Segmento, Versión, Califica, UTM y la respuesta (Ahorro **o** Inversión en Meta, la otra vacía o con lo que tenía antes).
- Que tenga `optin-15-12` + los tags correctos de landing, segmento, califica y versión, y **no** `optin-17-11`.
- Que no haya entrado a ningún workflow del 17/11.
- Que no haya quedado duplicado.

Después borrá los contactos de prueba (o pasame el link y los borro yo).

## Al terminar

Contame: qué quedó hecho, qué quedó en borrador esperando mi OK para publicar, qué no pudiste hacer y por qué, qué registros del 15/12 encontraste ya cargados y cómo quedaron, y cualquier diferencia entre lo que te describo y lo que encontraste en GHL.
