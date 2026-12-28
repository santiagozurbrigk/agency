# labios/voz: el audio final contra el crudo en 6 puntos, y transcripción de control
import json,sys,subprocess,numpy as np
v=sys.argv[1];rd=lambda f,a,d:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
t=0
S=[]
for a,b in json.load(open(f'edl_{v}.json'))['segs']: S.append((t,a,b-a)); t+=b-a
S=[s for s in S if s[2]>2.5]
for T,a,d in S[::max(1,len(S)//6)]:
    x=rd(f'VSL{v[1]}_editado.mp4',T+.2,2);y=rd(f'raw/{v}c2.mp4',a+.2,2);n=min(len(x),len(y));c=np.fft.irfft(np.fft.rfft(x[:n],2*n)*np.conj(np.fft.rfft(y[:n],2*n)));k=int(np.argmax(np.abs(c)));k=k-2*n if k>n else k;print(f'{T:.1f}s desfase {k/16:.1f} ms',end=' | ')
print()
