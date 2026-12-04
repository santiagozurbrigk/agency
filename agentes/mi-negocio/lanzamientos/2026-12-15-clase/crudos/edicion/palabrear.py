# -*- coding: utf-8 -*-
"""Transcribe cada bloque de voz con tiempos por palabra, en tiempo absoluto de la toma.

Hace falta para dos cosas: recortar dentro de un bloque en el limite exacto de una
frase, y poner los subtitulos despues. La transcripcion corrida no sirve para esto:
estira el final de una palabra para tapar una pausa y confunde tomas repetidas.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/v2')
from audio import leer
from faster_whisper import WhisperModel
REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'
CTX = 0.15

if __name__ == '__main__':
    mod = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
    ORDEN = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    bases = sorted(os.listdir(REELS))
    if ORDEN:
        bases = [b for p in ORDEN for b in bases if b.startswith(p)] + [b for b in bases if not b.startswith(tuple(ORDEN))]
    for base in bases:
        carp = REELS + base + '/'
        if not os.path.exists(carp + 'bloques.json'): continue
        if os.path.exists(carp + 'palabras-bloques.json'):
            print(f"ya estaba {base}", flush=True); continue
        t0 = time.time()
        bl = json.load(open(carp + 'bloques.json'))
        out = []
        for b in bl:
            ss = max(0.0, b['in'] - CTX)
            segs, _ = mod.transcribe(leer(carp + 'toma.mp4', ss=ss, t=b['out'] - ss + CTX),
                                     language="es", vad_filter=False, word_timestamps=True,
                                     condition_on_previous_text=False)
            pal = []
            for s in segs:
                for w in (s.words or []):
                    a, z = ss + w.start, ss + w.end
                    if z <= b['in'] - 0.05 or a >= b['out'] + 0.05: continue   # fuera del bloque
                    pal.append({"t": w.word.strip(), "s": round(max(a, b['in']), 3),
                                "e": round(min(z, b['out']), 3)})
            out.append({"n": b['n'], "in": b['in'], "out": b['out'], "palabras": pal})
        json.dump(out, open(carp + 'palabras-bloques.json', 'w'), ensure_ascii=False, indent=1)
        print(f"PALABRAS {base[:46]:<48} {sum(len(o['palabras']) for o in out):>5} palabras · {time.time()-t0:.0f}s", flush=True)
    print('FIN-PALABRAS', flush=True)
