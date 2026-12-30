Sos mi asistente para configurar ManyChat. Usá el navegador de mi computadora, donde ya tengo la sesión abierta. La cuenta de Instagram es @manudomzz.

Te adjunto proceso-setteo-para-ia.md, con el proceso completo y los guiones. Si algo de ese archivo no coincide con este mensaje, vale este mensaje.

REGLAS
- Antes de tocar nada, recorré las automatizaciones y pasame una lista: nombre, disparador, si está activa y qué manda. Esperá mi OK.
- Antes de editar un flujo que ya existe, duplicalo y dejá la copia apagada, con "COPIA" en el nombre.
- Trabajá en borrador. Antes de publicar o activar cada cambio, mostrame cómo quedó y esperá mi OK.
- No borres flujos, etiquetas, campos ni contactos.
- No le escribas a ninguna persona real ni mandes envíos masivos.
- No toques plan, pagos, usuarios ni conexiones de la cuenta.
- Si te pide contraseña, código o clave, frená y avisame. Los cargo yo.
- Todo lo que sale por Instagram lo dice Manu en primera persona. Ningún mensaje nombra a un equipo, a un setter ni a "Manu" como si fuera otro. Si encontrás uno que lo haga en los flujos actuales, mostrámelo.
- Ningún mensaje mete urgencia nuestra: nada de cupos, bonos con fecha ni precios que vencen. Si encontrás uno en los flujos actuales, mostrámelo.
- Copiá los textos tal cual, sin emojis ni signos de apertura de pregunta. [NOMBRE] es la variable del primer nombre.
- Si algo no existe o se llama distinto, decímelo. No inventes un reemplazo.

CAMBIO 1. ETIQUETAS Y CAMPOS
Creá solo los que falten, con el nombre exacto y sin #.
Etiquetas: entrada-reel, entrada-historia, entrada-bio, entrada-yt, entrada-anuncio, entrada-seguidor, recurso-enviado, respondio-calificacion, sin-origen, pendiente-setter, calificado, pasa-a-manu, low-ticket, no-calificado, llamada-propuesta, call-agendada, reagendar, no-show, lt-link-enviado, lt-compro, lt-senal-llamada, lt-baja, call-realizada, cliente-os, cliente-lite, no-cerro-seguimiento, no-cerro-definitivo.
Campos de contacto, tipo texto: entry_channel, entry_content_id, entry_keyword, situacion, tuvo_ventas, busca, apunta_a, perfil, ya_probo, para_cuando, motivo, decide, antiguedad, canal_venta, facturacion, objetivo, margen, vuelven, papeles, previa, recompra, capital, dolor, lt_recomendado, lt_plan, fecha_call. Además, proximo_contacto, tipo fecha.

BLOQUE COMÚN, "PREGUNTA INICIAL"
Lo usan los cambios 3, 5 y 6. El 2 tiene sus propias preguntas y el 4 queda con su mensaje de hoy. La pregunta va siempre con tres botones:
- Ya vendo: guarda situacion = marca.
- Estoy testeando: guarda situacion = testeando.
- Arranco de cero: guarda situacion = cero.
Los tres ponen respondio-calificacion y no mandan nada más: sigue una persona. Si contesta escribiendo en vez de tocar, también tiene que quedar con respondio-calificacion. Si ese bloque no lo permite, decime qué opciones hay.

CAMBIO 2. MRR, ES LO URGENTE
La bio dice: DM "MRR" para el paso a paso. También llega gente que manda la palabra respondiendo una historia. Hoy quien la escribe no recibe nada automático. Primero contesta tres preguntas y recién ahí recibe el recurso, según lo que contó.
- Dos entradas al mismo flujo, con la misma lista de palabras:
  - Mensaje directo, regla "Message is": etiqueta entrada-bio, entry_channel = ig_bio.
  - Respuesta a una historia: etiqueta entrada-historia, entry_channel = ig_historia.
  Si en un solo flujo no se puede distinguir por dónde entró, armá una automatización corta por entrada que ponga eso y después mande a las preguntas.
- Palabras, cargalas separadas:
  - Bien escrita: MRR, MRR!, MRR., "MRR"
  - Con error: MMR, MMR!, MMR., "MMR", MR, RMR, MRRR, MMRR, MMMR, NRR, MRE, MRT, M R R, M M R, M.R.R, M.M.R
  - Con algo adelante o atrás: hola MRR, hola MMR, buenas MRR, buenas MMR, DM MRR, DM MMR, quiero MRR, quiero MMR, MRR porfa, MMR porfa
  - La palabra anterior: SUSCRIPCIONES, SUSCRIPCION, SUSCRIPCIÓN
- No uses "Message contains": Manu habla de MRR con clientes y el flujo saltaría en medio de esas charlas. Si no entran todas las palabras en una regla, sumá otra regla igual.
- En las dos entradas guardá entry_keyword = MRR, la haya escrito como la haya escrito. Si la persona ya tenía entry_keyword = MRR, no arranques de nuevo: puede haber escrito MMR y después corregirse.
- Los textos van así, en minúscula, sin tildes y sin corregir. Cada renglón separado por una línea en blanco es un mensaje aparte, con 2 o 3 segundos entre uno y otro. Los botones van en el último.

Pregunta 1. Botones: Ya tengo mi ecom (situacion = marca, sigue en 2A), Estoy testeando (situacion = testeando, sigue en 2B) y Estoy de 0 (situacion = cero, sigue en 2C). Si escribe en vez de tocar un botón, poné respondio-calificacion y frená el flujo: sigue una persona.
como andass? ya te paso el paso a paso, te hago 3 preguntas rapidas asi te mando el que te sirve

vos ya tenes tu ecom o estas de 0??

Pregunta 2A. Botones: No me queda margen, No vuelven a comprar, Vender más. También tiene que aceptar que escriba. Guardá la respuesta en dolor y seguí en 3A.
buenisimo

y hoy que es lo que mas te esta costando con la marca?

Pregunta 3A. Botones: Se vuelve a comprar (recompra = si) y Una sola compra (recompra = no).
entiendo

ultima, sin que me digas que vendes: es algo que se termina y te vuelven a comprar, o es de una sola compra?

Pregunta 2B. Botones: Ya tuve ventas (tuvo_ventas = si) y Todavía nada (tuvo_ventas = no). Los dos siguen en 3B.
dale

y como te viene yendo con lo que testeas? ya tuviste ventas o todavia nada

Pregunta 3B. Botones: La oferta, Los anuncios y El producto. También tiene que aceptar que escriba. Guardá la respuesta en dolor.
okey

y que es lo que mas te esta trabando?

Pregunta 2C. Botones: Ya probé (ya_probo = si) y Sería lo primero (ya_probo = no). Los dos siguen en 3C.
entiendo

ya probaste vender algo o seria lo primero?

Pregunta 3C. Botones: No sé qué vender, Perder la plata y Que no me funcione. También tiene que aceptar que escriba. Guardá la respuesta en dolor.
okey

y que es lo que te frena para arrancar?

Entregas. Sale una sola:

Si ya vende:

E1. recompra = si, y dolor es No me queda margen o algo que escribió:
listo, este es el que te sirve: como pasar tu marca a suscripcion en 4 semanas con lo que ya tenes

https://claude.ai/artifact/UWdokPpLb9w1SfZxjyrksQ

toca Recorrido y mira primero el paso 2, ahi se arma la oferta, que es de donde sale lo que te queda

se ve mejor en la compu. queres que te diga como lo haria en tu caso?

E2. recompra = si, y dolor es No vuelven a comprar:
listo, este es el que te sirve: como pasar tu marca a suscripcion en 4 semanas con lo que ya tenes

https://claude.ai/artifact/UWdokPpLb9w1SfZxjyrksQ

toca Recorrido y mira primero el paso 6, es que hacer con alguien desde el dia que te compra para que vuelva

se ve mejor en la compu. queres que te diga como lo haria en tu caso?

E3. recompra = si, y dolor es Vender más:
listo, este es el que te sirve: como pasar tu marca a suscripcion en 4 semanas con lo que ya tenes

https://claude.ai/artifact/UWdokPpLb9w1SfZxjyrksQ

toca Recorrido y mira primero el paso 3, es venderle a los que ya te compraron, que es lo mas barato que hay

se ve mejor en la compu. queres que te diga como lo haria en tu caso?

E4. recompra = no:
el paso a paso es para productos que se vuelven a comprar, te lo dejo igual asi ves como funciona

https://claude.ai/artifact/UWdokPpLb9w1SfZxjyrksQ

queres seguir con lo que vendes o sumar algo que te vuelvan a comprar todos los meses?

Si está testeando, cualquiera sea la respuesta:

E5.
antes de ponerle mas plata pasa tu producto por esto, son las 7 preguntas que me hago yo antes de testear uno

https://claude.ai/artifact/QanXpujSPZCth4mKLtByAR

muchas veces el problema no es el anuncio, es el producto. en cual te dio que no?

Si arranca de cero, cualquiera sea la respuesta:

E6.
te entiendo, nos pasa a todos

lo de la suscripcion viene despues, primero va el producto. son las 7 preguntas que me hago yo antes de testear uno

https://claude.ai/artifact/QanXpujSPZCth4mKLtByAR

ya tenes alguno en mente?

- Con la entrega: etiquetas recurso-enviado y respondio-calificacion. Después no se manda nada más: sigue una persona.
- No pongas respondio-calificacion antes, porque el setter escribiría mientras el flujo sigue preguntando.
- Si contestó alguna pregunta y se cortó, a los 30 minutos poné respondio-calificacion y frená el flujo.
- Si no contestó ninguna, a las 3 horas mandá este recordatorio, una sola vez, con los botones de la pregunta 1:
me falta un dato para mandarte el que te sirve

vos ya tenes tu ecom o estas de 0??
- El link de E5 y E6 tiene que abrirse sin iniciar sesión. Probalo en una ventana de incógnito. Si pide cuenta, dejá el flujo en borrador y avisame.

CAMBIO 3. PLAYBOOK
Es el flujo que manda "Tengo listo el playbook completo de email marketing" con el botón Pasámelo.
- Al entrar: entrada-reel, entry_channel = ig_reel, entry_keyword = la palabra del reel, entry_content_id = el nombre del reel.
- Al entregar el playbook: recurso-enviado.
- El mensaje de los 30 minutos, que hoy dice "Y que onda? Avisame si pudiste verlo", se reemplaza por este, con los tres botones:
Te digo por qué parte del playbook te conviene empezar.

Hoy ya tenés una marca vendiendo, estás testeando o arrancás de cero?

CAMBIO 4. NUEVOS SEGUIDORES
Es el mensaje automático que agradece por seguir la cuenta.
- Acciones: entrada-seguidor y entry_channel = ig_seguidor, solo si la persona no tiene otra etiqueta que empiece con entrada-.
- Que no le salga a quien ya tiene recurso-enviado.
- El texto no se toca y no lleva botones. Hoy salen estas dos variantes; si encontrás otras, dejalas y mostrámelas:
como andass? gracias por el follow, te consulto vos ya tenes tu ecom o estas de 0??

todo bien? gracias por el follow, te hago una pregunta rapida asi te doy una mano, vos ya haces ecom o estas desde 0??
- Cuando contesta, cualquier respuesta: respondio-calificacion. Después no se manda nada más: sigue una persona.

CAMBIO 5. LOS DEMÁS REELS
En cada flujo de reel activo:
- Las mismas etiquetas y campos del cambio 3.
- Si la palabra solo funciona como comentario, sumala también como mensaje directo con "Message is". Alguien escribió "Creativos" por privado y no recibió nada.
- Revisá el paso que pide seguir la cuenta: a una persona que ya la seguía no la reconoció y nunca recibió el recurso. Decime cómo está armado antes de cambiarlo.
- Después de entregar el recurso, este mensaje con los tres botones:
Hola [NOMBRE], cómo andás? Vi que pediste [RECURSO].

Tengo varias cosas según tu caso, así que contame en qué punto estás y te mando lo que más te sirva: ya tenés una marca vendiendo, estás testeando o arrancás de cero?

CAMBIO 6. HISTORIAS Y YOUTUBE
Si la palabra de la historia es MRR o una variante, no va por acá: usa el flujo del cambio 2.
Si ya hay flujos, completalos. Si no, creá uno para cada uno.
- Historias: disparador de respuesta a historia con la palabra que yo te diga. Etiqueta entrada-historia, entry_channel = ig_historia. Mensaje:
Hola [NOMBRE], cómo andás? Vi que respondiste la historia.

Contame en qué punto estás así te mando algo que te sirva: ya tenés una marca vendiendo, estás testeando o arrancás de cero?
- YouTube: mensaje directo que contiene YT-. Etiqueta entrada-yt, entry_channel = youtube, y entry_content_id = el texto que escribió la persona. Mensaje:
Hola [NOMBRE], cómo andás? Vi que venís de un video de YouTube.

Contame en qué punto estás así te mando lo que sigue: ya tenés una marca vendiendo, estás testeando o arrancás de cero?

CAMBIO 7. RESPUESTAS GUARDADAS PARA EL INBOX
Con el mismo nombre y texto que tienen en el archivo adjunto. Primero estas:
- 3A. Link del de 49 y 3B. Link del de 78. Si se puede, que al usarlas pongan lt-link-enviado y guarden lt_recomendado en 49 o en 78. En el link, [PALABRA] es el campo entry_keyword y [ID DE CONTACTO] es el ID de contacto de ManyChat.
- Los ocho pasos de La estructura del setteo, con el número en el nombre. Son los que más se usan: cargalos primero.
- Los guiones de detalle de la etapa 3 (pasos 2 a 6) y los de la etapa 5. Los que dicen audio no se cargan como texto: los graba Manu.
- Las objeciones y la nutrición, con el día en el nombre (Día 2, Día 4, Día 6). La nutrición la manda el setter a mano: no armes una secuencia automática. El Día 14 no se carga, va por WhatsApp.
- Los de la etapa 6 no van: son para WhatsApp y teléfono.
Mostrame las primeras cinco antes de seguir con el resto.

CAMBIO 8. FILTROS DEL INBOX
- Contestar ahora: tiene respondio-calificacion y no tiene calificado, low-ticket, no-calificado, pasa-a-manu ni pendiente-setter.
- Retomar: tiene pendiente-setter o llamada-propuesta, y proximo_contacto es hoy o una fecha anterior. Si el filtro no permite fechas, avisame.
- App sin comprar: tiene lt-link-enviado y no tiene lt-compro.
- Proponer llamada: tiene lt-senal-llamada.

NO HAGAS
- La conexión con la plataforma (solicitud externa). Lleva una clave y la cargo yo.

AL TERMINAR CADA CAMBIO
Decime qué quedó publicado, qué quedó en borrador y qué tengo que probar yo desde otra cuenta. Al final, pasame una lista de lo hecho y lo pendiente.

Empezá recorriendo las automatizaciones y mostrame la lista.
