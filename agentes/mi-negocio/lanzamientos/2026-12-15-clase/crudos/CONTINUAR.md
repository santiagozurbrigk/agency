# Para continuar en una sesión nueva: crudos 15/12

Pegale esto a Claude en una sesión nueva de este repo (con el network secret de `www.googleapis.com` ya cargado en el entorno):

> Seguí con los crudos de la clase 15/12. Leé `agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/CONTINUAR.md` y terminá lo que falta.

## Qué falta

1. **6 crudos de pizarra**, cortados de `PAN11024.MP4` (Drive id `1TkPLj6w7RfYQ6Ql0urBnq_43uRlUFyg0`, 50,8 GB, 4K):
   - 26_ADQ-O1-piz · 40:50 – 44:54
   - 27_ADQ-O6-piz · 46:00 – 49:36
   - 28_ADQ-M1-piz · 49:35 – 53:09
   - 29_ADQ-M3-piz · 54:35 – 59:13
   - 30_ADQ-M6-piz · 59:12 – 1:03:32
   - 31_ADQ-Q2-piz · 1:03:31 – 1:09:12
   (nombres exactos y segundos en `jobs.json`)
2. **25 audios WAV** (48 kHz, 16 bit) de los crudos 07 al 31, en la subcarpeta «Audios». Ya están 01 a 06.

## Dónde va

- Carpeta de crudos en Drive: `1buNKzR28_IsXAyX2tUlx3fIlmQ8Ef9dJ` («Crudos clase 15-12»). Ya tiene 01 a 25.
- Subcarpeta de audios: `1Tf0ZhO6BuBDFm6wYpvX6ie1V69VCFmV_` («Audios»).

## Cómo (lo que funcionó)

- Las descargas anónimas (`drive.usercontent.google.com`) dan «Quota exceeded»: bajar siempre por la API, `https://www.googleapis.com/drive/v3/files/<id>?alt=media&supportsAllDrives=true`, con `Range` (el proxy pone el token).
- El video es demasiado grande para bajarlo entero: `cutR.py` arma un archivo *sparse* del tamaño del original, baja el `moov`, indexa los paquetes con `ffprobe`, y por cada crudo baja solo el rango de bytes que cubre ese tramo, corta con `ffmpeg -c copy` (sin recodificar), sube con `upload.sh` (subida resumable a la carpeta) y libera el rango con `fallocate -p`.
- Correr: `python3 cutR.py <nombres ya subidos>` (los que ya están en la carpeta se saltean). Ajustar la ruta `D` del script a una carpeta temporal nueva.
- Audios: `audios.py` baja cada crudo de la carpeta, extrae el WAV y lo sube a «Audios»; saltea los que ya están. Ajustar la ruta `D`.
- Los crudos de cámara 4K vienen girados 90° (la cámara grabó acostada); es igual en el original.
