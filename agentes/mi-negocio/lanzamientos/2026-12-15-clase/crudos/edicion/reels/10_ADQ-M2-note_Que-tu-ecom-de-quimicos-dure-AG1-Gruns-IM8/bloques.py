# -*- coding: utf-8 -*-
"""Lista los bloques de voz reales del toma.mp4 y transcribe cada uno por separado.
Sirve cuando la transcripcion general se perdio palabras y los limites quedaron corridos."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../v2')
import numpy as np
from audio import leer
from faster_whisper import WhisperModel
PASO, JUNTAR, MINIMO = 0.02, 0.35, 0.30

x = leer('toma.mp4')
n = int(PASO*16000); m = len(x)//n
e = 20*np.log10(np.sqrt((x[:m*n].reshape(m, n).astype(np.float64)**2).mean(1)) + 1e-9)
pal = json.load(open('palabras.json'))['palabras']
dentro = np.concatenate([e[int(w['s']/PASO):max(int(w['s']/PASO)+1, int(min(w['e'], w['s']+0.6)/PASO))] for w in pal])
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
jun = [r for r in jun if r[1]-r[0] >= MINIMO]

mod = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
out = []
for i, (a, b) in enumerate(jun):
    segs, _ = mod.transcribe(leer('toma.mp4', ss=max(0, a-0.15), t=b-a+0.3), language="es",
                             vad_filter=False, condition_on_previous_text=False)
    txt = " ".join(z.text.strip() for z in segs).strip()
    out.append({"n": i+1, "in": round(a, 2), "out": round(b, 2), "texto": txt})
    print(f"{i+1:>3} {a:7.2f}-{b:7.2f} ({b-a:5.1f}s)  {txt[:110]}", flush=True)
json.dump(out, open('bloques.json', 'w'), ensure_ascii=False, indent=1)
print(f"\n{len(out)} bloques · umbral {umbral:.0f} dB")
