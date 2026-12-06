Vas a armar en GoHighLevel (GHL) el flujo de WhatsApp API para una clase en vivo. Trabajás en mi Chrome, con mi sesión de GHL abierta. No tenés otro contexto que este mensaje: todo lo que necesitás está acá.

# 1. Contexto

- **Negocio:** Genesis OS. Manu Dominguez enseña a dueños de ecommerce de productos químicos/consumibles (limpieza, cosmética, etc.) a vender con clientes que les compran todos los meses (modelo de suscripción). Los mensajes los firma Manu y hablan como él: en argentino, minúscula casi siempre, sin signos de apertura (¿ ¡), cortos.
- **La clase:** martes 15 de diciembre de 2026, 18:00 hs de Argentina, privada, gratis y en vivo. Dura hasta las 19:30 más o menos.
- **Antes de la clase:** del miércoles 9/12 al lunes 14/12 hay una nutrición, un tema por día. **Después:** se venden los programas por aplicación; cierra el **viernes 18/12 a las 23:59**.
- **Subcuenta de GHL:** "Genesis OS". **Número de WhatsApp:** +1 555 498 9069 (nombre visible "Manuel Dominguez"), ya conectado.
- **Zona horaria:** America/Argentina/Buenos_Aires.

## Links (van en valores personalizados, ver parte 3)

| Valor | Link |
|---|---|
| Grupo de WhatsApp | https://chat.whatsapp.com/HBbSIYz620WJgSQp0ZuVDJ |
| Entrar a la clase | https://applygenesis.com/zoom |
| Agendar la clase en el calendario | https://applygenesis.com/calendario |
| Aplicación (post-clase) | https://applygenesis.com/aplication |
| Repetición (post-clase) | https://applygenesis.com/replay |
| Video de Operaciones (regalo del lunes) | https://applygenesis.com/data |
| Las 7 preguntas antes de testear (jueves) | https://claude.ai/artifact/AZNT2d6xdVPerM7A2sCUSk |
| Calculadora de cuánto te queda por venta (viernes) | https://claude.ai/artifact/KAMUYWeZ3epgDLnT3ReQuY |
| Simulador de cuánto entra el mes que viene (sábado) | https://claude.ai/artifact/Da322JsJroGQQVhEQMDPHm?sk=M53fse_xVzsmn2nVJZzDCQ |
| Mensajes para que el cliente vuelva a comprar (domingo) | https://claude.ai/artifact/DKfo3RdvAohQnNeRZJT1rh?sk=QQcZZBQAZC6GwJnOvBXs8A |

# 2. Reglas

1. Usá los textos EXACTOS de este mensaje. No corrijas, no resumas, no agregues signos de apertura (¿ ¡) ni emojis.
2. **No publiques ni actives ningún workflow** y no mandes mensajes a ningún contacto. Todo queda en borrador.
3. **Antes de mandar cada plantilla a revisión, mostrame cómo quedó y esperá mi OK.** Meta deja editar una plantilla aprobada solo una vez cada 24 hs: un error no se corrige hasta el día siguiente.
4. Si la interfaz no coincide con lo que te describo, o una acción no existe con ese nombre, frená y preguntame. No inventes un camino alternativo.
5. En los textos, `{{nombre}}` es `{{contact.first_name}}`.
6. Trabajá en el orden de las partes. Al terminar cada parte, pasame la lista de lo que hiciste y de lo que no pudiste hacer.

# 3. Cómo es el flujo que ya existe (el de la clase del 17/11)

En GHL está la carpeta de workflows **"Clase 17-11 · WhatsApp API"**, con todo armado y probado para la clase anterior. Este flujo se duplica y se adapta; no se arma de cero.

- **Ventana de 24 hs:** si el contacto respondió en las últimas 24 hs, se le escribe gratis con un mensaje interactivo (con botones). Si no, solo con una plantilla aprobada (paga). Antes de cada envío que abre una conversación va la acción "Customer Service Window Check": rama abierta → interactivo; rama cerrada → la plantilla (o nada, si el envío es "solo con ventana abierta").
- **No hay texto libre en los workflows de WhatsApp:** las acciones son plantilla, interactivo con 1 a 3 botones, botón de link o archivo. Los links van en un botón «Ver…» / «Abrir…».
- **Los workflows:**
  - `cl17 · W01 · Registro`: se dispara con el tag del opt-in. Manda la bienvenida con video (plantilla `cl17_i1_bienvenida`), el aviso del mail con foto (`cl17_i2_mail`), unas preguntas de perfil y pasa a W02.
  - `cl17 · W02 · Nutrición`: una columna de esperas ("Esperar hasta fecha/hora") que mete al contacto en un workflow por envío: `cl17 · W02 · D1A` … `D6A` (12:00, con pregunta) y `D1B` … `D6B` (19:30, solo con ventana abierta). Cada espera, si la fecha ya pasó, salta a la siguiente. Al final pasa a W03.
  - Cada A: ¿tiene el tag `cl17-fuera-nutricion`? → termina. Si no: tag env → ventana abierta: interactivo; cerrada: si ya tiene `cl17-reactivacion-pendiente` → tag `cl17-fuera-nutricion`; si no → tag `cl17-reactivacion-pendiente` + plantilla del día. Los botones de la plantilla saltan con "Ir a" a las mismas ramas del interactivo. Cada botón: tags (respuesta + toco-) → un mensaje con botón de link (la respuesta + el recurso).
  - `cl17 · W03 · Día de la clase`: columna de esperas del día de la clase (10:00, 12:00, 15:00 y la cuenta regresiva de 17:00 a 18:30, más 19:35) con un workflow por envío. Al final pasa a W04.
  - `cl17 · W04 · Post-clase`: filtro (tags `aplico` o `cliente` → termina), pregunta si estuvo, seguimiento del día siguiente, "quedan lugares" y "hoy cierro".
  - `cl17 · W05 · Respondió`: disparador "El cliente ha respondido" (WhatsApp) → quita `cl17-reactivacion-pendiente`.
- **Videos y fotos:** el archivo del encabezado de una plantilla es solo la muestra para Meta. El archivo real se elige en cada workflow con valores personalizados (`cl17_video_*`, `cl17_foto_*`). Por eso **las plantillas se mandan con los mismos videos y fotos del 17/11** y después se cambian sin volver a revisión.

# PARTE 1 · Editar 9 plantillas y mandarlas a revisión

Configuración > WhatsApp > Plantillas. **Editá** estas 9 plantillas existentes (no crees nuevas, no toques las demás). No cambies el nombre, el idioma, la categoría ni el archivo del encabezado (video o imagen): dejá el que tienen. Cambiá solo el cuerpo, las muestras de las variables y el texto de los botones (respuesta rápida). Si una no deja editarse, anotá el motivo y seguí.

**1) cl17_i1_bienvenida** · encabezado VIDEO (dejá el que tiene)
```
Buenas {{1}}, te grabé este video rápido para que entiendas cómo va a funcionar todo hasta la clase del martes 15 a las 18hs

Por las dudas si todavía NO te sumaste al grupo, te dejo el link acá:
https://chat.whatsapp.com/HBbSIYz620WJgSQp0ZuVDJ

Tipo:
el grupo es para todos, ahí suelto la data de cada día y el link de la clase
este chat es solo tuyo, acá te mando cosas según TU caso

Lo único: cada mensaje te llega con botones. Con que toques uno me alcanza para seguir mandándote cosas por acá, sin eso literalmente se me corta el chat

Arrancá con este 👇
```
Muestra {{1}}: Juan · Botón: Dale, entendido

**2) cl17_i2_mail** · encabezado IMAGEN (dejá la que tiene)
```
Otra cosa, te acaba de llegar un mail mío con el asunto "Todavía NO estás adentro ⚠️"

Ojo que puede caer en principal, en promociones o en spam, te dejo la foto así lo encontrás

Respondelo con un número del 1 al 4, así sé qué mostrarte a vos. Y de paso los mails de la semana te caen en principal y no se te pierden
```
Botones: Ya lo respondí | No lo encuentro

**3) cl17_d1a**
```
Che {{1}}, una pregunta

En qué escalón estás hoy?
```
Muestra {{1}}: Juan · Botones: Todavía no arranqué | Testeé sin resultado | Ya vendo

**4) cl17_d2a**
```
Che {{1}}, de los productos que testeaste, sabés por qué no funcionaron?
```
Muestra {{1}}: Juan · Botones: Ni idea | Más o menos | Todavía no testeé

**5) cl17_d3a**
```
Che {{1}}, sabés cuánto te queda de cada venta, después de pagar la pauta?
```
Muestra {{1}}: Juan · Botones: Casi nada | Más o menos | No lo sé

**6) cl17_d4a**
```
Che {{1}}, hoy sabés cuánto vas a vender el mes que viene?
```
Muestra {{1}}: Juan · Botones: Ni idea | Más o menos | Sí, lo sé

**7) cl17_d5a**
```
Che {{1}}, vos creés que en Argentina la gente se suscribe?
```
Muestra {{1}}: Juan · Botones: No, acá no | Puede ser | Sí

**8) cl17_d6a**
```
Che {{1}}, qué querés llevarte de la clase de mañana?
```
Muestra {{1}}: Juan · Botones: Mi primer producto | Vender estable | Escalar mi marca

**9) cl17_d7_1000** · encabezado IMAGEN (dejá la que tiene)
```
Buen diaa {{1}}, hoy es el día

🇦🇷 18:00 · 🇺🇾 18:00 · 🇨🇱 18:00 · 🇨🇴 16:00 · 🇲🇽 15:00 · 🇪🇸 22:00

Te muestro en vivo:

✅ Cómo facturo 275 millones por mes con 40% de margen, con clientes que me compran todos los meses
✅ Si estás arrancando: cómo llegar a tu primer millón por día estable con un ecommerce de químicos
✅ Si ya vendés con marca: cómo escalarla a 100 millones por mes sin depender de renovar creativos
✅ Los 3 regalos para los que están en vivo

Vas a estar? Tocá uno y te mando el link por acá
```
Muestra {{1}}: Juan · Botones: Ahí estaré | Llego tarde

**Las otras 8 plantillas se usan como están, sin editar:** `cl17_d7_1700`, `cl17_d7_1745`, `cl17_d7_1800` (cuenta regresiva), `cl17_post_pudiste`, `cl17_post_mie_estuvo`, `cl17_post_mie_repeticion`, `cl17_post_vie20` (se usa el jueves 17/12) y `cl17_post_sab21` (se usa el viernes 18/12).

Al terminar: pasame el estado de las 9 (En revisión / Aprobada / Rechazada / No se pudo editar) y **frená hasta mi OK** antes de la parte 2.

# PARTE 2 · Averiguar el disparador

En Automatización > Workflows buscá el workflow que recibe el registro de la landing de la clase del 15/12 (un "Inbound Webhook" desde applygenesis.com, que manda los mails de la clase del 15/12 y pone un tag de opt-in, parecido al `optin-17-11` de la clase anterior). **No lo cambies:** decime cómo se llama, qué tag pone y cuántos contactos tienen ese tag hoy. Frená hasta mi OK.

# PARTE 3 · Valores personalizados y tags

Configuración > Valores personalizados. Creá:

```
cl15_link_grupo = https://chat.whatsapp.com/HBbSIYz620WJgSQp0ZuVDJ
cl15_link_clase = https://applygenesis.com/zoom
cl15_link_calendario = https://applygenesis.com/calendario
cl15_link_aplicacion = https://applygenesis.com/aplication?utm_source=whatsapp&utm_medium=post-clase&utm_content=cl15
cl15_link_replay = https://applygenesis.com/replay
cl15_link_operaciones = https://applygenesis.com/data
cl15_link_preguntas = https://claude.ai/artifact/AZNT2d6xdVPerM7A2sCUSk
cl15_link_calculadora = https://claude.ai/artifact/KAMUYWeZ3epgDLnT3ReQuY
cl15_link_simulador = https://claude.ai/artifact/Da322JsJroGQQVhEQMDPHm?sk=M53fse_xVzsmn2nVJZzDCQ
cl15_link_flujos = https://claude.ai/artifact/DKfo3RdvAohQnNeRZJT1rh?sk=QQcZZBQAZC6GwJnOvBXs8A
cl15_lugares = PENDIENTE
cl15_video_i1 = (el mismo archivo que tiene hoy cl17_video_i1)
cl15_foto_i2 = (el mismo archivo que tiene hoy cl17_foto_i2)
cl15_foto_d7 = (el mismo archivo que tiene hoy cl17_foto_d7_1000)
```

Tags (Configuración > Tags), creá todos:
- Estado: cl15-reactivacion-pendiente, cl15-fuera-nutricion, cl15-estuvo, cl15-no-pudo, cl15-quiere, cl15-dudas, cl15-vio-replay, cl15-confirma, cl15-tarde, cl15-sin-mail
- Día 1: cl15-esc-cero, cl15-esc-testeo, cl15-esc-vende
- Día 2: cl15-crit-no, cl15-crit-medio, cl15-crit-sin-testear
- Día 3: cl15-mg-nada, cl15-mg-medio, cl15-mg-nose
- Día 4: cl15-mes-nose, cl15-mes-medio, cl15-mes-si
- Día 5: cl15-sus-no, cl15-sus-puede, cl15-sus-si
- Día 6: cl15-quiere-producto, cl15-quiere-estable, cl15-quiere-escalar
- Medición: env- y toco- para I1, I2, D1A, D2A, D3A, D4A, D5A, D6A, D7-10, D7-12, D7-15, POST, MIE16, JUE17

# PARTE 4 · Duplicar los workflows

Creá la carpeta **"Clase 15-12 · WhatsApp API"** y duplicá ahí los workflows de "Clase 17-11 · WhatsApp API". Renombrá `cl17` → `cl15` en el nombre de cada uno. En cada copia:

- Cambiá todos los tags `cl17-…` por los `cl15-…` de la parte 3.
- Cambiá todos los valores `cl17_…` por los `cl15_…`.
- Las plantillas siguen siendo las `cl17_…` (son las mismas que editaste).
- Los "Añadir al flujo" tienen que apuntar a las copias `cl15`, nunca a los `cl17`.
- Todo en borrador.

**No dupliques:** los `D1B` … `D6B` (en esta clase no hay mensaje de las 19:30 por este chat: lo de la noche va por el grupo), ni el envío de las 19:30 del miércoles del post-clase. Sacá de las columnas las esperas y los "Añadir al flujo" que los llamaban.

## W01 · Registro (más corto que el del 17/11)

- **Disparador:** tag agregado = el tag de opt-in del 15/12 (el de la parte 2). Reingreso: no.
- **Filtro de salida:** tags `cliente` o `aplico` → termina.
- **I.1:** tag env-I1 → plantilla `cl17_i1_bienvenida` con el video `cl15_video_i1`, {{1}} = nombre. Botón "Dale, entendido" → tag toco-I1 → I.2 como interactivo. Sin respuesta en 30 min → I.2 como plantilla `cl17_i2_mail`.
- **I.2:** tag env-I2, foto `cl15_foto_i2`, mismo texto que la plantilla 2.
  - "Ya lo respondí" → toco-I2 → mensaje: `Buenisimo, ahí te llega`
  - "No lo encuentro" → toco-I2 + cl15-sin-mail → mensaje con botón «Agendar la clase» (`cl15_link_calendario`): `Nada, buscalo en promociones o spam y respondelo con el número, así lo que te mando en la semana te cae en principal. Y dejá la clase agendada así no se te pasa:`
  - Sin respuesta en 24 hs → sigue.
- **Sacá** las preguntas de perfil (I.3, I.4), el roadmap (I.5), "lo que te perdiste" (I.6) y la pregunta de la noche.
- **Final:** si el día del mes es ≥ 15 → "Añadir al flujo: cl15 · W03 · Día de la clase". Si no → "cl15 · W02 · Nutrición".

## W02 · Nutrición (la columna)

Esperas (si la fecha ya pasó, saltar a la espera siguiente):

| Envío | Espera hasta |
|---|---|
| D1A | miércoles 9/12/2026 12:00 |
| D2A | jueves 10/12 12:00 |
| D3A | viernes 11/12 12:00 |
| D4A | sábado 12/12 12:00 |
| D5A | domingo 13/12 12:00 |
| D6A | lunes 14/12 12:00 |
| Al final | "Añadir al flujo: cl15 · W03 · Día de la clase" |

## Los 6 envíos (D1A a D6A)

Misma lógica que los `cl17 · W02 · DxA`. El interactivo (ventana abierta) lleva el mismo texto que la plantilla del día, con `{{contact.first_name}}` en lugar de {{1}}. Cada botón: tag de la respuesta + toco-DxA → **un solo mensaje con botón de link**: la primera línea del botón, una línea en blanco, el texto del recurso, y al final `Clase: martes 15, 18hs`. Timeout de la pregunta: 7 hs.

**D1A · miércoles 9** · plantilla `cl17_d1a` · botón de link «Ir al grupo» → `cl15_link_grupo`

| Botón | Tag | Primera línea |
|---|---|---|
| Todavía no arranqué | cl15-esc-cero | `Perfecto, arrancás con ventaja: no tenés nada que desarmar` |
| Testeé sin resultado | cl15-esc-testeo | `Casi siempre no es el producto: es que se testea sin criterio y se termina en cero` |
| Ya vendo | cl15-esc-vende | `Bien. Entonces lo tuyo es que no se te caiga y escalar sin depender de los creativos` |

Recurso: `Hay un orden para todo esto, y casi todos lo hacen al revés. Esta noche lo explico en un video en el grupo 👇`

**D2A · jueves 10** · plantilla `cl17_d2a` · botón «Ver las 7 preguntas» → `cl15_link_preguntas`

| Botón | Tag | Primera línea |
|---|---|---|
| Ni idea | cl15-crit-no | `Es lo más común: testeaste y saliste en cero, sin saber por qué` |
| Más o menos | cl15-crit-medio | `Ese más o menos es la diferencia entre testear y apostar a un producto` |
| Todavía no testeé | cl15-crit-sin-testear | `Mejor: arrancás con criterio desde el primer testeo` |

Recurso: `Te dejo las 7 preguntas que me hago antes de testear cualquier producto 👇`

**D3A · viernes 11** · plantilla `cl17_d3a` · botón «Hacer mi cuenta» → `cl15_link_calculadora`

| Botón | Tag | Primera línea |
|---|---|---|
| Casi nada | cl15-mg-nada | `Entonces facturás, pero no ganás. Le pasa a casi todos los que me escriben` |
| Más o menos | cl15-mg-medio | `Ese más o menos es plata que no sabés si tenés` |
| No lo sé | cl15-mg-nose | `Tranqui, casi nadie lo sabe. Y es el número que decide si vendés o si ganás` |

Recurso: `Hacé la cuenta con tus números en la calculadora 👇`

**D4A · sábado 12** · plantilla `cl17_d4a` · botón «Abrir el simulador» → `cl15_link_simulador`

| Botón | Tag | Primera línea |
|---|---|---|
| Ni idea | cl15-mes-nose | `Es lo normal si cada mes le tenés que vender a gente nueva` |
| Más o menos | cl15-mes-medio | `Ese más o menos depende de que la pauta no se caiga` |
| Sí, lo sé | cl15-mes-si | `Bien. Entonces ya tenés clientes que vuelven, y ahí está la plata` |

Recurso: `La plata no está en la primera venta, está en la segunda. Mirá cuánto te entra el mes que viene en el simulador 👇`

**D5A · domingo 13** · plantilla `cl17_d5a` · botón «Ver los mensajes» → `cl15_link_flujos`

| Botón | Tag | Primera línea |
|---|---|---|
| No, acá no | cl15-sus-no | `Yo también lo pensaba. Hoy 3.943 personas me compran todos los meses, acá` |
| Puede ser | cl15-sus-puede | `Tengo 3.943 personas que me compran todos los meses, con 7,2% de bajas` |
| Sí | cl15-sus-si | `Exacto. Y casi nadie lo está haciendo todavía` |

Recurso: `Te dejo los mensajes que uso para que el cliente me vuelva a comprar solo 👇`

**D6A · lunes 14** · plantilla `cl17_d6a` · botón «Ver el video» → `cl15_link_operaciones` · **sin** la línea `Clase: martes 15, 18hs`

| Botón | Tag | Primera línea |
|---|---|---|
| Mi primer producto | cl15-quiere-producto | `Anotado. Lo vemos en el primer tramo de la clase` |
| Vender estable | cl15-quiere-estable | `Anotado. Es justo el centro de la clase` |
| Escalar mi marca | cl15-quiere-escalar | `Anotado. Lo vemos al final, con mis números` |

Recurso: `Y como te prometí, el video de cómo se organiza por dentro una marca de 100 millones por mes 👇`

## W03 · Día de la clase (martes 15/12)

Misma columna que `cl17 · W03`, con las fechas del **15/12/2026** (10:00, 12:00, 15:00, 17:00, 17:45, 17:55, 18:00, 18:05, 18:10, 18:15, 18:20, 18:25, 18:30 y 19:35 → W04). Todos los links de la clase = `cl15_link_clase`, botón «Entrar a la clase». Foto de cada envío: `cl15_foto_d7` (la de muestra; la cambio yo).

**10:00 · D7-10** · plantilla `cl17_d7_1000` con ventana cerrada; interactivo con el mismo texto con ventana abierta.
- "Ahí estaré" → cl15-confirma + toco-D7-10 → botón «Entrar a la clase»: `Buenisimo, nos vemos a las 18. Te dejo el link así lo tenés a mano`
- "Llego tarde" → cl15-tarde + toco-D7-10 → botón «Entrar a la clase»: `Dale, entrá igual cuando puedas. Los 3 regalos son para los que están en vivo`

**12:00 · D7-12** · solo con ventana abierta
```
Liberate de 18 a 19:30. Compu, no celular, y algo para anotar que voy a soltar MUCHA data

Ya lo tenés bloqueado en el calendario?
```
Botón: Sí, ya lo bloqueé → toco-D7-12 → botón «Entrar a la clase»: `Ahí va, nos vemos en un rato`

**15:00 · D7-15** · solo con ventana abierta
```
Faltan 3 horas ⏰

Esto se llevan los que están en vivo: el agente que filtra tu producto antes de testear, la estrategia para tu primer millón por día estable y el sistema de agentes que renueva tus creativos
```
Botones: Ya me liberé | Llego justo → toco-D7-15 → botón «Entrar a la clase»: `Ahí va. Te dejo el link así entrás directo`

**Cuenta regresiva** (con ventana cerrada salen solo las plantillas de 17:00, 17:45 y 18:00; el resto, solo con ventana abierta):

| Hora | Mensaje |
|---|---|
| 17:00 | `Falta 1 hora ⏰ ya estoy armando todo. Buscá un lugar tranquilo y algo para anotar. En un rato te paso el link` (plantilla `cl17_d7_1700`; con ventana abierta, botón «Ya estoy listo») |
| 17:45 | `En 15 min arrancamos. Cerrá lo que tengas pendiente. Link para entrar 👇` (plantilla `cl17_d7_1745`, {{1}} = `cl15_link_clase`) |
| 17:55 | `Estamos entrando 🔴` |
| 18:00 | `🔴 Arrancamos. Entrá ahora 👇` (plantilla `cl17_d7_1800`, {{1}} = `cl15_link_clase`) |
| 18:05 | `Ya arrancó, entrá que todavía estás a tiempo` |
| 18:10 | `Los 3 regalos son solo para los que están en vivo 🎁` |
| 18:15 | `Si recién llegás, entrá igual: lo más importante todavía no pasó` |
| 18:20 | `Estoy mostrando mi panel por dentro 👀` |
| 18:25 | `Después se hace difícil engancharla, entrá ahora` |
| 18:30 | `Mirá cómo está el chat 🔥` |

## W04 · Post-clase

Misma lógica que `cl17 · W04`. Filtro: tags `aplico` o `cliente` → termina.

**POST · 19:35 del martes 15** · plantilla `cl17_post_pudiste` (ventana cerrada) o interactivo `Che {{contact.first_name}}, pudiste estar en la clase?`
- "Sí, estuve" → cl15-estuvo + toco-POST → botón «Aplicar» (`cl15_link_aplicacion`): `Gracias por quedarte hasta el final 🙏 Si querés que veamos tu caso con mi equipo, aplicá acá y te contactamos 👇`
- "No pude" → cl15-no-pudo + toco-POST → botón «Ver la repetición» (`cl15_link_replay`): `Que paja que no llegaste a estar. Te dejo la repetición, está arriba hasta el viernes 18 a las 23:59 👇`

**MIE16 · miércoles 16/12 12:00** · If/Else por `cl15-estuvo`:
- Estuvo → plantilla `cl17_post_mie_estuvo` / interactivo `Che {{contact.first_name}}, cómo te quedó la clase de ayer? Qué querés hacer?` [Quiero aplicar | Tengo dudas]
- No estuvo → plantilla `cl17_post_mie_repeticion` / interactivo `Che {{contact.first_name}}, pudiste ver la repetición?` [Sí, la vi | Todavía no]

| Botón | Tags | Mensaje con botón |
|---|---|---|
| Quiero aplicar | cl15-quiere + toco-MIE16 | «Aplicar»: `Buenisimo. Aplicá acá y mi equipo te contacta 👇` |
| Tengo dudas | cl15-dudas + toco-MIE16 + notificación interna a Manu | «Aplicar»: `Dale, aplicá acá y en la llamada te respondo todo 👇` |
| Sí, la vi | cl15-vio-replay + toco-MIE16 | «Aplicar»: `Buenisimo. Si querés que lo apliquemos en tu marca, aplicá acá 👇` |
| Todavía no | toco-MIE16 | «Ver la repetición»: `Te la dejo de nuevo, está arriba hasta el viernes a las 23:59 👇` |

**JUE17 · jueves 17/12 12:00** · plantilla `cl17_post_vie20` ({{1}} = nombre, {{2}} = `cl15_lugares`, {{3}} = `cl15_link_aplicacion`) o el mismo texto como interactivo [Quiero aplicar | Tengo dudas], con las mismas respuestas que el miércoles (tag toco-JUE17).

**VIE18 · viernes 18/12 12:00 · cierre** · plantilla `cl17_post_sab21` ({{1}} = nombre, {{2}} = `cl15_link_aplicacion`) o el mismo texto como mensaje con botón «Aplicar».

Si la espera del viernes ya pasó, sacá al contacto del workflow.

## W05 · Respondió

Duplicá `cl17 · W05 · Respondió`: disparador "El cliente ha respondido" (WhatsApp), filtro = el tag de opt-in del 15/12, acción: quitar `cl15-reactivacion-pendiente`. Reingreso activado.

# PARTE 5 · Lo que me tenés que pasar al final

1. El estado de las 9 plantillas.
2. La lista de workflows `cl15` creados (todos en borrador) y lo que no pudiste armar.
3. Las dudas o diferencias que encontraste con lo que te describí.

No publiques nada. La prueba con contactos reales y la publicación las hacemos juntos después.
