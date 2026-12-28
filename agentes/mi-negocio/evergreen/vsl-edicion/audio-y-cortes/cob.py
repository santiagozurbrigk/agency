import json
m=json.load(open('rem/meta_V1.json'));P=m['planos'];S=list(m['escenas'].values());C=json.load(open('rem/src/datos_v1.json'))['cortes'][1:]
for t in C:
    tap=any(x[0]+.1<t<x[1]-.1 for x in S);i=[k for k,p in enumerate(P) if abs(p['t']-t)<.06]
    if not tap and (not i or P[i[0]]['e']==P[i[0]-1]['e']): print('CORTE SIN CAMBIO',t)
# apariciones cortas de la persona y planos cortos
B=sorted(S);v=[];u=0
for a,b in B:
    if a-u>.02: v.append((u,a))
    u=max(u,b)
v.append((u,m['n']/25))
for a,b in v:
    if b-a<1: print('persona breve',round(a,2),round(b-a,2))
    pts=[a]+[p['t'] for p in P if a+.03<p['t']<b-.03]+[b]
    for x,y in zip(pts,pts[1:]):
        if y-x<1: print('plano breve',round(x,2),round(y-x,2))
