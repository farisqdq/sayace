import subprocess, time, urllib.request, json, sys, os, glob
model='/root/wp/drive_c/users/root/AppData/Local/ScreenAnswer/speech/ggml-base.en.bin'; port=18555
P=subprocess.Popen(['wb/bin/whisper-server','-m',model,'--host','127.0.0.1','--port',str(port),'-t','2','-nt'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(3)
def ask(wav, **kw):
    m='x'+os.urandom(8).hex(); body=b''
    for k,v in {**kw,'temperature':'0.0'}.items(): body+=f'--{m}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body+=f'--{m}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()+open(wav,'rb').read()+f'\r\n--{m}--\r\n'.encode()
    return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f'http://127.0.0.1:{port}/inference',body,{'Content-Type':f'multipart/form-data; boundary={m}'}),timeout=60).read().decode()
files=sorted(glob.glob('u/*_near.wav'))[:10]+sorted(glob.glob('u/*_far.wav'))[:10]
ask(files[0])
tj=tv=0; diff=0
for f in files:
    t=time.time(); a=" ".join(json.loads(ask(f, response_format='json', audio_ctx=768))['text'].split()); tj+=time.time()-t
    t=time.time(); r=json.loads(ask(f, response_format='verbose_json', audio_ctx=768)); b=" ".join(r['text'].split()); tv+=time.time()-t
    if a!=b: diff+=1; print("DIFF", f, "\n  json:", a[:110], "\n  verb:", b[:110])
print("json %.2fs verbose %.2fs, different texts: %d of %d" % (tj, tv, diff, len(files)))
P.kill()
