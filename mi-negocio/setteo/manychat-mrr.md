Sos mi asistente para armar un flujo en ManyChat. Usá el navegador de mi computadora, donde ya tengo la sesión abierta. La cuenta de Instagram es @manudomzz.

Vas a crear un solo flujo nuevo, con el nombre "MRR". Dejalo completo en borrador para que yo lo retoque ahí mismo.

REGLAS
- Antes de crearlo, fijate si ya hay un flujo o una palabra clave con MRR, MMR o SUSCRIPCIONES. Si hay, mostrámelo y esperá mi OK.
- No toques ningún otro flujo.
- Trabajá en borrador. Antes de publicar o activar cada cambio, mostrame cómo quedó y esperá mi OK.
- No borres flujos, etiquetas, campos ni contactos.
- No le escribas a ninguna persona real ni mandes envíos masivos.
- No toques plan, pagos, usuarios ni conexiones de la cuenta.
- Si te pide contraseña, código o clave, frená y avisame. Los cargo yo.
- Todo lo que sale por Instagram lo dice Manu en primera persona. Ningún mensaje nombra a un equipo, a un setter ni a "Manu" como si fuera otro. Si encontrás uno que lo haga en los flujos actuales, mostrámelo.
- Ningún mensaje mete urgencia nuestra: nada de cupos, bonos con fecha ni precios que vencen. Si encontrás uno en los flujos actuales, mostrámelo.
- Copiá los textos tal cual, sin emojis ni signos de apertura de pregunta. [NOMBRE] es la variable del primer nombre.
- Si algo no existe o se llama distinto, decímelo. No inventes un reemplazo.

ANTES DEL FLUJO
Creá solo lo que falte, con el nombre exacto y sin #.
- Etiquetas: entrada-bio, entrada-historia, recurso-enviado, respondio-calificacion.
- Campos de contacto, tipo texto: entry_channel, entry_keyword, situacion, tuvo_ventas, ya_probo, dolor, recompra.

EL FLUJO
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

CUANDO TERMINES
Mostrame el flujo entero, camino por camino. Con mi OK lo publicás y yo lo pruebo desde otra cuenta, que nunca haya escrito MRR:
1. Escribo MRR y toco Ya tengo mi ecom.
2. Desde otra cuenta escribo MMR y toco Estoy de 0.
3. Desde otra más respondo una historia con MMR y toco Estoy testeando.
Si no tengo tantas cuentas, después de cada prueba sacale a la mía las etiquetas entrada-bio, entrada-historia, recurso-enviado y respondio-calificacion, y vaciale los campos del flujo. Solo a la cuenta que yo te diga.
