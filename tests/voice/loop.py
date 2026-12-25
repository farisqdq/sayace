import subprocess, time, urllib.request, json, sys, os, glob, io, wave, random, threading
model='/root/wp/drive_c/users/root/AppData/Local/ScreenAnswer/speech/ggml-base.en.bin'
D='/opt/ace-rig/win/dump/'
P0=json.load(open(D+'00.json'))['prompt']
def serve(port): return subprocess.Popen(['wb/bin/whisper-server','-m',model,'--host','127.0.0.1','--port',str(port),'-t','2','-nt'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def ask(port, data, **kw):
    m='x'+os.urandom(8).hex(); body=b''
    for k,v in {'response_format':'text','temperature':'0.0',**kw}.items(): body+=f'--{m}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body+=f'--{m}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()+data+f'\r\n--{m}--\r\n'.encode()
    t=time.time(); r=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f'http://127.0.0.1:{port}/inference',body,{'Content-Type':f'multipart/form-data; boundary={m}'}),timeout=90).read().decode()
    return time.time()-t, " ".join(r.split())
def pack(pcm):
    b=io.BytesIO(); w=wave.open(b,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(pcm); w.close(); return b.getvalue()
clips=[wave.open(f).readframes(10**9) for f in sorted(glob.glob(D+'*.wav'))]
def variants():
    r=random.Random(5)
    while True:
        c=r.choice(clips); a=r.randrange(0,9600)*2; z=r.randrange(0,9600)*2
        yield pack(c[a:len(c)-z])
if __name__ == '__main__':
    procs=[serve(18561),serve(18562)]; time.sleep(3); res={}
    def run(name,port,kw):
        g=variants(); n=slow=0; worst=0; ex=set(); end=time.time()+45
        while time.time()<end:
            t,w=ask(port,next(g),prompt=P0,audio_ctx=512,**kw); n+=1; worst=max(worst,t)
            if t>3: slow+=1
            if w!='Hang up.': ex.add(w[:70])
        res[name]=(n,slow,round(worst,1),len(ex),list(ex)[:8])
    T=[threading.Thread(target=run,args=("now",18561,{})),threading.Thread(target=run,args=("no retries",18562,{"temperature_inc":"0.0"}))]
    [t.start() for t in T]; [t.join() for t in T]
    for k,v in res.items(): print(k,"asks %d slow %d worst %ss other texts %d"%v[:4],v[4])
    [p.kill() for p in procs]
