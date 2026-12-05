# El criterio de edición, como quedó después del crudo 10

Esto es lo que hay que repetir en cada creativo. El estilo del usuario manda y está en
`.claude/skills/editar-reel/estilo.md`; acá queda el **proceso**, que es lo que costó encontrar.

## La cadena completa

```
detector.py    bloques de voz reales + transcripción de cada uno  -> bloques.json
palabrear.py   cada bloque otra vez, con tiempo por palabra       -> palabras-bloques.json
analizar.py    marca tomas abortadas, ruido y bloques de dirección
dump.py        el texto de los bloques, para decidir leyendo
(decidir)      qué bloque queda de cada frase        -> decisiones-bloques.json
construir.py   aplica las decisiones                 -> edicion.json + palabras.json
render_corte.py  el corte limpio, para escucharlo    -> <base>-corte.mp4
(editar)       planos, zooms, gráficos, hook         -> edicion.json
render.mjs     el reel                               -> reel-editado.mp4
componer.sh    la captura flotante, los efectos y el 1.1x -> <base>-editado.mp4
```

`decisiones-bloques.json` lleva una entrada por creativo, con el número del creativo como clave:

```json
"23": {"quitar": [2,3,4,5,6,7,8,9,10,12,13,14],
       "recortar": {"11": {"out_tras": "en picada"}}}
```

`quitar` es la lista de bloques que se van; en los creativos largos conviene al revés, `quedan`
con los que se quedan. `recortar` corta **dentro** de un bloque, anclado en el texto y no en un
número: `out_tras` termina el tramo después de esa frase, `in_desde` lo arranca ahí, y
`ocurrencia` elige cuál de las apariciones si la frase está repetida. `construir.py` avisa si la
pausa en el punto de corte es menor a 0,16 s, que es donde el empalme se empieza a notar.
`aperturas` lista los bloques que son arranques alternativos: el creativo sale una vez por cada
uno, con el mismo cuerpo.

## 1. Los cortes: nunca confiar en la transcripción corrida

En las tomas largas Whisper **se pierde palabras** y **estira el fin de una palabra** para tapar
una pausa. Las dos cosas juntas dejan los límites corridos, y el corte termina pegando la cola de
una toma con la cabeza de otra. En el crudo 10 se escuchaba:

> «Porque no te… venden… Porque no te venden un producto, sino que…»

Había tres intentos y el corte se quedó con pedazos de los tres.

**Qué hacer:** `detector.py` parte el audio en bloques de voz por energía y transcribe cada bloque
por separado, con su propio contexto. Ahí se ve limpio cuántos intentos hay de cada frase. Se
queda **el último completo** de cada una.

Hay tres clases de bloque que no son guion y hay que sacar siempre:

- **Ruido y respiraciones.** La transcripción sale vacía o inventada: «¡Gracias por ver el vídeo!»,
  «¡Suscríbete!», «¡Puaz!».
- **Bloques de dirección.** Manu le habla al que graba, no a cámara: «volvemos ahí un poco»,
  «bajamos un poco», «un poco más», «lo vemos ahí», «¿podemos hacer un poco?», «perfecto», «listo».
  Son los más peligrosos porque son voz de verdad y el corte anterior los dejaba adentro.
- **Tomas abortadas.** Arrancan igual que un bloque posterior y se cortan solas: «Este video les va
  a quedar mar… alo…». No alcanza comparar con el bloque siguiente: en el crudo 26 la toma buena
  estaba ocho bloques más adelante, y en el medio había cuatro intentos y tres ruidos.

Un detalle que aparece seguido: la **cola** del último bloque repite el arranque del siguiente,
porque arrancó la frase, se cortó y la rehizo. Ahí no se descarta el bloque, se le recorta la cola
con `out_tras`. Si en el punto de corte no hay pausa, se usa la toma completa anterior.

Después de elegir los bloques, **rehacer `palabras.json` transcribiendo cada tramo elegido** con
0,25 s de contexto a cada lado, y aceptar la palabra si arranca cerca del borde (pegándola al
borde). Si no, se pierde la primera palabra de varios tramos.

Al terminar, **escuchar el corte entero** transcribiendo el `<base>-corte.mp4`. Pero compararlo
buscando frases exactas no sirve: el guion repite sus propias frases a propósito («un millón de
pesos por día» va en el cuerpo y en el CTA) y las dos transcripciones escriben distinto lo mismo.
De 32 cortes, ese control dio 150 avisos y casi todos eran ruido.

Lo que sí sirve son tres controles distintos:

- **Frases de dirección**, por texto exacto. Es confiable y es el que más importa: dio cero en los 32.
- **`comparar.py`**, que alinea las dos secuencias de palabras en vez de buscar coincidencias.
  Debajo del 93% de coincidencia hay algo roto; arriba, la diferencia es cómo lo escribe Whisper.
- **`empalmes.py`**, que compara la cola de cada tramo con la cabeza del siguiente. Es el único
  que ve la toma repetida pegada: arrancó la frase, se cortó, y la volvió a empezar. De 319
  empalmes encontró uno (crudo 13), y el crudo 27 tenía el mismo caso sin repetir las palabras.

**Ojo con la transcripción de corrido como juez.** Colapsa las repeticiones: en el crudo 13 decía
la frase una sola vez donde el audio la dice dos. Cuando los dos controles no coinciden, manda la
energía del audio, no ninguna de las dos transcripciones.

## 2. Los subtítulos: contra el guion, pero sin pisar lo que dice

Whisper escribe mal las marcas y los términos del nicho: «Wiener», «SSPA», «Bruins»,
«la gente que filtra», «te voy a arreglar», «el destino deja de ser una apuesta».
Los guiones escritos (`ads/guiones-ads.md`, `nutricion-reminder.md`, `post-clase-y-vsl.md`)
dicen lo que tenía que decir, así que alinear las dos secuencias encuentra los errores.

**Pero el guion no se aplica solo.** Está escrito en voseo y Manu tutea la mitad del
tiempo: pisar «tienes» con «tenés», o «puedes» con «podés», hace justo lo que hay que
evitar, que el subtítulo no diga lo que se escucha. De 150 candidatos que da el alineado,
sirven 74 y el resto es voseo o improvisación.

Entonces el alineado **encuentra**, y una lista curada en `corregir.py` **aplica**: marcas,
términos del nicho y palabras que no existen en castellano. Lo demás queda como se oye.

`guiones.py` lee los tres archivos de guion, que vienen en dos formatos: los ads de
adquisición encierran lo hablado en «comillas» y los de nutrición y VSL lo ponen en
líneas que arrancan con «>».

## 3. Los testimonios y el panel

Los guiones ya dicen dónde va cada captura: `[CAPTURA: dashboard de alumno · $5,9M ·
30,8% de margen]` antes de la frase que acompaña. Las capturas están en
`testimonios/alumnos/`, y el README de esa carpeta dice cuál es cuál y cuáles hay que
recortar antes de usar.

`flotante.py` convierte una captura en tarjeta flotante (esquinas redondeadas, sombra,
36 px de margen a cada lado). El ancho sale de medir dónde arranca la cabeza: la tarjeta
tiene que terminar unos 50 px antes. En el encuadre sentado, 560 px entran bien.

`componer.py` lee `composicion.json` de cada reel y pega todo en una pasada: las capturas
con su fade, el golpe de zoom en cada corte, los whooshes y la velocidad.

## 3b. El corte, al máximo (criterio del 07, 05/12)

Cabeza 0,015 s y cola 0,02 s: el borde de la voz medido por energía y nada más. Pausa
interna que parte el tramo, 0,22 s. Son variables de entorno, para poder probar:
`CABEZA=0.015 COLA=0.02 HUECO=0.22 python3 construir.py 07`.

El 07 queda en 68,5 s con **0,9 s de silencio en total** sobre 23 tramos, 0,035 s por
empalme, y ningún tramo con más de 0,06 s de aire. Verificado: 96,7% de coincidencia
con las 275 palabras intactas, así que apretar tanto no se come ninguna.

**El ruido de boca antes de la palabra.** Quedaba un tramo con 0,34 s de aire: a los
59,12 había un chasquido a −19 dB y la palabra arrancaba a los 59,88, con 0,20 s de
silencio en el medio. Whisper le había puesto el inicio de la palabra al ruido. La
regla que los separa: **si el silencio arranca antes de que termine la primera palabra,
lo que suena al principio no es la palabra, es ruido**, y el tramo empieza después del
silencio. En una pausa de verdad entre dos palabras, el silencio arranca después de que
la primera terminó. Lo mismo al final del tramo.

**Las correcciones van atadas al armado.** `construir.py` regenera `palabras.json` desde
cero, así que cada vez que se aprietan los cortes se perdían las 74 correcciones de
subtítulo y el reel volvía a decir «Wiener» y «la gente que filtra». Ahora `corregir.py`
se aplica al final de `construir.py`, siempre.

**Las ventanas de las capturas se calculan solas.** Sus `t` son del reloj del reel y se
mueven con cada cambio de tramos. `armar_composicion.py` las ancla a lo que dice: la
captura entra cuando empieza la frase y se va con el tramo, y ninguna se pisa con la
siguiente.

## 4. Las transiciones: cinco, que se turnan

Sobre un render ya aplanado no se puede hacer una disolvencia, porque los cuadros ya
están cortados. Lo que sí se puede es mover el encuadre, y eso alcanza. Cinco
animaciones que rotan corte a corte, todas de 0,17 s:

| | Qué hace |
|---|---|
| **golpe** | acerca un 5,5% y vuelve · va en uno de cada dos cortes |
| **barrido izq / der** | acerca 7,5% y corre el cuadro 2,5% para el costado |
| **caída** | acerca 7% y baja el cuadro un 2,2% |
| **destello** | sube el brillo 0,075 (unos 15 niveles) y vuelve en cuatro cuadros |

El acercamiento siempre tiene que ser mayor que el corrimiento, o asoma el borde negro.
Todo va en una sola pasada de `zoompan`, con las rampas sumadas en las expresiones de
`z`, `x` e `y`; el destello va aparte en `eq`.

Tres cosas que hacen fallar el filtro, y no dan un error que se entienda:
`zoompan` quiere `fps=30`, no la fracción `30/1`; un coeficiente negativo da `+-0.025`
y hay que envolverlo en paréntesis; y `eq` no conoce `in_time`, usa `t`.

## 4b. El piso del tramo

Con el hueco en 0,22 s, los de pizarra se parten mucho mas que el 07: ahi Manu habla con
mas micro-pausas. Sin piso quedaban planos de diez cuadros con media frase suelta («a
mes.», «Así», «existe.»). **Si partir deja un pedazo de menos de 0,8 s, no se parte**, y
esa pausa se queda. Cuesta cerca de un segundo por creativo y evita el tartamudeo.

Con el piso, los 22 quedan en 2,7 a 3,2 s de tramo promedio, que es la misma densidad
del 07 aprobado (2,98 s).

## 4c. Dónde va cada captura · la cabeza se mide a mano

**Ningún detector automático sirve en este material.** Probé los tres y los tres fallan:

- **Contra el borde de arriba del cuadro:** solo anda con fondo liso. En el set de
  podcast hay estantes y plantas y daba y=224 con la cabeza en 468.
- **Por tono de piel:** el sweater beige y la mesa de madera pasan el test. En el 18
  devolvió una mancha de y=0 a y=1188, o sea medio cuadro.
- **Por resta de fondo (la mediana temporal):** esta parecía la buena y es la peor,
  porque la premisa es falsa. Da por sentado que Manu se mueve y el set no, pero Manu
  casi no se mueve: la mediana de los cuadros **lo incluye a él**, así que la resta da
  cero sobre su cuerpo y el detector agarra cualquier otra cosa. En el 18 devolvía y=610
  con la cabeza en y=215; en el 20, y=624; en el 31, y=620. Encima miraba solo la franja
  central del cuadro, y en los de pizarra Manu está corrido a un lado: medía el pizarrón.

Con esas medidas mal, el 18, el 19, el 20, el 26, el 28, el 30 y el 31 salieron con la
captura flotando sobre la cabeza y **tapándole la cara entera**.

**Lo que se usa: la medida a ojo, con regla sobre el cuadro.** Para cada creativo, un
cuadro en el primer momento de captura y otro en el último, con una grilla de líneas cada
50 px encima, y de ahí se leen dos números: dónde arranca el pelo y dónde termina el
mentón. Se guarda lo más conservador de los dos momentos — la cabeza más alta y el mentón
más bajo. Están en `cabezas-adq.json` y `mentones-adq.json`.

Medido así, los 22 de adquisición dan la cabeza entre y=215 y y=540. Los quince de
pizarra están todos entre 215 y 380; los de podcast y notebook, entre 395 y 540.

Si aparece un creativo nuevo, hay que medirlo igual: no hay atajo automático.

## 4d. La regla de ubicación

Los dashboards de alumno (1,47 de ratio) y los roadmaps de regalo (1,56) son altos: a un
ancho legible no entran sobre la cabeza en el encuadre de pie.

- **Si (cabeza − 80) × 1,47 ≥ 455 px**, flota arriba: `y=4`, ancho = (cabeza − 80) × ratio
  con tope de 700 px. Son el 10 al 16.
- **Si no**, va **debajo del mentón**: `y = mentón + 25`, y el ancho sale del alto que
  queda hasta el subtítulo (que arranca en y≈1270), con tope de 940 px. Son el 17 al 31.

Dos cosas que importan y no son obvias:

1. **La decisión se toma una sola vez por creativo, no por captura.** Si se toma captura
   por captura, en un mismo video el panel (ancho y bajo) flota arriba y los dashboards
   van abajo, y se nota. Pasaba en el 24, el 25 y el 26.
2. **Se decide con una tarjeta de referencia fija (1,47), no con las que al creativo le
   tocaron.** El 28 no lleva dashboard de testimonio, así que la más alta que tenía era un
   roadmap (1,56), cruzaba el umbral por poco y quedaba arriba y chico mientras sus catorce
   hermanos de pizarra iban abajo.

## 4e. El centrado de la tarjeta

`flotante.py` deja 36 px de sombra **a cada lado** del PNG, simétricos. Entonces centrar
el PNG ya centra la tarjeta: `x = (ancho_cuadro − ancho_png) // 2`, y nada más.
`componer.py` le sumaba 36 de más y todas las tarjetas quedaban corridas a la derecha —
en las anchas, 106 px de margen a la izquierda contra 34 a la derecha.

**Para verificar esto no alcanza con mirar el reel renderizado:** `reel-editado.mp4` es la
salida de Remotion, sin composición y sin el 1,1x. El video a mirar es
`<nombre>-editado.mp4`, y los tiempos de `composicion.json` están en la línea de tiempo
previa a la velocidad, así que el momento a buscar es `((in+out)/2) / 1,1`.

## 5. Los regalos

Van **solo donde Manu no los muestra en pantalla**. Mirando un cuadro de cada creativo
en el momento en que los nombra: el 10, 12, 13, 14 y 15 tienen el iPad con la captura a
cámara, y los dos VSL la notebook. En el **03 el iPad está dado vuelta**, y el 07, 08,
11 y los quince de pizarra no tienen ningún dispositivo: esos llevan la tarjeta.

Y **cada tarjeta va con el regalo que está nombrando**, nunca otro. `regalos.py` busca
en qué segundo dice cada uno.

Va el **roadmap completo** de cada regalo, el del artifact, no la tarjeta chica con el
título solo: el usuario lo pidió así el 05/12. Son de ratio 1,56, altas, y por eso en los
de pizarra entran solo debajo del mentón (ver 4d). La tarjeta chica de
`ads/regalos-ipad.html` («Los 3», los `.fr` de 978×169) quedó descartada.

## 5. Los subtítulos (viejo)

El motor descarta la palabra cuyo `e` se pasa del `out` del tramo, así que hay que recortarle el
final al borde. Y hay que corregir a mano las marcas y los números: IM8, Grüns, Athletic Greens,
«el agente» (no «la gente»), «roadmap» (no «roma»), «testeo» (no «testigo»).

## 3. Los planos

- Todo cámara salvo que haya algo real que mostrar.
- **Si Manu está mostrando algo en pantalla, nada encima.** Los regalos los abre en la tablet.
- **Cuando nombra su marca y da sus números, va su panel flotando sobre la cabeza**, nunca
  partiendo la pantalla. Medir en qué fila arranca la cabeza y dejarle aire.
  **No entra en todos.** Medido en los 31: entra entero (760 px) en los 8 sentados, donde la
  cabeza arranca en y≈430-470; entra achicado a 640-720 px en 7; y en 11 no entra, porque de pie
  frente al pizarrón la cabeza arranca en y≈195-270 y arriba solo caben 330-590 px, que es
  ilegible. En esos va al costado, sobre el fondo, y nunca sobre el pizarrón si está usándolo.
  `panelar.py` propone la ventana y `cabezas.json` tiene la medición de cada uno.

## 4. Los zooms

Uno por giro o veredicto, nunca arrancando en un conector, nunca dos seguidos. **Mirar la foto de
cada zoom**: si en ese momento está parado o inclinado, el zoom le saca la cabeza del cuadro.

## 5. Los gráficos

Las tarjetas de cifra con varios valores se reparten en partes iguales y **se desincronizan** de lo
que dice. Una tarjeta por número, clavada al segundo en que lo dice. Si está el panel, no van.

## 6. El pulso: el corte cae en cuanto cierra la palabra

El bloque de energía es generoso de más: su borde está donde baja el ruido de sala, no donde
Manu deja de hablar. Entre las dos cosas hay medio segundo en cada punta, y en la cabeza eso
es Manu mirando el teleprompter antes de arrancar. Medido en el crudo 07: **10,5 s de aire
muerto sobre 79, el 13% del video**. En los 31, **118 s**.

El borde de palabra de Whisper tampoco sirve, porque estira el final para tapar la pausa. El
que manda es el audio: la voz se da por apagada 22 dB debajo de su propia mediana, sostenido
80 ms. Desde ahí, 60 ms de cabeza y 80 ms de cola, y nada más.

Una pausa de más de 0,45 s adentro de un tramo lo parte en dos y el hueco se va. Las de 0,2 a
0,35 s son respiraciones: cortarlas suena roto, no rápido.

Un tramo sin ninguna palabra se descarta.

**Ojo con los gráficos clavados por tiempo.** Sus `t` son del reloj del reel, así que cuando
los tramos se mueven hay que recalcularlos con `relojear.py`. Los zooms con `cue` no se tocan.

## 7. El final y la velocidad

El video termina décimas después de la última palabra, no dos segundos. Y va a **1.1x**, acelerando
imagen y audio en una sola pasada con el tono corregido.

## Lo que el motor no hace

La captura flotante, los efectos y el 1.1x se pegan después del render con `componer.sh`.
