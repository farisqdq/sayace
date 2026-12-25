import glob,random,soundfile as sf,numpy as np,json,os,wave,re
random.seed(5); os.makedirs('u',exist_ok=True); T={}
for t in glob.glob('libri/**/*.trans.txt',recursive=True):
    for l in open(t): a,b=l.strip().split(' ',1); T[a]=b
sp={}
for f in glob.glob('libri/**/*.flac',recursive=True):
    k=os.path.basename(f)[:-5]
    if os.path.getsize(f)<1000 or k not in T: continue
    try: d=sf.info(f).duration
    except Exception: continue
    if 2.5<d<8: sp.setdefault(k.split('-')[0],[]).append((f,k))
out=[]
for s in sp: out+=random.sample(sp[s],min(2,len(sp[s])))
random.shuffle(out); out=out[:60]; J=[]
for n,(f,k) in enumerate(out):
    x,_=sf.read(f); r=np.random.RandomState(n); 
    n0=int(.35*16000); ir=r.randn(n0)*np.exp(-np.arange(n0)/(.08*16000)); ir[0]=3.5; ir/=np.sqrt((ir**2).sum())
    y=np.convolve(x,ir)[:len(x)]; y=y+r.randn(len(y))*.02*np.abs(y).max(); 
    for tag,z,g in(('near',x,.6),('far',y,.12)):
        z=(z/np.abs(z).max()*g*32767).astype(np.int16)
        with wave.open(f'u/{n:02d}_{tag}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(z.tobytes())
    J.append((n,T[k],len(x)/16000))
json.dump(J,open('u.json','w')); print(len(J),'utterances',len(sp),'speakers',sum(j[2] for j in J)/60,'min')
