import sys; sys.argv=['x']
from loop import *
import array
W='/root/wp3/drive_c/users/root/AppData/Local/ScreenAnswer/speech/whisper/whisper-server.exe'
env={**os.environ,'WINEPREFIX':'/root/wp3','WINEDEBUG':'-all'}; env.pop('TMPDIR',None)
P=subprocess.Popen(['xvfb-run','-n','881','wine',W,'-m',r'Z:'+model.replace('/','\\'),'--host','127.0.0.1','--port','18571','-t','2','-nt'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,cwd=os.path.dirname(W))
pcms=[array.array('h',open(f,'rb').read()) for f in sorted(glob.glob('/opt/ace-rig/win/dump2/Ha*.pcm'))]
def clip(k,seed,frac=1):
    r=random.Random(seed*100+k); lead=[r.randint(-60,60) for _ in range(r.randrange(4000,9600))]; tail=[r.randint(-60,60) for _ in range(r.randrange(8000,12800))]
    p=pcms[k]; p=p[:int(len(p)*frac)]; return pack((array.array('h',lead)+array.array('h',[max(-32768,min(32767,x+r.randint(-60,60))) for x in p])+array.array('h',tail)).tobytes())
import socket
for _ in range(60):
    try: socket.create_connection(('127.0.0.1',18571),.5).close(); break
    except OSError: time.sleep(.5)
out=[]; end=time.time()+48; k=0
while time.time()<end:
    f=random.choice((1,1,1,.7,.5)); 
    try: t,w=ask(18571,clip(k%30,k//30,f),prompt=P0,audio_ctx=512)
    except Exception as e: out.append((99,k,f,repr(e)[:60])); break
    out.append((round(t,1),k,f,w[:60])); k+=1
print("windows program:",len(out),"asks, slow:",[x for x in out if x[0]>4][:8],"| texts:",sorted({x[3] for x in out})[:12])
subprocess.run(['wineserver','-k'],env=env)
