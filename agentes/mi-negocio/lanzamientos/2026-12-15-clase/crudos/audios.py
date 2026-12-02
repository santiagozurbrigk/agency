import subprocess,json,os,time
P='1buNKzR28_IsXAyX2tUlx3fIlmQ8Ef9dJ'; AF='1Tf0ZhO6BuBDFm6wYpvX6ie1V69VCFmV_'
D='/tmp/claude-0/-home-user-agency/19c2414f-4947-5d9a-a5dc-a58852635b05/scratchpad/aud/'
os.makedirs(D,exist_ok=True)
def ls(folder,mime):
    q=f"'{folder}' in parents and trashed=false and mimeType contains '{mime}'"
    r=subprocess.run(['curl','-s','-G','https://www.googleapis.com/drive/v3/files','--data-urlencode','q='+q,'--data-urlencode','fields=files(id,name)','--data-urlencode','pageSize=200'],capture_output=True,text=True).stdout
    return json.loads(r).get('files',[])
while True:
    vids=ls(P,'video'); have={f['name'] for f in ls(AF,'audio')}
    todo=[v for v in sorted(vids,key=lambda x:x['name']) if v['name'].replace('.mp4','.wav') not in have]
    if not todo:
        if len(vids)>=31: print('FIN-AUDIOS',len(have),flush=True); break
        time.sleep(60); continue
    v=todo[0]; mp=D+'v.mp4'; wav=D+v['name'].replace('.mp4','.wav')
    subprocess.run(['curl','-s','-o',mp,f"https://www.googleapis.com/drive/v3/files/{v['id']}?alt=media"],check=True)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',mp,'-vn','-c:a','pcm_s16le','-ar','48000','-y',wav],check=True)
    os.remove(mp)
    name=os.path.basename(wav)
    loc=subprocess.run(['curl','-s','-D','-','-o','/dev/null','-X','POST','https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable','-H','Content-Type: application/json; charset=UTF-8','-H','X-Upload-Content-Type: audio/wav','-d',json.dumps({'name':name,'parents':[AF]})],capture_output=True,text=True).stdout
    loc=[l.split(': ',1)[1].strip() for l in loc.splitlines() if l.lower().startswith('location:')][0]
    code=subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','-X','PUT',loc,'-H','Content-Type: audio/wav','--upload-file',wav],capture_output=True,text=True).stdout
    print(('AUDIO '+name) if code in('200','201') else f'AUDIO-FAIL {code} {name}',flush=True)
    os.remove(wav)
