import json,sys,subprocess,time,urllib.request,os,re,wave,io,difflib,concurrent.futures as cf
model,port,modes=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(',')
P=subprocess.Popen(['wb/bin/whisper-server','-m',model,'--host','127.0.0.1','--port',str(port),'-t','2','-nt'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
J=json.load(open("u.json"))[:int(os.environ.get("N",60))]; HINT="Ace is a voice assistant on a Windows PC. Apps: Spotify, Google Chrome, Discord, Steam, Notepad, File Explorer."
def ask(b,**s):
    m='xx'; s={'response_format':'text','temperature':'0.0',**s}
    body=b''.join(f'--{m}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k,v in s.items())+f'--{m}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\n\r\n'.encode()+b+f'\r\n--{m}--\r\n'.encode()
    return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f'http://127.0.0.1:{port}/inference',body,{'Content-Type':f'multipart/form-data; boundary={m}'}),timeout=60).read().decode()
W=lambda t:re.sub(r"[^a-z0-9 ]"," ",re.sub(r"[\[(].*?[\])]"," ",t.lower().replace("'",""))).split()
def err(r,h):
    d=list(range(len(h)+1))
    for i,a in enumerate(r,1):
        p=d[:]; d[0]=i
        for j,b in enumerate(h,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(a!=b))
    return d[-1]
for _ in range(100):
    try: ask(open('u/00_near.wav','rb').read()); break
    except Exception: time.sleep(.2)
for mode in modes:
    tag,ctx=mode.split(':'); e=n=0; t=time.time(); bad=0
    for k,ref,dur in J[:int(os.environ.get('N',60))]:
        s={'prompt':HINT}
        if ctx=='short': s['audio_ctx']=min(1500,max(512,(int(dur*50)+250)//64*64))
        if ctx=='mid': s['audio_ctx']=min(1500,max(768,(int(dur*50)+400)//64*64))
        h=W(ask(open(f'u/{k:02d}_{tag}.wav','rb').read(),**s)); r=W(ref); x=err(r,h); e+=x; n+=len(r); bad+= x>len(r)*.3
    print(f"{os.path.basename(model):22s} {tag:5s} ctx {ctx:6s} word errors {100*e/n:5.1f}%  badly wrong {bad:2d}/{len(J)}  {(time.time()-t)/len(J):.2f}s each",flush=True)
P.kill()
