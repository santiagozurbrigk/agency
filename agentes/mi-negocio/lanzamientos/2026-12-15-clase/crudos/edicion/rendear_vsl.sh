#!/bin/bash
# Rinde una VSL en tramos y los pega.
#
# Dos cosas aprendidas a los golpes:
#
# 1. De una sola pasada, el render muere SIEMPRE en el mismo punto: el segundo
#    156,4 del video de Manu, con «Failed to fetch .../proxy?...». El mensaje
#    culpa al disco, pero el disco estaba bien (escribi 1,5 GB en 0,4 s con el
#    render ya muerto). En tramos ese mismo cuadro sale sin chistar, asi que lo
#    que no aguanta es la pasada larga, no el cuadro. El audio tambien va en
#    tramos por eso: de una sola pasada moria en el mismo segundo.
#
# 2. Los tramos van MUDOS y el audio se pega aparte en WAV. Pegando tramos con
#    AAC, el codificador redondea cada uno a cuadros enteros de 21,3 ms y la
#    sobra se apila: medi +64 ms por tramo, +363 ms al final. La voz terminaba
#    casi cuatro decimas detras de los graficos.
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
MOTOR="$AQUI/motor-vsl"
CR="$1"; PROPS="$2"; SALIDA="$3"; CUADROS="$4"
TRAMO=${TRAMO:-1200}
FPS=30
TMP="$(dirname "$SALIDA")/.tramos-$(basename "$PROPS" .json)"
rm -rf "$TMP"; mkdir -p "$TMP"
cd "$MOTOR" || exit 1
COMUN=(--props="$PROPS" --public-dir="$CR" --concurrency=2
       --browser-executable=/opt/pw-browsers/chromium --log=error)

rinde() {  # rinde <salida> <extra...>; reintenta tres veces
  local f="$1"; shift
  for intento in 1 2 3; do
    nice -n 5 npx remotion render src/index.ts Vsl "$f" "$@" "${COMUN[@]}" && return 0
    echo "  reintento $intento de $(basename "$f")" >&2; sleep 5
  done
  return 1
}

LISTA="$TMP/lista.txt"; : > "$LISTA"
PEDAZOS=()
i=0
for (( a=0; a<CUADROS; a+=TRAMO )); do
  b=$(( a + TRAMO - 1 )); (( b >= CUADROS )) && b=$(( CUADROS - 1 ))
  n=$(( b - a + 1 ))
  v=$(printf '%s/%03d.mp4' "$TMP" "$i")
  s=$(printf '%s/%03d.wav' "$TMP" "$i")
  rinde "$v" --crf=20 --muted --frames="$a-$b" || { echo "FALLO la imagen $a-$b" >&2; exit 1; }
  rinde "$s" --codec=wav --frames="$a-$b"      || { echo "FALLO el audio $a-$b"  >&2; exit 1; }
  echo "file '$v'" >> "$LISTA"
  PEDAZOS+=("$n:$s")
  echo "  tramo $a-$b listo"
  i=$(( i + 1 ))
done

python3 -I "$AQUI/pegar_audio.py" "$TMP/voz.wav" "$FPS" "${PEDAZOS[@]}" || exit 1
# los tramos salen del mismo codificador, asi que la imagen se pega sin recodificar
ffmpeg -v error -y -f concat -safe 0 -i "$LISTA" -c copy "$TMP/mudo.mp4" || exit 1
ffmpeg -v error -y -i "$TMP/mudo.mp4" -i "$TMP/voz.wav" -map 0:v -map 1:a \
       -c:v copy -c:a aac -b:a 192k "$SALIDA" || exit 1
rm -rf "$TMP"
echo "LISTO $SALIDA"
