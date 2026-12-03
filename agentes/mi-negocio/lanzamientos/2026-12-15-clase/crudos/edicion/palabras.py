# -*- coding: utf-8 -*-
"""Transcribe cada toma.mp4 palabra por palabra -> palabras.json (formato de la skill).

Sin filtro de voz: con el filtro puesto se comia el arranque de las frases que venian
despues de un silencio largo. Como sin filtro Whisper puede inventar texto en el silencio,
se descarta toda palabra que caiga donde no hay energia.
"""
import sys, os, json, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/v2')
import numpy as np
from audio import leer
from faster_whisper import WhisperModel
REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'
PASO, UMBRAL = 0.02, -60.0

modelo = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
for base in sorted(os.listdir(REELS)):
    carp = REELS + base + '/'
    toma, sal = carp + 'toma.mp4', carp + 'palabras.json'
    if not os.path.exists(toma) or os.path.exists(sal): continue
    t0 = time.time()
    dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',toma],
                               capture_output=True, text=True).stdout.strip())
    x = leer(toma)
    segs, _ = modelo.transcribe(x, language="es", vad_filter=False,
                                word_timestamps=True, condition_on_previous_text=False)
    pal = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
           for s in segs for w in (s.words or []) if w.word.strip()]
    n = int(PASO*16000); m = len(x)//n
    e = 20*np.log10(np.sqrt((x[:m*n].reshape(m, n).astype(np.float64)**2).mean(1)) + 1e-9)
    def nivel(a, b):
        i, j = int(a/PASO), max(int(a/PASO)+1, int(b/PASO))
        return float(np.percentile(e[i:j], 80)) if j <= len(e) else -99.0
    limpio = [w for w in pal if nivel(w['s'], w['e']) >= UMBRAL]
    json.dump({"idioma": "es", "duracion": dur, "palabras": limpio}, open(sal, "w"), ensure_ascii=False)
    print(f"PALABRAS {base}  {len(limpio)} palabras (descartadas {len(pal)-len(limpio)} en silencio)  {time.time()-t0:.0f}s", flush=True)
print('FIN-PALABRAS', flush=True)
