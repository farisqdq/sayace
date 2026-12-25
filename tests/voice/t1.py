import mod,glob,sys,random,numpy as np,collections
from multiprocessing import Pool
ns=mod.ns; V=ns['VOICE']; look=mod.E.look
files=collections.defaultdict(list)
for f in sorted(glob.glob('crema/*.wav')): files[f.split('/')[1][:4]].append(f)
def norm(v): v=np.array(v); return list(v/np.linalg.norm(v))
def room(b,noise=0.0,rev=False,gain=1.0,seed=0):
    x=np.frombuffer(b,np.int16).astype(np.float32); r=np.random.RandomState(seed)
    if rev:
        n=int(.35*16000); ir=r.randn(n)*np.exp(-np.arange(n)/(.09*16000)); ir[0]=3.; ir/=np.sqrt((ir**2).sum()); x=np.convolve(x,ir)[:len(x)]
    x=x*gain
    if noise: x=x+r.randn(len(x))*noise*np.abs(x).max()
    return np.clip(x,-32767,32767).astype(np.int16).tobytes()
def one(sp):
    out=collections.Counter(); fs=files[sp]; neu=[f for f in fs if '_NEU_' in f]
    rnd=random.Random(int(sp)); others=[f for s in files if s!=sp for f in files[s]]
    short=ns['loud_part'](mod.load(neu[0]))[:25600]  # eight tenths of a second, like "hey Ace"
    def run(tag,sets,fl,**k):
        fl=fl[::3] if len(fl)>12 else fl
        for f in fl:
            V.update(sets); b=room(mod.load(f),seed=hash(f)%999,**k) if k else mod.load(f)
            held=len(ns['loud_part'](b)); got=ns['only_mine'](b,soft=.12 if tag.endswith('(TV)') else 0.0)
            out[tag,'n']+=1; out[tag,'none']+= not got
            g=len(ns['loud_part'](got)) if got else 0
            out[tag,'cut']+= bool(got) and g<0.8*held
    now=look((short*3)[:max(25600,len(short))]); full=look(mod.load(neu[1])); mine=norm(sum(np.array(look(mod.load(f))) for f in neu[2:8]))
    test=[f for f in fs if f not in neu[:8]]; calm=[f for f in test if '_NEU_' in f or '_HAP_' in f]; ang=[f for f in test if '_ANG_' in f or '_SAD_' in f]
    oth=rnd.sample(others,24)
    known={'mine':mine,'now':full,'weak':False}; weak={'mine':None,'now':now,'weak':True}; new={'mine':None,'now':full,'weak':False}
    run('me, known voice, calm',known,calm); run('me, known voice, loud/quiet mood',known,ang)
    run('me, first time, short opener',weak,calm+ang[:10]); run('me, first time, long opener',new,calm+ang[:10])
    run('me, known, far from mic + noise',known,calm+ang[:10],rev=True,noise=.03)
    run('me, new, far from mic + noise',new,calm+ang[:10],rev=True,noise=.03)
    bad=look(mod.load(others[rnd.randrange(len(others))]))
    run('ME AFTER WRONG VOICE LEARNED',{'mine':None,'now':bad,'weak':False},calm+ang[:10])
    run('other person, known voice',known,oth); run('other person, softer (TV)',known,oth); run('me, known, speaking softly (TV)',known,calm); run('other person, short opener',weak,oth)
    return out
if __name__=='__main__':
    with Pool(3) as p: rs=p.map(one,sorted(files)[:15] if len(sys.argv)<2 else sorted(files))
    t=collections.Counter()
    for r in rs: t.update(r)
    for k in dict.fromkeys(a for a,_ in t): print(f"{k:38s} n={t[k,'n']:4d}  ignored {100*t[k,'none']/t[k,'n']:5.1f}%   words cut {100*t[k,'cut']/t[k,'n']:5.1f}%")
