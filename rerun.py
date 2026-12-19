"""Fresh numerical replay. Preserves archived results."""
from pathlib import Path
import subprocess,sys,os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('replay')
if p.exists():raise SystemExit('Choose a fresh output directory')
for script in ('main','verify_ind','sweep','wait_test','confirm','late'):
    args=[p/'reference.json',p/'check.json'] if script=='verify_ind' else [p]
    subprocess.run([sys.executable,'-B',script+'.py',*args],check=True)
print('Numerical replay complete.')
