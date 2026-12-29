# v12/v10: música y efectos parecidos a los de la referencia; la voz es la misma de siempre
import json,sys,subprocess,numpy as np
from synth import SR,hp,lp
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.io import wavfile
import os
v=sys.argv[1]; m=json.load(open(f'rem/meta_{v.upper()}.json')); E=m['escenas']; segs=json.load(open(f'edl_{v}.json'))['segs']
ev=[tuple(x) for x in json.load(open(f'fx_{v}.json'))]+[tuple(x) for x in json.load(open(f'foco_{v}.json')) if x[0]=='foco']
ev=[x for x in ev if not E['gai'][0]-.02<=x[1]<E['ment'][0]-.02 or x[0]=='cont'] if v=='v2' else [x for x in ev if not E['gai'][0]-.02<=x[1]<E['gai'][1]]
def rd(f,ch=1): 
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return x if ch==1 else x.reshape(-1,ch).T
raw=rd(f'raw/{v}c1.mp4'); F=int(.005*SR); vo=[]
for a,b in segs:
    x=raw[round(a*SR):round(b*SR)].copy(); x=np.pad(x,(0,round((b-a)*SR)-len(x))); r=np.linspace(0,1,F); x[:F]*=r; x[-F:]*=r[::-1]; vo.append(x)
vo=np.concatenate(vo); N=round(m['n']/25*SR); vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]; vo=hp(vo,75)
env=np.sqrt(uniform_filter1d(vo**2,int(.03*SR))+1e-10); db=20*np.log10(env); th=np.percentile(db[db>-50],50)
g=np.where(db>th,-(db-th)*.6,0); g=uniform_filter1d(g,int(.05*SR)); vo=vo*10**(g/20)
act=db>-45; rms=lambda x: np.sqrt(np.mean(x**2)+1e-12); vo*=10**(-18/20)/rms(vo[act])
on=uniform_filter1d(maximum_filter1d(act.astype(float),int(.35*SR)),int(.25*SR)); D=N/SR; t=np.arange(N)/SR
# --- música: un solo tema en Re menor a 76, empalmado sobre el compás
mu0=rd('el/mus1.mp3',2); BT=60/76; bt=json.load(open('el/beats.json'))['mus1']; ph=np.angle(np.mean(np.exp(2j*np.pi*np.array(bt)/BT)))/(2*np.pi)*BT%BT
ini=ph+BT*4; mu=mu0[:,int(ini*SR):]; L=int(144*SR)-int(ini*SR)
if v=='v1':
    # punto de empalme: el salto (en compases enteros) donde los dos pedazos se parecen más
    lo=lp(mu.mean(0),1500)[::24]; s2=SR//24; e=int(4*4*BT*s2); fin=int((128*BT)*s2); A=np.abs(np.fft.rfft(lo[fin:fin+e])); sc=[]
    for k in range(4,60,4):
        p=int(k*BT*s2); B=np.abs(np.fft.rfft(lo[p:p+e])); sc.append((float(np.dot(A,B)/np.linalg.norm(A)/np.linalg.norm(B)),k))
    q,k=max(sc); print('empalme',q,k); X=int(8*BT*SR); f0=int(128*BT*SR); r=np.linspace(0,np.pi/2,X); out=mu[:,:f0+X].copy(); p=int(k*BT*SR)
    while out.shape[1]<N+SR:
        sg=mu[:,p:f0+X].copy(); out[:,-X:]=out[:,-X:]*np.cos(r)+sg[:,:X]*np.sin(r); out=np.concatenate([out,sg[:,X:]],1)
    mu=out
else:
    if mu.shape[1]<N: raise SystemExit('corta')
mu=mu[:,:N].copy()
# bombo grave a tempo sólo en el arranque y en la oferta
kt=np.arange(int(.5*SR))/SR; kick=np.sin(2*np.pi*np.cumsum(46+50*np.exp(-kt*30))/SR)*np.exp(-kt*8); hot=[(0,30),(207,D-1)] if v=='v1' else [(0,8.2),(93,D-1)]
mr=np.sqrt(uniform_filter1d(np.mean(mu**2,0),4*SR)+1e-9); mu=mu/np.maximum(mr,.03)
kk=np.zeros(N); 
for i in range(int(D/BT)):
    a=i*BT
    if any(x<=a<y for x,y in hot): j=int(a*SR); z=kick[:N-j]; kk[j:j+len(z)]+=z
lvl=np.full(N,-29.5); lvl[t<(3.5 if v=='v1' else 2.5)]=-26.5
for a,b in hot[1:]: lvl[(t>=a)&(t<b)]=-28.5
# el tema se corta un momento antes de los golpes importantes, como en la referencia
KEY=[E['cinco'][0],E['jose'][0]+.8,E['precio'][0]]
for a in KEY: lvl[(t>a-1.3)&(t<a)]-=9
lvl=uniform_filter1d(lvl,int(.7*SR))+(1-on)*3.5
mu=(mu+kk*1.5)*10**(lvl/20)*np.clip((D-t)/2.2,0,1)*np.clip(t/.15,0,1)
# --- efectos
def nz(n,s): return np.random.default_rng(s).standard_normal(n)
def pop(f=205,s=0):
    n=int(.13*SR); x=np.arange(n)/SR; return (np.sin(2*np.pi*np.cumsum(f*(1+.55*np.exp(-x*70)))/SR)*np.exp(-x*38)+.10*lp(nz(n,s),2500)*np.exp(-x*220))*np.clip(x/.002,0,1)
def tick(s=0):
    n=int(.05*SR); x=np.arange(n)/SR; return (.6*np.sin(2*np.pi*1500*x)+.4*lp(nz(n,s),5000))*np.exp(-x*120)
def sub(d=1.,f=56):
    n=int((d+.4)*SR); x=np.arange(n)/SR; b=np.sin(2*np.pi*np.cumsum(f+60*np.exp(-x*22))/SR)*np.exp(-x*3.2/d)*np.clip(x/.003,0,1); return np.tanh(1.6*b)*.8+.25*lp(nz(n,1),500)*np.exp(-x*22)
def lim(x,a,b): return x[int(a*SR):int(b*SR)].copy()
def norm(x): return x/np.abs(x).max()
WH=[norm(rd('el/wh1.mp3')),norm(rd('el/wh2.mp3'))]; RI=norm(rd('el/ri1.mp3')); DI=norm(lp(rd('el/di1.mp3'),6500)); CA=norm(lp(rd('el/ca1.mp3'),7000)); TY=norm(np.concatenate([rd('el/ty1.mp3'),rd('el/ty2.mp3')]))
fx=np.zeros((2,N)); log={}
def put(n,x,at,g,pan=0):
    i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; fx[0,i:i+len(x)]+=x*g*(1-max(0,pan)); fx[1,i:i+len(x)]+=x*g*(1+min(0,pan)); log[n]=log.get(n,0)+1
G=lambda d:10**(d/20)
big={E['cinco'][0]+.05,E['precio'][0]+.05}|{x[0] for x in m['det'].values()}|{tt for k,tt in ev if k in('golpe','dia')}
last=-9
for b in sorted(big):
    if b-last>.6: put('golpe',sub(1.),b,G(-9)); last=b
put('golpe',sub(1.8,42),.1,G(-8))
for k in('jose','lio','andi','carl'): # la cifra termina de subir
    c=[tt for n,tt in ev if n=='cont' and E[k][0]<=tt<E[k][1]]
    if c: put('caja',CA,c[0]+.95,G(-19)); put('golpe',sub(.7),c[0]+1.0,G(-13))
for n,tt in ev:
    if n=='cont':
        for i in range(12): put('tick',tick(i),tt+1.1*(i/12)**.8,G(-29))
for b in [E['cinco'][0],E['pil'][0]+.35,E['precio'][0],E['jose'][0],[x for n,x in ev if n=='dia'][0]]+([E['logo'][0]] if 'logo' in E else []): put('subida',RI,b-2.0,G(-19))
last=-9; i=0
sc=sorted([(a,'e') for a,b in E.values()]+[(a,'l') for a,b in m['lado'].values()]+[(tt,'s') for n,tt in ev if n=='sube'])
for a,k in sc:
    if a-last<.9 or a<.5: continue
    put('soplo',WH[i%2],a-.42,G(-17 if k!='l' else -21),.35*(-1)**i); last=a; i+=1
pp=sorted([(tt,n) for n,tt in ev if n in('pop','pal','pilar','foco','brillo')]); last=-9; run=0
for tt,n in pp:
    if tt-last<.075: continue
    run=run+1 if tt-last<.45 else 0; last=tt; put(n if n=='foco' else 'pop',pop(205*2**(min(run,7)*(2/12 if n in('pilar',) else .6/12)),run),tt+.04,G({'pilar':-11,'brillo':-20,'foco':-17,'pal':-18}.get(n,-14.5)),.2*(-1)**run)
# Test Builder: subida, golpe con el 13 y una nota por agente que se enciende (escala de Re menor)
esc=[0,2,3,5,7,8,10,12,14,15,17,19,20]; ag=[x for n,x in ev if n=='agente']; tr=[x for n,x in ev if n=='trece'][0]
put('subida',RI,tr-2.0,G(-14)); put('golpe',sub(1.9,44),tr,G(-9)); put('soplo',WH[0],tr-.40,G(-13)); put('soplo',WH[1],tr-.20,G(-17),-.3)
for i,x in enumerate(ag): put('agente',pop(146.8*2**(esc[i]/12),i),x,G(-16),-.35+.7*i/12)
put('campana',DI,ag[-1]+.08,G(-20))
for x in [x for n,x in ev if n=='remate']: put('golpe',sub(1.1,50),x,G(-12)); put('campana',DI,x+.05,G(-20))
# Genesis AI en 3D: las partículas se juntan (subida y granitos), golpe con el nombre y brillo al pasar la luz
tg=[w[1] for w in json.load(open(f'rem/src/datos_{v}.json'))['words'] if w[0]=='Genesis' and w[1]>E['gai'][0]][0]-.03; gi=E['gai'][0]
put('subida',RI,tg-2.0,G(-16)); put('golpe',sub(1.7,44),tg,G(-9)); put('soplo',WH[1],tg-.32,G(-14))
for i,x in enumerate(np.linspace(gi+.05,tg-.05,14)): put('grano',pop(293.7*2**(esc[i%13]/12),i),x,G(-27+7*i/13),.45*(-1)**i)
put('campana',DI,tg+.5,G(-21))
# calendario: un tic por día y campanita con cada tarea lista
td=[x for n,x in ev if n=='dia'][0]; a0=E['sem'][0]+.3; a1=td-.3
u=np.linspace(0,1,400); me=u*u*(3-2*u); av=.35*u+.65*me
for d in range(28): put('tick',tick(d),a0+(a1-a0)*float(np.interp((d+1)/28.01,av,u)),G(-24))
for i in range(6): put('pop',pop(260*2**(i/12),i),td+.5+i*.07,G(-17))
put('campana',DI,td+.62,G(-20))
sb=[x for n,x in ev if n=='sube' and E['duda'][0]<=x<=E['duda'][1]]; z=(sb[0] if sb else E['duda'][0]+1.2); T0=E['duda'][0]+.15; put('tecleo',lim(TY,0,z-T0)*1.0,T0,G(-24)); put('campana',DI,z+.45,G(-23))
if v=='v1':
    for n,tt in ev:
        if n=='pop' and E['ventas'][0]<=tt<E['ventas'][1]: put('campana',DI,tt+.03,G(-20))
print(log); mix=np.stack([vo,vo])+mu+fx; wavfile.write(f'mix_{v}.wav',SR,mix.T.astype(np.float32))
sp=on>.95; dB=lambda x:round(float(20*np.log10(rms(x))),1); bn=lambda x:hp(lp(x,4000),500)
print(v,'voz',dB(vo[act]),'musica bajo voz',dB(mu[:,sp]),'efectos',dB(fx[:,sp]),'| 500-4k: voz',dB(bn(vo)[act]),'mus',dB(bn(mu[0])[sp]),'fx',dB(bn(fx[0])[sp]))
W=int(.2*SR); nb=N//W; V=np.sqrt(np.mean(bn(vo)[:nb*W].reshape(nb,W)**2,1)); Z=np.sqrt(np.mean(bn(mu[0]+fx[0])[:nb*W].reshape(nb,W)**2,1)); A=np.mean(on[:nb*W].reshape(nb,W),1)>.95; A&=V>10**(-32/20); r=20*np.log10(V/(Z+1e-9)); print('claridad voz/fondo: mediana',round(float(np.median(r[A])),1),'p2',round(float(np.percentile(r[A],2)),1),'ventanas <6dB',[round(i*.2,1) for i in np.where(A&(r<6))[0]][:30])
o=subprocess.run(['ffmpeg','-hide_banner','-i',f'mix_{v}.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(o[o.rindex('{'):]); ga=-14-float(j['input_i']); print('ganancia',ga)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'mix_{v}.wav','-af',f'volume={ga}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=0,aresample=48000','-c:a','pcm_s24le',f'final_{v}.wav'],check=True)
o=subprocess.run(['ffmpeg','-hide_banner','-i',f'final_{v}.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print(' '.join(o[o.rindex('Integrated'):].split()))
