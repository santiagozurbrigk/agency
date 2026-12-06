# WhatsApp API · Clase del martes 15/12 · Plantillas

Sale del flujo del 17/11 (`../../2026-11-17-webinar/whatsapp/flujo-wsp-api/script-wsp-api-clase-17nov-V3-carga-ghl.md`). La idea es **editar las plantillas `cl17_*` que ya están aprobadas** y mandarlas de nuevo a revisión, en vez de crear plantillas nuevas: así los workflows del 17/11 ya las tienen conectadas y solo hay que duplicarlos y cambiarles fechas y tags.

## Cómo es el flujo del 17/11 (lo que se reusa)

- **5 workflows:** W01 Registro (bienvenida con video, mail, 2 preguntas de perfil, roadmap) · W02 Nutrición (una columna de esperas que mete al contacto en un workflow por envío: A a las 12:00 con pregunta, B a las 19:30) · W03 Día de la clase (cuenta regresiva de 10:00 a 19:35) · W04 Post-clase · W05 Respondió (saca el tag de reactivación cuando contesta).
- **Ventana de 24 hs:** si respondió en las últimas 24 hs, sale un interactivo gratis; si no, la plantilla (paga). Por eso solo hay plantilla para los envíos que abren el día (las A, el 10:00 del martes, la cuenta regresiva y el post-clase). Las B y las respuestas a botones no llevan plantilla.
- **Reactivación:** el que no responde una plantilla recibe una más al día siguiente; si tampoco responde, queda `fuera-nutricion` y solo vuelve el día de la clase.
- **Videos y fotos:** el archivo de la plantilla es solo la muestra para Meta. El real se elige en cada workflow con los valores `cl17_video_*` / `cl17_foto_*`. **Por eso las plantillas se mandan con los mismos videos del 17/11 y después se cambian sin volver a revisión.**

## Qué cambia en cada plantilla

| # | Plantilla | ¿Se edita? | Por qué |
|---|---|---|---|
| 1 | `cl17_i1_bienvenida` | **Sí** | Dice «martes 17». El video queda el del 17/11 |
| 2 | `cl17_i2_mail` | **Sí** | El mail 0 del 15/12 pide responder con un número del 1 al 4, no con SUSCRIPCIÓN |
| 3 a 8 | `cl17_d1a` … `cl17_d6a` | **Sí** | Las preguntas siguen la creencia de cada día del 15/12 |
| 9 | `cl17_d7_1000` | **Sí** | Las promesas de la clase son las del 15/12 |
| 10 a 12 | `cl17_d7_1700`, `_1745`, `_1800` | No | No nombran fecha ni promesas |
| 13 a 15 | `cl17_post_pudiste`, `_mie_estuvo`, `_mie_repeticion` | No | Genéricas |
| 16 | `cl17_post_vie20` | No (se usa el **jueves 17/12**) | «Quedan {{2}} lugares»: el nombre queda viejo, el texto sirve |
| 17 | `cl17_post_sab21` | No (se usa el **viernes 18/12**) | «Hoy a la noche cierro»: sirve para el cierre del viernes 18 |

**Límite de Meta:** una plantilla aprobada se puede editar **1 vez cada 24 hs y hasta 10 veces en 30 días**. Mientras está en revisión no se puede usar. Hay que revisar bien los textos antes de mandar, porque un error no se corrige hasta el día siguiente.

## Los textos nuevos (exactos)

### 1 · `cl17_i1_bienvenida` · encabezado VIDEO (el mismo del 17/11)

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

### 2 · `cl17_i2_mail` · encabezado IMAGEN (la misma)

```
Otra cosa, te acaba de llegar un mail mío con el asunto "Todavía NO estás adentro ⚠️"

Ojo que puede caer en principal, en promociones o en spam, te dejo la foto así lo encontrás

Respondelo con un número del 1 al 4, así sé qué mostrarte a vos. Y de paso los mails de la semana te caen en principal y no se te pierden
```
Botones: Ya lo respondí | No lo encuentro

### 3 · `cl17_d1a` · Mié 9 · «Hay un orden, y casi todos lo hacen al revés»

```
Che {{1}}, una pregunta

En qué escalón estás hoy?
```
Muestra {{1}}: Juan · Botones: Todavía no arranqué | Testeé sin resultado | Ya vendo

### 4 · `cl17_d2a` · Jue 10 · «Testeaste y saliste en cero»

```
Che {{1}}, de los productos que testeaste, sabés por qué no funcionaron?
```
Muestra {{1}}: Juan · Botones: Ni idea | Más o menos | Todavía no testeé

### 5 · `cl17_d3a` · Vie 11 · «Facturar no es ganar»

```
Che {{1}}, sabés cuánto te queda de cada venta, después de pagar la pauta?
```
Muestra {{1}}: Juan · Botones: Casi nada | Más o menos | No lo sé

### 6 · `cl17_d4a` · Sáb 12 · «Saber cuánto entra el mes que viene»

```
Che {{1}}, hoy sabés cuánto vas a vender el mes que viene?
```
Muestra {{1}}: Juan · Botones: Ni idea | Más o menos | Sí, lo sé

### 7 · `cl17_d5a` · Dom 13 · «En Argentina nadie se suscribe»

```
Che {{1}}, vos creés que en Argentina la gente se suscribe?
```
Muestra {{1}}: Juan · Botones: No, acá no | Puede ser | Sí

### 8 · `cl17_d6a` · Lun 14 · «Mañana es la clase»

```
Che {{1}}, qué querés llevarte de la clase de mañana?
```
Muestra {{1}}: Juan · Botones: Mi primer producto | Vender estable | Escalar mi marca

### 9 · `cl17_d7_1000` · Mar 15 · encabezado IMAGEN (la misma)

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

## Prompt para Claude en Chrome (pegalo en una sesión con acceso a tu navegador)

```
Vas a editar plantillas de WhatsApp en GoHighLevel (GHL), en mi Chrome, con mi sesión abierta, en la subcuenta "Genesis OS". Número: +1 555 498 9069 ("Manuel Dominguez").

Reglas:
1. Usá los textos EXACTOS del archivo plantillas-wsp-api-15-12.md (te los pego abajo). No corrijas, no resumas, no agregues signos de apertura (¿ ¡) ni emojis.
2. No crees plantillas nuevas: EDITÁ las existentes cl17_i1_bienvenida, cl17_i2_mail, cl17_d1a, cl17_d2a, cl17_d3a, cl17_d4a, cl17_d5a, cl17_d6a y cl17_d7_1000 (Configuración > WhatsApp > Plantillas). No toques ninguna otra.
3. No cambies el nombre, el idioma, la categoría ni el archivo del encabezado (video o imagen): dejá el que ya tiene. Cambiá solo el cuerpo, las muestras de las variables y el texto de los botones.
4. Antes de mandar cada una a revisión, mostrame cómo quedó y esperá mi OK.
5. No publiques ni actives ningún workflow ni mandes mensajes a ningún contacto.
6. Si una plantilla no deja editarse (por ejemplo, porque ya se editó en las últimas 24 hs), anotá el motivo y seguí con la próxima.
7. Si la interfaz no coincide con lo que te describo, frená y preguntame.
8. Al final, pasame el estado de cada una (En revisión / Aprobada / Rechazada / No se pudo editar).

[PEGAR ACÁ LA SECCIÓN «Los textos nuevos»]
```

## Lo que sigue después de las plantillas (no está hecho)

- Duplicar W01 a W05 como `cl15 · …`, con el disparador en el tag del opt-in del 15/12, las esperas en las fechas nuevas (nutrición del 9 al 14/12, clase 15/12, post del 15 al 18/12) y las respuestas de cada botón según el día.
- Valores personalizados: link de la clase = applygenesis.com/zoom, aplicación = applygenesis.com/aplication, repetición = applygenesis.com/replay, lugares de OS.
- Los videos de Manu: reemplazar los `cl17_video_*` cuando estén grabados.
