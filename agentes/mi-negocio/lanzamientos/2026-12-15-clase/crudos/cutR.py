import json,subprocess,os,urllib.request,bisect,struct,sys
D='/tmp/claude-0/-home-user-agency/19c2414f-4947-5d9a-a5dc-a58852635b05/scratchpad/crudos/'
SIZE={"B":2790042462,"C":764807853,"D":9073215977,"A":1669105543,"E":50826473052}
def url(fid): return f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media&supportsAllDrives=true"
def get(fid,a,b):
    import time
    for k in range(12):
        if k: time.sleep(min(60,5*k))
        d=subprocess.run(['curl','-s','-L','-A','Mozilla/5.0','-r',f'{a}-{b}',url(fid)],capture_output=True).stdout
        if len(d)==b-a+1: return d
    raise Exception(f'short {len(d)}')
def fetch(fid,sp,a,b):
    CH=64*1024*1024
    with open(sp,'r+b') as f:
        o=a
        while o<=b:
            e=min(b,o+CH-1); f.seek(o); f.write(get(fid,o,e)); o=e+1
done=set(sys.argv[1:])
jobs=[j for j in json.load(open(D+'jobs.json')) if j['letra'] in SIZE and j['out'] not in done]
prepared={}
for j in jobs:
    L=j['letra']; fid=j['fid']; sp=D+f'{L}_sparse.mp4'
    if L not in prepared:
        if not os.path.exists(sp):
            with open(sp,'wb') as f: f.truncate(SIZE[L])
            # walk top-level boxes to find moov
            o=0
            while o<SIZE[L]:
                h=get(fid,o,o+15); s,t=struct.unpack('>I4s',h[:8])
                if s==1: s=struct.unpack('>Q',h[8:16])[0]
                if t!=b'mdat': fetch(fid,sp,o,o+s-1)
                else:
                    with open(sp,'r+b') as f: f.seek(o); f.write(h)
                if s==0: break
                o+=s
        out=subprocess.run(['ffprobe','-v','quiet','-show_entries','packet=pts_time,size,pos','-of','csv=p=0',sp],capture_output=True,text=True).stdout
        pk=[]
        for l in out.splitlines():
            p=l.split(',')
            if len(p)>=3 and p[0]!='N/A' and p[2]!='N/A': pk.append((float(p[0]),int(p[2]),int(p[1])))
        pk.sort(); prepared[L]=(pk,[x[0] for x in pk])
        print('index',L,len(pk),flush=True)
    pk,ts=prepared[L]; s,e=j['s'],j['e']
    sel=pk[bisect.bisect_left(ts,max(0,s-8)):bisect.bisect_right(ts,e+2)]
    a=min(x[1] for x in sel); b=max(x[1]+x[2] for x in sel)-1
    fetch(fid,sp,a,b)
    o=D+j['out']
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','quiet','-ss',str(s),'-i',sp,'-t',str(e-s),'-map','0','-c','copy','-avoid_negative_ts','make_zero','-y',o],check=True)
    r=subprocess.run([D+'../upload.sh',o,j['out']],capture_output=True,text=True); print(r.stdout.strip(),flush=True)
    os.remove(o); subprocess.run(['fallocate','-p','-o',str(a),'-l',str(b-a+1),sp])
print('FIN-R',flush=True)
