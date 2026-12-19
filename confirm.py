"""Freeze a single protocol, test 32 fresh strengths and new anchors, then perturb the readout."""
from wait_test import *
def fit(y,dt):
    mid=y[:,1:-1,:];end=y[:,2:,:]+y[:,:-2,:]
    c=(mid*end).sum((1,2))/(2*(mid*mid).sum((1,2)))
    return np.arccos(np.where(abs(c)<1,c,np.nan))/dt
def noisy(row,rng,level,n):
    out=[]
    for key in ['size','shape']:
        d=np.array(row[key]['d'])
        obs=d[None]+level*rng.normal(size=(n,)+d.shape)
        obs[:,:,:,0]=d[None,:,:,0]
        r=s.metrics(obs.reshape(n*9,2,len(s.T),3))[0].reshape(n,9,3)
        out.append(fit(r,row['step']))
    return out[1]**2-out[0]**2
def confirm(path):
    lock=load(path/'lock.json')
    spec=dict(files={k:sha(BASE/k) for k in ['wait_test.py','sweep.py','confirm.py','scout.py','lab.py']},
              hashes={k:sha(path/k) for k in ['lock.json','wait.json','plan.json']},n=32,k_seed=2500771,
              shapes_seed=20261501,range_K=[0.,14.],step=.18,K_tolerance=1e-5,
              noise=[1e-12,1e-10,1e-8,1e-6,1e-4],n_noise=32,noise_seed=55823)
    dump(path/'holdout_plan.json',spec)
    k_values=np.random.default_rng(spec['k_seed']).uniform(*spec['range_K'],size=spec['n'])
    a=r4.start(spec['n'],spec['shapes_seed']);errs=[];rows=[]
    for i,k in enumerate(k_values):
        read=labread('local',float(k),[z[i:i+1] for z in a],None,errs)
        z=infer(read,.43,np.array([[.12,0.,0.,0.]]),spec['step'])
        g=infer(read,lock['tau'],np.array(lock['strokes']),spec['step'])
        est=None if z['omega'] is None or g['omega'] is None else g['omega']**2-z['omega']**2
        rows.append(dict(k=float(k),step=spec['step'],estimate=est,size=z,shape=g))
    err=np.array([np.inf if r['estimate'] is None else abs(r['estimate']-r['k']) for r in rows])
    assert len(errs)==spec['n']*36 and max(errs)<1.e-8
    rng=np.random.default_rng(spec['noise_seed']);noise=[]
    for level in spec['noise']:
        delta=np.concatenate([abs(noisy(row,rng,level,spec['n_noise'])-row['k']) for row in rows])
        finite=delta[np.isfinite(delta)]
        noise.append(dict(level=level,n=len(delta),invalid=int(len(delta)-len(finite)),
                       median=float(np.median(finite)) if len(finite) else None,within_01=int((delta<.01).sum())))
    summ=dict(hits=int((err<spec['K_tolerance']).sum()),n=len(err),median=float(np.median(err)),
              max_error=float(err.max()),dop853_n=len(errs),dop853_peak=max(errs),noise=noise)
    print(summ)
    dump(path/'holdout.json',dict(summary=summ,rows=rows))
if __name__=='__main__':confirm(Path(sys.argv[1]))
