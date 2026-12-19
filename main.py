"""Replayable star-only experiments. Exercise strict R4 first, then a modified law."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import hashlib,json,sys
import numpy as np
import lab as l,scout as s,r4,pilot
from pilot import dump
BASE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
KINDS=('single','strict','local')
T=np.arange(66)*.01
SEED=515002
def stats(a):
    return dict(n=len(a),lo=float(a.min()),median=float(np.median(a)),hi=float(a.max()),hits=int((a>s.FLOOR).sum()))
def release(log,tag,kind,anchor,ms,strokes,t=T,record=None,**kw):
    d,q,p,a,saved=l.run(kind,anchor,ms,strokes,t,**kw)
    assert len(d)==len(anchor[0])==len(ms)
    if log is not None:
        for i in range(len(d) if record is None else record):
            log.append(dict(test=tag,kind=kind,tau=float(ms[i]),strokes=strokes[i].tolist(),
                  omega=l.W,beta=l.B,eps=kw.get('eps',l.EPS) if kind=='local' else 0.,coupling=l.K,
                  x=anchor[0][i].tolist(),v=anchor[1][i].tolist(),m=anchor[2][i].tolist(),
                  t=t.tolist(),d=d[i].tolist(),q=np.broadcast_to(q[i],(3,)).tolist(),p=np.broadcast_to(p[i],(3,)).tolist()))
    return d,q,p,a,saved
def stress(path,log,n=512):
    # Arbitrary shape AND scale. Neither world is confined to a quiescent average field here.
    rng=np.random.default_rng(551911)
    a=r4.start(n,515001);ms=rng.uniform(.27,1.4,n)
    u=s.basis(rng.uniform(0,2*np.pi,(n,4)))*rng.uniform(.15,1,(n,4,1))
    u[:,:,0]=rng.uniform(-.21,.21,(n,4))
    A=release(log,'stress','single',a,ms,u,save=True,record=24)
    B=release(log,'stress','strict',a,ms,u,save=True,record=24)
    g=abs(A[0]-B[0]).max(axis=(1,2))
    result=dict(seed=551911,anchor=515001,n=n,gap=stats(g),min_distance=float(A[0].min()),
                max_abs_q=float(abs(A[4][2]).max()),max_layer_diff=float(np.ptp(B[4][2],axis=-1).max()),
                max_xy_gap=float(abs(A[4][0]-B[4][0]).max()),release_a_gap=float(abs(A[3]-B[3]).max()),
                tau=ms.tolist(),strokes=u.tolist(),peak=g.tolist())
    assert g.max()<1e-10
    dump(path/'stress.json',result);print('mixed',result['gap'],result['max_abs_q'],flush=True)
def animation(path,ms,word):
    anchor=r4.start(1,4182)
    seq=s.DIRECTIONS[word]
    t=np.linspace(0,.65,196);past,xx=l.move(anchor[0][0],anchor[3][0],ms,seq,90)
    r=dict(past_t=past.tolist(),past=xx.tolist(),t=t.tolist(),tau=ms,eps=l.EPS,word=word,strokes=seq.tolist())
    y={};err={}
    for k in KINDS:
        y[k],q,p,a,st=l.run(k,anchor,np.array([ms]),seq[None],t,save=True,dt=.001)
        r[k]=st[0][0].tolist()
        if k=='single':a0=a
        err[k]=float(abs(a-a0).max())
        r[k+'_gap']=abs(y[k]-y['single']).max(2)[0].tolist()
    r['acceleration_gaps']=err
    assert max(err.values())<1e-8
    dump(path/'movie.json',r);print('movie',err,max(r['local_gap']),flush=True)
def test(path,log,ms,word,n=96):
    a=r4.start(n,SEED);an=[np.repeat(z,2,0) for z in a]
    tau=np.full(2*n,ms);seq=s.DIRECTIONS[word]
    raw=np.stack([seq,s.mirror(seq)])
    u=np.tile(raw,(n,1,1));res={};stored={}
    for k in KINDS:
        d,q,p,acc,_=release(log,'selected',k,an,tau,u)
        if k=='single':baseline=d;ref=acc
        g=abs(d[::2]-d[1::2]).max(2)
        cross=abs(d[::2]-baseline[::2]).max(2);da=abs(acc-ref).max()
        res[k]=dict(own=stats(g.max(1)),against_single=stats(cross.max(1)),q=q[0].tolist(),
               p=p[0].tolist(),accel_vs_single=float(da),accel_pair=float(abs(acc[::2]-acc[1::2]).max()),
               min_distance=float(d.min()),peak=g.max(1).tolist(),cross_peak=cross.max(1).tolist(),
               median=np.median(g,axis=0).tolist(),first=d[:2].tolist())
        stored[k]=d
        assert da<1e-8
        print('heldout',k,res[k]['own'],res[k]['against_single'],da,flush=True)
    # Referee-only replay on the exact theoretical period. Do not use for model choice.
    truth=float(np.pi/np.sqrt(l.W**2+l.K))
    d,q,p,acc,_=release(log,'analytic','local',an,np.full(len(u),truth),u,record=4)
    exact=dict(tau=truth,qa=float(abs(q).max()),a_gap=float(abs(acc-ref).max()),
          peak_change=float(abs(d-stored['local']).max()),p=p[0].tolist(),own=stats(abs(d[::2]-d[1::2]).max((1,2))))
    d0=l.run('local',an,tau,u,T,eps=0.)[0]
    # Untouched vs same-world comparison of both mirror histories. Different dynamics
    # can already differ from the single baseline on an unprepared release.
    none=l.run('local',a,tau[::2],np.zeros_like(u[::2]),T)[0]
    zero=stats(abs(none-baseline[::2]).max((1,2)))
    out=dict(seed=SEED,t=T.tolist(),kinds=res,exact=exact,epsilon_zero=float(abs(d0-baseline).max()),
               unprepared_against_single=zero,estimated_K=float((np.pi/ms)**2-(np.pi/.8)**2))
    print('controls',exact,zero,out['estimated_K'],flush=True);dump(path/'test.json',out)
def run(path):
    path.mkdir(parents=True,exist_ok=False)
    assert sha(BASE/'r4.py')=='06945dca2c20c59971d652137d1bc77baef8eca364792a601223358078861df3'
    dump(path/'plan.json',dict(seeds=[4182,515001,SEED],n=96,mixed=512,methods=KINDS,
       stage='Local development lock after pilot. Not an external preregistration.',
       files={f:sha(BASE/f) for f in ['lab.py','r4.py','scout.py','pilot.py','main.py','verify_ind.py']},
       grid=s.GRID.tolist(),directions=s.DIRECTIONS.tolist(),times=s.T.tolist(),gate=s.GATE,floor=s.FLOOR))
    pilot.run(path)
    deck=load(path/'search.json')
    assert not deck['single']['winner'] and not deck['strict']['winner']
    best=deck['local']['winner'];ms=best['tau'];word=best['word']
    dump(path/'lock.json',dict(tau=ms,word=word,strokes=s.DIRECTIONS[word].tolist(),
       pretest={f:sha(path/f) for f in ['plan.json','search.json']}))
    log=[];animation(path,ms,word)
    stress(path,log);test(path,log,ms,word)
    dump(path/'reference.json',log)
    print('independent checks requested',len(log),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
