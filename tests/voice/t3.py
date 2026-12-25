from t1 import *
def dist(sp):
    fs=files[sp]; neu=[f for f in fs if '_NEU_' in f]; rnd=random.Random(int(sp)); others=[f for s in files if s!=sp for f in files[s]]; out=collections.defaultdict(list); like=ns['voice_likeness']; lp=ns['loud_part']
    now=look(lp(mod.load(neu[1]))+lp(mod.load(neu[2]))); nowf=look(room(lp(mod.load(neu[1]))+lp(mod.load(neu[2])),rev=True,noise=.02,seed=3))
    test=[f for f in fs if f not in neu[:8]]
    for mood in('NEU','HAP','SAD','ANG'):
        for f in [f for f in test if f'_{mood}_' in f][:6]:
            b=mod.load(f); out['me near '+mood].append(like(now,look(lp(b)))); out['me far room, opener there too '+mood].append(like(nowf,look(lp(room(b,rev=True,noise=.02,seed=4)))))
    for f in rnd.sample(others,24): b=mod.load(f); out['other near'].append(like(now,look(lp(b)))); out['other far'].append(like(nowf,look(lp(room(b,rev=True,noise=.02,seed=4)))))
    return dict(out)
if __name__=='__main__':
    with Pool(3) as p: rs=p.map(dist,sorted(files))
    t=collections.defaultdict(list)
    for r in rs:
        for k,v in r.items(): t[k]+=v
    print('percentiles 1 2 5 10 25 50 75 90 95 99')
    for k in sorted(t): print(f"{k:40s}",' '.join(f'{x:5.2f}' for x in np.percentile(t[k],[1,2,5,10,25,50,75,90,95,99])),len(t[k]))
