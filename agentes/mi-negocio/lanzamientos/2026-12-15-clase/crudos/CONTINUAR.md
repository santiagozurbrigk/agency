# Para continuar en una sesión nueva: crudos 15/12

Pegale esto a Claude en una sesión nueva de este repo:

> Seguí con los crudos de la clase 15/12. Leé `agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/CONTINUAR.md` y terminá lo que falta.

## Lo primero: el token de Drive

**Nada se puede subir sin un token de Drive vivo.** Es lo único que bloquea el trabajo.

- Hace falta un *access token* de OAuth con scope `https://www.googleapis.com/auth/drive`, de la cuenta dueña de la carpeta (`santiagozurbrigkwork@gmail.com`); por ejemplo del OAuth 2.0 Playground.
- Se carga como network secret de `www.googleapis.com` (header `Authorization`, prefijo `Bearer`): el proxy lo inyecta solo. Se pide con `request_credential`.
- **Dura una hora.** La subida completa son ~19 GB de video más ~1 GB de audio, así que puede no alcanzar para todo de una: los scripts son relanzables y suben solo lo que falte.
- Para chequear si está vivo: `curl -s -o /dev/null -w '%{http_code}' -G 'https://www.googleapis.com/drive/v3/about' --data-urlencode 'fields=user'` → `200` sirve, `401` está vencido.

## Qué falta

1. **Subir los 6 crudos de pizarra** (26 al 31), cortados de `PAN11024.MP4`. Se cortan en ~12 min con `cortar_e.py`.
2. **25 audios WAV** (48 kHz, 16 bit, estéreo) de los crudos 07 al 31. Ya están 01 a 06.
   - Los 15 de los crudos 17 a 31 salen del mismo `cortar_e.py` (recorta del master y extrae el WAV).
   - Los 10 de los crudos 07 a 16 salen con `audios_bcd.py`: baja el crudo ya cortado de Drive, le saca el WAV y lo sube.

## Dónde va

- Crudos: carpeta `1buNKzR28_IsXAyX2tUlx3fIlmQ8Ef9dJ` («Crudos clase 15-12»). Ya tiene 01 a 25.
- Audios: subcarpeta `1Tf0ZhO6BuBDFm6wYpvX6ie1V69VCFmV_` («Audios»). El nombre del WAV es el del video con `.wav`.

## Cómo correrlo

Copiá los scripts a una carpeta temporal nueva y corré desde ahí (cada uno se ubica solo con `__file__`; `jobs.json` lo leen de la ruta del repo):

```
cp agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/{lib,prep_e,cortar_e,subir,audios_bcd}.py \
   agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/orquestar.sh  <carpeta-temporal>/
python3 <carpeta-temporal>/prep_e.py      # sparse + moov + índice de PAN11024 (~1 min)
python3 <carpeta-temporal>/cortar_e.py    # 6 videos + 15 WAV (~27 min, ~43 GB de bajada)
python3 <carpeta-temporal>/subir.py       # sube lo que haya en out/ y falte en Drive
python3 <carpeta-temporal>/audios_bcd.py  # los 10 WAV de los crudos 07 a 16
```

`orquestar.sh` hace la secuencia sola: espera que terminen los cortes, espera a que el token responda 200 y después sube todo. Todos son idempotentes: lo que ya está en Drive se saltea, y lo que ya está subido se borra del disco local.

Hace falta ~45 GB de disco libre: los 6 videos pesan ~17 GB y los rangos del master se van liberando con `fallocate -p`.

## Lo que hay que saber (aprendido a los golpes)

- **Bajada anónima** por `drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`: anda a ~67 MB/s y acepta `Range`, **sin token**. Es por donde conviene bajar.
  - Pero tiene cuota por archivo y cuando se agota **devuelve HTTP 200 con una página HTML de «Quota exceeded»**, no un error. Un `Range` chico sobre esa página devuelve 206 y parece que funcionó: **hay que validar que la cantidad de bytes sea la pedida**, que es lo que hace `lib.get`. Hoy los masters B, C y D están con la cuota agotada y E anda bien.
  - `lib.get` alterna entre la ruta anónima y la API (`https://www.googleapis.com/drive/v3/files/<id>?alt=media&supportsAllDrives=true`), así que si una se cae usa la otra.
- **El conector de Drive de la sesión (MCP) corta las subidas en 10 MB**, así que no sirve para los crudos ni para los WAV. Sí sirve para listar carpetas sin token. Por eso el token es obligatorio.
- `PAN11024.MP4` son 50,8 GB y no se baja entero: `prep_e.py` arma un archivo *sparse* del tamaño del original, baja solo las cajas que no son `mdat` (el `moov` son 2,3 MB y está al principio), indexa los 309.155 paquetes con `ffprobe` y guarda el índice en `E_index.json`. Después `cortar_e.py` baja, por crudo, solo el rango de bytes que cubre ese tramo (con 8 s de colchón antes, para caer en un keyframe), corta con `ffmpeg -c copy` y libera el rango.
- Al cortar, `ffmpeg` escupe un montón de `Invalid NAL unit size` / `Error splitting the input into NAL units`: es que al abrir el archivo lee los agujeros del sparse (ceros). **Es ruido, no afecta el corte**: los 6 videos quedaron con la duración exacta, 3840×2160 a 25 fps y audio AAC 48 kHz estéreo, y decodifican limpio.
- Los masters B y C (grabaciones de OBS) tienen el `moov` al final; D y E (cámara) lo tienen al principio.
- Los crudos de cámara 4K vienen girados 90° (la cámara grabó acostada); es igual en el original.
