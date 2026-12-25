import json,sys,subprocess,time,urllib.request,os,re
model,port,tag=sys.argv[1],int(sys.argv[2]),sys.argv[3]; N=int(os.environ.get('N',30))
P=subprocess.Popen(['wb/bin/whisper-server','-m',model,'--host','127.0.0.1','--port',str(port),'-t','3','-nt'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
J=json.load(open('u.json'))[:N]; HINT="Ace is a voice assistant on a Windows PC. Apps: Spotify, Google Chrome, Discord, Steam, Notepad, File Explorer."
def ask(b,**s):
    m='xx'; s={'response_format':'verbose_json','temperature':'0.0',**s}
    body=b''.join(f'--{m}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k,v in s.items())+f'--{m}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\n\r\n'.encode()+b+f'\r\n--{m}--\r\n'.encode()
    return json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f'http://127.0.0.1:{port}/inference',body,{'Content-Type':f'multipart/form-data; boundary={m}'}),timeout=60).read().decode())
W=lambda t:re.sub(r"[^a-z0-9 ]"," ",re.sub(r"[\[(].*?[\])]"," ",t.lower().replace("'",""))).split()
def err(r,h):
    d=list(range(len(h)+1))
    for i,a in enumerate(r,1):
        p=d[:]; d[0]=i
        for j,b in enumerate(h,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(a!=b))
    return d[-1]
for _ in range(100):
    try: r=ask(open('u/00_near.wav','rb').read()); break
    except Exception: time.sleep(.2)
if os.environ.get('SHOW'): print(json.dumps(r)[:1500]); P.kill(); sys.exit()
out=[]
for k,ref,dur in J:
    t=time.time(); r=ask(open(f'u/{k:02d}_{tag}.wav','rb').read(),prompt=HINT,audio_ctx=min(1500,max(768,(int(dur*50)+400)//64*64))); took=time.time()-t
    segs=r.get('segments') or []; lp=min((s.get('avg_logprob',0) for s in segs),default=-9); ns=max((s.get('no_speech_prob',0) for s in segs),default=0)
    wp=[w.get('probability',1) for s in segs for w in s.get('words',[])]
    ref_w=W(ref); e=err(ref_w,W(r.get('text','')))/max(1,len(ref_w))
    out.append((round(e,2),round(lp,2),round(min(wp,default=0),2),round(sum(wp)/max(1,len(wp)),2),round(took,2),round(dur,1)))
json.dump(out,open(f'conf_{os.path.basename(model)[:10]}_{tag}.json','w')); P.kill()
bad=[o for o in out if o[0]>.2]; good=[o for o in out if o[0]<=.2]
print(tag,os.path.basename(model),'bad',len(bad),'good',len(good),'time/audio',round(sum(o[4] for o in out)/sum(o[5] for o in out),2))
print(' bad  avg_logprob',sorted(o[1] for o in bad)); print(' good avg_logprob',sorted(o[1] for o in good))
print(' bad  mean word p',sorted(o[3] for o in bad)); print(' good mean word p',sorted(o[3] for o in good))
