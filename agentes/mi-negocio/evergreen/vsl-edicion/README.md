# Edición de los VSL 1 y 2 (Remotion)

- `remotion/src/V1.tsx` y `V2.tsx`: qué gráfico entra con qué palabra. `piezas.tsx` y `kit.tsx`: los gráficos.
- `audio-y-cortes/`: `edl_*.json` son los cortes (segundos del crudo); los scripts arman video base, recorte de persona, música y mezcla.
- Los videos no están acá: los crudos están en Drive y los terminados se entregaron en el chat. Para volver a renderizar hay que bajar los crudos a `raw/` (`v1c1`, `v1c2`, `v2c1`, `v2c2`) y correr: `base.py`, `meta.mjs`, `matte.py`, `render.mjs`, `mezcla.py`, `unir.sh`.
- Las rutas de los scripts apuntan a la carpeta de trabajo de la sesión: hay que ajustarlas.

## Versión 2 (28/12/2026)

- VSL 1 recortado de nuevo: `edl2.py` arma los cortes, `datos.py` los tiempos por palabra, `ctc.py` transcribe literal para encontrar repeticiones y `cob.py` avisa si un corte quedó sin cambio de plano.
- Carlitos va con la cifra sola. José lleva la captura del 1 al 30 de noviembre (`pruebas/jose.png`), en los dos VSL.

## Pantallas reales del campus (28/12/2026: VSL 1 v9 y VSL 2 v7)

- Las pantallas de demo salieron. `Camara` (`kit.tsx`) mueve el encuadre sobre las grabaciones reales y `Real` (`piezas.tsx`) las pone en el marco. Los encuadres están en píxeles de la grabación de 2520x1530.
- Van en `remotion/public/campus/` (`fast-roadmap`, `agentes`, `genesis-ai`, `ad-radar`, `funnel-hacking`, en .mp4). No están en el repositorio: hay que pedírselas al usuario.
- Contactos quedó sin pantalla hasta que el usuario decida.

## Respuesta de Genesis AI y mapa de una marca (28/12/2026: VSL 1 v10 y VSL 2 v8)

- `Tomas` (`piezas.tsx`) encadena varias tomas reales en el mismo marco, cada una con su segundo de inicio y su velocidad.
- Grabaciones nuevas en `remotion/public/campus/`: `gai-pregunta`, `gai-respuesta`, `funnel-reporte` (.mp4). Tampoco están en el repositorio.
- El audio es el mismo de las versiones anteriores. Contactos sigue sin pantalla hasta que el usuario decida.
- Gymshark es una marca de terceros: no presentarla como clienta. El rótulo "En vivo · GetHookd" de esa pantalla queda fuera de cuadro.

## Campus sin zoom (29/12/2026: VSL 1 v11 y VSL 2 v9)

- El encuadre de las pantallas queda quieto y lo que se nombra se señala con `marcas` (en `Tomas` y `Camara`): `linea` subraya, `caja` recuadra y oscurece el resto, `et` agrega una etiqueta con el mismo texto que muestra la app. Las posiciones están en píxeles de la grabación.
- `Real` ya no existe: todas las pantallas usan `Tomas`.

## Más fluidez, pilares y calendario nuevos, sonido nuevo (29/12/2026: VSL 1 v12 y VSL 2 v10)

- Los gráficos van a 50 cuadros por segundo. `flujo.py` pasa las grabaciones del campus a 50 y saca los cuadros repetidos (`fr-*.mp4`); `pega.py` arma las imágenes `pie-*.png` para que el scroll sea un solo movimiento.
- `Pilares` muestra cada herramienta con su grabación real (`p-*.mp4`). Contactos lleva un dibujo sin nombres ni datos hasta que el usuario decida.
- `SemanasDia` es el calendario que se llena de tareas y se junta en un día.
- `mezcla2.py` reemplaza a `mezcla.py`: música y efectos de `sonido/` (generados, parecidos a los de la referencia que pasó el usuario; no son los originales). `fxlog.mjs` y `fxlog2.mjs` listan en qué segundo aparece cada elemento. La voz y los cortes no cambiaron.

## Test Builder nuevo (29/12/2026: VSL 1 v13 y VSL 2 v11)

- Escena `Agentes`: nombre metálico sobre la galaxia real, el 13 que cae y las trece tarjetas que se encienden de a una.

## Genesis AI en 3D (29/12/2026: VSL 1 v14 y VSL 2 v12)

- Escena `Cerebro` (VSL 1 1:52, VSL 2 0:26). Reemplaza la pantalla dentro del marco.
- El cerebro es el de la app: `cerebro.py` saca las partículas de `campus/fr-gen.mp4` (160 cuadros con transparencia
  en `public/cerebro/`, que no se suben) y deja en `src/cerebro.json` los puntos del primer cuadro, que son los que se
  juntan al principio. Órbitas, piso y título son gráficos. La frase de abajo es la que muestra la app.
- No es zoom sobre la pantalla: la cámara gira alrededor. El título va en su propio espacio 3D para que no lo corte el piso.
- Sonido (`mezcla2.py`, bloque "Genesis AI en 3D"): subida, granitos mientras se junta, golpe con el nombre y campana.
