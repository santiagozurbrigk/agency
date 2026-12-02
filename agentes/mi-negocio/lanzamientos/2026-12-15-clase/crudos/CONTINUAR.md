# Crudos 15/12: terminado

Los 31 crudos y sus 31 audios están en Drive. No queda nada pendiente.

- Crudos: carpeta `1buNKzR28_IsXAyX2tUlx3fIlmQ8Ef9dJ` («Crudos clase 15-12») — 31 videos, 49,67 GB.
- Audios: subcarpeta `1Tf0ZhO6BuBDFm6wYpvX6ie1V69VCFmV_` («Audios») — 31 WAV, 1,44 GB.

Verificado contra `jobs.json`: están los 31 nombres exactos en cada carpeta, sin duplicados, sin archivos inesperados y ninguno por debajo de 100 KB. Los 6 videos de pizarra (26 al 31) se cortaron de `PAN11024.MP4` con `-c copy` y dan la duración esperada, 3840×2160 a 25 fps y audio AAC 48 kHz estéreo. Los WAV son `pcm_s16le` 48 kHz / 16 bit / estéreo y ninguno está mudo.

## Si hay que rehacer algo

Los scripts quedan acá y son todos idempotentes: lo que ya está en Drive se saltea, así que se pueden volver a correr sin romper nada.

Copiá los scripts a una carpeta temporal nueva y corré desde ahí (cada uno se ubica solo con `__file__`; `jobs.json` lo leen de la ruta del repo):

```
cp agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/{lib,prep_e,cortar_e,subir,audios_bcd}.py \
   agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/orquestar.sh  <carpeta-temporal>/
python3 <carpeta-temporal>/prep_e.py      # sparse + moov + índice de PAN11024 (~1 min)
python3 <carpeta-temporal>/cortar_e.py    # 6 videos + 15 WAV (~27 min, ~43 GB de bajada)
python3 <carpeta-temporal>/subir.py       # sube lo que haya en out/ y falte en Drive
python3 <carpeta-temporal>/audios_bcd.py  # los 10 WAV de los crudos 07 a 16
```

`orquestar.sh` hace la secuencia sola: espera que terminen los cortes, espera a que el token de Drive responda 200 y después sube todo.

Hace falta ~45 GB de disco libre: los 6 videos pesan ~17 GB y los rangos del master se van liberando con `fallocate -p`.

## El token de Drive

Para subir cualquier cosa hace falta un *access token* de OAuth con scope `https://www.googleapis.com/auth/drive`, de la cuenta dueña de la carpeta (`santiagozurbrigkwork@gmail.com`); por ejemplo del OAuth 2.0 Playground (Step 2 → **Refresh access token** → copiar el valor que empieza con `ya29.`, no el refresh token `1//...`).

Se carga como network secret de `www.googleapis.com` (header `Authorization`, prefijo `Bearer`) y el proxy lo inyecta solo; se pide con `request_credential`. Dura una hora, pero la subida completa (~19 GB) tarda ~6 min a 60 MB/s, así que alcanza de sobra.

**Si hay una entrada vieja para ese host, tapa a la nueva**: el síntoma es que Google responde 401 con `CREDENTIALS_MISSING` (o sea, no llega *ningún* header) en vez de "Invalid Credentials". Hay que borrar la vieja a mano en el entorno (menú del entorno en la barra de título → Edit → Network secrets) antes de cargar la nueva. Para chequear si el token está vivo:

```
curl -s -o /dev/null -w '%{http_code}' -G 'https://www.googleapis.com/drive/v3/about' --data-urlencode 'fields=user'
```

## Lo que hay que saber (aprendido a los golpes)

- **Bajada anónima** por `drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`: anda a ~67 MB/s y acepta `Range`, **sin token**. Es por donde conviene bajar.
  - Pero tiene cuota por archivo y cuando se agota **devuelve HTTP 200 con una página HTML de «Quota exceeded»**, no un error. Un `Range` chico sobre esa página devuelve 206 y parece que funcionó: **hay que validar que la cantidad de bytes sea la pedida**, que es lo que hace `lib.get`. En su momento los masters B, C y D estaban con la cuota agotada y E andaba bien.
  - `lib.get` alterna entre la ruta anónima y la API (`https://www.googleapis.com/drive/v3/files/<id>?alt=media&supportsAllDrives=true`), así que si una se cae usa la otra.
- **El conector de Drive de la sesión (MCP) corta las subidas en 10 MB**, así que no sirve para los crudos ni para los WAV. Sí sirve para listar carpetas sin token. Por eso el token es obligatorio.
- `PAN11024.MP4` son 50,8 GB y no se baja entero: `prep_e.py` arma un archivo *sparse* del tamaño del original, baja solo las cajas que no son `mdat` (el `moov` son 2,3 MB y está al principio), indexa los 309.155 paquetes con `ffprobe` y guarda el índice en `E_index.json`. Después `cortar_e.py` baja, por crudo, solo el rango de bytes que cubre ese tramo (con 8 s de colchón antes, para caer en un keyframe), corta con `ffmpeg -c copy` y libera el rango.
- Al cortar, `ffmpeg` escupe un montón de `Invalid NAL unit size` / `Error splitting the input into NAL units`: es que al abrir el archivo lee los agujeros del sparse (ceros). **Es ruido, no afecta el corte**.
- Los masters B y C (grabaciones de OBS) tienen el `moov` al final; D y E (cámara) lo tienen al principio.
- Los crudos de cámara 4K vienen girados 90° (la cámara grabó acostada); es igual en el original.
