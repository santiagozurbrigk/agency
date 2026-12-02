# -*- coding: utf-8 -*-
"""Saca un cuadro del video en cada limite y arma una hoja de contacto."""
import sys, os, json, bisect, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)) + '/'
c2 = json.load(open(D+'cam2.json'))
FID = {'E': lib.FID['E'], 'D': lib.FID['D'], 'F': c2['F']['fid'], 'G': c2['G']['fid']}
IDX = {L: json.load(open(D+f'{L}_index.json')) for L in ('E','D','F','G')}
TS  = {L: [p[0] for p in IDX[L]] for L in IDX}

def sacar(L, t, destino, ancho=640):
    pk, ts = IDX[L], TS[L]
    t0, t1 = max(0, t-3), t+1
    sel = pk[bisect.bisect_left(ts, t0): bisect.bisect_right(ts, t1)]
    if not sel: return False
    a = min(p[1] for p in sel); b = max(p[1]+p[2] for p in sel) - 1
    sp = D + f'{L}_sparse.mp4'
    lib.fetch(FID[L], sp, a, b)
    r = subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,t-2.5)),'-i',sp,'-ss','2.5',
                        '-frames:v','1','-vf',f'scale={ancho}:-2', destino], capture_output=True)
    subprocess.run(['fallocate','-p','-o',str(a),'-l',str(b-a+1), sp])
    return os.path.exists(destino) and os.path.getsize(destino) > 0

def hoja(imgs, etiquetas, salida, cols=5, ancho=440):
    ims = [Image.open(p) for p in imgs]
    al = [int(i.height * ancho / i.width) for i in ims]
    h = max(al) + 26
    filas = (len(ims) + cols - 1)//cols
    lienzo = Image.new('RGB', (cols*ancho, filas*h), (18,18,20))
    dib = ImageDraw.Draw(lienzo)
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    except Exception: f = ImageFont.load_default()
    for k, im in enumerate(ims):
        x, y = (k % cols)*ancho, (k//cols)*h
        lienzo.paste(im.resize((ancho, al[k])), (x, y+26))
        dib.text((x+6, y+4), etiquetas[k], fill=(255,230,120), font=f)
    lienzo.save(salida, quality=86)
    return salida
