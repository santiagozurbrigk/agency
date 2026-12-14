# Manu y holding: horas fijas por frente (base 15)

Armado el lunes 14/12/2026. Baja a tierra el marco **Manu y holding** del mapa del plan, y las §7 y §8 de la [base 15](15-plan-desde-las-llamadas.md). Se apoya en [`../investigacion/llamadas-manu-2026-11/patrones.md`](../investigacion/llamadas-manu-2026-11/patrones.md) §1 y §6, y en Platform (`clients`, `class_slots`, `tasks`), leído hoy.

> Convenciones: «» = textual de una llamada. `[DECIDIR · quién]` = decisión que falta. `[PROPUESTA]` = lo propone este documento y alguien lo tiene que confirmar. Repo público: sin nombres de clientes ni de marcas.

**Qué resuelve:** P7 (el tiempo de Manu está repartido en cuatro frentes y la consultoría es el menos atendido) y P9 (el holding se mezcla con la consultoría). De costado, P3: todo lo que Manu repite pasa a SOP o a mensaje.

---

## 0. Los datos que ordenan todo

| Dato | De dónde |
|---|---|
| En un mes, ~20 h de llamadas grabadas: ~7 con clientes, ~6 con el equipo y ~7 en el holding y la primera marca asociada. La consultoría, que es lo que se vende, se lleva un tercio. | Patrones §1 |
| En las reuniones internas (50 a 87 min) las decisiones ocupan 10 a 15 min. | Patrones §1 |
| En los 1 a 1 con clientes avanzados, más de la mitad puede ser charla de negocios ajenos a la entrega. | Patrones §1 |
| Clientes activos: 6 de Genesis OS, 9 de Genesis Lite y 1 de Fast Subscription. | `clients` |
| Grupales: 4 por semana a las 19 h (lunes y miércoles José, martes y jueves Manu). 3 de las 4 mezclan OS, Lite y OG. Los 1 a 1 no tienen día ni hora. | `class_slots` |
| **26 tareas abiertas a nombre de Manu, 13 vencidas** (la más vieja, del 16/11). Casi todas son del plan evergreen (base 12), que la base 15 reemplaza en lo que choca. | `tasks` |
| **La primera marca del holding pasa a operación diaria desde diciembre.** El holding crece y no tiene tope. | Patrones §6 |

**Conclusión:** a Manu no le falta tiempo para la entrega porque trabaje poco, sino porque no tiene bloques. Todo entra como llamada, sin agenda, y lo que más crece (el holding) es lo que menos se vende. El plan es: bloques fijos por frente, menos llamadas internas, una lista de tareas que sea real y todas las decisiones pendientes en una sola sesión.

---

## 1. Semana tipo

`[PROPUESTA]` `[DECIDIR · Manu]` Respeta lo que ya existe (grupales a las 19 h, bloque de cámara del jueves de Marketing) y deja las mañanas de lunes a miércoles para equipo y clientes.

| Día | Mañana | Tarde y noche |
|---|---|---|
| Lunes | 10:00-11:00 **Reunión de equipo** (agenda y acta, §2) · 11:00-11:30 **Revisión de rojos** del semáforo | Marcas propias · 19:00 grupal Validar (coach) |
| Martes | **Holding** (bloque 1) | Marcas propias · 19:00 **grupal Validar (Manu)** |
| Miércoles | 10:00-12:15 **1 a 1 de OS** (3 de 45 min) | Marcas propias · 19:00 grupal Validar (coach) |
| Jueves | 09:00-12:00 **Bloque de cámara** (SOPs, YouTube y reels) | Marcas propias · 19:00 **grupal OS (Manu)** |
| Viernes | **Holding** (bloque 2) | Marcas propias |
| Todos los días | 12:30 y 18:30: **mensajes**, 30 min cada bloque | |

### Horas por frente

| Frente | Horas por semana | Qué entra |
|---|---|---|
| Entrega Genesis | ~6,5 | 2 grupales de 60 min, 3 × 1 a 1 de OS (cada cliente OS tiene uno cada dos semanas), revisión de rojos |
| Cámara | 3 | El bloque del jueves |
| Equipo | 1 + mensajes | La reunión del lunes. Los mensajes (5 h por semana en total) se reparten entre todos los frentes |
| Holding y marca asociada | `[DECIDIR · Manu]` propuesta: **6 h, en 2 bloques** | Con tope. Lo que no entra pasa a la semana siguiente o lo toma su equipo |
| Marcas propias | El resto | |

**Cómo se arma:** el 1 a 1 cada dos semanas sale del texto único de Ventas ([`../ventas/ventas-base-15.md`](../ventas/ventas-base-15.md) §2), que Manu todavía tiene que aprobar. Si aprueba otra frecuencia, cambia el bloque del miércoles. Con 6 clientes de OS son 3 llamadas por semana; con 10, son 5 y el bloque pasa a 4 h.

**Las grupales:** hoy 3 de las 4 mezclan programas. Desde la primera grupal con formato nuevo, se separan por carril: lunes y miércoles Validar con el coach (José hasta el 1/1, después el coach nuevo), martes Validar con Manu y jueves OS con Manu. El formato es el de la base 15 §4.3.

---

## 2. Reglas de las reuniones y de los pedidos

### 2.1 Reunión de equipo (lunes, 60 min como máximo)

1. **Agenda escrita el domingo a la noche,** en el canal del equipo. Sin agenda no hay reunión.
2. **Cada punto dice qué se necesita:** decidir, informar o pedir ayuda. Los «informar» se mandan por escrito y no se tratan en la reunión.
3. **Orden:** primero lo que necesita una decisión de Manu, después el resto.
4. **Acta al terminar:** decisión, quién y para cuándo. La escribe Santi y se sube al canal en el día. Plantilla A.
5. **Nada de charla social dentro de la hora.** Si sobra tiempo, se termina antes.

### 2.2 Cómo se le pide algo a Manu

| Qué | Por dónde | Formato | Plazo de respuesta |
|---|---|---|---|
| Una decisión | Mensaje escrito o la reunión del lunes | Plantilla B: contexto en 3 líneas, opciones, recomendación, para cuándo | 48 h por mensaje, o el lunes |
| Un dato que solo él tiene (un número, una captura, una frase) | Mensaje escrito | Qué falta, para qué pieza y para cuándo | En el bloque de mensajes del día |
| Aprobar un texto o un guion | Mensaje con el texto | Lo que cambió, marcado | 48 h. Si no contesta, se va con el texto y él corrige después |
| Una grabación | El bloque del jueves | El guion en el teleprompter el miércoles | Nunca fuera del bloque |
| Una urgencia (cuenta caída de un cliente OS, un cobro, un problema legal) | Llamada o audio | — | En el momento |

**La regla:** lo que se resuelve con un SOP o con un mensaje no lleva llamada. Si alguien pide una llamada, primero se pregunta si alcanza con un audio.

### 2.3 Los 1 a 1 de OS

- 45 min, en el bloque del miércoles. El cliente manda la agenda 24 h antes (ya existe el formulario de llamada en Platform, `forms` y `form_responses`).
- Abre con la revisión de los compromisos de la última llamada y cierra con los nuevos, cargados en el campus.
- Los temas que no son de su marca (otros negocios, competidores, terceros) se cortan: «eso lo hablamos en otro momento». Si el cliente quiere hablar de sumarse como socio, se toma el dato y va por el camino formal del holding (§5.4), no dentro de la llamada de entrega.

---

## 3. Lo que Manu deja de hacer

| Hoy lo hace Manu | Pasa a | Desde |
|---|---|---|
| Responder en vivo las dudas que ya tienen respuesta | Link al SOP (biblioteca de entrega) | A medida que se graban los SOPs |
| Casos del carril Validar en las grupales de lunes y miércoles | Coach nuevo, con la matriz de inserción (mira, hace supervisado, hace con revisión, hace solo) | Antes del 1/1 |
| Responder DMs de prospectos | Setter | Cuando se elija |
| Guionar y editar | Santi y Mati guionan; el editor edita | Ya; el editor cuando haya presupuesto |
| Cobranzas, semáforo y resúmenes de las grupales | Operador `[DECIDIR · Manu y Santi]`. Los resúmenes los escribe el coach de cada grupal | Esta semana |
| Llamadas internas para informar | Mensaje escrito | Ya |
| Llamar a los clientes en rojo | El coach para Lite; Manu solo para OS | Con el semáforo |

---

## 4. Las 26 tareas abiertas en Platform

Hoy la lista de Manu no sirve para saber qué tiene que hacer: la mitad está vencida y gran parte viene de un plan que cambió. `[PROPUESTA]` Santi la limpia con Manu en 20 minutos, en la reunión del lunes, con estos criterios:

| Qué hacer | Cuáles | Cuántas |
|---|---|---|
| **Cerrar como superadas** | Grabaciones con fecha pasada del plan evergreen (ads del webinar y post-webinar del 16 y 17/11, grabación extraordinaria del 23/11, «Estudio» de las semanas 2 y 3, grabación de la semana del 30/11), la aprobación del texto de la semana puente, la historia y el hype de la semana 0, el test del SOP 01 y el reporte por fases de las llamadas del 17/11 | 11 |
| **Juntar en una sola decisión** | Las 3 tareas sobre qué se le entrega a S3 dentro de OS: se resuelven con el texto único de qué incluye OS (Ventas §2) | 3 → 1 |
| **Pasar a la lista de datos** (§4.1) | Los otros 6 «Datos pendientes» del evergreen | 6 |
| **Pasar al bloque del jueves** | TikTok crudos, flywheel v2 | 2 |
| **Reasignar** | Onboarding retroactivo de 3 clientes (al coach), testimonios (a Mati, que los pide en el momento del logro), «1 WhatsApp más» (al operador) | 4 |

Después de la limpieza, en la lista de Manu quedan solo sus decisiones (§5) y lo que graba. Regla: **ninguna tarea de Manu sin fecha, y ninguna vencida más de 7 días** sin que se cierre o se le cambie la fecha en la reunión del lunes.

### 4.1 Datos que solo Manu tiene

Se le piden juntos, por escrito, una sola vez, y los contesta en un bloque de mensajes:
1. El monto que se cobra el 1 de cada mes (para el VSL).
2. El margen real y la captura de la pauta apagada.
3. El período y las capturas antes y después del caso de un cliente.
4. Las frases y capturas marcadas para confirmar en los guiones de cada semana.
5. El día 1 y las semanas por fase para «Por dentro».
6. El primer cliente OS con un cobro recurrente (cuando ocurra).
7. **La ficha única de números propios** (Marketing §1.1), con captura: 3.943 suscriptores, 7,2% de bajas, CAC de USD 18 contra 36 y 77% de retención. Y una sola cifra de facturación, si se va a usar.

---

## 5. Holding: separarlo de la consultoría

### 5.1 Reglas

1. **Es otro negocio, con otro tiempo y otra caja.** Tiene su tope de horas (§1) y su propia cuenta. No se pagan gastos del holding con la caja de Genesis ni al revés.
2. **No se usa como prueba de la consultoría** hasta que tenga resultados con números propios.
3. **El equipo de Genesis no trabaja para el holding sin acuerdo.** Si una persona del equipo opera una marca del holding, queda escrito cuántas horas y quién las paga.
4. **Los clientes de la consultoría pasan a socios solo por el camino formal** (§5.4).

### 5.2 Antes de sumar la segunda marca

| Qué | Hoy | Quién | Para cuándo |
|---|---|---|---|
| Acuerdo escrito con la primera marca, con un solo set de números | El reparto cambió entre llamadas (una versión con 40% de fondo y el resto en partes iguales, otra con 40/30/30) y también la facturación base | Manu y su socio | Antes de cobrar el primer porcentaje |
| Quién paga el equipo operativo y desde cuándo | Genesis pone equipo antes de cobrar y no está claro quién lo paga | Manu y su socio | En el acuerdo |
| Criterio de caja y stock mínimos para operar una marca | La primera marca arrancó con poco stock y sin caja para producir | Manu | Antes de evaluar la segunda |
| Estructura legal y fiscal del porcentaje | Sin definir | Contador y abogado | Antes de cobrar |
| Accesos con cuentas propias e invitaciones | Se compartieron contraseñas por chat y se apagó la verificación en dos pasos | Quien opere la marca | **Esta semana** |
| One-pager de capacidad (§5.3) | Un socio de la marca lo pidió | Santi arma, Manu aprueba | Antes de la segunda marca |

### 5.3 One-pager de capacidad del holding (estructura)

La pregunta que cualquier dueño va a hacer: «¿hay realmente capacidad para sostener una nueva marca? ¿Con cuánta gente la escalás?». Una página con:
1. Qué hace el holding (operación, equipo, sistemas y logística) y qué pone la marca (marca, producto al costo y stock).
2. El equipo por marca, con rol y horas.
3. Los sistemas propios (panel de finanzas y stock, fábrica de anuncios, bandeja de atención).
4. El primer mes con una marca: los 7 pasos de entrada (filtro, información, sistemas, agentes especialistas, revisión humana, prioridades, optimización).
5. Cuántas marcas se pueden operar con el equipo de hoy, y qué hace falta para la siguiente.
6. Casos: solo con números propios y con permiso por escrito.

### 5.4 Camino formal de cliente a socio

1. Si en una llamada de venta o de entrega un dueño pide «alguien que opere, a porcentaje», se toma el dato y se le dice que se le responde por otro camino, con fecha (Ventas §5).
2. El caso entra en el bloque del holding, no en el de entrega.
3. Se evalúa con los criterios del holding (escalabilidad, unit economics, caja y stock mínimos, sin claims agresivos).
4. Si avanza, la conversación sale de la consultoría: otra llamada, otro canal y otro acuerdo.
5. Mientras tanto, si es cliente, sigue en su carril de entrega como cualquier otro.

---

## 6. Las decisiones que le tocan a Manu

`[PROPUESTA]` **Una sola sesión de decisiones de 60 min esta semana**, con Santi, después de la clase del 15/12 y antes del cierre del carrito. Cada decisión va con la plantilla B y una recomendación. Lo que no se decide ahí, se decide el lunes siguiente.

| # | Decisión | Recomendación | Bloquea |
|---|---|---|---|
| 1 | Aprobar el texto único de qué incluye Lite y OS, con la frecuencia del 1 a 1 | 1 a 1 cada dos semanas, 45 min | El contrato, el campus y el guion del closer |
| 2 | Las dos contradicciones de la clase | Las propuestas de Marketing §1.3 | La clase del 15/12 (**antes**) |
| 3 | Cómo se presentan las capturas de José | Sin la palabra «alumno» | Los anuncios |
| 4 | Semana tipo (§1) | La de este documento | Todo lo demás |
| 5 | Horas del holding por semana | 6 h en 2 bloques | El tope del holding |
| 6 | Quién es el operador | — | Cobranzas y semáforo |
| 7 | Fecha de entrada y alcance del coach nuevo | Antes del 21/12, para que haga la matriz con José | El 1/1 |
| 8 | Presupuesto para un editor | Sí, desde enero | Todo el sistema de contenido |
| 9 | Renovación de OS a los 4 meses | — | Los OS que terminan primero |
| 10 | Pausa de acceso por falta de pago: actuales o solo nuevos | Solo nuevos, y a los actuales se les avisa | Las 7 cuotas vencidas |
| 11 | Oferta de USD 800 | Postergar hasta que la entrega esté ordenada | — |

---

## 7. Cómo se mide

Los viernes, 10 min, Santi con el calendario de Manu:

| Métrica | Meta |
|---|---|
| Horas en llamadas internas por semana | 2 o menos |
| Horas en el holding | Dentro del tope |
| Horas de entrega Genesis | Las de la semana tipo |
| Tareas de Manu vencidas hace más de 7 días | 0 |
| Decisiones pendientes con más de 2 semanas | 0 |
| Grabaciones fuera del bloque del jueves | 0 |

---

## 8. Plantillas

**A · Acta de la reunión del lunes**

> Reunión de equipo · [fecha] · [quiénes]
> Decisiones:
> 1. [decisión] · quién: [nombre] · para cuándo: [fecha]
> 2. …
> Quedó pendiente: [tema] · se decide: [fecha]

**B · Pedido de decisión a Manu**

> Decisión: [en una línea]
> Contexto: [3 líneas como máximo]
> Opciones: A) … B) …
> Recomiendo: [A o B], porque [una línea]
> Necesito la respuesta para: [fecha], porque bloquea [qué]

**C · Corte de un tema ajeno en un 1 a 1**

> Eso me interesa, pero hoy esta hora es para tu marca. Lo anoto y lo hablamos en otro momento. Volvamos a [compromiso].

---

## 9. Tareas

| Qué | Quién | Cuándo |
|---|---|---|
| Sesión de decisiones (§6) | Manu y Santi | Esta semana, antes del cierre del carrito |
| Decidir las contradicciones de la clase | Manu y Santi | **Antes de la clase del 15/12** |
| Accesos del holding con cuentas propias y verificación en dos pasos | Quien opere la marca | Esta semana |
| Limpiar las 26 tareas de Platform (§4) | Santi con Manu | Reunión del lunes 21/12 |
| Pedido único de datos (§4.1) | Santi | Esta semana |
| Cargar la semana tipo en el calendario de Manu | Santi | Cuando Manu la apruebe |
| Separar las grupales por carril en `class_slots` | Santi | Con la primera grupal de formato nuevo |
| One-pager de capacidad del holding | Santi arma, Manu aprueba | Antes de la segunda marca |
| Acuerdo escrito con la primera marca, contador y abogado | Manu y su socio | Antes de cobrar el primer porcentaje |
