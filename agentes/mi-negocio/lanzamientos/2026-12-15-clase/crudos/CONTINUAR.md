# Crudos 15/12 — definitivos

**Terminado.** Los 31 creativos están en Drive, uno por carpeta, con la cámara correcta y el audio de micrófono sincronizado.

- Carpeta: **`Crudos clase 15-12 · definitivos`** (`1dQISE0wkROf6zRsZ-tpW2r2fGBIUagD1`), 31 subcarpetas, 26,71 GB.
- Dentro de cada una: `<nombre>.mp4` y `<nombre>.wav`.
- La carpeta vieja `Crudos clase 15-12` quedó intacta. **Es material viejo**: cámara equivocada y audio de cámara. Se puede borrar.

## Las dos cosas que estaban mal

**1. La cámara.** Los crudos originales se cortaron de la subcarpeta `cam 1` (`PAN11024` / `PAN11025`). Ahí Manu **no mira al lente**: tiene la vista corrida hacia un costado. La cámara a la que le habla es la de `cam 2` (`PAN21025` / `PAN21026`). Se ve de una en un primer plano de las dos al mismo instante.

**2. El audio.** Los videos de cámara traen el audio de la cámara. El bueno está en dos archivos de grabadora que estaban sueltos en la carpeta `301126`, al lado de las subcarpetas de cámara:

| grabadora | formato | dura | va con |
|---|---|---|---|
| `261130_195909_TRACK05.wav` | mono 44,1 kHz 24 bit | 71:53 | la toma de pizarra |
| `261130_211518_TRACK05.wav` | mono 44,1 kHz 24 bit | 11:49 | la toma de podcast |

Cubren los crudos 12 al 31. Los crudos 01 al 11 salen de los videos de la carpeta `MANUEL`, que son otro dispositivo y conservan su propio audio.

## Sincronización

Medida por correlación del audio de cada cámara contra la grabadora, en cuatro ventanas repartidas a lo largo de cada toma (`sync.py`). Está en `sync.json`; el desfase es `microfono = camara + desfase0 + deriva × t`:

| cámara | archivo | desfase en t=0 | deriva |
|---|---|---|---|
| cam 1 pizarra | `PAN11024` | +7,8225 s | +10,4 ppm |
| **cam 2 pizarra** | `PAN21025` | **+17,6457 s** | +11,8 ppm |
| cam 1 podcast | `PAN11025` | −11,8765 s | +11,0 ppm |
| **cam 2 podcast** | `PAN21026` | **−15,3650 s** | −6,4 ppm |

La deriva son 0,04 s en toda la toma (un cuadro) y se aplica igual. Verificado sobre el resultado final: **−4,3 ms en cam 1 y −0,2 ms en cam 2**, y el wav suelto coincide con el audio del video a 0,0 ms en los 20.

Ojo con una trampa: el desfase de cada cámara es el suyo. Usar el de la pareja corre el audio 9,8 s (pasó, y así se detectó).

## Cómo se decidieron los cortes

Nada de esto salió a ojo. Se transcribió con `faster-whisper` (modelo `medium`, español, tiempos palabra por palabra) 2 h 24 min de material: las dos pistas de micrófono y los tres videos de los 01–11. Las transcripciones quedan en `transcripciones/` — vale la pena conservarlas, son ~50 min de CPU.

Con eso, `informe.py` e `informe_abc.py` imprimen por crudo qué se dice alrededor de los límites y dónde están los silencios, y `limites.py` / `limites_abc.py` fijan el corte buscando la frase exacta de arranque y de cierre en los tiempos palabra por palabra, con 1,5 s de aire antes y 1,8 s después.

Se recortaron **41 minutos** de material muerto: pizarra en blanco, Manu escribiendo, y colas de la pieza anterior. Los peores eran el 31 (5:41 → 1:18), el 25 (5:17 → 1:09) y el 21 (5:20 → 1:37). Verificado mirando los cuadros con `cuadros.py`: en los arranques viejos el 26 empezaba con la pizarra en blanco, el 27, 29 y 31 con Manu escribiendo, y el 22, 23 y 30 con la cola del video anterior.

Los cortes son continuos: incluyen todas las tomas repetidas de la pieza, para que el editor elija.

## Los cortes

| # | pieza | fuente | desde | hasta | dura | antes |
|---|---|---|---|---|---|---|
| 1 | **VSL-REGISTRO** · VSL de registro | `2026-12-01 17-32-12.mp4` | 0:01.3 | 15:57.9 | 957s | 966s (−9s) |
| 2 | **VSL-THANKYOU** · VSL de la thank you | `2026-12-01 17-32-12.mp4` | 16:09.4 | 21:52.1 | 343s | 346s (−3s) |
| 3 | **NUT-N10** · Qué es el modelo de suscripción | `2026-12-01 18-01-43.mp4` | 0:03.9 | 5:52.3 | 348s | 349s |
| 4 | **NUT-N11** · La cuenta de un cliente | `2026-12-01 18-01-43.mp4` | 7:02.5 | 10:49.6 | 227s | 300s (−73s) |
| 5 | **NUT-N12** · Por qué puedo pagar $50.000 por cliente | `2026-12-01 18-01-43.mp4` | 12:19.0 | 16:22.8 | 244s | 282s (−38s) |
| 6 | **NUT-N13** · El 1 del mes ya está cobrado | `2026-12-01 18-01-43.mp4` | 17:43.3 | 23:00.8 | 317s | 398s (−81s) |
| 7 | **NUT-N14** · Qué producto sirve | `2026-12-01 18-01-43.mp4` | 24:33.8 | 28:07.9 | 214s | 264s (−50s) |
| 8 | **REM-R1** · Reminder · El regalo | `2026-12-01 18-01-43.mp4` | 28:48.6 | 32:05.7 | 197s | 197s |
| 9 | **REM-R2** · Reminder · La prueba | `2026-12-01 18-01-43.mp4` | 33:42.3 | 36:32.0 | 170s | 222s (−52s) |
| 10 | **ADQ-M2-note** · Que tu ecom de químicos dure (AG1, Grüns, IM8) | `2026-12-01 18-48-27.mp4` | 0:04.2 | 6:38.9 | 395s | 396s |
| 11 | **ADQ-O5-bn** · «Manu, en Argentina nadie se suscribe» | `2026-12-01 18-48-27.mp4` | 7:09.3 | 10:00.5 | 171s | 209s (−38s) |
| 12 | **ADQ-A1-pod** · Buen CTR, buen CPC y cero ventas | `PAN21026.MP4` (cam 2) | 1:02.8 | 3:24.6 | 142s | 146s (−4s) |
| 13 | **ADQ-B2-pod** · Tus ahorros no van a un winner | `PAN21026.MP4` (cam 2) | 4:02.4 | 5:48.9 | 107s | 115s (−8s) |
| 14 | **ADQ-B3-pod** · Vivir del ecom con un winner | `PAN21026.MP4` (cam 2) | 6:01.9 | 7:56.6 | 115s | 115s |
| 15 | **ADQ-O1-pod** · 10% de profit | `PAN21026.MP4` (cam 2) | 8:29.6 | 10:12.9 | 103s | 108s (−5s) |
| 16 | **ADQ-O2-pod** · 50 palos y sin sueldo | `PAN21026.MP4` (cam 2) | 10:26.8 | 11:54.2 | 87s | 97s (−10s) |
| 17 | **ADQ-A6-piz** · Los que muestran autos (toma 1) | `PAN21025.MP4` (cam 2) | 0:13.7 | 1:28.1 | 74s | 90s (−16s) |
| 18 | **ADQ-A1-piz** · Si apagaste más de 20 testeos | `PAN21025.MP4` (cam 2) | 5:29.9 | 6:52.3 | 82s | 226s (−144s) |
| 19 | **ADQ-A2-piz** · Sumá lo que gastaste en testeos | `PAN21025.MP4` (cam 2) | 9:37.1 | 11:10.8 | 94s | 95s |
| 20 | **ADQ-A4-piz** · Ya pagó una mentoría | `PAN21025.MP4` (cam 2) | 13:57.0 | 15:47.5 | 110s | 277s (−167s) |
| 21 | **ADQ-A5-piz** · Qué hacés el mes siguiente | `PAN21025.MP4` (cam 2) | 19:31.2 | 21:08.6 | 97s | 320s (−223s) |
| 22 | **ADQ-A6-piz-t2** · Los que muestran autos (toma 2) | `PAN21025.MP4` (cam 2) | 23:38.4 | 24:57.1 | 79s | 233s (−154s) |
| 23 | **ADQ-B4-piz** · Pegaste un winner y creés que ya está | `PAN21025.MP4` (cam 2) | 27:32.5 | 29:52.8 | 140s | 298s (−158s) |
| 24 | **ADQ-B5-piz** · Lo que tiene tu sueldo | `PAN21025.MP4` (cam 2) | 32:38.8 | 34:15.0 | 96s | 95s |
| 25 | **ADQ-O4-piz** · Tu marca depende de vos | `PAN21025.MP4` (cam 2) | 38:22.0 | 39:30.7 | 69s | 317s (−248s) |
| 26 | **ADQ-O1-piz** · 10% de profit | `PAN21025.MP4` (cam 2) | 43:02.8 | 44:55.5 | 113s | 244s (−131s) |
| 27 | **ADQ-O6-piz** · $50.000 de CPA y 40% de margen | `PAN21025.MP4` (cam 2) | 47:51.9 | 49:38.8 | 107s | 216s (−109s) |
| 28 | **ADQ-M1-piz** · Cada winner se cae al segundo mes | `PAN21025.MP4` (cam 2) | 51:51.4 | 53:10.2 | 79s | 214s (−135s) |
| 29 | **ADQ-M3-piz** · El triple de CPA y rentables | `PAN21025.MP4` (cam 2) | 57:38.4 | 59:16.6 | 98s | 278s (−180s) |
| 30 | **ADQ-M6-piz** · Con un producto winner, el último pierde | `PAN21025.MP4` (cam 2) | 62:15.2 | 63:36.1 | 81s | 260s (−179s) |
| 31 | **ADQ-Q2-piz** · Mentor: testeá químicos | `PAN21025.MP4` (cam 2) | 67:56.6 | 69:14.6 | 78s | 341s (−263s) |

Los crudos 01–11 salen entre 1,3 y 7,3 s más largos que la columna «dura»: esos videos tienen keyframes muy espaciados y el corte sin recomprimir cae en el keyframe anterior. Es **cabecera de más, no cola faltante** — se comprobó que la cola coincide con el master en el instante pedido, y ese sobrante es silencio. Recortarlo exacto obligaría a recomprimir.

## Rehacerlo

```
python3 prep.py E F D G        # sparse + indice de paquetes de cada camara
python3 transcribir.py mic_E.wav mic_D.wav
python3 sync.py                # desfases -> sync.json
python3 limites.py             # cortes 12-31 -> cortes_nuevos.json
python3 limites_abc.py         # cortes 01-11
python3 producir2.py           # cam 2 + microfono, una carpeta por creativo
python3 producir_abc.py        # crudos 01-11 con su propio audio
python3 subir2.py              # sube cada carpeta y libera disco
```

`esperar_token.sh` espera a que el token de Drive responda 200 y encadena la subida. Todo es relanzable: lo que ya está en Drive se saltea.

Hace falta ~35 GB de disco libre. Los masters no se bajan enteros: se arma un archivo *sparse* del tamaño del original, se baja solo el `moov`, se indexan los paquetes con `ffprobe` y después, por crudo, solo el rango de bytes que cubre ese tramo, que se libera con `fallocate -p` al terminar.

## El token de Drive

Hace falta un *access token* de OAuth con scope `https://www.googleapis.com/auth/drive`, de `santiagozurbrigkwork@gmail.com`. **Dura una hora.** Se guarda como network secret de `www.googleapis.com`, header `Authorization`, prefijo `Bearer`, valor `ya29...` solo (sin la palabra `Bearer`).

Tres cosas que costaron varias vueltas:

- **Editar la entrada existente la deja vacía.** El síntoma es 401 con `CREDENTIALS_MISSING` / «Login Required», o sea que no llega *ningún* header. Hay que **borrar la entrada y crear una nueva**.
- **401 con `authError` / «Invalid Credentials» es otra cosa**: el token sí llega y Google lo rechaza, o sea que está vencido o mal copiado.
- **El botón *Refresh access token* del Playground puede fallar en silencio**: deja el token viejo en el campo y uno copia ese. Conviene probarlo en el **Step 3** del propio Playground (`GET https://www.googleapis.com/drive/v3/about?fields=user`) y no copiar nada hasta ver un **200**. Si da 401, hay que rehacer el Step 1 autorizando de cero.

## Lo demás que hay que saber

- **Bajada anónima** por `drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`: ~67 MB/s, acepta `Range` y **no necesita token**. Pero cuando se agota la cuota **devuelve HTTP 200 con una página HTML de «Quota exceeded»**, no un error, y un `Range` chico sobre esa página devuelve 206 y parece que funcionó: hay que validar la cantidad de bytes, que es lo que hace `lib.get`.
- **El conector de Drive de la sesión (MCP) corta las subidas en 10 MB**, así que no sirve para estos archivos. Sí para listar.
- Al cortar del archivo sparse, `ffmpeg` escupe `Invalid NAL unit size` / `Error splitting the input into NAL units`: es que lee los agujeros. Es ruido, no afecta el corte.
- Los videos de cámara vienen **girados 90°** y sin metadato de rotación: la cámara grabó acostada. Es igual en el original. Para mirarlos derechos, `-vf transpose=1`.
- Hay un segundo rodaje de septiembre en el Drive (`04.09.26/AUDIO`, `TRACK02_*.wav`) que no tiene nada que ver con esto.

## Fase 1 de edición: el corte limpio

Hecho. Los 31 creativos quedaron cortados: sin silencios, sin tomas repetidas y sin charla de
producción. **De 92 minutos de toma quedan 41.** El detalle por creativo está en
`edicion/resumen_cortes.txt`, y el porqué de cada decisión en `edicion/decisiones.json`.

El VSL de registro sale en **dos versiones**, porque en el rodaje grabó dos aperturas distintas
que no son tomas repetidas sino dos ofertas: `-corte-lite.mp4` («Llegar a tu primer millón por día
estable…») y `-corte-os.mp4` («Escalar tu e-commerce de químicos a 100 millones de pesos por mes…»).

### Cómo se hizo

```
python3 edicion/armar_tomas.py     # toma.mp4 por creativo, en su formato nativo
python3 edicion/palabras.py        # transcripción palabra por palabra -> palabras.json
python3 edicion/cortar.py          # tramos sin silencios -> edicion.json + tramos.txt
python3 edicion/aplicar.py         # saca las tomas repetidas segun decisiones.json
python3 edicion/render_corte.py    # <base>-corte.mp4
```

Los `edicion.json` y `palabras.json` de cada creativo quedan en `edicion/reels/`: son la entrada
de la fase 2 (planos, zooms, subtítulos y motion graphics con la skill `editar-reel`).

### Tres cosas que costaron encontrar

- **El filtro de voz de Whisper se come el arranque de las frases que vienen después de un silencio
  largo.** En un crudo se perdían 42 palabras, y el corte habría empezado a mitad de frase. Hay que
  transcribir con `vad_filter=False` y descartar después, por energía, lo que caiga en silencio
  (sin filtro Whisper a veces inventa texto donde no hay nada).
- **Whisper estira el fin de una palabra para tapar una pausa**, así que un silencio de 5 s puede
  quedar escondido adentro de un tramo y no cortarse. Por eso `cortar.py` usa las palabras para
  saber DÓNDE hay voz y la energía del audio para medir CUÁNTO silencio hay entre dos palabras.
- **Al pegar los tramos, el archivo terminaba declarando el doble de fps**: el cuadro AAC no
  termina donde termina el cuadro de video y cada empalme se corre unos milisegundos. La solución
  es armar video y audio por separado — el video con un número entero de cuadros por tramo, el
  audio concatenado en crudo — y juntarlos recién al final.

### Lo que quedó sin resolver

Algunas frases se cortan solas porque Manu las dejó a medias y no hay otra toma: «y tus creativos
rinden mucho», «gano un 45% porque no estoy», «esto específicamente para». Se dejaron: son
contenido único, sacarlas sería sacar información y no limpieza.
