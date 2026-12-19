"""Secondary analyses. No field ports. All new probes move only stars."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from main import *
from multiprocessing import get_context
def sweep(k):
    # Reassign transverse coupling in both stages of the modified law only.
    old=l.K;orig=l.deriv
    def alternate(kind,st,m,eps):
        x,v,q,p=st
        u,w,p,g=orig(kind,st,m,eps)
        assert kind=='local'
        return u,w,p,g-(k-old)*(q-q.mean(1,keepdims=True))
    l.K=k;l.deriv=alternate
    try:
        a=r4.start(1,4182)
        tr=s.search(l.oracle('local',a));z=tr['winner']
        res=dict(k=k,winner=z,n=tr['trials'],true_tau=np.pi/np.sqrt(k+l.W**2),trace=tr['trace'])
        if z:
            ms=z['tau'];word=z['word']
            init=r4.start(1,4182);a=[np.repeat(z,2,axis=0) for z in init]
            st=s.DIRECTIONS[word]
            d,q,p,acc,_=l.run('local',a,np.array([ms,ms]),np.stack((st,s.mirror(st))),T)
            res.update(estimated=(np.pi/ms)**2-(np.pi/.8)**2,acc_gap=float(abs(acc[0]-acc[1]).max()),signal=float(abs(d[0]-d[1]).max()))
        return res
    finally:l.K=old;l.deriv=orig
def amplitudes(path):
    lock=load(path/'lock.json');seq=np.array(lock['strokes'])
    a=r4.start(96,SEED);an=[np.repeat(z,2,0) for z in a]
    tau=np.full(192,lock['tau']);st=np.tile(np.stack([seq,s.mirror(seq)]),(96,1,1))
    out=[]
    for eps in [0.,1e-6,1e-5,2e-5,1e-4,.001,.01,.12]:
        d,q,p,acc,_=l.run('local',an,tau,st,T,eps=eps)
        out.append(dict(eps=eps,**stats(abs(d[::2]-d[1::2]).max((1,2)))))
    print('sensitivity',out,flush=True)
    dump(path/'sensitivity.json',out)
def rank(path):
    # Reuse temporal pattern, exercise its orthogonal shape direction.
    lock=load(path/'lock.json');idx=np.array(lock['word'])
    axes=np.stack([s.DIRECTIONS[idx],s.DIRECTIONS[(idx+6)%24]])
    an=[np.repeat(z,4,0) for z in r4.start(1,4182)]
    tau=np.full(4,lock['tau']);sides=np.stack((axes[0],-axes[0],axes[1],-axes[1]))
    z=[]
    for k in KINDS:
        for mag in (.28,.028,.0028,.00028):
            st=sides*(mag/s.MAG)
            d,q,p,acc,_=l.run(k,an,tau,st,T)
            response=(d[::2]-d[1::2])/(2*mag)
            mat=response[:,30].T
            z.append(dict(kind=k,length=mag,sv=np.linalg.svd(mat,compute_uv=False).tolist(),
                     matrix=mat.tolist(),strokes=st.tolist(),d=d.tolist(),time=float(T[30])))
    dump(path/'rank.json',z)
    print('singular values',[(u['length'],u['sv']) for u in z if u['kind']=='local'])
def go(path):
    with get_context('spawn').Pool(3) as pool:
        future=pool.map_async(sweep,[0.,1.7,3.6,7.2,10.,14.])
        amplitudes(path);rank(path)
        out=future.get()
    print('sweep',[{k:v for k,v in row.items() if k not in ['trace','winner']} for row in out])
    dump(path/'couplings.json',out)
if __name__=='__main__':go(Path(sys.argv[1]))
