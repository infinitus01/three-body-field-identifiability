import numpy as np,json,scout,lab,r4,sys
from pathlib import Path
def dump(f,z):Path(f).write_text(json.dumps(z,separators=(',',':'),allow_nan=False)+'\n')
def run(path):
    path.mkdir(exist_ok=True,parents=True)
    a=r4.start(1,4182);results={}
    for kind in ['single','strict','local']:
        z=scout.search(lab.oracle(kind,a))
        print(kind,{k:v for k,v in z.items() if k!='trace'},flush=True)
        results[kind]=z
    dump(path/'search.json',results)
if __name__=='__main__': run(Path(sys.argv[1]))
