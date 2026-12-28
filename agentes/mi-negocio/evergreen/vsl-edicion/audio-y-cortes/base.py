import json,subprocess,sys
v=sys.argv[1];segs=json.load(open(f'edl_{v}.json'))['segs']
ex='+'.join(f"between(n\\,{round(a*25)}\\,{round(b*25)-1})" for a,b in segs)
ps=[]
for c in('c1','c2'):
    open(f'f_{v}{c}.txt','w').write(f"select='{ex}',setpts=N/25/TB,eq=contrast=1.05:saturation=1.08:gamma={'1.10' if c=='c1' else '1.06'}")
    ps.append(subprocess.Popen(['ffmpeg','-v','error','-y','-threads','2','-i',f'raw/{v}{c}.mp4','-filter_script:v',f'f_{v}{c}.txt','-an','-r','25','-c:v','libx264','-preset','veryfast','-crf','17','-g','10','-bf','0','-pix_fmt','yuv420p',f'rem/public/base_{v}_{c}.mp4']))
[p.wait() for p in ps]
