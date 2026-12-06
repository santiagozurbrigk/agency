#!/bin/bash
# Rinde los 22 anuncios de adquisicion y los verifica.
#
# Cada anuncio son dos pasos: el motor (reel-editado.mp4) y componer.py, que le
# pega las capturas, le aplica la velocidad y lo normaliza a -14 LUFS. Cada paso
# se reintenta dos veces: a Remotion se le cae el servidor de cuadros cada tanto
# y no vale la pena perder el anuncio entero por eso.
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
REELS="${CRUDOS:?falta CRUDOS}reels"
export REMOTION_CHROME=${REMOTION_CHROME:-/opt/pw-browsers/chromium}
cd "$AQUI" || exit 1

# Sin argumentos van los 22; con argumentos, solo esos. La pasada completa tarda
# mas de las dos horas que aguanta el entorno, asi que conviene poder retomar.
PEDIDOS=${*:-$(seq 10 31)}

fallaron=()
for n in $PEDIDOS; do
  D=$(ls -d "$REELS"/${n}_* 2>/dev/null | head -1)
  [ -z "$D" ] && continue
  nombre=$(basename "$D")
  ok=0
  for intento in 1 2 3; do
    nice -n 5 node motor-ads/scripts/render.mjs "$D" >/dev/null 2>&1 \
      && nice -n 5 python3 -I componer.py "$D" >/dev/null 2>&1 \
      && { ok=1; break; }
    echo "  reintento $intento de $n" >&2
    sleep 5
  done
  if [ $ok -eq 1 ]; then
    echo "LISTO $n  $(date +%H:%M:%S)"
  else
    echo "FALLO $n" >&2
    fallaron+=("$n")
  fi
done

echo
echo "=== cuadros rotos (tiene que dar 0 en todos) ==="
for n in $(seq 10 31); do
  D=$(ls -d "$REELS"/${n}_* 2>/dev/null | head -1); [ -z "$D" ] && continue
  f=$(ls "$D"/*-editado.mp4 2>/dev/null | grep -v /reel-editado | head -1)
  [ -n "$f" ] && nice -n 10 python3 -I buscar_rotos.py "$f"
done

echo
echo "=== volumen (tiene que dar -14 en todos) ==="
for n in $(seq 10 31); do
  D=$(ls -d "$REELS"/${n}_* 2>/dev/null | head -1); [ -z "$D" ] && continue
  f=$(ls "$D"/*-editado.mp4 2>/dev/null | grep -v /reel-editado | head -1)
  [ -n "$f" ] && nice -n 10 python3 -I medir_lufs.py "$f"
done

[ ${#fallaron[@]} -gt 0 ] && echo && echo "FALLARON: ${fallaron[*]}"
echo "FIN"
