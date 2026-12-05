# -*- coding: utf-8 -*-
"""Pega sobre el render lo que el motor no hace: las capturas flotando, el golpe de
zoom en cada corte, los whooshes y el 1.1x.

Lee <carpeta>/composicion.json:
  {"velocidad": 1.1, "golpe": true,
   "capturas": [{"img": "...", "in": 37.0, "out": 42.9, "y": 4, "whoosh": true}]}
Los tiempos son del reel ya renderizado, antes de acelerar.
"""
import json, os, subprocess, sys, tempfile, shutil
from fractions import Fraction
D = os.path.dirname(os.path.abspath(__file__)) + '/'

FADE, GOLPE_DUR = 0.35, 0.17

# Cinco animaciones que se turnan corte a corte, para que no sea siempre la misma.
# amp = cuanto acerca · dx/dy = cuanto corre, en partes del ancho/alto · luz = destello.
# El acercamiento tiene que ser mayor que el corrimiento, si no asoma el borde negro.
ANIMACIONES = [
    ('golpe',        dict(amp=0.055, dx=0,      dy=0,     luz=0)),
    ('barrido izq',  dict(amp=0.075, dx=-0.025, dy=0,     luz=0)),
    ('golpe',        dict(amp=0.055, dx=0,      dy=0,     luz=0)),
    ('barrido der',  dict(amp=0.075, dx=0.025,  dy=0,     luz=0)),
    ('golpe',        dict(amp=0.055, dx=0,      dy=0,     luz=0)),
    ('caida',        dict(amp=0.070, dx=0,      dy=0.022, luz=0)),
    ('golpe',        dict(amp=0.055, dx=0,      dy=0,     luz=0)),
    ('destello',     dict(amp=0.030, dx=0,      dy=0,     luz=0.075)),
]

def correr(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: raise RuntimeError(' '.join(cmd[:6]) + '\n' + r.stderr.decode('utf8','replace')[-1600:])
    return r

def info(f):
    g = lambda k, s='v:0': subprocess.run(
        ['ffprobe','-v','error','-select_streams',s,'-show_entries','stream='+k,
         '-of','default=nw=1:nk=1', f], capture_output=True, text=True).stdout.strip().split('\n')[0]
    return int(g('width')), int(g('height')), g('r_frame_rate'), int(g('channels','a:0') or 1)

def cortes_de(carp):
    """los segundos del reel donde empalma un tramo con el siguiente"""
    segs = json.load(open(carp + 'edicion.json'))['segmentos']
    t, out = 0.0, []
    for s in segs[:-1]:
        t += s['out'] - s['in']; out.append(round(t, 3))
    return out

def componer(carp):
    carp = os.path.abspath(carp) + '/'
    base = os.path.basename(carp.rstrip('/'))
    cfg = json.load(open(carp + 'composicion.json'))
    fuente = carp + 'reel-editado.mp4'
    W, H, fps_txt, canales = info(fuente)
    fps = float(Fraction(fps_txt))
    caps = cfg.get('capturas', [])
    tmp = tempfile.mkdtemp(prefix='comp-', dir=D)
    try:
        paso = fuente
        # 1. las capturas flotando y el golpe de zoom, en una sola pasada
        filtros, entradas, etiqueta = [], [], '0:v'
        for i, c in enumerate(caps, 1):
            img = c['img'] if os.path.isabs(c['img']) else D + c['img']
            dur = round(c['out'] - c['in'], 3)
            # en una ventana corta, 0,35 s de fundido a cada lado se comen casi todo
            fade = round(min(FADE, max(0.12, (dur - 0.8)/2)), 3)
            entradas += ['-loop', '1', '-t', f'{dur}', '-i', img]
            ancho = info(img)[0]
            # el PNG ya trae 36 px de sombra a cada lado: centrarlo centra la
            # tarjeta. El +36 que habia aca la corria 36 px a la derecha.
            x = (W - ancho)//2
            filtros.append(
                f"[{i}:v]format=rgba,fade=t=in:st=0:d={fade}:alpha=1,"
                f"fade=t=out:st={round(dur-fade,3)}:d={fade}:alpha=1,"
                f"setpts=PTS-STARTPTS+{c['in']}/TB[p{i}]")
            filtros.append(
                f"[{etiqueta}][p{i}]overlay=x={x}:y={c.get('y',4)}:eval=init:"
                f"enable='between(t,{c['in']},{c['out']})'[v{i}]")
            etiqueta = f'v{i}'
        if cfg.get('golpe'):
            cortes = cortes_de(carp)
            rampa = lambda c: (f"between(in_time,{c},{round(c+GOLPE_DUR,3)})"
                               f"*(1-(in_time-{c})/{GOLPE_DUR})")
            usadas, az, ax, ay, al = [], [], [], [], []
            for k, c in enumerate(cortes):
                nombre, v = ANIMACIONES[k % len(ANIMACIONES)]
                usadas.append(nombre); r = rampa(c)
                az.append(f"{v['amp']}*{r}")
                # entre parentesis: un coeficiente negativo da "+-0.025", que ffmpeg rechaza
                if v['dx']: ax.append(f"({v['dx']}*iw*{r})")
                if v['dy']: ay.append(f"({v['dy']}*ih*{r})")
                if v['luz']: al.append(f"{v['luz']}*{r.replace('in_time', 't')}")
            z = '+'.join(az) or '0'
            x = 'iw/2-(iw/zoom/2)' + (('+' + '+'.join(ax)) if ax else '')
            y = 'ih/2-(ih/zoom/2)' + (('+' + '+'.join(ay)) if ay else '')
            # zoompan quiere un numero, no la fraccion "30/1"
            fps_num = f"{fps:g}"
            filtros.append(f"[{etiqueta}]zoompan=z='1+({z})':d=1:x='{x}':y='{y}':"
                           f"s={W}x{H}:fps={fps_num}[vz]")
            etiqueta = 'vz'
            if al:
                filtros.append(f"[{etiqueta}]eq=brightness='{'+'.join(al)}':eval=frame[vl]")
                etiqueta = 'vl'
            from collections import Counter
            cfg['_animaciones'] = ', '.join(f"{n}x{k}" for k, n in Counter(usadas).items())
        if filtros:
            sal = f'{tmp}/video.mp4'
            correr(['ffmpeg','-v','error','-y','-i',fuente] + entradas +
                   ['-filter_complex', ';'.join(filtros), '-map', f'[{etiqueta}]', '-map','0:a',
                    '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
                    '-r',fps_txt,'-fps_mode','cfr','-c:a','copy', sal])
            paso = sal

        # 2. los whooshes, bien por debajo de la voz
        marcas = [c['in'] - 0.45 for c in caps if c.get('whoosh')] + \
                 [c['out'] - 0.35 for c in caps if c.get('whoosh')]
        if marcas:
            correr(['ffmpeg','-v','error','-y','-i',paso,'-vn','-ac','2','-ar','48000',
                    '-c:a','pcm_s24le', f'{tmp}/voz.wav'])
            import numpy as np, soundfile as sf
            voz, sr = sf.read(f'{tmp}/voz.wav', always_2d=True)
            w1, _ = sf.read(D + 'comp/sfx/whoosh-sube.wav')
            w2, _ = sf.read(D + 'comp/sfx/whoosh-baja.wav')
            mezcla = voz.copy()
            for k, t in enumerate(marcas):
                w = w1 if k < len(marcas)//2 else w2
                w = w/max(abs(w).max(), 1e-9)*(10**(-18.0/20))
                i0 = max(0, int(t*sr)); j0 = min(len(mezcla), i0+len(w)); L = j0-i0
                if L > 0: mezcla[i0:j0, 0] += w[:L]; mezcla[i0:j0, 1] += w[:L]
            if abs(mezcla).max() > 0.999: mezcla *= 0.999/abs(mezcla).max()
            sf.write(f'{tmp}/voz-sfx.wav', mezcla, sr, subtype='PCM_24')
            correr(['ffmpeg','-v','error','-y','-i',paso,'-i',f'{tmp}/voz-sfx.wav',
                    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k',
                    '-shortest', f'{tmp}/consfx.mp4'])
            paso = f'{tmp}/consfx.mp4'

        # 3. la velocidad, imagen y audio en una sola pasada
        v = cfg.get('velocidad', 1.0)
        shutil.copy(paso, carp + 'sin-acelerar.mp4')
        salida = carp + base + '-editado.mp4'
        if abs(v - 1.0) < 1e-6:
            shutil.copy(paso, salida)
        else:
            correr(['ffmpeg','-v','error','-y','-i',paso,'-filter_complex',
                    f'[0:v]setpts=PTS/{v}[v];[0:a]atempo={v}[a]','-map','[v]','-map','[a]',
                    '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
                    '-r',fps_txt,'-fps_mode','cfr','-c:a','aac','-b:a','192k',
                    '-movflags','+faststart', salida])
        dur = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration',
                              '-of','default=nw=1:nk=1', salida], capture_output=True, text=True).stdout.strip()
        print(f"LISTO {salida}  ({float(dur):.2f}s · {fps_txt} · {len(caps)} capturas"
              f"{' · ' + cfg.get('_animaciones','') if cfg.get('golpe') else ''})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    for c in sys.argv[1:]: componer(c)
