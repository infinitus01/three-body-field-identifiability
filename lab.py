"""R5 black boxes. The input is a desired triangle history, never a field operation."""
import numpy as np
import r4
W=np.pi/.8;K=5.;B=.8;EPS=.12
J=np.array([1,2,0]);L=np.array([2,0,1])
def geom(x,v=None):
    dr=x[...,J,:]-x[...,L,:]; rr=(dr*dr).sum(-1)
    R=rr.mean(-1,keepdims=True);h=rr/R
    if v is None:return R,h
    rr1=2*(dr*(v[...,J,:]-v[...,L,:])).sum(-1)
    return R,h,(rr1-h*rr1.mean(-1,keepdims=True))/R
def feasible(x,s):
    R,h=geom(x)
    assert np.max(abs(R-2.25))<5e-15
    assert np.max(abs(s[:,:,1:].sum(-1)))<3e-15
    endpoints=h[:,None,:]+s[:,:,1:]
    assert endpoints.min()>0 and np.max(np.linalg.norm(endpoints-1,axis=-1))<np.sqrt(1.5)
    assert np.min(1+s[:,:,0])>0
    return float(np.max(np.linalg.norm(endpoints-1,axis=-1)))
def move(x0,spin,tau,seq,n=80):
    # Absolute triangle realization with a fixed edge direction in the rotating frame.
    t=np.linspace(-len(seq)*tau,0,len(seq)*n+1)
    ix=np.minimum(np.arange(len(t))//n,len(seq)-1)
    g=np.sin(np.pi*(np.arange(len(t))/n-ix))**4
    f=seq[ix]*g[:,None]
    R,h=geom(x0)
    rr=R*(1+f[:,:1])*(h+f[:,1:])
    x=np.zeros((len(t),3,2));x[:,1,0]=np.sqrt(rr[:,2])
    x[:,2,0]=(rr[:,2]+rr[:,1]-rr[:,0])/(2*x[:,1,0])
    x[:,2,1]=np.sqrt(rr[:,1]-x[:,2,0]**2)*np.sign(np.linalg.det(x0[1:]-x0[0]))
    x-=x.mean(1,keepdims=True)
    a=spin*t+np.arctan2(*(x0[1]-x0[0])[::-1])
    c=np.cos(a)[:,None];s=np.sin(a)[:,None];u=x[:,:,0];v=x[:,:,1]
    xx=np.stack((u*c-v*s,u*s+v*c),-1)
    assert max(np.max(abs(geom(xx)[1]-h-f[:,1:])),np.max(abs(xx[-1]-x0)))<4e-15
    return t,xx
Z,A=np.polynomial.legendre.leggauss(32);U=(Z+1)/2;A*=.5
G=np.sin(np.pi*U)**4;DG=4*np.pi*np.sin(np.pi*U)**3*np.cos(np.pi*U)
def prepare(kind,tau,strokes,eps=EPS):
    # Convolution on each prescribed pulse, including both derivative components.
    # At rest at the beginning, no state replacement at the release.
    n,k=strokes.shape[:2];dim=1 if kind=='single' else 3
    q=np.zeros((n,dim));p=np.zeros_like(q)
    for j in range(k):
        t=tau[:,None]*(k-j-U)
        f=strokes[:,j,:1]
        if kind=='single' or kind=='strict' or kind=='local':
            q+=W*((np.sin(W*t)@(A*G))*tau)[:,None]*f
            p+=W**2*((np.cos(W*t)@(A*G))*tau)[:,None]*f
        else:raise ValueError(kind)
        if kind=='local':
            nu=np.sqrt(W**2+K)
            l=strokes[:,j,1:]
            q+=(W**2*eps/nu)*(np.sin(nu*t)@(A*DG))[:,None]*l
            p+=W**2*eps*(np.cos(nu*t)@(A*DG))[:,None]*l
    return q,p
def deriv(kind,st,m,eps):
    x,v,q,p=st
    if kind!='local':return r4.derivatives(st,m,'wave' if kind=='single' else 'layers',W,B)
    u,w,p,g=r4.derivatives(st,m,'layers',W,B)
    dh=geom(x,v)[2]
    return u,w,p,g+(W**2*eps)*dh
def fly(kind,x,v,m,q,p,t,eps=EPS,dt=.002,save=False):
    if kind!='local' and not save:return r4.evolve('wave' if kind=='single' else 'layers',x,v,m,q,p,t,step=dt)
    st=(x,v,q,p);d=[];states=[]
    def f(z):return deriv(kind,z,m,eps)
    def add(y,k,h):return tuple(v+h*a for v,a in zip(y,k))
    for j,tt in enumerate(t):
        d.append(np.sort(np.linalg.norm(r4.edges(st[0]),axis=-1),axis=-1))
        if save:states.append(st)
        if j==len(t)-1:break
        step=t[j+1]-tt;count=int(np.ceil(step/dt-1e-9));h=step/count
        for _ in range(count):
            a=f(st);b=f(add(st,a,h/2));c=f(add(st,b,h/2));e=f(add(st,c,h))
            st=tuple(y+(h/6)*(k+2*l+2*j0+z) for y,k,l,j0,z in zip(st,a,b,c,e))
    d=np.stack(d,axis=1)
    if save:return d,[np.stack(a,axis=1) for a in zip(*states)]
    return d
def run(kind,anchor,tau,strokes,t,eps=EPS,dt=.002,save=False):
    x,v,m=anchor[:3]
    feasible(x,strokes)
    q,p=prepare(kind,tau,strokes,eps)
    a=deriv(kind,(x,v,q,p),m,eps)[1]
    r=fly(kind,x,v,m,q,p,t,eps,dt,save)
    if save:d,states=r
    else:d=r;states=None
    if not (np.all(np.isfinite(d)) and d.min()>.25):raise ValueError('near encounter')
    return d,q,p,a,states
def oracle(kind,anchor):
    def query(tau,strokes,t):
        a=[np.repeat(z[:1],len(tau),axis=0) for z in anchor]
        return run(kind,a,tau,strokes,t)[0]
    return query
