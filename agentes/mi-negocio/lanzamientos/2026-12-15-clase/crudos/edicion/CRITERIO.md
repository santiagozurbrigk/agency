# El criterio de edición, como quedó después del crudo 10

Esto es lo que hay que repetir en cada creativo. El estilo del usuario manda y está en
`.claude/skills/editar-reel/estilo.md`; acá queda el **proceso**, que es lo que costó encontrar.

## La cadena completa

```
detector.py       bloques de voz reales + transcripción de cada uno  -> bloques.json
(decidir)         qué bloque queda de cada frase                     -> edicion.json
palabras por bloque  transcribir cada tramo elegido con su contexto  -> palabras.json
render_corte.py   el corte limpio, para escucharlo                   -> <base>-corte.mp4
(editar)          planos, zooms, gráficos, hook                      -> edicion.json
render.mjs        el reel                                            -> reel-editado.mp4
componer.sh       la captura flotante, los efectos y el 1.1x         -> <base>-editado.mp4
```

## 1. Los cortes: nunca confiar en la transcripción corrida

En las tomas largas Whisper **se pierde palabras** y **estira el fin de una palabra** para tapar
una pausa. Las dos cosas juntas dejan los límites corridos, y el corte termina pegando la cola de
una toma con la cabeza de otra. En el crudo 10 se escuchaba:

> «Porque no te… venden… Porque no te venden un producto, sino que…»

Había tres intentos y el corte se quedó con pedazos de los tres.

**Qué hacer:** `detector.py` parte el audio en bloques de voz por energía y transcribe cada bloque
por separado, con su propio contexto. Ahí se ve limpio cuántos intentos hay de cada frase. Se
queda **el último completo** de cada una. Los bloques cortos cuya transcripción es «¡Gracias por
ver el vídeo!» o vacía son respiraciones y ruido: se descartan.

Después de elegir los bloques, **rehacer `palabras.json` transcribiendo cada tramo elegido** con
0,25 s de contexto a cada lado, y aceptar la palabra si arranca cerca del borde (pegándola al
borde). Si no, se pierde la primera palabra de varios tramos.

Al terminar, **escuchar el corte entero** transcribiendo el `<base>-corte.mp4`. Es la única forma
de confirmar que no quedaron repeticiones ni frases cortadas.

## 2. Los subtítulos

El motor descarta la palabra cuyo `e` se pasa del `out` del tramo, así que hay que recortarle el
final al borde. Y hay que corregir a mano las marcas y los números: IM8, Grüns, Athletic Greens,
«el agente» (no «la gente»), «roadmap» (no «roma»), «testeo» (no «testigo»).

## 3. Los planos

- Todo cámara salvo que haya algo real que mostrar.
- **Si Manu está mostrando algo en pantalla, nada encima.** Los regalos los abre en la tablet.
- **Cuando nombra su marca y da sus números, va su panel flotando sobre la cabeza**, nunca
  partiendo la pantalla. Medir en qué fila arranca la cabeza y dejarle aire.

## 4. Los zooms

Uno por giro o veredicto, nunca arrancando en un conector, nunca dos seguidos. **Mirar la foto de
cada zoom**: si en ese momento está parado o inclinado, el zoom le saca la cabeza del cuadro.

## 5. Los gráficos

Las tarjetas de cifra con varios valores se reparten en partes iguales y **se desincronizan** de lo
que dice. Una tarjeta por número, clavada al segundo en que lo dice. Si está el panel, no van.

## 6. El final y la velocidad

El video termina décimas después de la última palabra, no dos segundos. Y va a **1.1x**, acelerando
imagen y audio en una sola pasada con el tono corregido.

## Lo que el motor no hace

La captura flotante, los efectos y el 1.1x se pegan después del render con `componer.sh`.
