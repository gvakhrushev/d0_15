"""Audit the fixed diagnostic Core13. No operator tuning; not a physical null.
Independently implement the printed rule for 12 PDG masses. Evaluate one-input
uncertainty shifts, every label set keeping gamma and strange fixed, and a
control restricted to the original particle classes. Run from repo root.
"""
from pathlib import Path
import itertools as it, json, math, hashlib
from functools import lru_cache
import numpy as np
import mpmath as mp
if not __debug__:raise ValueError("Do not disable assertions")
mp.mp.dps=65
db=Path("05_EXPERIMENTS/PDG")
manifest=json.loads((db/"pdg_dataset_manifest.json").read_text())
raw=Path(manifest["expected_data_path"]).read_bytes()
assert hashlib.sha256(raw).hexdigest()==manifest["sha256"]
protocol=json.loads((db/"core13_geometry_protocol.json").read_text())
pids=[0]+protocol["legacy_core_pdgids"][1:]
groups=[tuple(protocol['shell_defs'][n]) for n in "ABC"]
assert groups==[(1,2,3,10,11),(4,5,8,9),(2,3,12,13)]
assert pids==[0,5,1,15,24,13,3,4,23,11,2,6,25]
data={}
for row in raw.decode().splitlines():
 if not row.strip() or row.startswith('*'):continue
 for pid in map(int,row[:32].split()):
  if pid in pids:
   data[pid]=tuple(mp.mpf(row[a:b].strip())*1000 for a,b in [(33,51),(52,60),(61,69)])
assert len(data)==12
phi=mp.phi; d=phi-mp.mpf("1.5")
fib=sorted({int(mp.fib(k)) for k in range(1,13)})
grid=sorted((mp.log10(2**n*phi**k*c),abs(n)+abs(k)+rank,abs(n),abs(k),c,n,k)
            for n,k in it.product(range(-16,17),repeat=2) for rank,c in enumerate(fib,1))
from bisect import bisect_left
H0=mp.log10(2**23*(2*mp.pi)**3*phi**(mp.mpf(233)/4)/mp.mpf("0.51099895"))/d
@lru_cache(None)
def rawpoint(pid,shift):
 if not pid:return 0,0,0,0,0
 vals=data[pid]
 m=vals[0]+(vals[shift] if shift else 0)
 log=mp.log10(m)
 t=bisect_left(grid,(log,))
 near=grid[t-6:t+6]
 nearest=min(abs(x[0]-log) for x in near)
 item=min((x for x in near if abs(x[0]-log)-nearest<mp.mpf("1e-54")),key=lambda x:x[1:])
 _,_,v,_,c,n,k=item
 return v,(H0+log/d)%13,n,k,c
def nodes(pid=-1,shift=0):
 rawpts=[rawpoint(x,shift if x==pid else 0) for x in pids]
 ref=rawpts[6][1]
 return [(float(a),float(ref+(b-ref+mp.mpf("6.5"))%13-mp.mpf("6.5"))) for a,b,*_ in rawpts]
def solve(sub):
 # Compute circle in centre-of-mass coordinates using normal equations.
 X=np.asarray(sub)
 avg=X.mean(axis=0);v=X-avg
 vv=(v*v).sum(axis=1);M=2*v.T@v
 assert abs(np.linalg.det(M))>1e-8
 off=np.linalg.solve(M,v.T@vv)
 radius=np.sqrt(vv.mean()+off@off)
 residual=np.linalg.norm(v-off,axis=1)-radius
 return np.array([radius,np.sqrt((residual**2).mean()),max(abs(residual)),np.linalg.cond(M)])
def fit(pts,g):
 return np.array([solve([pts[i-1] for i in sub]) for sub in g])
def ratios(f):
 return np.array([f[0,0]/f[1,0]/float(phi)**2, f[2,0]/f[1,0]/float(phi)**4])
def good(r):return bool(((r>.5)&(r<1.5)).all())
pts=nodes(); orig=fit(pts,groups); R=ratios(orig)
assert good(R) and max(abs(R-[1.069452,.973255]))<5.1e-7
assert max(abs(orig[:,0]-[7.161143,2.557677,17.061719]))<5.1e-7
result={'sha256':manifest['sha256'],'nodes':[dict(id=i+1,pdgid=v,xy=pts[i],n_k_c=rawpoint(v,0)[2:]) for i,v in enumerate(pids)],
        'r_rms_max_condition':orig.tolist(),'ratios':R.tolist(),'variations':[]}
for v in pids[1:]:
 for shift in (1,2):
  ps=nodes(v,shift);f=fit(ps,groups);r=ratios(f)
  i=pids.index(v)
  result['variations'].append(dict(pid=v,mev=float(data[v][0]+data[v][shift]),
   signed_shift_mev=float(data[v][shift]),xy=ps[i],n_changed=ps[i][0]!=pts[i][0],
   ratios=r.tolist(),passed=good(r)))
# Minimal change check, alter one input up to a fraction of its tabulated error.
def minimal_shift(pid):
 baseline_n=rawpoint(pid,0)[0]; m=data[pid][0]
 closest={}
 # Multiplicative Voronoi boundaries. All candidates are near a unique mass or tied at n+rank.
 g=[]
 for row in grid:
  if not g or abs(g[-1][0]-row[0])>mp.mpf("1e-52"):g.append(row)
  elif row[1:]<g[-1][1:]:g[-1]=row
 for direction in [1,-1]:
  err=data[pid][1 if direction==1 else 2]
  z=bisect_left(g,(mp.log10(m),))
  z=min([z,z-1],key=lambda i:abs(g[i][0]-mp.log10(m)))
  while True:
   u=z+direction
   border=mp.power(10,(g[z][0]+g[u][0])/2)
   shift=(border-m)/err
   if shift>=1:break
   new=nodes();index=pids.index(pid)
   assert index!=6
   new[index]=(g[u][2],float(pts[index][1]+mp.log10(border/m)/d))
   ratio=ratios(fit(new,groups))
   if not good(ratio):
    closest[direction]=dict(pid=pid,mev=float(border),fraction=float(shift),from_n=g[z][2],to_n=g[u][2],ratios=ratio.tolist())
    break
   z=u
 return list(closest.values())
result['first_failing_nearest_cell']=[]
for pid in [5,1,15,24,13,4,23,11,2,6,25]:
 result['first_failing_nearest_cell']+=minimal_shift(pid)
# Preserve membership sizes, A/C overlap, gamma and the unwrap reference.
U=set(range(1,14))-{1,7}
@lru_cache(None)
def calc(sub):return solve([pts[i-1] for i in sub])
def rank(samples):
 stats=dict(count=0,pass_window=0,at_least_as_close=0,at_least_as_close_and_round=0,min_margin=1,closest=None)
 target=max(abs(R-1))
 # Per-point radial error, normalized by radius, weighted equally across shells.
 roundness=lambda mat:np.sqrt(np.mean((mat[:,1]/mat[:,0])**2))
 rr=roundness(orig)
 for g in samples:
  F=np.array([calc(tuple(sorted(h))) for h in g])
  r=ratios(F)
  dev=max(abs(r-1))
  win=good(r)
  stats['count']+=1;stats['pass_window']+=win
  if dev<=target+1e-11:
   stats['at_least_as_close']+=1
   if roundness(F)<=rr+1e-11:stats['at_least_as_close_and_round']+=1
  if dev<stats['min_margin']:
   stats.update(min_margin=float(dev),closest=[sorted(x) for x in g],closest_ratios=r.tolist())
 stats.update(target=float(target),roundness=float(rr))
 return stats
def choices(s,k):
 for t in it.combinations(sorted(s),k):yield set(t)
def samples():
 for pair in choices(U,2):
  for a in choices(U-pair,2):
   for c in choices(U-pair-a,2):
    for b in choices(U-pair-a-c,4):
     yield pair|a|{1},b,pair|c
def families():
 # Quark, charged lepton and boson labels are permuted within class only.
 for ps in it.product(*(it.permutations(a) for a in ([2,3,8,11,12],[4,6,10],[5,9,13]))):
  mapping=dict(zip([2,3,8,11,12,4,6,10,5,9,13],it.chain(*ps)));mapping[1]=1
  yield [tuple(mapping[i] for i in g) for g in groups]
result['unrestricted']=rank(samples())
result['within_class']=rank(families())
assert result['unrestricted']['count']==207900 and result['within_class']['count']==4320
for name in ('unrestricted','within_class'):print(name,result[name])
print('Rejected under one tabulated shift:',[r for r in result['variations'] if not r['passed']])
print('Nearest boundary:',sorted(result['first_failing_nearest_cell'],key=lambda d:d['fraction'])[:3])
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
