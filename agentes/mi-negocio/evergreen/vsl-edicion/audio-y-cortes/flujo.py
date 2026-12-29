import cv2,sys,numpy as np,subprocess
cv2.setNumThreads(1)
src,a,b,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; W,H=2520,1530
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-i',src,'-frames:v',str(int((b-a)*25)+1),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','50','-i','-','-c:v','libx264','-preset','veryfast','-crf','13','-g','25','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',out],stdin=subprocess.PIPE)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
sm=lambda f:cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(W//2,H//2),interpolation=cv2.INTER_AREA)
def mid(A,B,ga,gb,ks):
    f=D.calc(ga,gb,None); g=D.calc(gb,ga,None); f=cv2.resize(f,(W,H))*2; g=cv2.resize(g,(W,H))*2
    for k in ks:
        x=cv2.remap(A,gx-f[...,0]*k,gy-f[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); y=cv2.remap(B,gx-g[...,0]*(1-k),gy-g[...,1]*(1-k),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        yield cv2.addWeighted(x,1-k,y,k,0)
prev=None;n=0;dup=0
while True:
    r=p.stdout.read(W*H*3)
    if len(r)<W*H*3: break
    F=np.frombuffer(r,np.uint8).reshape(H,W,3); g=sm(F)
    if prev is None: prev=F;pg=g;hueco=1;o.stdin.write(F.tobytes());continue
    # un cuadro repetido de la captura: se saltea y se reparte el movimiento
    if np.abs(g.astype(int)-pg).mean()<.02 and hueco<4: hueco+=1;dup+=1;continue
    N=2*hueco
    for m in mid(prev,F,pg,g,[i/N for i in range(1,N)]): o.stdin.write(m.tobytes())
    o.stdin.write(F.tobytes()); prev=F;pg=g;hueco=1;n+=1
o.stdin.close();o.wait();print(out,n,'unicos',dup,'repetidos')
