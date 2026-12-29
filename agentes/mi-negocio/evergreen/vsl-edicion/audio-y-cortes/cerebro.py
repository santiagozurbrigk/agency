# saca el cerebro real de la grabación de Genesis AI: resta lo que está quieto (halo, anillo, base) y deja las partículas con transparencia
import cv2,numpy as np,subprocess,json,os
from concurrent.futures import ThreadPoolExecutor as TP
cv2.setNumThreads(1); X,Y,W,H,N,K=750,100,1112,700,160,1.25
r=subprocess.run(['ffmpeg','-v','error','-i','rem/public/campus/fr-gen.mp4','-vf',f'crop={W}:{H}:{X}:{Y}','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
V=np.frombuffer(r,np.uint8).reshape(-1,H,W,3); print(V.shape); bg=np.percentile(V[::6],30,axis=0).astype(np.float32); bg=np.maximum(bg,0)
os.makedirs('rem/public/cerebro',exist_ok=True)
def limpia(i):
    x=V[i].astype(np.float32)-bg; b=cv2.GaussianBlur(np.maximum(x,0),(0,0),14); x=np.clip(x-b*.85-5,0,None)*1.9
    x=cv2.resize(x,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4); s=cv2.GaussianBlur(x,(0,0),1.6); return np.clip(x+(x-s)*.7,0,255)
def sale(i):
    x=limpia(i); a=255*(x.max(2)/255)**.72; q=np.clip((a-60)/170,0,1)[...,None]; c=np.array([58,138,255.])*(1-q)+np.array([226,244,255.])*q; o=np.dstack([c,a]).clip(0,255).astype(np.uint8); cv2.imwrite(f'rem/public/cerebro/{i:03d}.webp',o,[cv2.IMWRITE_WEBP_QUALITY,88])
with TP(4) as p: list(p.map(sale,range(min(N,len(V)))))
x=limpia(0); g=cv2.GaussianBlur(x.max(2),(0,0),1); m=(g==cv2.dilate(g,np.ones((5,5))))&(g>26); ys,xs=np.nonzero(m); print('puntos',len(xs)); o=np.argsort(-g[ys,xs])[:5200]
json.dump([[int(xs[k]),int(ys[k]),int(g[ys[k],xs[k]])] for k in o],open('rem/src/cerebro.json','w'),separators=(',',':'))
