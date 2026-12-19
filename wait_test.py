"""Secondary diagnostic devised after the duration heuristic failed.
Only prescribed star histories + free releases are available to infer().
The hold is a global rigid rotation: s=dh/dt=0 for the whole hold.
"""
from main import *
from scipy.integrate import solve_ivp
import verify_ind as vi
def infer(read,ms,st,step):
    # Two opposite one-channel histories, followed by 9 distinct waits
    D=read(ms,st,step*np.arange(9))
    y=s.metrics(D)[0]  # observed differences in initial squared-length curvature
    mid=y[1:-1];ends=y[2:]+y[:-2]
    res=dict(y=y.tolist(),amplitude=float(abs(y).max()),d=D.tolist(),delta=step,omega=None)
    if res['amplitude']<1e-6:return res
    c=float((mid*ends).sum()/(2*(mid*mid).sum()))
    res.update(c=c,residual=float(np.linalg.norm(ends-2*c*mid)/np.linalg.norm(mid)))
    if abs(c)<1:res['omega']=float(np.arccos(c)/step)
    return res
def labread(kind,k,anchor,seqs,errs):
    def read(ms,st,waits):
        strokes=np.stack((st,-st));n=2*len(waits)
        x,v,m=[np.repeat(z,n,0) for z in anchor[:3]]
        # Prepare past by the same star controls. No writes during or after the hold.
        nu=np.sqrt(l.W**2+k)
        old=l.K;l.K=k
        try:q,p=l.prepare(kind,np.full(2,ms),strokes)
        finally:l.K=old
        zs=np.repeat(waits,2)[:,None];qh=0.;ph=0.
        for f,Q,P in [(l.W,q.mean(1,keepdims=True),p.mean(1,keepdims=True)),
            (nu,q-q.mean(1,keepdims=True),p-p.mean(1,keepdims=True))]:
            Q=np.tile(Q,(len(waits),1));P=np.tile(P,(len(waits),1))
            qh=qh+np.cos(f*zs)*Q+np.sin(f*zs)/f*P
            ph=ph+np.cos(f*zs)*P-f*np.sin(f*zs)*Q
        orig=l.deriv
        def adjusted(kind,st,m,eps):
            u,w,p,g=orig(kind,st,m,eps)
            if kind=='local':g-=(k-old)*(st[2]-st[2].mean(1,keepdims=True))
            return u,w,p,g
        l.deriv=adjusted
        try:d=l.fly(kind,x,v,m,qh,ph,s.T)
        finally:l.deriv=orig
        # Separate DOP853 readout, using independently propagated preparation,
        # hold and release. Check every row before accepting.
        for j in range(n):
            eps=l.EPS if kind=='local' else 0.
            row=dict(kind=kind,omega=l.W,beta=l.B,eps=eps,coupling=k,
                     tau=ms,strokes=strokes[j%2],x=x[j],v=v[j],m=m[j],t=s.T)
            z,w2,eps,c=vi.prepare(row)
            def rhs(t,z):
                half=len(z)//2
                return list(z[half:])+vi.field_rhs(z[:half],0.,[0.]*half,w2,eps,c)
            if waits[j//2]>0:
                sol=solve_ivp(rhs,(0,waits[j//2]),z,**vi.OPTIONS)
                assert sol.success
                z=sol.y[:,-1]
            ref=vi.release(row,z,w2,eps,c)
            errs.append(float(abs(ref-d[j]).max()))
        return d.reshape(len(waits),2,len(s.T),3)
    return read
def run_wait(path):
    a=r4.start(1,4182);z=load(path/'lock.json')
    chosen=dict(tau=z['tau'],word=z['word'])
    cases=[('single',5.,chosen),('strict',5.,chosen),('local',5.,chosen)]+[('local',row['k'],row['winner']) for row in load(path/'couplings.json')]
    tests=[];errs=[]
    for kind,k,w in cases:
        read=labread(kind,k,a,None,errs)
        for dt in [.18,.09]:
            first=infer(read,.43,np.array([[.12,0.,0.,0.]]),dt)
            second=infer(read,w['tau'],s.DIRECTIONS[w['word']],dt)
            f=first['omega'];g=second['omega']
            estimate=g**2-f**2 if g is not None and f is not None else None
            row=dict(kind=kind,k=k,step=dt,omega=f,nu=g,estimate=estimate,word=w['word'],tau=w['tau'],size=first,shape=second)
            print(kind,k,dt,f,g,estimate,flush=True)
            tests.append(row)
    assert max(errs)<1e-8
    dump(path/'wait.json',dict(cases=tests,check_n=len(errs),max_d_error=max(errs)))
    print('Independent wait checks',len(errs),max(errs))
if __name__=='__main__':run_wait(Path(sys.argv[1]))
