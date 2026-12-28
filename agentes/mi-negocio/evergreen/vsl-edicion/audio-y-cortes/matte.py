import json,subprocess,numpy as np,onnxruntime as ort,os,sys
from PIL import Image
v=sys.argv[1]
m=json.load(open(f'rem/meta_{v.upper()}.json'));so=ort.SessionOptions();so.intra_op_num_threads=2
se=ort.InferenceSession('models/rvm.onnx',so)
for k,(a,b) in m['det'].items():
    f0=int(np.ceil(a*25-1e-3));f1=int(np.ceil(b*25))+1;pre=max(0,f0-12);d=f'rem/public/matte/{v}_{k}';os.makedirs(d,exist_ok=True)
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(pre/25),'-i',f'rem/public/base_{v}_c2.mp4','-frames:v',str(f1-pre),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    X=np.frombuffer(r,np.uint8).reshape(-1,1080,1920,3);rec=[np.zeros((1,1,1,1),np.float32)]*4
    for i,x in enumerate(X):
        src=(x.astype(np.float32)/255).transpose(2,0,1)[None]
        fgr,pha,*rec=se.run(None,{'src':src,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([.3],np.float32)})
        if pre+i<f0: continue
        al=np.clip((pha[0,0]-.06)/.88,0,1);o=np.dstack([(fgr[0].transpose(1,2,0)*255).clip(0,255),al*255]).astype(np.uint8)
        Image.fromarray(o,'RGBA').save(f'{d}/{pre+i:05d}.webp',quality=92,method=1)
    print(v,k,f0,f1,len(X),flush=True)
