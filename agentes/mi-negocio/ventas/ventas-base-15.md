# Ventas: prometer lo que se entrega (base 15)

Armado el lunes 14/12/2026, un día antes de la clase del 15/12. Baja a tierra el marco **Ventas** del mapa del plan y la §5 de la [base 15](../bases/15-plan-desde-las-llamadas.md). Todo lo que acá choca con los guiones viejos lo reemplaza: los guiones ([B2B](llamadas-b2b-b2c/01-script-llamada-b2b-genesis.md) y [B2C](llamadas-b2b-b2c/02-script-llamada-b2c-mentoria.md)) ya apuntan a este documento.

> Convenciones: «» = textual de una llamada. `[DECIDIR · quién]` = decisión que falta. Repo público: sin nombres de clientes ni de leads.

**Qué resuelve:** P2 (el cliente que entra no es el que el programa espera), P1 (se vende personalizado y se entrega grupal) y P6 (se pierde plata por falta de seguimiento).

---

## 0. Lo urgente, hoy lunes 14/12 (dato del harness de esta madrugada)

| Alerta | Cuántos | Qué se hace hoy | Quién |
|---|---|---|---|
| Leads calificados de la clase del 15/12 sin contactar hace más de 24 h | **28**, los más viejos con 6 días esperando, todos asignados al mismo SDR | Repartirlos hoy entre el SDR y el setter o alguien del equipo (ver §6). Mensaje de la §6.2 a todos antes de las 14 h; llamada a los que contesten | Santi asigna, SDR y setter ejecutan |
| Llamadas de venta del 14/11 sin resultado cargado | **3** | Que el closer cargue asistencia y resultado. Si no cerraron, entran al seguimiento de la §4 desde el paso 14 días | Closer |
| Cuotas vencidas | 7 | Fuera de Ventas: va por cobranzas (Entrega 3) | Operador |

**Regla:** un lead calificado se contacta antes de las 24 h. Si el SDR no llega, se reparte; no se espera.

---

## 1. Calificar por etapa, además de por capital

Hasta ahora se calificaba por plata (B2C: más de USD 3.000 para invertir; B2B: USD 100 a 500+ por día en Meta). Con eso solo, se le vendió OS a gente que todavía tenía que validar: **en el último onboarding, solo 3 de 21 tenían una marca andando.**

### 1.1 Las 6 preguntas (setter, SDR y closer hacen las mismas)

| # | Pregunta | Qué escuchás | Campo en Platform (`lead_launches`) |
|---|---|---|---|
| 1 | ¿Hoy vendés? ¿Qué vendés y por dónde? | Sí / no / testeando | `sells_today`, `sells_what` |
| 2 | ¿Cuánto facturás por mes, más o menos? ¿Cuánto ponés por día en Meta? | Número | `inversion_meta` y nota |
| 3 | ¿Ese producto lo venís vendiendo estable? ¿Aguanta unos USD 60 por día en Meta durante 3 días y te deja plata? | Es el criterio de Manu de «validado» | nota |
| 4 | ¿Cada cuánto se termina? ¿Te vuelven a comprar? | Recompra natural o no | `repurchase_cycle` |
| 5 | Si es suplemento o cosmético: ¿tiene registro sanitario? ¿Facturás las ventas? | En regla o no | nota |
| 6 | ¿Con cuánto capital contás para stock y pauta? | Número | `capital` |

### 1.2 El carril sale de las respuestas, no de las ganas del lead

| Lo que contestó | Carril | Qué se vende |
|---|---|---|
| Vende, el producto aguanta ~USD 60/día durante 3 días y es rentable, tiene recompra natural, tiene caja y está en regla | **Suscripción** | Genesis OS (`lane = os`) |
| Vende y tiene todo lo anterior, **pero no está en regla** (sin registro o sin facturar) | **Suscripción, después de regularizar** | OS con la condición dicha en la llamada: «la suscripción arranca cuando esté en regla». Si no lo acepta, Lite |
| Vende pero no es estable, o no es rentable, o todavía testea | **Validar** | Genesis Lite (`lane = lite`) |
| No vende y tiene capital | **Validar** | Genesis Lite |
| No vende y no tiene capital (menos de USD 3.000) | Sin llamada | Contenido y clase (`lane = sin_llamada`) |
| Gasta más de USD 500/día en Meta o factura decenas de millones por mes | **Lead grande** | Llamada con Manu (§5) |

**Lo que no se hace:**
- Venderle OS al que tiene que validar «porque quiere» o porque puede pagarlo. Se le vende Lite y se le dice que el pase a OS es el paso siguiente.
- Presentar Lite como «OS barato». Son dos momentos distintos de la marca.

La frase para el que quiere OS y le toca Validar:

> Te voy a ser honesto: si hoy te vendo OS, te cobro por montar una suscripción sobre un producto que todavía no sabemos si vende. La suscripción multiplica lo que ya funciona; si no hay nada andando, multiplica cero. Primero validamos el producto en el carril Validar, y cuando lo valides, el pase a OS es el paso siguiente. Hoy tenemos clientes de Lite que ya están para pasar.

---

## 2. Qué incluye cada programa: las mismas palabras en el guion, el contrato y el campus

Este es **el texto único**. El closer lo dice así, el contrato lo dice así y el campus lo dice así. Si algo cambia, cambia en los tres. Es un borrador armado desde la §4.2 de la base 15: **Manu lo tiene que aprobar antes del cierre del carrito del 15/12** (tarea T6 del mapa).

### Genesis Lite · carril Validar · USD 2.000

> Para el que arranca o todavía no tiene un producto validado. **La promesa: llegar a un producto que vende y es rentable**, con el criterio de Manu: aguanta unos USD 60 por día durante 3 días y te deja plata.
>
> - **Un plan de 8 semanas en el campus**, con tareas por semana:
>   - Semanas 1 y 2: cuenta y fanpage calientes, cuenta de respaldo y checkout armado.
>   - Semanas 3 a 6: testeo por concepto y primeros ganadores.
>   - Semanas 7 y 8: escalado y criterio de validado.
> - **Los SOPs de Manu en video**: cada tema técnico explicado una vez, para volver a verlo cuando lo necesites.
> - **Una grupal Validar por semana**, de 60 minutos, con agenda: mandás tu pregunta por formulario hasta 24 h antes y tenés tu caso con tiempo propio.
> - **Soporte por escrito**, con respuesta en menos de 24 horas hábiles.
> - **Al validar, el pase a OS.**

### Genesis OS · carril Suscripción · USD 5.000 · 4 meses

> Para el que ya vende, tiene un producto con recompra, tiene caja y está en regla. **La promesa: tu suscripción lanzada antes del día 45 y tus primeros suscriptores pasando el cuarto cobro**, que es donde se quedan.
>
> Todo lo de Lite, más:
> - **Diagnóstico de suscripción en la primera semana**: tus números (margen, recompra, ticket, cuánto podés pagar por cliente).
> - **Una llamada 1 a 1 cada dos semanas** (8 en los 4 meses), con agenda que se manda antes. `[DECIDIR · Manu: frecuencia exacta y si la toma Manu o el coach]`
> - **Revisión semanal de tu cuenta publicitaria y tus números**, por escrito o en un video corto.
> - **El sistema de suscripción**: checklist de lanzamiento, portal anti-baja y el playbook de los primeros 3 cobros.
> - **Una grupal OS aparte**, solo con marcas en tu etapa.

### Las palabras que se dejan de usar

| Se decía | Por qué se saca | Se dice |
|---|---|---|
| «Personalizado» | Un cliente OS reclamó en una llamada grabada que pagó personalizado y recibe grupales, y Manu le dio la razón | «Una llamada 1 a 1 cada dos semanas y una revisión semanal de tu cuenta» |
| «Chat 1 a 1 directo con Manu y José» | José deja de ser coach el 1/1, y el chat directo sin tiempo de respuesta es lo que hoy se pierde en Discord | «Soporte por escrito, con respuesta en menos de 24 h hábiles» |
| «Sesiones 1 a 1 con Manu cuando las pidas» | Sin límite no se puede cumplir | La frecuencia de arriba |
| «3 grupales por semana» (Mentoría) | No es lo que se entrega | «Una grupal Validar por semana, con agenda» |
| «Hecho por nosotros» (OS) | Lo que se entrega es plan, revisión y 1 a 1: lo implementa el cliente con nosotros al lado | «Lo armamos con vos: vos implementás y nosotros revisamos cada semana» `[DECIDIR · Manu: si hay algo que de verdad hace el equipo, se nombra acá]` |
| «Es la última llamada» / «en noviembre no entra nadie» | Urgencia falsa | La fecha real de cierre del carrito |
| Cifras de ingresos prometidas | Meta ya bajó anuncios por «inversiones garantizadas» | La cuenta con sus números y los casos con captura |

---

## 3. Cómo termina cada llamada

**Ninguna llamada termina sin una de estas dos cosas:**
1. **Una fecha agendada** (pago, segunda llamada con el socio, o el primer seguimiento de la §4), cargada en Platform en `next_action_at`.
2. **Un «no» explícito**, cargado como finalizado con su motivo (`finalized_reason`).

«Lo pienso y te aviso» no es ninguna de las dos. La respuesta del closer:

> Dale, tiene sentido pensarlo. Para no dejarlo en el aire: ¿qué es puntualmente lo que tenés que pensar? … Perfecto. Te escribo el [día, a 2 días] a las [hora] y me decís sí o no. ¿Te queda bien?

### Nada de promesas sin dueño

En una llamada grabada se le prometió a un prospecto calificado una «auditoría gratis» y nunca se hizo. Desde hoy:
- **No se ofrece nada que no esté en este documento.** Si el closer o Manu ofrecen algo (un recurso, un análisis, un caso), se agenda en la llamada con fecha y queda en Platform como tarea con responsable.
- **La auditoría no se regala:** es el primer entregable del programa. En la llamada se ve el gap, no se arma el plan (ya estaba en el guion; ahora vale también para Manu).

### El reporte de 2 minutos después de cada llamada

En Platform (`sales_reports`), siempre, cierre o no:
- Carril (`lane`) y a dónde va (`goes_to`: OS, Lite, holding, nada).
- Dolor con sus palabras (`pain_quote`) y lo que lo hizo comprar o no (`buy_reason` / `no_close_reason`).
- Objeciones.

Lo que se carga acá alimenta el banco de ángulos del orgánico: es el mismo dato que usa Marketing.

---

## 4. Seguimiento a los 2, 7 y 14 días

Para todo lead calificado que tuvo llamada y no cerró ni dijo que no. Se carga en Platform con `followup_cadence` y el harness avisa cuando vence `next_followup_at`.

**La regla del caso:** cada seguimiento lleva un caso del **mismo nicho o la misma etapa** que el lead (de `testimonios/` o del caso documentado del mes), con captura y permiso. Nunca el mismo mensaje para todos.

### Día 2 · retomar lo que quedó pendiente

> Hola [nombre], ¿cómo va? Quedamos en hablar hoy. Me dijiste que lo que tenías que pensar era [lo que dijo]. ¿Lo pudiste ver? Decime si avanzamos o si preferís que lo dejemos acá, cualquiera de las dos está bien.

### Día 7 · un caso de alguien como él

> [Nombre], te paso esto porque me acordé de lo que me contaste de [su problema con sus palabras]. [Caso: alguien en su misma etapa / nicho, qué tenía, qué hizo, qué número logró, con captura]. Lo que cambió fue [la decisión clave]. ¿Seguís con ganas de resolver lo tuyo este mes?

### Día 14 · el cierre del seguimiento

> [Nombre], último mensaje sobre esto para no llenarte el WhatsApp. Si en algún momento querés retomarlo, escribime y lo vemos. ¿Lo dejamos acá o querés que hablemos esta semana?

- Si no contesta al día 14: se finaliza con motivo «sin respuesta» y pasa a la nutrición general (contenido y la próxima clase).
- Si contesta en cualquier paso: vuelve a tener `next_action_at` con fecha.
- **Audio o nota de video en vez de texto cuando se pueda.** Se decidió para la nutrición porque los textos sonaban «NPC»; vale igual para el seguimiento.

---

## 5. Lead grande: pasa por Manu

**Quién:** gasta más de USD 500 por día en Meta, o factura decenas de millones de pesos por mes. El setter o el SDR no lo pasan al closer: le agendan directo con Manu.

### La pregunta que define todo

Algunos no quieren una consultoría sino un socio. Pasó en una llamada grabada: «yo no quiero una consultoría, quiero alguien que sepa lo que sabés vos, que me escale y se lleve un porcentaje». Manu lo pregunta temprano:

> Antes de mostrarte nada: ¿vos lo querés hacer con tu equipo y que nosotros te guiemos, o buscás a alguien que se meta en la operación y vaya a porcentaje?

| Respuesta | Qué se hace |
|---|---|
| «Con mi equipo, que ustedes guíen» | Llamada de OS normal (guion B2B), con la calificación de la §1 |
| «Alguien que opere, a porcentaje» | **No se vende consultoría.** Se toman sus números y se le dice que se le responde por el holding en una fecha concreta (se agenda en la llamada). Va por el camino del holding, con criterio (marco Manu y holding): caja y stock mínimos, acuerdo escrito, y nunca antes de que el acuerdo con la primera marca esté por escrito |
| No sabe | OS. Si en los 4 meses la marca y la relación funcionan, el pase a socio se habla por un camino formal, no en medio de una llamada de entrega |

**Para la llamada con Manu:** la misma regla de la §3 (fecha o «no»), y el reporte lo carga el closer o el setter que la agendó, no Manu.

---

## 6. Setter para DMs y WhatsApp

`[DECIDIR · Santi y Mati: quién y desde cuándo]`. Con la alerta de hoy (28 leads sin contactar), **la propuesta es que arranque esta semana**, aunque sea medio tiempo, tomando los leads del webinar que el SDR no llega a tocar en 24 h y los DMs de Instagram.

### 6.1 Qué hace y qué no

| Hace | No hace |
|---|---|
| Contesta DMs y WhatsApp en menos de 1 h en horario laboral | No vende ni da precios |
| Hace las 6 preguntas de la §1 por chat o audio | No promete nada que no esté en la §2 |
| Asigna carril provisorio y lo carga en Platform | No le dice al lead que «no califica»: lo lleva a la clase o al contenido |
| Agenda la llamada con el closer (o con Manu si es lead grande) y le pasa el resumen | No deja un lead sin próximo paso |

### 6.2 Guion

**Primer mensaje (lead del webinar o DM con palabra clave):**

> Hola [nombre], soy [nombre] del equipo de Manu. Vi que te anotaste a la clase de [día] / que escribiste [palabra]. Para mandarte lo que te sirve a vos: ¿hoy ya vendés algo o estás arrancando?

**Si vende:**

> Buenísimo. ¿Qué vendés y más o menos cuánto facturás por mes? ¿Y ese producto te vuelve a comprar la gente o es de una sola vez?

Seguir con las preguntas 3 a 6 de la §1, de a una, como charla. Si arranca a contar el problema, dejarlo y anotar sus palabras.

**Si está arrancando:**

> Perfecto, la mayoría de los que entran están en esa. ¿Ya testeaste algún producto o todavía no? ¿Con cuánto contás para arrancar, entre stock y pauta?

**Pase a la llamada (si califica):**

> Por lo que me contás, tiene sentido que lo veas con [closer / Manu] en una llamada de 45 minutos: ve tus números y te dice qué camino tiene sentido para vos. ¿Te queda mejor [día y hora] o [día y hora]?

**Si no califica todavía:**

> Te soy honesto: para lo que hacemos en el programa hoy te conviene primero [ver la clase / este video del SOP]. Te lo paso y en unos días te pregunto cómo te fue. ¿Dale?

### 6.3 El traspaso al closer (antes de la llamada)

Cargado en Platform (`sdr_notes`) y en el grupo del lead:
- Carril provisorio y las respuestas a las 6 preguntas.
- El dolor con sus palabras, entre comillas.
- Qué vio (clase, reel, palabra) y qué espera de la llamada.

El closer no repite las preguntas: las confirma y profundiza.

---

## 7. Todo queda en Platform

Platform ya tiene casi todo lo necesario. No hay que construir nada para arrancar; hay que **cargarlo siempre**.

| Momento | Qué se carga | Dónde |
|---|---|---|
| Primer contacto del setter o SDR | Respuestas de la §1, carril provisorio, notas | `lead_launches`: `sells_today`, `sells_what`, `repurchase_cycle`, `capital`, `lane`, `sdr_notes` |
| Agenda | Llamada con closer o Manu | `sales_calls` |
| Después de la llamada | Asistencia, resultado y reporte | `sales_calls.result`, `sales_reports` |
| No cerró y no dijo que no | Cadencia de seguimiento y próxima fecha | `followup_cadence`, `next_followup_at`, `next_action_at` |
| «No» o día 14 sin respuesta | Finalizado y motivo | `finalized_reason` |

**Las alertas del harness que miran esto** (ya existen): leads calificados sin contactar en 24 h y llamadas pasadas sin resultado. **Falta una:** leads con llamada que no cerraron y no tienen próximo paso (`next_action_at` vacío y no finalizados). `[Pedir al campus · Santi]`

**La métrica:** leads calificados sin próximo paso = 0 (base 15, §11). Se mira los lunes.

---

## 8. Tareas de Ventas

| Tarea del mapa | Qué es | Quién | Cuándo | Estado |
|---|---|---|---|---|
| — | Repartir los 28 leads calificados sin contactar | Santi | Hoy 14/12 | **Nuevo, urgente** |
| — | Cargar resultado de las 3 llamadas del 14/11 | Closer | Hoy 14/12 | **Nuevo** |
| T5 | Guion del closer: calificar por etapa | Mati | Antes del 15/12 | Hecho en los guiones B2B y B2C: apuntan a la §1 |
| T6 | Qué incluye Lite y OS | Santi con Manu | Antes del cierre del carrito | Borrador en la §2: **falta que Manu lo apruebe** |
| T14 | Mismas palabras en guion y contrato | Mati | Esta semana | Guiones listos con la §2. Falta pasar la §2 al contrato y al campus cuando Manu apruebe |
| T28 | Setter: quién y desde cuándo | Mati | Antes del 31/12 | Guion y criterio listos (§6). Falta la persona |
| T29 | Seguimiento de los leads sin próximo paso | Mati | Antes del 31/12 | Mensajes listos (§4). Arranca con los del 15/12 |
| — | Alerta de leads sin próximo paso en el harness | Santi | Antes del 31/12 | Pedir al campus |
