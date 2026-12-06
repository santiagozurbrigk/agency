# Revisión de edición · anuncios clase 15/12

Carpeta revisada: Drive «1sA4LaVddPnMCl3U7eouQbv3UXA9WwXew» (22 anuncios ADQ 10–31 + 4 aperturas de VSL).
Cómo se revisó: cada video cuadro por cuadro (detector de cuadros rotos), volumen (LUFS), una foto por segundo, los subtítulos leídos en alta resolución contra la transcripción del audio, y cada anuncio contra su guion (`guiones-ads.md`).
Los tiempos son del video editado (segundos).

## 1. Errores que se repiten en todos (arreglar en la plantilla / el render)

### 1.1 Cuadros rotos en los cortes (los 22 anuncios) · PRIORIDAD ALTA
En casi cada cambio de toma hay **1 cuadro suelto roto**: o negro (se ve solo el subtítulo o la captura sobre fondo negro) o la imagen de cámara "rota" en tiras repetidas. Dura 1 cuadro (0,03 s) pero en el celular se ve como un parpadeo. Es un error del render (el cuadro de la cámara no llegó a cargar), no de los crudos. Solución: volver a renderizar esos cuadros o reemplazar cada uno por el cuadro anterior.

| Video | Segundos |
|---|---|
| 10 M2-note | 35.10 · 37.17 |
| 11 O5-bn | 16.00 · 18.17 · 29.63 |
| 12 A1-pod | 11.37 · 44.03 · 55.00 |
| 13 B2-pod | 10.23 · 14.40 · 25.77 · 46.30 |
| 14 B3-pod | 14.40 · 26.80 · 32.63 · 55.93 |
| 15 O1-pod | 4.57 · 12.50 · 25.10 · 26.40 |
| 16 O2-pod | 8.80 |
| 17 A6-piz t1 | 19.93 · 41.37 |
| 18 A1-piz | 33.37 · 45.47 |
| 19 A2-piz | 5.10 · 40.10 |
| 20 A4-piz | 40.03 · 50.73 |
| 21 A5-piz | 16.63 · 39.03 |
| 22 A6-piz t2 | 7.10 · 17.70 · 29.47 |
| 23 B4-piz | 31.03 · 49.37 |
| 24 B5-piz | 14.53 · 33.23 |
| 25 O4-piz | 10.57 · 16.07 · 30.63 · 36.43 |
| 26 O1-piz | 17.63 · 23.53 · 51.27 |
| 27 O6-piz | 19.83 · 28.90 · 38.40 · 42.37 · 56.63 · 57.17 |
| 28 M1-piz | 12.00 · 23.07 · 25.27 |
| 29 M3-piz | 34.67 · 45.43 |
| 30 M6-piz | 36.30 |
| 31 Q2-piz | 16.60 |
| VSL apertura 43s (muestra) | 33.83 |
| VSL apertura 43s v2 | 14.93 |

### 1.2 Volumen muy bajo en 20 de los 22 · PRIORIDAD ALTA
- 10 y 11: −15/−16 LUFS (bien para Instagram).
- 12 a 31: entre −25,7 y −28,2 LUFS → suenan **unos 11 dB más bajo** que el 10 y el 11 y que el resto del feed. Normalizar todos a ~−14 LUFS (pico máx. −1 dBTP).

### 1.3 Falta el cierre «15 de Diciembre» (los 22)
El guion pide el mismo cierre en todos: «15 de Diciembre» grande en naranja y flecha al botón. No está en ninguno. Además todos terminan **0,1 s después de la última palabra**: no hay aire y en varios el audio sigue sonando en el último cuadro (10, 13, 16, 26, 29), así que el final se siente cortado. Agregar la placa de cierre (1,5–2 s).

### 1.4 No hay nada en el hook además de la cara (los 22)
El criterio de edición pide algo visual en el primer segundo (texto del hook, captura o número). Ninguno lo tiene. Ver además las capturas de hook que pide el guion y faltan (punto 2).

### 1.5 Capturas que se quedan demasiado y pisan el CTA
- 17: el dashboard de $6,4M sigue arriba durante «Y el martes… a las 18 horas» (≈35–38 s).
- 22: igual, el dashboard sigue en «Y por eso… a las 18» (≈35–36 s).
- 27: el panel de suscriptores queda ≈16 s seguidos (36–51 s), todo el arranque del CTA.
- 31: el panel queda ≈13 s (31–43 s), también sobre el CTA.

### 1.6 Zoom que corta la cara (pizarra)
En la pizarra Manu se mueve y el zoom fijo lo deja fuera de cuadro:
- 20 @15 s: media cara fuera del cuadro a la izquierda (también @7 s, @10 s, @14 s, @19 s, @20 s queda pegado al borde).
- 17 @29 s: cara cortada al borde.
- 19 @4 s: la cabeza toca el borde de arriba.
- 31 @0 s (el hook): está cortado contra el borde izquierdo, y vuelve a pasar en @6, @10 y @16.
Reencuadrar el zoom siguiendo la cara o no hacer zoom en esas frases.

### 1.7 Detalles de subtítulos que se repiten
- **Número 3.943 sin punto** en 22, 23 y 31 («3943»); en el resto está «3.943».
- **Una línea partida en dos** (supera el ancho): 19 «aprendiste absolutamente / nada» (6 s), 23 «estás completamente / equivocado» (2 s), 25 «anuncio nuevo / constantemente» (27 s), 27 «anuncios nuevos / constantemente» (59 s), 30 «buscarlos completamente / desde» (27 s).
- **Dos frases en un mismo bloque**: 23 «tus El martes» (35 s), 27 «completamente desde Y» (35 s), 26 «40% de Esto» (18 s), 28 «los meses Con» (13 s).
- **Mayúsculas mal**: «Winner/Winners» en medio de frase (20, 22), «Ecom» (23), «argentina» en minúscula (11 @10 s), el 31 arranca con «testé» en minúscula.
- **Puntuación** aunque el estilo es sin puntuación: 11 «¿Por eso el … vivo?» (no es pregunta), 24 «¿sabes cuánto te … que viene?», 15 «¿sí?».

## 2. Lo que pide el guion y no está

| Video | Falta |
|---|---|
| 11 O5-bn | **El blanco y negro del arranque.** El formato es «objeción en blanco y negro»: los primeros 2–3 s («Manu, en Argentina nadie se suscribe») van en B/N y corte a color al responder. Está todo a color. |
| 12 A1-pod | La captura del Ads Manager desde el segundo 0 (buen CTR, CPC bajo, 0 compras). Es el hook visual del anuncio. |
| 15 O1-pod | La captura del margen en 9% (Scalafy) durante el hook, el antes/después de la marca cliente y la tarjeta «1ª venta 5% · 2ª venta 45%». Entre 0 y 52 s no aparece **ningún** gráfico. |
| 26 O1-piz | La captura del margen en 9% en el hook y el antes/después de la marca cliente. |
| 20 A4-piz | La captura del alumno de $6,6M · 24,5% (dice «facturó 6,6 millones» a los 21–22 s y no se muestra nada). |
| 10 M2-note | Los subtítulos van encima de la pantalla de la notebook (10–23 s), justo cuando se muestran las páginas de AG1/Grüns/IM8: tapan la prueba. Subirlos o bajarlos en ese tramo. |

Ojo de contenido: el mismo dashboard ($18,3M · 23,35%) se usa en el 13 como «un alumno» y en el 16 como «una marca que trabaja conmigo».

## 3. Subtítulos con palabras mal (verificados en pantalla)

| Video | Seg. | Dice | Debería decir |
|---|---|---|---|
| 11 | 18 | Afuera así **congelaron** marcas | así **crearon** / así es como crearon |
| 11 | 14 | nadie se **suscriba** | nadie se **suscribe** |
| 11 | 9 | de bajas **mensual** | de bajas **mensuales** |
| 11 | 30 | **pudieron a** clase | (lo que dice el audio: «te doy una clase» o similar) |
| 11 | 43 | **hará dar a** todos tus creativos | **renovará** todos tus creativos |
| 12 | 36–37 | Ahí no **me dices** si alguien… me **dices** si | Ahí no **medís** si alguien… **medís** si |
| 12 | 8 | sabes qué te | **sabés** qué te |
| 12 | 50 | por 100% estable | por **día** 100% estable (falta «día») |
| 12 | 52 | Así si asistís | Así **que** si asistís |
| 16 | 26 | Y si ya tenés una base de ___ ahí están | falta «**clientes**» (el subtítulo desaparece en esa palabra) |
| 16 | 22 | se le **cobran** automático | se le **cobra en** automático |
| 16 | 48 | el sistema que **usan mis marcas** | que **uso en** mis marcas |
| 17 | 0 | Este video le va a **quedar** mal | les va a **caer** mal (verificar con el audio) |
| 17 | 36 | **Y en** martes | **Y el** martes |
| 17 | 38 | mostrar el panel **de mis mes** por mes | el panel **de mis marcas** mes por mes |
| 17 | 43 | **a gente** que filtre | **el agente** que filtra |
| 18 | 0 | **Este es su voz** 20 testeos | **Este sos vos**: 20 testeos (es el hook) |
| 18 | 3.5 | **Preventirás** un producto | revisar con el audio (guion: «producto, tres días, si no vende apagás») |
| 18 | 4.7 | esperas | **esperás** |
| 19 | 3 | Ahora **díseme** qué | **decime** qué |
| 19 | 50 | horas **te dieron** a mostrar | (audio: «te doy una clase» o similar) |
| 19 | 64 | termina con «Anotate ahí» sin audio y la frase anterior queda «abajo te llega» | cerrar con «te llega todo» y sacar el subtítulo suelto |
| 20 | 39 | son los que **me gracias** | los que me **compran** gracias |
| 20 | 42 | horas **te darán** | (audio: «te doy una clase» o similar) |
| 20 | 58 | absolutamente todo **así** te registrás | todo **si** te registrás |
| 21 | 4 | **Mes 1 ve** / hasta un producto | revisar con el audio (frase sin sentido; ¿«Mes 1 pegás un producto»?) |
| 21 | 2 | qué haces | qué **hacés** |
| 23 | 1.8 | de **el** e-commerce | **del** e-commerce |
| 23 | 35 | porque son **tus** El martes | son **tuyos**. El martes (separar las frases) |
| 23 | 41 | te dieron una clase | (audio: «te doy una clase» o similar) |
| 24 | 3 | ¿**sabes** cuánto | **sabés** cuánto |
| 26 | 46 | asistís regalo el | asistís **te** regalo el |
| 26 | 55 | y te veo **hoy** | y te veo **ahí** (verificar con el audio) |
| 27 | 35 | completamente desde **Y** | desde **cero** (falta la palabra) |
| 27 | 52 | Así si asistís | Así **que** si asistís |
| 28 | 44 | el sistema que **arrasnúa** tus creativos | que **renueva** tus creativos |
| 29 | 32 | **yo** tenés corriendo | **ya** tenés corriendo |
| 29 | 54 | **Arrátate** acá abajo | **Anotate** acá abajo |
| 30 | 19 | es un **cobre** automático | es un **cobro** automático |
| 31 | 40 | testear químicos ganar | testear químicos **para** ganar |
| 31 | 43 | por 100% estable | por **día** 100% estable |

Los que dicen «revisar con el audio» son frases donde el subtítulo no tiene sentido pero la transcripción automática tampoco es segura: escucharlas antes de corregir.

## 4. Aperturas del VSL

- **Genesis Lite 45s** y **Genesis OS 45s** terminan con el arranque de la frase siguiente cortado («Nuevo producto…» / «No, pero…», a 0,02 s del final). Si van sueltas, cortar antes; si se empalman con el resto del VSL, revisar que el empalme no repita esas palabras.
- Los textos chicos de las placas (debajo de «3.943», «60 segundos», «sin romper nada») son muy chicos para leerse en celular.
- Placa «sin importar» (31 s): casi 1 s de placa vacía antes de que aparezcan las tarjetas.
- Las dos versiones viejas (43s muestra y 43s v2) tienen un cuadro roto (33.83 y 14.93) y la muestra dice «cómo **puedes** replicarlo para vos» (las nuevas ya dicen «podés»).
