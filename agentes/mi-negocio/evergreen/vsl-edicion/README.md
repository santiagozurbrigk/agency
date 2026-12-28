# Edición de los VSL 1 y 2 (Remotion)

- `remotion/src/V1.tsx` y `V2.tsx`: qué gráfico entra con qué palabra. `piezas.tsx` y `kit.tsx`: los gráficos.
- `audio-y-cortes/`: `edl_*.json` son los cortes (segundos del crudo); los scripts arman video base, recorte de persona, música y mezcla.
- Los videos no están acá: los crudos están en Drive y los terminados se entregaron en el chat. Para volver a renderizar hay que bajar los crudos a `raw/` (`v1c1`, `v1c2`, `v2c1`, `v2c2`) y correr: `base.py`, `meta.mjs`, `matte.py`, `render.mjs`, `mezcla.py`, `unir.sh`.
- Las rutas de los scripts apuntan a la carpeta de trabajo de la sesión: hay que ajustarlas.

## Versión 2 (28/12/2026)

- VSL 1 recortado de nuevo: `edl2.py` arma los cortes, `datos.py` los tiempos por palabra, `ctc.py` transcribe literal para encontrar repeticiones y `cob.py` avisa si un corte quedó sin cambio de plano.
- Carlitos va con la cifra sola. José lleva la captura del 1 al 30 de noviembre (`pruebas/jose.png`), en los dos VSL.
