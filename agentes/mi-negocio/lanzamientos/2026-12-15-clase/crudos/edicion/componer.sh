#!/bin/bash
# Pega sobre el render lo que el motor no hace: la captura del panel flotando sobre la
# cabeza, los dos whooshes por debajo de la voz, y al final el 1.1x.
#
#   ./componer.sh <carpeta-del-reel> <P_IN> <P_OUT> [<Y>] [<VELOCIDAD>]
#
# Sin P_IN/P_OUT salta el panel (y los whooshes, que marcan su entrada y salida).
# Y es la fila donde arranca la imagen del panel: hay que medirla en un cuadro del
# momento en que aparece, porque si Manu esta parado o inclinado le tapa la cara.
set -e
AQUI="$(cd "$(dirname "$0")" && pwd)"
CARP="$(cd "$1" && pwd)"; P_IN="$2"; P_OUT="$3"; Y="${4:-4}"; VEL="${5:-1.1}"
BASE="$(basename "$CARP")"
cd "$CARP"
[ -f reel-editado.mp4 ] || { echo "falta reel-editado.mp4 en $CARP"; exit 1; }
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of default=nw=1:nk=1 reel-editado.mp4 | tr -d "\r," )
ANCHO=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 reel-editado.mp4)

PASO=reel-editado.mp4
if [ -n "$P_IN" ] && [ -n "$P_OUT" ]; then
  FADE=0.35
  DUR=$(python3 -c "print(round($P_OUT-$P_IN,2))")
  SALE=$(python3 -c "print(round($DUR-$FADE,2))")
  # el png trae 36 px de sombra a cada lado, asi que para centrar la tarjeta se resta
  X=$(python3 -c "import subprocess;w=int(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width','-of','csv=p=0','$AQUI/comp/panel-flotante.png'],capture_output=True,text=True).stdout);print(($ANCHO-w)//2+36)")
  ffmpeg -v error -y -i "$PASO" -loop 1 -t "$DUR" -i "$AQUI/comp/panel-flotante.png" \
   -filter_complex "[1:v]format=rgba,fade=t=in:st=0:d=$FADE:alpha=1,\
fade=t=out:st=$SALE:d=$FADE:alpha=1,setpts=PTS-STARTPTS+$P_IN/TB[p];\
[0:v][p]overlay=x=$X:y=$Y:eval=init:enable='between(t,$P_IN,$P_OUT)'[v]" \
   -map "[v]" -map 0:a -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p \
   -r "$FPS" -fps_mode cfr -c:a copy con-panel.mp4
  PASO=con-panel.mp4

  # los whooshes marcan la entrada y la salida del panel, bien por debajo de la voz
  ffmpeg -v error -y -i "$PASO" -vn -ac 2 -ar 48000 -c:a pcm_s24le voz.wav
  P_IN="$P_IN" P_OUT="$P_OUT" SFX="$AQUI/comp/sfx" python3 - <<'PY'
import os, numpy as np, soundfile as sf
voz, sr = sf.read('voz.wav', always_2d=True)
w1, _ = sf.read(os.environ['SFX'] + '/whoosh-sube.wav')
w2, _ = sf.read(os.environ['SFX'] + '/whoosh-baja.wav')
def poner(mix, w, t, pico_db=-18.0):
    w = w/max(abs(w).max(), 1e-9)*(10**(pico_db/20))
    i = max(0, int(t*sr)); j = min(len(mix), i+len(w)); L = j-i
    if L <= 0: return
    mix[i:j, 0] += w[:L]; mix[i:j, 1] += w[:L]
pin, pout = float(os.environ['P_IN']), float(os.environ['P_OUT'])
mix = voz.copy()
poner(mix, w1, pin-0.45); poner(mix, w2, pout-0.35)
if abs(mix).max() > 0.999: mix *= 0.999/abs(mix).max()
sf.write('voz-con-sfx.wav', mix, sr, subtype='PCM_24')
d = mix - voz
def pico(x, a, b):
    i, j = int(a*sr), int(b*sr)
    return 20*np.log10(max(abs(x[i:j]).max(), 1e-9)) if j > i else -99
ctrl = (pin+pout)/2
print(f"  efectos: sube {pico(d,pin-0.6,pin+0.6):.1f} dB · baja {pico(d,pout-0.6,pout+0.6):.1f} dB"
      f" · control {pico(d,ctrl-1,ctrl+1):.0f} dB")
PY
  ffmpeg -v error -y -i "$PASO" -i voz-con-sfx.wav -map 0:v:0 -map 1:a:0 \
   -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest con-sfx.mp4
  PASO=con-sfx.mp4
fi

# el 1.1x: imagen y audio en una sola pasada, en la cadencia nativa
cp "$PASO" sin-acelerar.mp4
ffmpeg -v error -y -i sin-acelerar.mp4 \
 -filter_complex "[0:v]setpts=PTS/$VEL[v];[0:a]atempo=$VEL[a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -r "$FPS" -fps_mode cfr \
 -c:a aac -b:a 192k -movflags +faststart "$BASE-editado.mp4"
rm -f voz.wav voz-con-sfx.wav con-panel.mp4 con-sfx.mp4
echo "LISTO $CARP/$BASE-editado.mp4  ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$BASE-editado.mp4")s · $FPS)"
