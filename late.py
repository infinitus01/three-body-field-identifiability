"""Post hoc noise comparison on identical synthetic readings; no additional intervention."""
from confirm import *
def go(path):
    spec=load(path/'holdout_plan.json');rows=load(path/'holdout.json')['rows']
    rng=np.random.default_rng(spec['noise_seed']);results=[]
    for level in spec['noise']:
        early=[];late=[]
        for row in rows:
            n=spec['n_noise'];dt=row['step'];e=[];f=[]
            for key in ['size','shape']:
                d=np.array(row[key]['d'])
                obs=d[None]+level*rng.normal(size=(n,)+d.shape)
                obs[:,:,:,0]=d[None,:,:,0]
                y=s.metrics(obs.reshape(n*9,2,len(s.T),3))[0].reshape(n,9,3)
                e.append(fit(y,dt))
                yy=obs[:,:,0,-1]**2-obs[:,:,1,-1]**2
                f.append(fit(yy,dt))
            for v,dest in [(e,early),(f,late)]:dest.extend(abs(v[1]**2-v[0]**2-row['k']))
        def stats0(a):
            a=np.array(a);finite=np.isfinite(a)
            return dict(median=float(np.median(a[finite])) if finite.any() else None,
              n=len(a),invalid=int((~finite).sum()),ok=int((a<.01).sum()))
        results.append(dict(level=level,early=stats0(early),late=stats0(late)))
    for r,b in zip(results,load(path/'holdout.json')['summary']['noise']):
        assert b['within_01']==r['early']['ok'] and b['median']==r['early']['median']
    print(results)
    dump(path/'late.json',results)
if __name__=='__main__':go(Path(sys.argv[1]))
