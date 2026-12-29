import cv2,numpy as np,subprocess
W,H=2520,1530
def fr(f,t): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout,np.uint8).reshape(H,W,3)
def une(f,t0,t1,yb,out,x0=205,x1=2395):
    A,B=fr(f,t0),fr(f,t1); g=lambda z:cv2.cvtColor(z,cv2.COLOR_BGR2GRAY).astype(np.float32)
    T=g(A)[yb-260:yb,x0:x1]; R=cv2.matchTemplate(g(B)[:,x0:x1],T,cv2.TM_CCOEFF_NORMED); _,v,_,(px,py)=cv2.minMaxLoc(R); off=yb-260-py; print(out,'bajada',off,'parecido',round(v,4),px)
    # la imagen arranca 60 px antes del borde y se funde
    y0=yb-60; P=B[y0-off:H].copy(); al=np.ones((len(P),W),np.float32); al[:60]=np.linspace(0,1,60)[:,None]; cv2.imwrite(out,np.dstack([P,(al*255).astype(np.uint8)])); print('  arranca en',y0,'alto total',y0+len(P))
une('campus/5-ad-radar.mp4',2,8.6,1500,'rem/public/campus/pie-radar.png'); une('campus/11-funnel-reporte.mp4',79,82.4,1420,'rem/public/campus/pie-funnel.png',212,2401)
