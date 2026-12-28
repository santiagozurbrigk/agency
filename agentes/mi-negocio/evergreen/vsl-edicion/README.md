# Edición de los VSL 1 y 2 (Remotion)

- `remotion/src/V1.tsx` y `V2.tsx`: qué gráfico entra con qué palabra. `piezas.tsx` y `kit.tsx`: los gráficos.
- `audio-y-cortes/`: `edl_*.json` son los cortes (segundos del crudo); los scripts arman video base, recorte de persona, música y mezcla.
- Los videos no están acá: los crudos están en Drive y los terminados se entregaron en el chat. Para volver a renderizar hay que bajar los crudos a `raw/` (`v1c1`, `v1c2`, `v2c1`, `v2c2`) y correr: `base.py`, `meta.mjs`, `matte.py`, `render.mjs`, `mezcla.py`, `unir.sh`.
- Las rutas de los scripts apuntan a la carpeta de trabajo de la sesión: hay que ajustarlas.
