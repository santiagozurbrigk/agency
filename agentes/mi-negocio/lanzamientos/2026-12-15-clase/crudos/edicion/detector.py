# -*- coding: utf-8 -*-
"""Detector de tomas: parte cada toma.mp4 en bloques de voz reales (por energia del
audio) y transcribe cada bloque por separado, con su propio contexto.

Es la unica forma confiable de ver cuantos intentos hay de cada frase: la
transcripcion corrida se pierde palabras en las tomas largas y deja los limites
corridos, y entonces el corte pega la cola de una toma con la cabeza de otra.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/v2')
import numpy as np
from audio import leer
from faster_whisper import WhisperModel
REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'
PASO, JUNTAR, MINIMO = 0.02, 0.35, 0.30

def bloques_de(x, pal):
    n = int(PASO*16000); m = len(x)//n
    e = 20*np.log10(np.sqrt((x[:m*n].reshape(m, n).astype(np.float64)**2).mean(1)) + 1e-9)
    dentro = np.concatenate([e[int(w['s']/PASO):max(int(w['s']/PASO)+1, int(min(w['e'], w['s']+0.6)/PASO))]
                             for w in pal]) if pal else e
    umbral = max(float(np.percentile(e, 10))+8, float(np.median(dentro))-28)
    hay = e > umbral
    runs, k = [], 0
    while k < len(hay):
        if hay[k]:
            j = k
            while j < len(hay) and hay[j]: j += 1
            runs.append([k*PASO, j*PASO]); k = j
        else: k += 1
    jun = []
    for r in runs:
        if jun and r[0]-jun[-1][1] <= JUNTAR: jun[-1][1] = r[1]
        else: jun.append(list(r))
    return [r for r in jun if r[1]-r[0] >= MINIMO], umbral

if __name__ == '__main__':
    pedidos = sys.argv[1:]
    mod = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
    for base in sorted(os.listdir(REELS)):
        if pedidos and base[:2] not in pedidos: continue
        carp = REELS + base + '/'
        if os.path.exists(carp + 'bloques.json'):
            print(f"ya estaba {base}", flush=True); continue
        t0 = time.time()
        x = leer(carp + 'toma.mp4')
        pal = json.load(open(carp + 'palabras.json'))['palabras']
        jun, umbral = bloques_de(x, pal)
        out = []
        for i, (a, b) in enumerate(jun):
            segs, _ = mod.transcribe(leer(carp + 'toma.mp4', ss=max(0, a-0.15), t=b-a+0.3),
                                     language="es", vad_filter=False, condition_on_previous_text=False)
            out.append({"n": i+1, "in": round(a, 2), "out": round(b, 2),
                        "texto": " ".join(z.text.strip() for z in segs).strip()})
        json.dump(out, open(carp + 'bloques.json', 'w'), ensure_ascii=False, indent=1)
        print(f"BLOQUES {base[:46]:<48} {len(out):>3} bloques · umbral {umbral:.0f} dB · {time.time()-t0:.0f}s", flush=True)
    print('FIN-DETECTOR', flush=True)
