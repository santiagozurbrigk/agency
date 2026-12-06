# -*- coding: utf-8 -*-
"""Transcribe un video YA CORTADO con tiempos por palabra, en su propio reloj.

Distinto de palabrear.py, que transcribe bloque por bloque sobre la toma cruda.
Acá hace falta el reloj del corte: el plan de escenas se escribe contra el video
que se va a renderizar, y reconstruir esos tiempos desde edicion.json desfasa
(ese archivo tiene las dos aperturas y cada corte usa una sola).

No se le pasa la ruta del video al modelo: la version de PyAV que hay instalada
rompe con «open() got an unexpected keyword argument 'metadata_errors'». Se
decodifica el wav a mano y se le pasa el arreglo.

    python3 -I palabras_corte.py <video.mp4> [...]
"""
import json, os, subprocess, sys, tempfile, time, wave
import numpy as np
from faster_whisper import WhisperModel


def pista(video):
    """El audio del video como float32 mono a 16 kHz, que es lo que espera."""
    with tempfile.TemporaryDirectory() as tmp:
        w = tmp + '/a.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vn',
                        '-ac', '1', '-ar', '16000', '-f', 'wav', w], check=True)
        with wave.open(w) as f:
            crudo = f.readframes(f.getnframes())
    return np.frombuffer(crudo, dtype=np.int16).astype(np.float32) / 32768.0


def transcribir(mod, video):
    segs, _ = mod.transcribe(pista(video), language='es', vad_filter=False,
                             word_timestamps=True, condition_on_previous_text=False)
    pal = []
    for s in segs:
        for w in (s.words or []):
            t = w.word.strip()
            if t:
                pal.append({'w': t, 's': round(w.start, 3), 'e': round(w.end, 3)})
    return pal


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    mod = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=4)
    for video in sys.argv[1:]:
        t0 = time.time()
        destino = os.path.splitext(video)[0] + '-palabras.json'
        pal = transcribir(mod, video)
        json.dump({'palabras': pal}, open(destino, 'w'), ensure_ascii=False, indent=1)
        print(f"{os.path.basename(destino)}  {len(pal)} palabras  "
              f"hasta {pal[-1]['e']:.1f}s  ·  {time.time()-t0:.0f}s", flush=True)
    print('FIN', flush=True)
