import json,sys,subprocess,numpy as np
from synth import *
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.io import wavfile
v=sys.argv[1]; m=json.load(open(f'rem/meta_{v.upper()}.json')); E=m['escenas']; segs=json.load(open(f'edl_{v}.json'))['segs']
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'raw/{v}c1.mp4','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
F=int(.005*SR); vo=[]
for a,b in segs:
    x=raw[round(a*SR):round(b*SR)].copy(); x=np.pad(x,(0,round((b-a)*SR)-len(x))); r=np.linspace(0,1,F); x[:F]*=r; x[-F:]*=r[::-1]; vo.append(x)
vo=np.concatenate(vo); N=round(m['n']/25*SR); vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
vo=hp(vo,75)
# compresión suave 2.5:1 sobre la envolvente
env=np.sqrt(uniform_filter1d(vo**2,int(.03*SR))+1e-10); db=20*np.log10(env); th=np.percentile(db[db>-50],50)
g=np.where(db>th,-(db-th)*.6,0); g=uniform_filter1d(g,int(.05*SR)); vo=vo*10**(g/20)
act=db>-45; rms=lambda x: np.sqrt(np.mean(x**2)); vo*=10**(-18/20)/rms(vo[act])
on=uniform_filter1d(maximum_filter1d(act.astype(float),int(.35*SR)),int(.25*SR))
D=N/SR
if v=='v1': hot=[(0,30,1),(41,64,.55),(205,245,.75),(293,D,.7)]; base=.12
else: hot=[(0,8,1),(94,118,.6),(122,D,.75)]; base=.15
full=lambda t: next((h for a,b,h in hot if a<=t<b),base)
mu=music(D,full); t=np.arange(N)/SR
lvl=np.where(t<(4 if v=='v1' else 3),-32.5,-37.0); lvl=uniform_filter1d(lvl.astype(float),int(1.5*SR)); lvl+= (1-on)*4
mr=np.sqrt(uniform_filter1d(np.mean(mu**2,0),4*SR)+1e-9); mu=mu/np.maximum(mr,.02)*10**(lvl/20)
fo=np.clip((D-t)/1.2,0,1); mu*=fo*np.clip(t/.15,0,1)
fx=np.zeros(N)
def put(x,at,g):
    i=max(0,int(at*SR)); x=x[:N-i]; fx[i:i+len(x)]+=x*g
bo=['cinco','jose','precio'] ; 
for k in bo: put(boom(),E[k][0]+(.05 if k!='jose' else .9),.34)
put(boom(),.12 if v=='v1' else m['det']['plata'][0],.30)
last=-9
for k,(a,b) in sorted(E.items(),key=lambda x:x[1]):
    if k in bo or a-last<3.2: continue
    put(whoosh(),a-.22,.13); last=a
mix=np.stack([vo,vo])+mu+fx
wavfile.write(f'mix_{v}.wav',SR,mix.T.astype(np.float32))
sp=on>.95; print(v,'voz',20*np.log10(rms(vo[act])),'musica bajo voz',20*np.log10(rms(mu[:,sp])),'primeros 4s',20*np.log10(rms(mu[:,:4*SR])))
o=subprocess.run(['ffmpeg','-hide_banner','-i',f'mix_{v}.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(o[o.rindex('{'):])
ga=-14-float(j['input_i']); print('ganancia',ga)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'mix_{v}.wav','-af',f'volume={ga}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=0,aresample=48000','-c:a','pcm_s24le',f'final_{v}.wav'],check=True)
o=subprocess.run(['ffmpeg','-hide_banner','-i',f'final_{v}.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print(o[o.rindex('Integrated'):])
