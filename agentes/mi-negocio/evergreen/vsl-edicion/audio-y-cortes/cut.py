import json,wave,numpy as np,sys
KEEP={'v1':[(2.9,17.6),(21.8,31.6),(31.6,43.9),(44.0,57.4),(57.6,86),(92.3,100),(113.9,148.9),(174.6,193.4),(198.0,211.9),(244.0,256.5),(275.8,302),(309.8,389),(389.3,413.8),(420.4,426.5),(428.5,447.3),(454.0,490.5),(490.8,500),(500.4,509.8),(509.9,528)],
'v2':[(3.0,16.5),(25.6,30),(56.2,71.0),(80.0,87.5),(97.8,118.5),(127.2,143.0),(159.6,175.5),(194.0,206.5),(229.0,245.5),(245.9,256),(261.0,306),(308.8,317),(323.3,333.2),(344.6,356)]}
def rms(v):
    w=wave.open(f'raw/{v}c1.wav');x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)/32768.
    n=len(x)//160;return 20*np.log10(np.sqrt((x[:n*160].reshape(n,160)**2).mean(1))+1e-6)
def build(v):
    db=rms(v);nf=np.percentile(db,10);pk=np.percentile(db,90);th=-50.
    sp=db>th
    segs=[]
    for a,b in KEEP[v]:
        i0,i1=int(a*100),min(int(b*100),len(db));on=np.flatnonzero(sp[i0:i1])+i0
        # descartar chasquidos aislados <60ms
        gr=np.split(on,np.flatnonzero(np.diff(on)>12)+1); gr=[(g[0],g[-1]+1) for g in gr if g[-1]-g[0]>=6]
        cur=None;loc=[]
        for s,e in gr:
            if cur and s-cur[1]<=30: cur[1]=e
            else:
                cur=[s,e];loc.append(cur)
        for k,(s,e) in enumerate(loc): segs.append([max(i0,s-7)/100,min(i1,e+11+(9 if k==len(loc)-1 else 0))/100])
    m=[segs[0]]
    for s in segs[1:]:
        if s[0]-m[-1][1]<.05 and s[0]>=m[-1][0]: m[-1][1]=s[1]
        else: m.append(s)
    # a cuadro (25 fps)
    m=[[round(a*25)/25,round(b*25)/25] for a,b in m];return m,(nf,pk,th)
if __name__=='__main__':
    for v in('v1','v2'):
        m,i=build(v);W=[w for s in json.load(open(f'T_{v}.json')) for w in s['w']]
        t=0;out=[];print(v,'umbral',i,len(m),'tramos',sum(b-a for a,b in m))
        for a,b in m:
            ws=[w for w in W if 0]
            for w in ws: out.append([w[0].strip(),round(t+max(0,w[1]-a),2),round(t+min(b-a,w[2]-a),2)])
            if 0: print(f"{t:6.2f} | {a:.2f}-{b:.2f} | {''}");t+=b-a
        json.dump(dict(segs=m,words=out,dur=t),open(f'edl_{v}.json','w'),ensure_ascii=False)
