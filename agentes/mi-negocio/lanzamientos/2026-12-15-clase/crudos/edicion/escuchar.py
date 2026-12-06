# -*- coding: utf-8 -*-
"""Vuelve a transcribir un tramo puntual de un video, para decidir que dice.

La revision marco una decena de subtitulos como «escuchar el audio»: el subtitulo
no tiene sentido pero la transcripcion automatica tampoco es confiable. Antes de
corregirlos contra el guion hay que oir el tramo, porque el guion esta en voseo y
Manu tutea la mitad del tiempo: pisar el subtitulo con el guion seria justo lo
que hay que evitar.

    python3 -I escuchar.py <video.mp4> <desde> <hasta> [<desde> <hasta> ...]
"""
import subprocess, sys, tempfile, wave
import numpy as np
from faster_whisper import WhisperModel


def pista(video, ss, t):
    with tempfile.TemporaryDirectory() as tmp:
        w = tmp + '/a.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', video, '-t', str(t),
                        '-vn', '-ac', '1', '-ar', '16000', '-f', 'wav', w], check=True)
        with wave.open(w) as f:
            crudo = f.readframes(f.getnframes())
    return np.frombuffer(crudo, dtype=np.int16).astype(np.float32) / 32768.0


if __name__ == '__main__':
    video = sys.argv[1]
    ventanas = [(float(a), float(b)) for a, b in zip(sys.argv[2::2], sys.argv[3::2])]
    mod = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=4)
    for a, b in ventanas:
        segs, _ = mod.transcribe(pista(video, a, b - a), language='es', vad_filter=False,
                                 condition_on_previous_text=False, beam_size=5)
        txt = ' '.join(s.text.strip() for s in segs).strip()
        print(f"  {a:6.1f}-{b:<6.1f} {txt}", flush=True)
