import json,numpy as np,wave
o=json.load(open('edl_v1_viejo.json'))['segs']
w=wave.open('raw/v1c1.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
lv=lambda a,b:20*np.log10(max(np.sqrt((x[int(a*16000)+k*320:int(a*16000)+k*320+320]**2).mean()) for k in range(max(1,int((b-a)*50))))+1e-6)
S=[list(s) for i,s in enumerate(o) if i not in(6,8,10,42,72)]
for s in S:
    if s[0]==373.24: s[0]=375.60
    if s[1]==284.80: s[1]=284.44
m=[S[0]]
for s in S[1:]:
    if 0<=s[0]-m[-1][1]<=.5 and s[0]!=284.92: m[-1][1]=s[1]
    else: m.append(s)
for i,s in enumerate(m):   # aire al final de cada tramo, si es silencio real
    for k in range(5):
        b=round(s[1]+.04,2)
        if i<len(m)-1 and lv(s[1],b)<-56 and (m[i+1][0]-b>.3 or m[i+1][0]<s[0]): s[1]=b
        else: break
m=[[round(round(a*25)/25,2),round(round(b*25)/25,2)] for a,b in m]
d=sum(b-a for a,b in m);json.dump(dict(segs=m,dur=d,ext=1),open('edl_v1.json','w'));print(len(m),round(d,2));print(m)
