# Tracking del setteo orgánico · propuesta v1

Documento base para seguir puliendo. Cubre desde que alguien escribe una palabra hasta que entra a la llamada de cierre. Está armado sobre lo que **ya existe** en Genesis Platform (tablas `leads`, `lead_launches`, `lead_events`, `content_pieces`, `ghl_appointments`, `sales_calls`, `landing_visit_log` y el funnel `evergreen-organico`), para no duplicar nada.

> Marcas: **[AUTO]** lo carga una integración, **[1 CLIC]** lo marca alguien con un botón (el CRM guarda quién y cuándo), **[MANO]** lo completa el setter o el triager.

---

## 1. Reglas del recorrido que asume este tracking

- **Toda la conversación de setting es por DM de Instagram**, desde la cuenta de Manu. Ningún punto de contacto manda a WhatsApp.
- **WhatsApp aparece recién cuando el lead agenda**: triage, grupo con el closer, recursos y recordatorios.
- Los 4 puntos de contacto son **reel, historia, bio de Instagram y YouTube**.
- **Entre la agenda y la llamada hay 2 días como mínimo, sí o sí.** El calendario de GoHighLevel tiene un aviso mínimo de 48 h, así no ofrece horarios antes. **Al lead nunca se le dice que la espera es a propósito: para él, la agenda está llena** y esos son los primeros huecos libres. Uso interno: esos 2 días son para nutrir: VSL, caso, un SOP o herramienta, el recurso de su problema y la tarea de traer 3 números.

---

## 2. Cómo sabemos por dónde entró cada lead

El canal lo da **el tipo de disparador de ManyChat**, no la palabra. Con la palabra se sabe qué dolor o subavatar trae; con el disparador, por dónde llegó. Así la misma palabra (por ejemplo, CUENTA) se puede usar en un reel, una historia y un video de YouTube sin perder el origen.

| Canal | Qué hace la persona | Disparador de ManyChat | Qué sabemos | Automático |
|---|---|---|---|---|
| **Reel** | Comenta la palabra en el reel | «Comentario en publicación», **una automatización por reel** | Canal = reel, la pieza exacta, la palabra | Sí |
| **Historia** | Responde la historia con la palabra (o toca el sticker) | «Respuesta a historia» | Canal = historia, la palabra. La pieza: si la automatización es para una historia puntual, exacta; si es «cualquier historia», la del día (el CRM la cruza con `content_pieces` por fecha) | Sí |
| **Bio** | Escribe por DM una **palabra exclusiva de la bio** (por ejemplo, GENESIS) o toca el link de la bio | «Palabra clave por DM» con la palabra de bio, o **link de referencia** `ig.me/m/(cuenta)?ref=bio` | Canal = bio | Sí |
| **YouTube** | Toca el link de la descripción o del comentario fijado | **Link de referencia** `ig.me/m/(cuenta)?ref=yt-(código del video)` | Canal = YouTube y el video exacto | Sí |
| **YouTube «de oído»** | Escribe la palabra por DM a mano, sin tocar ningún link | «Palabra clave por DM» sin ref | Solo la palabra. Puede venir de YouTube o de un reel que vio sin comentar | **No.** Queda como `dm-sin-origen` y el setter pregunta una vez «¿por dónde nos encontraste?» [MANO] |

**Reglas para que funcione:**
1. **La palabra de la bio nunca se usa en otra pieza.** Si no, se confunde con el resto.
2. **YouTube siempre lleva el link de referencia**: en la descripción, en el comentario fijado y, si se nombra la palabra en el video, decir «tocá el link de la descripción» en vez de «escribime la palabra». Ese es el único modo de medir YouTube sin preguntar.
3. Si Manu quiere seguir diciendo la palabra en voz alta en YouTube, se puede sumar una **variante exclusiva para YouTube** (por ejemplo, CICLO-YT o una palabra distinta por video). Escribirla delata el canal aunque no toque el link.
4. **Cada pieza tiene un código** (el `id` de `content_pieces`) y ese código va en la automatización de ManyChat del reel, en el `ref` de YouTube y en el `utm_content` de cualquier link.
5. **Probar cada automatización desde una cuenta ajena el día que se carga.** Hoy la palabra que llega al CRM falla porque a ManyChat le falta el encabezado `X-Genesis-Secret` (las 2 llamadas que hay en `ingest_log` del endpoint `palabra` dieron ese error).

> **A verificar:** que la cuenta de ManyChat tenga habilitados los links de referencia de Instagram (`ig.me/m/...?ref=`). Si no, YouTube se resuelve con la palabra exclusiva por video (punto 3).

---

## 3. Qué pasa en ManyChat en el primer mensaje [AUTO]

Cuando entra la palabra, ManyChat:
1. Guarda en campos propios: `canal`, `pieza`, `palabra` y `fecha_entrada`.
2. Llama al endpoint `palabra` de Genesis Platform (con el encabezado `X-Genesis-Secret`) con `instagram`, `keyword`, `canal`, `pieza` y la fecha. El CRM crea o actualiza el lead y su `lead_launches` del lanzamiento `evergreen` vigente, con `entry_channel`, `entry_content_id`, `entry_keyword` y la etapa **Palabra recibida**.
3. Manda el video de la palabra y la pregunta.
4. Cuando la persona responde ese primer mensaje, vuelve a llamar al CRM y la pasa a **En conversación** (`answered = true`, con fecha). Así la tasa de respuesta por pieza y por canal sale sola.

**Primer contacto vs. último contacto:** si alguien que ya es lead vuelve a escribir otra palabra, **no se pisa el origen**. El primer canal queda en `entry_channel` y el nuevo se registra como evento en `lead_events` (tipo `palabra_repetida`). Para el reporte se usa el primero, y la ventana se puede configurar (ver punto 7).

---

## 4. Links con UTM

Los UTM solo sirven en links web. En este recorrido aparecen en tres lugares:

**a) El link de la agenda que manda el setter.** Es el más importante: une el DM con la cita de GoHighLevel. El link lo arma ManyChat con los campos del lead, así el setter no escribe nada:

```
(link del calendario)?first_name={nombre}&email={email}&phone={whatsapp}
  &utm_source=instagram
  &utm_medium={canal}          reel | historia | bio | youtube | dm-sin-origen
  &utm_campaign=evergreen-organico
  &utm_content={pieza}         código de content_pieces
  &utm_term={palabra}
  &sdr={setter}
  &ig={usuario de instagram}
```

Para tener nombre, email y WhatsApp antes de mandar el link, el setter dispara en ManyChat un paso de «datos para la confirmación». Pide WhatsApp y email con validación y los manda al CRM. Con eso, cuando llega la cita de GoHighLevel (endpoint `agenda`), el CRM la une al lead por email o teléfono **sin que nadie la cruce a mano**.

**b) Links de YouTube y de la bio que van a una landing (aplicación directa).** Llevan:
`utm_source=youtube|instagram`, `utm_medium=descripcion|comentario|bio`, `utm_campaign=evergreen-organico` y `utm_content={pieza}`. La landing ya los guarda en `landing_visit_log`.

**c) Los recursos de nutrición** (VSL, caso, recurso del problema). Conviene mandarlos con un link corto propio, del estilo `/r/(código)?l=(lead)`, que registre el clic y redirija. Así «¿vio los recursos?» deja de ser una pregunta y pasa a ser un dato [AUTO]. Si no se arma el redireccionador, queda como [MANO] en el chequeo de 24 h.

**Convención de nombres:** todo en minúscula, sin espacios ni tildes y con guiones. Una tabla de equivalencias en el CRM traduce el código a un nombre legible (`reel` → «Instagram · reel»), como hoy pasa con `source`.

---

## 5. Qué se registra, etapa por etapa

### Automático o con un clic

| Dato | Campo en el CRM | Cómo llega |
|---|---|---|
| Canal, pieza y palabra de entrada | `entry_channel`, `entry_content_id`, `entry_keyword` | [AUTO] ManyChat → endpoint `palabra` |
| Fecha y hora en que escribió | `lead_events` (tipo `palabra`) | [AUTO] |
| Respondió el primer mensaje | `answered` + fecha | [AUTO] ManyChat |
| Primera respuesta del setter (para la velocidad) | `lead_events` (tipo `sdr`, primer mensaje humano) | [AUTO] si ManyChat avisa cuando un humano toma la conversación; si no, [1 CLIC] «Lo tomé» |
| WhatsApp y email | `leads.phone`, `leads.email` | [AUTO] paso de datos de ManyChat |
| Agendó, día de la cita y UTM del link | `agendo`, `ghl_appointments`, `application_tracking` | [AUTO] GoHighLevel → endpoint `agenda` |
| Ruta: triage o directo | `route` / `lane` | [1 CLIC] el setter elige al agendar. La regla del divisor la puede sugerir el CRM con lo cargado |
| Triage hecho, chat, grupo creado y confirmado | `ghl_appointments.triage_at`, `chat_at`, `grupo_at`, `confirmado_at` (+ quién) | [1 CLIC] estos campos ya existen |
| Vio cada recurso | `lead_events` (tipo `recurso`) | [AUTO] con el link corto, o [MANO] |
| Se presentó a la llamada | `sales_calls.attendance` | [AUTO] por Fathom (cruza por email), o [1 CLIC] del closer |
| Resultado y caja | `sales_calls.result`, `amount_collected` | [MANO] del closer (ya existe) |

### A mano: lo mínimo que tiene que cargar el setter

Todo con listas desplegables, salvo la frase textual. La idea es que el registro completo tome menos de 1 minuto por lead.

| Cuándo | Campo | Valores |
|---|---|---|
| Al primer intercambio real | `real_conversation` | sí / no |
| Apenas se nota | `subavatar` | S1 breakeven · S2 tratamiento · S3 vende pero no construye |
| Durante la calificación | `sells_today`, `sells_what` | sí/no + qué y dónde |
| | `repurchase_cycle` | semanal · mensual · bimestral · trimestral · más |
| | `capital` | por rangos: menos de 2.000 · 2.000 a 5.000 · más de 5.000 · no dijo |
| | `wanted_when` | ya · este mes · 1 a 3 meses · sin apuro |
| Consecuencia | `pain` + `quote` | el dolor en una línea + **la frase textual** |
| Al cerrar el setting | `sdr_qualified` | califica / no califica |
| Si no califica o se cae | `no_cuenta_reason` | no vende hoy · sin capital · no responde · no le interesa · ya tiene a alguien · otro |
| Si queda pendiente | `next_action`, `next_action_at` | qué y cuándo (el CRM avisa) |
| Solo si no hay origen | `entry_channel` | reel · historia · bio · youtube · recomendación · otro |
| Triage | atendió · califica · motivo | lista + nota corta |

---

## 6. Las métricas

Todas se pueden cortar por **canal, pieza, palabra, subavatar y setter**, y por período.

### Volumen (cuánta gente entra y por dónde)
| Métrica | Cómo se calcula |
|---|---|
| Palabras recibidas | Leads con etapa ≥ Palabra recibida en el período |
| **Por canal** | Lo mismo, agrupado por `entry_channel`: reel, historia, bio, YouTube, sin origen |
| Por pieza y por palabra | Agrupado por `entry_content_id` y `entry_keyword` (`content_results` y `keyword_results` ya lo hacen por pieza y palabra; falta sumar el canal) |
| % sin origen | `dm-sin-origen` / total. **Alarma si pasa del 15%**: falta algún link de referencia |

### Embudo del setting (tasas, de un paso al siguiente)
| Paso | Métrica | Referencia |
|---|---|---|
| 1 | Responde el primer mensaje / palabras | ~50% (benchmark Limitless) |
| 2 | Conversación real / responde | — |
| 3 | Completa la calificación / conversación real | ~43% → ~33% por paso (benchmark) |
| 4 | Califica / completa | Línea de base propia |
| 5 | Agenda / califica | Línea de base propia |
| 6 | Va a triage / agenda (y el resto, directo) | Si sube, el setting se está acortando |
| 7 | Atiende el triage / va a triage · califica en el triage / atiende | Línea de base |
| 8 | Se presenta / agenda, **con y sin triage por separado** | Línea de base |
| 9 | Cierra / se presenta · caja | Del closer |

**Para el contenido:** la métrica norte por canal y por pieza es **llamadas que se presentan por cada 100 palabras** (y caja por cada 100 palabras cuando haya volumen). Así un reel que trae muchas palabras pero ninguna llamada no se confunde con uno bueno.

### Velocidad (los tiempos)
| Métrica | Meta |
|---|---|
| Primera respuesta del setter (mediana y % en menos de 20 min) | Menos de 20 min; alerta con cualquiera de más de 24 h |
| Palabra → agenda | Línea de base, en horas o días |
| Agenda → llamada de triage | Minutos (la ventana de oro es justo después de agendar) |
| Agenda → llamada de cierre | **Nunca menos de 2 días.** Alerta si entra una cita antes (por ejemplo, cargada a mano). Si pasa de 7, suele bajar el show rate |
| Material consumido antes de la call | Recursos abiertos / enviados por lead; cruzarlo con show rate y cierre para ver si la nutrición mueve la aguja |
| Sin actividad | Lead sin movimiento hace más de X días → aparece en «para seguir» |

### Del setter
Conversaciones atendidas por día, registros completos (meta: 90% o más), seguimientos hechos en fecha y agendas por cada 100 conversaciones.

---

## 7. Períodos y tiempos configurables

Dos cosas distintas que conviene no mezclar:

**a) El período del reporte** (filtro arriba del tablero):
- Hoy · 7 días · 14 días · 30 días · este mes · personalizado.
- **Comparar contra el período anterior** del mismo largo.
- **Modo cohorte o modo actividad.** Cohorte: «de los que escribieron la semana pasada, cuántos agendaron» (para comparar canales y piezas de forma justa). Actividad: «cuántas agendas hubo la semana pasada», vengan de cuando vengan (para la operación del día a día). Por defecto: cohorte para contenido y actividad para el equipo.

**b) Los tiempos del proceso** (una pantalla de configuración, guardada en `funnels.config` del funnel `evergreen-organico`):

| Parámetro | Valor inicial |
|---|---|
| Meta de primera respuesta | 20 min |
| Alerta de primera respuesta | 24 h |
| Seguimiento único por visto | 48 h |
| Lead «frío» sin actividad | 7 días |
| Llamar al triage después de agendar | 15 min |
| Espera mínima entre la agenda y la llamada | 2 días (aviso mínimo de 48 h en el calendario) |
| Recordatorios antes de la llamada | 24 h · 2–3 h · 30 min · 10 min |
| Ventana de atribución (si vuelve a escribir, sigue contando el primer canal) | 30 días |
| % sin origen que dispara la alarma | 15% |

Cambiar un valor no reescribe la historia: cada lead guarda la fecha real de cada evento y las métricas se recalculan con el valor nuevo.

---

## 8. Tablero mínimo sugerido

1. **Fila de arriba:** palabras · respuesta al 1.er mensaje · calificados · agendas · show rate · caja, con la flecha contra el período anterior.
2. **Por canal:** una fila por canal (reel, historia, bio, YouTube, sin origen) con el embudo completo y las llamadas por cada 100 palabras.
3. **Top piezas:** las 10 piezas con más agendas en el período y las 5 con muchas palabras y ninguna agenda.
4. **Velocidad:** la mediana de la primera respuesta por día y la lista de leads esperando respuesta hace más de 20 min.
5. **Para seguir hoy:** leads con `next_action_at` vencido, triages sin hacer y grupos sin crear.

---

## 9. Pendientes para definir

- [ ] Habilitar el link de referencia de Instagram en ManyChat y probarlo desde YouTube.
- [ ] Agregar el encabezado `X-Genesis-Secret` en el pedido externo de ManyChat al endpoint `palabra`.
- [ ] Configurar el aviso mínimo de 48 h en el calendario de GoHighLevel del orgánico.
- [ ] Armar la biblioteca de SOPs y herramientas por subavatar para el día 1 de la nutrición.
- [ ] Elegir la palabra exclusiva de la bio.
- [ ] Definir si YouTube usa solo el link o también una palabra propia por video.
- [ ] Sumar `entry_channel` a las vistas `content_results` y `keyword_results`, y el endpoint de «respondió el primer mensaje».
- [ ] Decidir si se arma el link corto de recursos (`/r/...`) o se marca a mano.
- [ ] Confirmar que el calendario de GoHighLevel acepta nombre, email y teléfono por URL y guarda los UTM (hoy guarda la URL completa en `attributionSource`).
