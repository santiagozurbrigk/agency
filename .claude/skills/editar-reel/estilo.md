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

- Ninguna frase se escucha dos veces. Antes de entregar, pasar el audio cortado por un modelo que transcriba
  literal (CTC/wav2vec2): Whisper borra solo las repeticiones y las frases a medio decir, y no avisa.
- Un corte de cámara a cámara siempre cambia de plano o de tamaño. Si la imagen salta con el mismo encuadre, queda raro.
- Las pausas de menos de medio segundo dentro de una frase no se cortan. Al final de una frase queda aire.

## Cuándo cambio de plano

## Cuándo hago zoom

## El hook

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

## Lo que no quiero nunca

- Captura en el caso de Carlitos en los VSL: no la tenemos. Va la cifra sola. En el de José va únicamente la del
  1 al 30 de noviembre ($1000.3M, 17.092 órdenes), nunca las de un solo día.
- Pantallas de demo o recreadas del campus. Solo grabaciones reales de la app: ni marcas, ni anuncios, ni contactos, ni
  respuestas, ni números agregados. Lo que no está grabado se le pide al usuario. Van grandes y quietas (ver
  la regla de zoom que sigue). No usar el cartel "21 clases" sin confirmarlo: la app muestra 26 en total.
- Zoom sobre las pantallas del campus: baja la calidad y no se llega a leer. El encuadre queda fijo, con las líneas de
  texto enteras, y lo que se nombra se señala encima: subrayado, recuadro y el resto apenas oscurecido.
- La pantalla de Contactos sin preguntarle antes al usuario: varios figuran como "Muy pronto".

## Movimiento y sonido de los VSL

- **Fluidez:** animaciones a 50 cuadros por segundo. Las grabaciones de pantalla no pueden trabarse: sin
  cuadros repetidos, sin saltos de scroll y sin cortar de golpe entre dos tomas; se pasa de una a otra con
  un empuje suave. Nada aparece ni desaparece en seco.
- **Gráficos de lista (pilares, herramientas):** no alcanza con ícono y nombre. Que se vea lo real adentro
  de cada tarjeta, en movimiento, con entrada fuerte, brillo y profundidad.
- **Gráficos que explican una idea:** que no queden vacíos. El calendario muestra qué se hace en esas
  semanas y cómo todo eso entra en un día.
- **Herramientas con muchas partes (Test Builder):** épico y premium. Fondo negro, luz naranja, título metálico
  gigante, la cifra que entra con un golpe y cada parte con su tarjeta grande y legible, que se enciende de a una.
  La grabación real queda de fondo. Los nombres son exactamente los de la app. Nada de un mapa chico con letra chica.
- **Presentar una herramienta (Genesis AI):** nada de pantalla plana dentro de un marco. Lo real de la app sale del
  marco y se vuelve una escena 3D: fondo negro, partículas que se juntan, cámara que gira, anillos con profundidad
  y título metálico con volumen que cae con la palabra.
- **Sonido:** música oscura y minimalista en Re menor a 76, baja y grave. "Pop" grave y corto con cada
  elemento que aparece, golpe bien grave en las cifras y los títulos fuertes, soplo de aire en los cambios
  de escena y una subida antes de los momentos clave. Son parecidos a los de la referencia, no los originales.

## Correcciones

(Una línea por corrección, la más nueva arriba: fecha · qué no te gustó · qué regla quedó escrita
y en qué sección.)

- 2026-12-29 · VSL 1 y 2: la pantalla de Genesis AI, "quiero que se vea más high ticket, un efecto de animación que se vea 3D" · regla en "Movimiento y sonido de los VSL".
- 2026-12-29 · VSL 1 y 2: el mapa de "13 agentes" "no se entiende bien y no se aprecia", lo quiere "más épico", "más high ticket" · regla en "Movimiento y sonido de los VSL".
- 2026-12-29 · VSL 1 y 2: "me gustaría que utilicemos los mismos efectos de sonido" del VSL de Limitless · regla en "Movimiento y sonido de los VSL".
- 2026-12-29 · VSL 1 y 2: "se ven como muy robóticas, necesito que haya más fluidez en todas las animaciones" · regla en "Movimiento y sonido de los VSL".
- 2026-12-29 · VSL 2: el calendario de "semanas de trabajo" quedaba "un poco vacío" · regla en "Movimiento y sonido de los VSL".
- 2026-12-29 · VSL 1 y 2: las tarjetas de "6 pilares" no gustaron, "más dopamínico, que tenga más cosas" · regla en "Movimiento y sonido de los VSL".
- 2026-12-28 · VSL 1 y 2: "no quiero que hagas tanto zoom, sino que subrayes sobre lo que estás hablando" · regla en "Lo que no quiero nunca".
- 2026-12-28 · VSL 1 y 2: "necesito que sean grabaciones reales del campus, no quiero que inventes nada" · regla en "Lo que no quiero nunca".
- 2026-12-28 · VSL 1 y 2: el usuario pasó la captura del mes de José y pidió sumarla · regla en "Lo que no quiero nunca".
- 2026-12-28 · VSL 1: "hay cortes que quedan raros o se vuelven a repetir" · reglas nuevas en "Cómo corto".
- 2026-12-28 · VSL 1 y 2: José y Carlitos salían con capturas que no tenemos · regla en "Lo que no quiero nunca".
