import json,sys,wave,numpy as np,torch
from transformers import Wav2Vec2ForCTC
v=sys.argv[1]; torch.set_num_threads(4)
m=Wav2Vec2ForCTC.from_pretrained('models/w2v').eval(); inv={i:c for c,i in json.load(open('models/w2v/vocab.json')).items()}
w=wave.open(f'raw/{v}c1.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.;assert w.getframerate()==16000
o={}
for i,(a,b) in enumerate(json.load(open(f'edl_{v}.json'))['segs']):
    y=x[int(a*16000):int(b*16000)].astype(np.float32);y=np.pad(y,1600);y=(y-y.mean())/(y.std()+1e-7)
    with torch.inference_mode(): p=m(torch.tensor(y)[None]).logits[0].argmax(-1).numpy()
    s='';ch=[];u=-1
    for k,c in enumerate(p):
        if c!=u and inv[c] not in('<pad>','<s>','</s>','<unk>'): s+=inv[c].replace('|',' ');ch.append(round(a+k*.02-.1,2))
        u=c
    o[i]=[a,b,s,ch];print(i,f'{a:.2f}-{b:.2f}',s,flush=True)
json.dump(o,open(f'ctc_{v}.json','w'),ensure_ascii=False)
