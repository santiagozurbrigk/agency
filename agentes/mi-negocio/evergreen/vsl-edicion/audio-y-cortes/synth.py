# música y efectos propios (sintetizados, sin licencias)
import numpy as np
SR=48000
def lp(x,fc,order=2):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(order,fc,fs=SR,output='sos'),x)
def hp(x,fc):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(2,fc,'high',fs=SR,output='sos'),x)
def f(m): return 440*2**((m-69)/12)
def boom():
    t=np.arange(int(1.6*SR))/SR; fr=36+70*np.exp(-t*14); ph=2*np.pi*np.cumsum(fr)/SR
    b=np.sin(ph)*np.exp(-t*2.6); b=np.tanh(1.8*b)*.8
    n=lp(np.random.default_rng(1).standard_normal(len(t)),900)*np.exp(-t*30)*.8
    return b+n
def whoosh(d=.55):
    n=int(d*SR); r=np.random.default_rng(2).standard_normal(n); t=np.linspace(0,1,n)
    env=np.sin(np.pi*t**.7)**2; a=lp(r,700)*1.6; b=lp(hp(r,500),3200)
    return (a*(1-t)+b*t*.5)*env*.5
def tick():
    t=np.arange(int(.12*SR))/SR; return np.sin(2*np.pi*(520+500*np.exp(-t*90))*t)*np.exp(-t*55)*.5
def music(dur,full):
    """full(t): 0..1 cuánta percusión y graves (gancho y oferta altos, explicación bajo)"""
    bpm=96; beat=60/bpm; bar=4*beat; N=int((dur+4)*SR); L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(3)
    ch=[[45,57,60,64,71],[41,57,60,64,69],[48,55,60,64,71],[43,55,59,62,69]]
    k=0;t0=0
    kt=np.arange(int(.35*SR))/SR; kick=np.sin(2*np.pi*np.cumsum(44+75*np.exp(-kt*32))/SR)*np.exp(-kt*11)
    ht=int(.06*SR); hat=hp(rng.standard_normal(ht),6000)*np.exp(-np.arange(ht)/SR*70)
    def add(x,at,g,pan=0):
        i=int(at*SR); 
        if i>=N: return
        x=x[:N-i]; L[i:i+len(x)]+=x*g*(1-pan); R[i:i+len(x)]+=x*g*(1+pan)
    while t0<dur+1:
        c=ch[(k//2)%4]; e=full(t0)
        if k%2==0:
            n=int((2*bar+1.2)*SR); t=np.arange(n)/SR; env=np.minimum(1,t/1.0)*np.clip((2*bar+1.2-t)/1.2,0,1)
            pad=np.zeros((2,n))
            for m in c[1:]:
                for det,p in((-.06,0),(.06,1),(0,None)):
                    ph=(f(m+det)*t+rng.random())%1; s=2*ph-1
                    if p is None: pad+=s*.6
                    else: pad[p]+=s
            for p in(0,1): add2=lp(pad[p],620,2)*env*.055; (L if p==0 else R)[int(t0*SR):int(t0*SR)+n]+=add2[:max(0,N-int(t0*SR))]
            sub=np.sin(2*np.pi*f(c[0]-12 if c[0]>43 else c[0])*t)*env; add(sub,t0,.10+.10*e)
        arp=[c[1],c[3],c[4],c[3],c[2],c[3],c[4]+0,c[3]]
        for i,m in enumerate(arp):
            t=np.arange(int(.9*SR))/SR; s=(np.sin(2*np.pi*f(m+12)*t)+.35*np.sin(2*np.pi*f(m+24)*t)*np.exp(-t*8))*np.exp(-t*4.5)*np.minimum(1,t/.006)
            add(s,t0+i*beat/2,.045*(.6+.4*e)*(1 if i%2==0 else .7),.25*(-1)**i)
        for b in range(4):
            if e>.05: add(kick,t0+b*beat,.42*e)
            if e>.3: add(hat,t0+(b+.5)*beat,.05*e,.2)
        t0+=bar;k+=1
    x=np.stack([L,R])[:, :int(dur*SR)]
    return x/np.abs(x).max()*.8
