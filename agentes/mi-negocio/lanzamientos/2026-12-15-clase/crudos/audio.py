import subprocess, numpy as np
def leer(path, ss=None, t=None, sr=16000):
    cmd=['ffmpeg','-v','error']
    if ss is not None: cmd += ['-ss', str(ss)]
    cmd += ['-i', path]
    if t is not None: cmd += ['-t', str(t)]
    cmd += ['-vn','-ac','1','-ar',str(sr),'-f','f32le','-']
    d=subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(d, dtype=np.float32)
