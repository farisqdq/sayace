# the voice functions of Ace, run here with real recordings
import re,sys,types,time,json,math,base64,zlib,collections,threading,wave,io,os,numpy as np,onnxruntime as ort
SRC=os.environ.get('SRC','/home/user/sayace/screen_answer.pyw')
src=open(SRC,encoding='utf-8').read()
def grab(a,b): i=src.index(a); return src[i:src.index(b,i)]
ns={'collections':collections,'threading':threading,'time':time,'math':math,'json':json,'re':re,'wave':wave,'options':{'my_voice':True},
    'log_error':lambda w:(_ for _ in ()).throw(RuntimeError(w)),'_sealed':lambda a,b:a,'EAR':{'voice':None}}
exec(re.search(r'^VOICE = .*$',src,re.M).group(0),ns)
exec(re.search(r'^VOICE_TONES = .*?(?=^\S)',src,re.M|re.S).group(0),ns)
exec(grab('def voice_likeness','def voice_engine'),ns); exec(grab('def voice_learn','def wav_sound'),ns)
class F:
    def write_bytes(s,b): pass
ns['VOICE_FILE']=F()
so=ort.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1
vm=re.search(r'^VOICE_MODEL = \((.*?)\)$',src,re.M|re.S).group(0); exec(vm,ns)
mp='/root/wp/drive_c/users/root/AppData/Local/ScreenAnswer/speech/'+ns['VOICE_MODEL'][3]
class Eng:
    def __init__(s):
        s.t=ort.InferenceSession(zlib.decompress(base64.b64decode(ns['VOICE_TONES'])),so,providers=['CPUExecutionProvider'])
        s.m=ort.InferenceSession(mp,so,providers=['CPUExecutionProvider'])
        s.w=np.array([(0.5-0.5*math.cos(2*math.pi*i/399))**0.85 if i<400 else 0. for i in range(512)],np.float32)
        mel=lambda h:1127*math.log(1+h/700); low,step=mel(20),(mel(8000)-mel(20))/81; b=[]
        for l in range(257):
            at=(mel(l*16000/512)-low)/step; b+=[max(0.,min(at-k,k+2-at)) if l<256 else 0. for k in range(80)]
        s.b=np.array(b,np.float32).reshape(257,80)
    def look(s,sound):
        x=np.frombuffer(sound[:len(sound)//2*2],np.int16).astype(np.float32)[None]
        f=s.t.run(['feats'],{'wave':x,'window':s.w,'mel':s.b})[0].reshape(1,-1,80)
        e=s.m.run(['embs'],{'feats':f})[0].ravel(); e=e/(np.linalg.norm(e) or 1); return [float(v) for v in e]
E=Eng(); ns['voice_engine']=lambda:E
def load(p):
    with wave.open(p) as w: return w.readframes(w.getnframes())
