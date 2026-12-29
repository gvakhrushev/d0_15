"""Direct check of primary phi grid in pdg_density, using separate code and fixed seed.
The reference frequencies are properties of illustrative controls, not physical p-values."""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import numpy as np,json,math,runpy,contextlib,io
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):p=runpy.run_path(str(Path(__file__).with_name('pdg_control.py')))
m=np.array([p['masses'][i] for i in p['fixed']])
grid=np.unique([2.**n*p['phi']**k*c for c in p['fib'] for k in range(-16,17) for n in range(-16,17)])
rng=np.random.default_rng(729)
ref=json.loads(Path(__file__).with_name('pdg_density.json').read_text())['phi']
for mode in ['octaves','whole','common_scale']:
 n1=n2=0
 for _ in range(50):
  if mode=='octaves':sample=np.exp2(np.floor(np.log2(m))+rng.random((4096,12)))
  if mode=='whole':sample=np.exp2(rng.uniform(-1,math.log2(200000),(4096,12)))
  if mode=='common_scale':sample=m*np.exp2(rng.uniform(-.5,.5,(4096,1)))
  j=grid.searchsorted(sample)
  a,b=grid[j-1],grid[j]
  fitted=np.where(sample**2<=a*b,a,b)
  error=np.abs(fitted/sample-1.)
  n1+=np.count_nonzero(np.median(error,axis=1)<=ref['observed_median'])
  n2+=np.count_nonzero(error.max(axis=1)<=ref['observed_max'])
 N=4096*50
 for key,observed in [('median_le',n1/N),('max_le',n2/N)]:
  theory=ref[mode][key]
  low,high=theory if isinstance(theory,list) else (theory,theory)
  assert low-.005<observed<high+.005
  print(mode,key,observed,N)
