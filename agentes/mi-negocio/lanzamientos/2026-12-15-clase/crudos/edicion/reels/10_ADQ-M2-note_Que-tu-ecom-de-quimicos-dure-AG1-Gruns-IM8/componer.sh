#!/bin/bash
# Pega encima del render lo que el motor no hace: la captura flotando y los efectos.
set -e
cd "$(dirname "$0")"
SAL=10_ADQ-M2-note_Que-tu-ecom-de-quimicos-dure-AG1-Gruns-IM8-editado.mp4
P_IN=28.36; P_OUT=43.77; FADE=0.35
DUR=$(python3 -c "print(round($P_OUT-$P_IN,2))")

# 1. la captura flotando sobre la cabeza, con entrada y salida suaves
ffmpeg -v error -y -i reel-editado.mp4 -loop 1 -t "$DUR" -i panel-flotante.png \
 -filter_complex "[1:v]format=rgba,fade=t=in:st=0:d=$FADE:alpha=1,\
fade=t=out:st=$(python3 -c "print(round($DUR-$FADE,2))"):d=$FADE:alpha=1,\
setpts=PTS-STARTPTS+$P_IN/TB[p];\
[0:v][p]overlay=x=124:y=4:eval=init:enable='between(t,$P_IN,$P_OUT)'[v]" \
 -map "[v]" -map 0:a -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p \
 -r 30 -fps_mode cfr -c:a copy con-panel.mp4

# 2. los dos whooshes, bien por debajo de la voz
ffmpeg -v error -y -i con-panel.mp4 -vn -ac 2 -ar 48000 -c:a pcm_s24le voz.wav
python3 - <<'PY'
import numpy as np, soundfile as sf
voz, sr = sf.read('voz.wav', always_2d=True)
w1,_ = sf.read('sfx/whoosh-sube.wav'); w2,_ = sf.read('sfx/whoosh-baja.wav')
def poner(mix, w, t, pico_db=-18.0):
    w = w/max(abs(w).max(),1e-9)*(10**(pico_db/20))
    i=int(t*sr); j=min(len(mix), i+len(w)); L=j-i
    mix[i:j,0]+=w[:L]; mix[i:j,1]+=w[:L]
mix=voz.copy()
poner(mix, w1, 28.36-0.45)
poner(mix, w2, 43.77-0.35)
if abs(mix).max()>0.999: mix*=0.999/abs(mix).max()
sf.write('voz-con-sfx.wav', mix, sr, subtype='PCM_24')
d=mix-voz
def pico(x,a,b):
    i,j=int(a*sr),int(b*sr); return 20*np.log10(max(abs(x[i:j]).max(),1e-9))
print(f"  efectos: whoosh1 {pico(d,27.8,29.0):.1f} dB · whoosh2 {pico(d,43.2,44.3):.1f} dB · control {pico(d,60,65):.0f} dB")
PY
ffmpeg -v error -y -i con-panel.mp4 -i voz-con-sfx.wav -map 0:v:0 -map 1:a:0 \
 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$SAL"
rm -f voz.wav voz-con-sfx.wav con-panel.mp4
echo "LISTO $SAL"

# 3. el reel va a 1.1x: imagen y audio en una pasada, con el tono corregido
# ffmpeg -i "$SAL" -filter_complex "[0:v]setpts=PTS/1.1[v];[0:a]atempo=1.1[a]" \
#   -map "[v]" -map "[a]" -r 30 -fps_mode cfr -c:v libx264 -preset veryfast -crf 19 \
#   -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart final.mp4
