from t1 import *
def dist(sp):
    fs=files[sp]; neu=[f for f in fs if '_NEU_' in f]; rnd=random.Random(int(sp)); others=[f for s in files if s!=sp for f in files[s]]; out=collections.defaultdict(list); like=ns['voice_likeness']; lp=ns['loud_part']
    short=lp(mod.load(neu[0]))[:25600]
    now=look((short*3)[:max(25600,len(short))]); full=look(mod.load(neu[1])); mine=norm(sum(np.array(look(mod.load(f))) for f in neu[2:8]))
    test=rnd.sample([f for f in fs if f not in neu[:8]],16); oth=rnd.sample(others,24)
    for f in test:
        b=mod.load(f); far=room(b,rev=True,noise=.03,seed=1)
        for n,x in(('near',b),('far',far)):
            h=lp(x)
            for d,m in(('whole',10**9),('.8s',25600)):
                y=h[:m]; y=y if len(y)>=25600 else (y*4)[:25600]; v=look(y)
                out['me',n,d,'short opener'].append(like(now,v)); out['me',n,d,'known'].append(max(like(mine,v),like(full,v)))
    for f in oth:
        h=lp(mod.load(f))
        for d,m in(('whole',10**9),('.8s',25600)):
            y=h[:m]; y=y if len(y)>=25600 else (y*4)[:25600]; v=look(y)
            out['other','near',d,'short opener'].append(like(now,v)); out['other','near',d,'known'].append(max(like(mine,v),like(full,v)))
    return dict(out)
if __name__=='__main__':
    with Pool(3) as p: rs=p.map(dist,sorted(files))
    t=collections.defaultdict(list)
    for r in rs:
        for k,v in r.items(): t[k]+=v
    print('likeness percentiles 1 2 5 10 25 50 75 90 95')
    for k in sorted(t): print(f"{' '.join(k):34s}",' '.join(f'{x:5.2f}' for x in np.percentile(t[k],[1,2,5,10,25,50,75,90,95])),len(t[k]))
