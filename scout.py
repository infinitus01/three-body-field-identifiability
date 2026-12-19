"""Proposes star motions from sorted triangle distances only.
No simulator imports. Tests opposite shape preparations at fixed global size.
"""
import numpy as np
from itertools import product
T=np.r_[np.arange(13)*.004,np.arange(6,31)*.01]
GRID=np.linspace(.32,1.20,12)
N=24; MAG=.28; GATE=1e-7; FLOOR=1e-5
def basis(theta):
    a=np.cos(theta)/np.sqrt(2);b=np.sin(theta)/np.sqrt(6)
    return MAG*np.stack([np.zeros_like(a),a+b,-a+b,-2*b],axis=-1)
DIRECTIONS=basis(2*np.pi*np.arange(N)/N)
PATS=np.array([[1,*s] for s in product((-1,1),repeat=3)])
def mirror(st):
    a=st.copy();a[...,1:]*=-1
    return a
def metrics(d):
    dy=d[:,0]**2-d[:,1]**2; t=T[:13]
    weights=np.linalg.pinv((t[:,None]/t[-1])**np.arange(2,9))[0]*2/(t[-1]**2)
    acc=np.einsum('t,ntj->nj',weights,dy[:,:13])
    bend=abs(dy-.5*acc[:,None,:]*T[None,:,None]**2).max((1,2))
    peak=abs(d[:,0]-d[:,1]).max((1,2))
    return acc,bend,peak
def search(query):
    log=[]
    def measure(ts,words,stage):
        st=DIRECTIONS[words];pair=np.stack([st,mirror(st)],1)
        d=query(np.repeat(ts,2),pair.reshape(-1,4,4),T.copy()).reshape(len(ts),2,len(T),3)
        acc,bend,peak=metrics(d)
        log.extend(dict(stage=stage,word=w.tolist(),tau=float(t),acc=a.tolist(),bend=float(b),peak=float(p)) for w,t,a,b,p in zip(words,ts,acc,bend,peak))
        return acc,bend,peak
    # First survey: any shape axis, all orderings along that axis, both polarities.
    words=(np.arange(N//2)[:,None,None]+(PATS[None,:,:]<0)*(N//2)).reshape(-1,4)
    ts=np.tile(GRID,len(words));ws=np.repeat(words,len(GRID),axis=0)
    a,b,g=measure(ts,ws,'survey')
    choices=[]
    for i,w in enumerate(words):
        for j in range(len(GRID)-1):
            l=i*len(GRID)+j;r=l+1
            if np.dot(a[l],a[r])<0 and min(b[l],b[r])>FLOOR:
                k=int(np.argmax(abs(a[l]-a[r])))
                choices.append((float(min(b[l],b[r])),i,j,k,float(a[l,k])))
    pool=sorted(choices,reverse=True)[:6]
    if pool:
        w=np.array([words[i] for _,i,j,k,s in pool]);axis=np.array([k for _,i,j,k,s in pool])
        left=np.array([GRID[j] for _,i,j,k,s in pool]);right=np.array([GRID[j+1] for _,i,j,k,s in pool]);sign=np.array([s for _,i,j,k,s in pool])
        # The arm with the largest local response gives the scalar for each bracket.
        for k in range(30):
            mid=(left+right)/2
            a,b,g=measure(mid,w,'bisect')
            side=a[np.arange(len(pool)),axis]*sign>0
            left=np.where(side,mid,left);right=np.where(side,right,mid)
    def eligible(row):return max(map(abs,row['acc']))<GATE and row['peak']>FLOOR
    def best():
        candidates=[r for r in log if eligible(r)]
        if not candidates:return None
        top=max(r['peak'] for r in candidates)
        return min((r for r in candidates if r['peak']>=top-2e-8),key=lambda r:max(map(abs,r['acc'])))
    initial=best()
    if initial:
        word=np.array(initial['word']);tau=initial['tau']
        for j in range(4):
            variants=np.tile(word,(N,1));variants[:,j]=np.arange(N)
            a,b,g=measure(np.full(N,tau),variants,'slot'+str(j))
            ok=abs(a).max(1)<GATE
            if np.any(ok):word=variants[np.argmax(np.where(ok,g,-1))].copy()
    return dict(trials=len(log),brackets=len(choices),continued=len(pool),winner=best(),
                initial=initial,largest_observed=max(r['peak'] for r in log),trace=log)
