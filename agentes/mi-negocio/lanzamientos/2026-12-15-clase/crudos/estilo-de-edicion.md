# Mi estilo de edición

> Este archivo es TU estilo. La skill lo lee antes de cada edición y le gana a `criterio.md`
> cuando dicen cosas distintas. Arranca casi vacío a propósito: se llena de dos maneras,
> mirando reels que te gustan (las referencias) y corrigiendo lo que no te gustó de cada edición.
> Lo podés abrir y cambiar a mano cuando quieras.

## Los números (esto es lo que lee el motor)

Cambiá los valores, no los nombres. Si rompés el formato, la skill te avisa.

```json
{
  "subtitulos": {
    "fuente": "Inter Tight",
    "peso": 800,
    "tamano": 66,
    "color": "#F2EDE4",
    "resaltado": "#F26A1B",
    "borde": "#0B0B0C",
    "grosorBorde": 8,
    "caja": null,
    "mayusculas": false,
    "palabrasPorLinea": 3,
    "sinPuntuacion": true,
    "posicionCam": 0.7,
    "posicionSplit": 0.5
  },
  "cortes": {
    "silencioMax": 0.35,
    "aireAntes": 0.08,
    "aireDespues": 0.12
  },
  "zoom": {
    "cuanto": 1.15,
    "origenY": 0.4
  },
  "hook": {
    "fuente": "Inter Tight",
    "fondo": "#0B0B0C",
    "color": "#F2EDE4",
    "tamano": 60,
    "posicionY": 0.14,
    "duracion": 3,
    "borde": "#F26A1B"
  },
  "cta": {
    "fuente": "Inter Tight",
    "tamano": 150,
    "color": "#F26A1B",
    "posicionY": 0.25
  },
  "split": {
    "fondo": "#0B0B0C",
    "encuadreCam": 0.35,
    "ajusteBroll": "contain"
  },
  "graficos": {
    "acento": "#F26A1B",
    "fondo": "#0B0B0C",
    "claro": "#F2EDE4",
    "fuente": "Inter Tight",
    "desenfoque": 18,
    "oscurecer": 0.45,
    "brillo": 0.6,
    "entrada": 0.45,
    "duracion": 3.5
  }
}
```

Qué es cada cosa:

- `subtitulos.fuente`: cualquier fuente de Google Fonts, escrita igual que en fonts.google.com.
- `resaltado`: el color de la palabra que se está diciendo. `null` para que no resalte.
- `caja`: un color de fondo detrás del subtítulo (por ejemplo `"#000000"`). `null` sin caja.
- `posicionCam` / `posicionSplit`: a qué altura va el subtítulo, de 0 (arriba) a 1 (abajo).
  En mitad y mitad conviene 0.50, justo en la costura.
- `cortes.silencioMax`: un silencio más largo que esto (en segundos) se corta.
- `aireAntes` / `aireDespues`: cuánto se deja antes y después de cada palabra para que el corte
  no se coma el principio o el final.
- `zoom.cuanto`: 1.15 es 15% más cerca. `origenY` es hacia dónde se acerca (0.40 = un poco
  arriba del centro, donde suele estar la cara).
- `split.encuadreCam`: qué parte de tu cara queda en la mitad de abajo (0 = la parte de arriba
  de la toma, 1 = la de abajo).
- `ajusteBroll`: `contain` muestra lo de arriba entero, `cover` lo recorta para llenar.
- `hook.borde`: color del borde de la caja del hook (con brillo). `null` para la caja redonda sin borde.
- `graficos`: los motion graphics. `acento` es el color que brilla (el naranja de Genesis),
  `fondo` el negro de las placas, `claro` el de los puntos, líneas y textos chicos.
  `desenfoque` (en píxeles) y `oscurecer` (0 a 1) son cuánto se apaga la cámara atrás de un
  gráfico. `brillo` (0 a 1) es cuánto glow tiene el acento. `entrada` es cuánto tarda en
  aparecer (segundos) y `duracion` cuánto dura un gráfico si no se dice otra cosa.

## Mis referencias

(Cada reel que te gusta y QUÉ te gusta de él, con tus palabras. Las medidas completas quedan en
`estilo/referencias/<nombre>/medidas.md`.)

- **guia-infoproductos** (video de YouTube de 31 min, "Guía definitiva para hacer +$100.000 USD en
  2026 con Infoproductos"). Le gusta: "los motion graphics y animaciones y estilo". Es horizontal y
  largo: de acá se copia la estética de los gráficos, no el ritmo ni el formato. La referencia es
  roja y negra, pero **se usa con la paleta de Genesis**: naranja #F26A1B, negro #0B0B0C y hueso
  #F2EDE4, con Inter Tight (la guía de estilo de la marca).

## Cómo corto

- **El corte no arranca antes de que hable.** Si en el primer cuadro está mirando el guión o el
  teleprompter, se corre el arranque hasta donde levanta la vista. Lo único que lo frena es que
  mover el corte se coma la primera palabra: ahí se deja.
- **Cuando una frase tiene varias tomas, no alcanza con leer la transcripción corrida.** En las
  tomas largas la transcripción se pierde palabras, los límites de los tramos quedan corridos y el
  corte termina pegando la cola de una toma con la cabeza de otra: se escucha «Porque no te…
  venden… Porque no te venden un producto». Hay que detectar los bloques de voz por la energía del
  audio y transcribir cada bloque por separado, con su propio contexto. Ahí se ve limpio cuántos
  intentos hay de cada frase y cuál es el último completo, que es el que queda.

## Cuándo cambio de plano

- **Si Manu está mostrando algo en pantalla —un iPad, una Mac, lo que sea— no va ninguna animación
  encima.** Que se vea cómo lo muestra él. Vale sobre todo para los regalos, que los abre en la
  tablet, pero también para cualquier otra cosa que esté enseñando.
- **Cuando nombra su marca y da sus números, va la captura de su panel**
  (`agentes/mi-negocio/ventas/oferta-genesis-img/manu-panel-compacto.webp`: 3943 suscripciones
  activas, 1626 nuevos, 275.2M de ingresos recurrentes, 7,2% de cancelaciones). Reemplaza a las
  tarjetas de cifra: si está el panel, no van las tarjetas.
- **La captura va FLOTANDO sobre la cabeza, nunca partiendo la pantalla en dos.** La cámara sigue
  a pantalla completa y la captura se apoya encima, con esquinas redondeadas y una sombra suave,
  entrando y saliendo con un fundido de 0,35 s. Hay que medir en qué fila arranca la cabeza en ese
  tramo y dimensionarla para que le quede aire: nunca rozarla.

## Cuándo hago zoom

## El hook

- **El cartel del hook no va si le tapa la cara.** Cuando está parado y lejos de cámara, la caja
  le cae justo encima: ahí no va. Antes de dejarlo, mirar la foto del segundo 0,3.

## Motion graphics

(De guia-infoproductos, con la paleta de Genesis. Se piden en `edicion.json` → `graficos`.)

- Paleta negro + naranja Genesis con brillo. Hueso solo para puntos, líneas finas y textos
  chicos. Nada de otros colores.
- Cuando hay un gráfico encima de la cámara, la cámara se desenfoca y se oscurece atrás.
- Números y cifras en tarjetas rojas con degradé y borde fino.
- Conceptos en placas sobre fondo negro con viñeta roja: tarjetas con íconos de línea unidas por
  una línea blanca con nodos, que aparecen de a una.
- Crecimiento = línea punteada roja que sube, con puntos blancos y una etiqueta con borde rojo.
- Títulos de sección: mayúsculas, sans muy gruesa, roja con glow.
- Las animaciones entran suave (deslizan y aparecen); nada rebota.
- Un gráfico va donde la frase dice algo que se puede VER: una cifra, un crecimiento, una lista
  de pasos, el arranque de una sección. Si no se puede escribir el porqué, no va.

## Los subtítulos

- Inter Tight, blancos hueso con borde negro, la palabra que se está diciendo en naranja Genesis.
- Se apagan mientras hay una placa a pantalla completa (pasos, título).

## El pulso

**El corte cae en cuanto cierra la palabra.** Ni bien termina de hablar, corta: lo quiero lo
más frenético posible. Nada de esperar a que baje el ruido de sala.

Esto no se mide con el bloque de energía, que es generoso de más y deja medio segundo de aire
en cada punta, ni con el borde de palabra de Whisper, que estira el final para tapar la pausa.
Se mide buscando dónde se apaga la voz de verdad: 22 dB por debajo de la mediana de la voz,
sostenido 80 ms. Desde ahí, 60 ms de cabeza para no comerse la consonante y 80 ms de cola.

**Si en el tramo Manu no habla, no va.** Y si queda mirando al costado al teleprompter antes
de arrancar, eso se corta: el tramo empieza en la primera palabra, no donde subió el ruido.

Una pausa de más de 0,45 s adentro de un tramo se corta en dos y queda un salto. Las de 0,2
a 0,35 s son respiraciones y se dejan: cortarlas suena roto, no rápido.

En el crudo 07 esto eran 10,5 s de aire muerto sobre 79, el 13% del video. En los 31, 118 s.

## La velocidad

- **El reel va a 1.1x.** Se acelera al final, imagen y audio en una sola pasada, con el tono
  corregido (`atempo`) para que la voz no suene aguda, y manteniendo los fps nativos.

## Lo que no quiero nunca

- **Segundos muertos al final.** El video termina unas décimas después de la última palabra, no
  dos segundos después. Se mide dónde cae la energía del audio y se corta ahí.

- **Cuadros inventados.** Cada video se entrega en los fps con los que se grabó: los VSL a 60, los
  verticales de teléfono a 30, la cámara 4K a 25. Nada de subir a 60 duplicando cuadros: el archivo
  diría 60 fps pero no se vería más fluido, y en la cámara de 25 el patrón queda desparejo
  (2, 2, 3, 2, 3...). El editor conforma al timeline que use.

## Correcciones

- 2026-12-03 · pidió el reel a 1.1x · quedó la regla en *La velocidad*.
- 2026-12-03 · la captura partía la pantalla en dos, el cartel del hook le tapaba la cara y
  sobraban 2,2 s al final · quedaron las tres reglas en *Cuándo cambio de plano*, *El hook* y
  *Lo que no quiero nunca*.
- 2026-12-03 · animaciones encima de lo que Manu muestra en la tablet, y faltaba su panel cuando da
  los números · quedaron las dos reglas en *Cuándo cambio de plano*.
- 2026-12-03 · cortes que arrancan con él mirando el guión · quedó la regla en *Cómo corto*.
- 2026-12-03 · pidió música; no hay librería propia a mano, se usaron dos whooshes sintetizados a
  −18 dBFS solo en los cambios de plano · si aparece su librería de efectos, reemplazarlos.
- 2026-12-03 · en el crudo 10 se escuchaban frases repetidas y otras cortadas a la mitad · quedó la
  regla de segmentar por energía del audio y transcribir bloque por bloque en *Cómo corto*.
- 2026-12-02 · pidió todo a 60 fps y después prefirió lo contrario al ver que en la cámara de 25
  son cuadros repetidos · quedó la regla "cuadros inventados" en *Lo que no quiero nunca*.

(Una línea por corrección, la más nueva arriba: fecha · qué no te gustó · qué regla quedó escrita
y en qué sección.)
