import json
S=json.load(open('edl_v1.json'))['segs'];O=json.load(open('edl_v1_viejo.json'))['segs'];V=json.load(open('datos_v1_viejo.json'))['words']
def new(r):
    t=0
    for a,b in S:
        if a-.001<=r<=b+.001: return t+r-a
        t+=b-a
    return None
W=[];t=0
MAN={6:[],8:[],10:[],42:[],72:[],
7:[('y',40.16),('llevo',40.22),('más',40.42),('de',40.6),('5',40.74),('millones',41.08),('de',41.40),('dólares',41.50),('facturados.',41.78,42.4)],
9:[('Tengo',52.80),('una',52.94),('consultora',53.06),('donde',53.54),('trabajo',53.72),('con',54.04),('dueños',54.16),('de',54.38),('marca',54.46),('y',54.80),('más',54.86),('de',54.98),('15000',55.08),('seguidores',55.55),('entre',56.10),('mis',56.34),('redes',56.50),('sociales.',56.74,57.24)],
11:[('Y',60.72),('los',60.78),('alumnos',60.90),('que',61.14),('pasan',61.22),('por',61.42),('mis',61.54)],
43:[('Y',316.78),('ahora',316.84),('dejá',317.10),('de',317.28),('mostrarte',317.35),('cuánto',317.76),('vale',318.02),('cada',318.22),('uno',318.46),('de',318.58),('estos',318.64)],
73:[('Es',476.46),('matemáticamente',476.68)]}
def man(L,sig):
    R=[]
    for i,w in enumerate(L):
        e=w[2] if len(w)>2 else (L[i+1][1] if i+1<len(L) else sig)
        R.append([w[0],w[1],e])
    return R
for i,(a,b) in enumerate(O):
    ws=[[w[0],a+w[1]-t,a+w[2]-t] for w in V if t-.02<=(w[1]+w[2])/2<t+b-a-.02];t+=b-a
    if i in(7,9): ws=man(MAN[i],b)
    elif i in(11,43): ws=man(MAN[i],ws[1 if i==11 and ws[0][0].strip()=='mis' else 0][1])+(ws[1:] if ws[0][0].strip()=='mis' else ws)
    elif i==73: ws=man(MAN[i],477.38)+ws
    elif i in MAN: ws=[]
    for w in ws:
        n0=new(min(max(w[1],a),b-.05)); 
        if n0 is None: print('fuera',i,w[0]);continue
        if W and n0<W[-1][1]: n0=W[-1][1]+.12
        W.append([w[0],round(n0,2),round(max(n0+.04,n0+w[2]-w[1]),2)])
for x,y in zip(W,W[1:]):
    if y[1]<x[1]: print('orden',x,y)
    x[2]=min(x[2],max(y[1],x[1]+.02))
c=[0]+json.load(open('cortes_new.json'));dur=json.load(open('edl_v1.json'))['dur']
json.dump(dict(words=W,cortes=c,dur=round(dur,2)),open('rem/src/datos_v1.json','w'),ensure_ascii=False)
print(len(V),len(W),dur);print(' '.join(w[0].strip() for w in W))
