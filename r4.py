"""Dimensionless three-body laboratory. A query delivers sorted lengths only.
Pulse response is analytic. The hidden state is never patched at release
except in the explicit erase control. tau is on a 0.001 time grid.
"""
import numpy as np
PERIOD_HALF=800
BETA=.8
AMP=.26
KINDS=('instant','wave','erase','uniform','layers')
I=np.array([0,0,1]);J=np.array([1,2,2])
def edges(x):return x[...,I,:]-x[...,J,:]
def size(x):return np.sum(edges(x)**2,axis=-1).mean(axis=-1)
def start(n,seed):
    rng=np.random.default_rng(seed);out=[]
    while len(out)<n:
        x=rng.normal(size=(3,2))
        x-=x.mean(0);x*=np.sqrt(2.25/size(x))
        if size(x)!=2.25:continue  # select representable anchors, do not adjust a force
        d=np.sort(np.linalg.norm(edges(x),axis=-1))
        if d[0]<1.17 or min(np.diff(d))<.065:continue
        spin=rng.choice([-1.,1.])*rng.uniform(.57,1.02)
        v=spin*np.stack([-x[:,1],x[:,0]],axis=-1)
        m=rng.uniform(.59,1.08,3)
        out.append((x,v,m,spin))
    return [np.stack(z) for z in zip(*out)]
def pulse_state(ms,signs,half=PERIOD_HALF,amp=AMP):
    # exact range reduction in integer ticks; sin(k*pi) represented exactly.
    ms=np.asarray(ms,dtype=int);signs=np.array(signs,float)
    w=np.pi*1000/half
    k=(ms+half//2)//half
    residual=ms-k*half
    sn=(-1.)**k*np.sin(np.pi*residual/half)
    cs=(-1.)**k*np.cos(np.pi*residual/half)
    nu=2*np.pi/(ms*.001)
    # q' gain sum for the two harmonics in sin^3(2pi u).
    gain=sum(b*w*w*(l*nu)/(w*w-(l*nu)**2) for b,l in ((.75,1),(-.25,3)))
    q=np.zeros_like(nu);p=np.zeros_like(nu)
    for sign in signs.T:
        q,p=(cs*q+sn*p/w-sign*amp*gain*sn/w,
             cs*p-w*sn*q+sign*amp*gain*(1-cs))
    return q,p
def initial(kind,ms,signs,half=PERIOD_HALF,amp=AMP):
    if kind=='instant':
        q=np.zeros(len(ms));p=q.copy()
    else:
        q,p=pulse_state(ms,signs,half,amp)
        if kind=='erase':q*=0;p*=0
    count=3 if kind=='layers' else 1
    return np.repeat(q[:,None],count,1),np.repeat(p[:,None],count,1)
def derivatives(state,m,kind,w,beta):
    x,v,q,p=state
    delta=x[:,None,:,:]-x[:,:,None,:]
    r2=(delta*delta).sum(-1)+np.eye(3)
    a=(delta*(m[:,None,:]*r2**(-1.5))[...,None]).sum(2)
    s=(size(x)/2.25-1)[:,None]
    y=s if kind=='instant' else q
    if kind=='uniform':a+=beta*y[...,None]*np.array([1.,-.4])
    else:a-=beta*y[...,None]*(x-x.mean(axis=1,keepdims=True))
    g=w*w*(s-q)
    if kind=='layers':g-=5.*(q-q.mean(1,keepdims=True))
    if kind=='instant':g=np.zeros_like(q)
    return v,a,p,g
def evolve(kind,x,v,m,q,p,t,half=PERIOD_HALF,beta=BETA,step=.002,states=False):
    w=np.pi*1000/half
    st=(x,v,q,p);f=lambda z:derivatives(z,m,kind,w,beta)
    def bump(a,b,h):return tuple(x+h*y for x,y in zip(a,b))
    rec=[];xs=[];hs=[]
    for j,tt in enumerate(t):
        rec.append(np.sort(np.linalg.norm(edges(st[0]),axis=-1),axis=-1))
        if states:
            xs.append(st[0]);hs.append(st[2] if kind!='instant' else (size(st[0])/2.25-1)[:,None])
        if j+1==len(t):break
        dt=t[j+1]-tt
        k=int(np.ceil(dt/step-1.e-9))
        h=dt/k
        for _ in range(k):
            a=f(st);b=f(bump(st,a,h*.5));c=f(bump(st,b,h*.5));d=f(bump(st,c,h))
            st=tuple(z+(h/6)*(i+2*j0+2*k0+l) for z,i,j0,k0,l in zip(st,a,b,c,d))
    dist=np.stack(rec,axis=1)
    if states:return dist,np.stack(xs,axis=1),np.stack(hs,axis=1)
    return dist
def instrument(kind,anchor,half=PERIOD_HALF):
    def query(ms,signs,t):
        q,p=initial(kind,ms,signs,half)
        x,v,m=[np.repeat(a[:1],len(ms),axis=0) for a in anchor[:3]]
        return evolve(kind,x,v,m,q,p,t,half)
    return query
