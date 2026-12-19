import json,sys
from pathlib import Path
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('results')
def read(name):return json.loads((base/(name+'.json')).read_bytes())
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('ThreeBody_R5.html')
w=read('wait')['cases']
W=[{**{k:v[k] for k in ('kind','omega','nu','estimate','step','k')},'size':v['size']['y'],'shape':v['shape']['y']} for v in w if v['step']==.18 and v['kind']!='single']
obj=dict(m=read('movie'),S=read('sensitivity'),W=W)
out.write_text(Path('page.tpl').read_text(encoding='utf8').replace('__R5__',json.dumps(obj,separators=(',',':'),allow_nan=False)),encoding='utf8')
