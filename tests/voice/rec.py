# the recorder's own decisions, run on a pretend clock over real speech: into how many pieces is one sentence cut?
import re,sys,json,types,collections,numpy as np,queue,wave,os
SRC=sys.argv[1]; tag=sys.argv[2]; bump=len(sys.argv)>3
src=open(SRC,encoding='utf-8').read(); a=src.index('def record_voice('); b=src.index('\ndef hear(path)',a); code=src[a:b]
clock=[1000.0]
class T:
    time=staticmethod(lambda:clock[0])
    @staticmethod
    def sleep(s): clock[0]+=s
class Stop(Exception): pass
def run(x):
    clock[0]=1000.0; lv=[int(np.abs(x[i:i+800]).max())//256 for i in range(0,len(x),800)]
    pieces=[]; start=[0]
    def level():
        i=int(round((clock[0]-1000)/.05))-1
        if i>=len(lv)+60: raise Stop
        return lv[i] if 0<=i<len(lv) else lv[-1]
    class Mci:
        argtypes=None
        def __call__(s,cmd,reply,n,h):
            if cmd.startswith('status'): reply.value=str(level())
            return 0
    ct=types.SimpleNamespace(windll=types.SimpleNamespace(winmm=types.SimpleNamespace(mciSendStringW=Mci())),create_unicode_buffer=lambda n:types.SimpleNamespace(value=''))
    class P:
        def __init__(s,*a): pass
        def __truediv__(s,o): return s
        def mkdir(s,**k): pass
        def exists(s): return True
        def stat(s): return types.SimpleNamespace(st_size=99999)
    ev=lambda v=False:types.SimpleNamespace(is_set=lambda:v,set=lambda:None,clear=lambda:None)
    CALL={'on':True,'parts':''}; EAR={'louds':collections.deque(maxlen=120),'floor':None,'level':0.0,'loud_at':0.0,'voice':None,'peak':0,'barge':False,'top':0,'keyed':False}
    trims=[]
    ns=dict(time=T,ctypes=ct,wintypes=types.SimpleNamespace(LPCWSTR=0,LPWSTR=0,UINT=0,HANDLE=0),DATA_DIR=P(),options={'pause':2.5},voice_stop=ev(),voice_hold=ev(),CALL=CALL,EAR=EAR,ace_talking=lambda:False,over_echo=lambda *a:False,barge_in=lambda:0,events=queue.Queue(),collections=collections,trim_wav=lambda p,s,e:trims.append((s,e)),wav_peak=lambda p:9999)
    exec(code,ns)
    try:
        while True:
            t0=clock[0]-1000
            p=ns['record_voice'](limit=40,patience=30,need_speech=True,name='sa_ear1',stopped=lambda:False,pause=0.7,ear=EAR)
            if p: s,e=trims[-1]; pieces.append((round(t0+s,2),round(t0+e,2))); CALL['parts']='x'
    except Stop: pass
    return pieces
if __name__=='__main__':
    J=json.load(open('u.json')); tot=collections.Counter(); lost=0; speech=0
    for k,ref,dur in J:
        with wave.open(f'u/{k:02d}_{tag}.wav') as w: x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
        q=np.random.RandomState(k).randn(16000*2)*np.abs(x).max()*.004
        lead=q[:12800].copy()
        if bump: lead[9000:9400]+=np.random.RandomState(k).randn(400)*9000
        z=np.concatenate([lead,x,q]); p=run(z); tot[len(p)]+=1
        lv=np.array([np.abs(x[i:i+800]).max() for i in range(0,len(x),800)]); on=np.where(lv>.1*lv.max())[0]*.05+.8
        c=sum(any(s<=t<=e for s,e in p) for t in on); lost+=len(on)-c; speech+=len(on)
    n=len(J); print(f"{os.path.basename(SRC):18s} {tag:5s} {'key click first' if bump else '':16s} pieces per sentence {sum(k*v for k,v in tot.items())/n:.2f}  whole {100*tot[1]/n:.0f}%  not heard at all {100*tot[0]/n:.0f}%  speech lost {100*lost/speech:.1f}%")
