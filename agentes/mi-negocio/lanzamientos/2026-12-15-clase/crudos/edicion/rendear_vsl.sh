#!/bin/bash
# Rinde una VSL en tramos y los pega.
#
# De una sola pasada, a los 156 s de los 254, a Remotion se le cayo el servidor
# que le saca los cuadros al video de Manu («Failed to fetch .../proxy?...»).
# Culpo al disco en el mensaje, pero el disco estaba bien: escribi 1,5 GB en
# 0,4 s con el render ya muerto. Partido en tramos, un fallo cuesta un tramo y
# cada uno se reintenta solo.
set -u
MOTOR="$(cd "$(dirname "$0")/motor-vsl" && pwd)"
CR="$1"; PROPS="$2"; SALIDA="$3"; CUADROS="$4"
TRAMO=${TRAMO:-1200}
TMP="$(dirname "$SALIDA")/.tramos-$(basename "$PROPS" .json)"
rm -rf "$TMP"; mkdir -p "$TMP"
cd "$MOTOR" || exit 1
LISTA="$TMP/lista.txt"; : > "$LISTA"
i=0
for (( a=0; a<CUADROS; a+=TRAMO )); do
  b=$(( a + TRAMO - 1 )); (( b >= CUADROS )) && b=$(( CUADROS - 1 ))
  f=$(printf '%s/%03d.mp4' "$TMP" "$i")
  for intento in 1 2 3; do
    nice -n 5 npx remotion render src/index.ts Vsl "$f" --crf=20 \
      --frames="$a-$b" --props="$PROPS" --public-dir="$CR" \
      --browser-executable=/opt/pw-browsers/chromium --concurrency=2 --log=error && break
    echo "  reintento $intento del tramo $a-$b" >&2; sleep 5
  done
  [ -s "$f" ] || { echo "FALLO el tramo $a-$b" >&2; exit 1; }
  echo "file '$f'" >> "$LISTA"
  echo "  tramo $a-$b listo"
  i=$(( i + 1 ))
done
# los tramos salen del mismo codificador, asi que se pegan sin recodificar
ffmpeg -v error -y -f concat -safe 0 -i "$LISTA" -c copy "$SALIDA" || exit 1
rm -rf "$TMP"
echo "LISTO $SALIDA"
