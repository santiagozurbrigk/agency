# -*- coding: utf-8 -*-
"""Pega los tramos que quedaron y deja <base>-corte.mp4, en el formato nativo de la toma.

El video y el audio se arman por separado y recien al final se juntan:
 - video: cada tramo se comprime con un numero ENTERO de cuadros y se pegan sin recomprimir,
   asi la cadencia queda constante en la tasa nativa;
 - audio: se concatena en crudo (PCM) muestra por muestra y se comprime una sola vez.
Hacerlo todo junto empuja cada empalme unos milisegundos, porque el cuadro AAC no termina
donde termina el cuadro de video, y el archivo termina declarando el doble de fps.
"""
import os, sys, json, subprocess, time, tempfile, shutil
from fractions import Fraction
D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = D + 'reels/'
SR = 48000

def correr(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(' '.join(cmd[:8]) + '\n' + r.stderr.decode('utf8', 'replace')[-400:])
    return r

def info(toma):
    r = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                        'stream=r_frame_rate','-of','csv=p=0', toma], capture_output=True, text=True)
    c = subprocess.run(['ffprobe','-v','error','-select_streams','a:0','-show_entries',
                        'stream=channels','-of','csv=p=0', toma], capture_output=True, text=True)
    return r.stdout.strip(), int(c.stdout.strip() or 1)

def armar(toma, segs, salida):
    fps_txt, ch = info(toma); fps = float(Fraction(fps_txt))
    tmp = tempfile.mkdtemp(prefix='corte-', dir=D)
    try:
        partes = []
        with open(f'{tmp}/audio.raw', 'wb') as raw:
            for i, s in enumerate(segs):
                n = max(1, round((s['out'] - s['in']) * fps))
                dur = n / fps
                p = f'{tmp}/{i:04d}.mp4'
                correr(['ffmpeg','-v','error','-y','-ss',f"{s['in']:.4f}",'-i',toma,
                        '-map','0:v:0','-an','-frames:v',str(n),
                        '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                        '-r',fps_txt,'-fps_mode','cfr','-video_track_timescale','90000', p])
                partes.append(p)
                a = correr(['ffmpeg','-v','error','-ss',f"{s['in']:.4f}",'-i',toma,
                            '-t',f'{dur:.6f}','-map','0:a:0','-vn','-ac',str(ch),'-ar',str(SR),
                            '-f','s16le','-'])
                raw.write(a.stdout)
        with open(f'{tmp}/lista.txt','w') as f:
            for p in partes: f.write(f"file '{os.path.basename(p)}'\n")
        correr(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{tmp}/lista.txt',
                '-c','copy', f'{tmp}/video.mp4'])
        correr(['ffmpeg','-v','error','-y','-i',f'{tmp}/video.mp4',
                '-f','s16le','-ar',str(SR),'-ac',str(ch),'-i',f'{tmp}/audio.raw',
                '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k',
                '-shortest','-movflags','+faststart', salida])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    pedidos = sys.argv[1:]
    for base in sorted(os.listdir(REELS)):
        if pedidos and base[:2] not in pedidos: continue
        carp = REELS + base + '/'
        ed = json.load(open(carp + 'edicion.json'))
        salidas = [(carp + base + '-corte.mp4', ed['segmentos'])]
        # Un creativo con dos aperturas distintas sale dos veces: la misma pieza
        # con un arranque y con el otro, nunca los dos arranques juntos.
        aperturas = json.load(open(D + 'decisiones-bloques.json')).get(base[:2], {}).get('aperturas')
        if aperturas:
            cuerpo = [s for s in ed['segmentos'] if s.get('bloque') not in aperturas]
            salidas = []
            for i, b in enumerate(aperturas, 1):
                ap = [s for s in ed['segmentos'] if s.get('bloque') == b]
                salidas.append((f'{carp}{base}-corte-apertura{i}.mp4',
                                [dict(s, n=k+1) for k, s in enumerate(ap + cuerpo)]))
        for sal, segs in salidas:
            if os.path.exists(sal) and os.path.getsize(sal) > 1e5: continue
            esp = sum(s['out']-s['in'] for s in segs)
            t0 = time.time(); armar(carp + 'toma.mp4', segs, sal)
            inf = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                                  'stream=r_frame_rate,nb_frames','-show_entries','format=duration',
                                  '-of','csv=p=0', sal], capture_output=True, text=True).stdout.split()
            print(f"CORTE {os.path.basename(sal):<54} {inf[0]:>12}  dur={inf[1]:>9} (esperado {esp:7.2f})"
                  f"  {os.path.getsize(sal)/2**20:4.0f} MB  {time.time()-t0:3.0f}s", flush=True)
    print('FIN-CORTES', flush=True)
