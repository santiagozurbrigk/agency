#!/bin/bash
# Rinde una VSL en tramos y los pega.
#
# De una sola pasada, a los 156 s de los 254, a Remotion se le cayo el servidor
# que le saca los cuadros al video de Manu («Failed to fetch .../proxy?...»).
# Culpo al disco en el mensaje, pero el disco estaba bien: escribi 1,5 GB en
# 0,4 s con el render ya muerto. Partido en tramos, un fallo cuesta un tramo y
# cada uno se reintenta solo.
#
# Los tramos van MUDOS y el audio se rinde aparte, de una sola pasada. Pegando
# tramos con audio, el AAC redondea cada uno a cuadros enteros de 21,3 ms y esa
# sobra se apila: medi +64 ms por tramo, +363 ms al final. La voz terminaba casi
# cuatro decimas detras de los graficos.
set -u
MOTOR="$(cd "$(dirname "$0")/motor-vsl" && pwd)"
CR="$1"; PROPS="$2"; SALIDA="$3"; CUADROS="$4"
TRAMO=${TRAMO:-1200}
TMP="$(dirname "$SALIDA")/.tramos-$(basename "$PROPS" .json)"
rm -rf "$TMP"; mkdir -p "$TMP"
cd "$MOTOR" || exit 1
COMUN=(--props="$PROPS" --public-dir="$CR"
       --browser-executable=/opt/pw-browsers/chromium --log=error)

LISTA="$TMP/lista.txt"; : > "$LISTA"
i=0
for (( a=0; a<CUADROS; a+=TRAMO )); do
  b=$(( a + TRAMO - 1 )); (( b >= CUADROS )) && b=$(( CUADROS - 1 ))
  f=$(printf '%s/%03d.mp4' "$TMP" "$i")
  for intento in 1 2 3; do
    nice -n 5 npx remotion render src/index.ts Vsl "$f" --crf=20 --muted \
      --frames="$a-$b" --concurrency=2 "${COMUN[@]}" && break
    echo "  reintento $intento del tramo $a-$b" >&2; sleep 5
  done
  [ -s "$f" ] || { echo "FALLO el tramo $a-$b" >&2; exit 1; }
  echo "file '$f'" >> "$LISTA"
  echo "  tramo $a-$b listo"
  i=$(( i + 1 ))
done

# el audio entero de una vez, sin cortes que redondear
for intento in 1 2 3; do
  nice -n 5 npx remotion render src/index.ts Vsl "$TMP/voz.wav" --codec=wav \
    --concurrency=2 "${COMUN[@]}" && break
  echo "  reintento $intento del audio" >&2; sleep 5
done
[ -s "$TMP/voz.wav" ] || { echo "FALLO el audio" >&2; exit 1; }
echo "  audio listo"

# los tramos salen del mismo codificador, asi que la imagen se pega sin recodificar
ffmpeg -v error -y -f concat -safe 0 -i "$LISTA" -c copy "$TMP/mudo.mp4" || exit 1
ffmpeg -v error -y -i "$TMP/mudo.mp4" -i "$TMP/voz.wav" -map 0:v -map 1:a \
       -c:v copy -c:a aac -b:a 192k -shortest "$SALIDA" || exit 1
rm -rf "$TMP"
echo "LISTO $SALIDA"
