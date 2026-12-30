"""Post hoc sensitivity of the 12-mass nearest-grid fit. No physical null is presumed.
Brackets for the even-sample median integrate independent logarithmic controls.
Also change a single shared unit to preserve every mass ratio.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import numpy as np, math, runpy,json,io,contextlib
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):p=runpy.run_path(str(Path(__file__).with_name('pdg_control.py')))
m=np.array([p['masses'][i] for i in p['fixed']]);z=np.log(m)
assert len(m)==12
octave=math.log(2)
def basis(q,ks):
 return np.unique(np.sort(np.array([n*octave+k*math.log(q)+math.log(c) for n in range(-16,17)
                       for k in range(-16,17) for c in ks]).round(14)))
def error(grid,x):
 j=np.searchsorted(grid,x)
 assert j.min()>0 and j.max()<len(grid)
 lo,hi=grid[j-1],grid[j]
 y=np.where(x-lo<=hi-x,lo,hi)
 return np.abs(np.expm1(y-x)),np.abs(y-x)
def overlap(a,b,lo,hi):
 # sum_j length( [lo_j,hi_j] intersect [a,b] ), bounds a,b arrays
 def primitive(x):
  l=np.sort(lo);h=np.sort(hi)
  il=l.searchsorted(x);ih=h.searchsorted(x)
  return (il-ih)*x-np.r_[0.,l.cumsum()][il]+np.r_[0.,h.cumsum()][ih]
 return primitive(b)-primitive(a)
def cdf(grid,left,right,thresholds):
 # t=log(m), nearest log result has cell [L,R]. Error <= e iff
 # -log(1+e) <= t - log(nearest) <= -log(1-e).
 mid=(grid[1:]+grid[:-1])/2
 L,R=np.maximum(left,np.r_[-np.inf,mid]),np.minimum(right,np.r_[mid,np.inf])
 sel=L<R
 value=overlap(-np.log1p(thresholds),-np.log1p(-thresholds),(L-grid)[sel],(R-grid)[sel])/(right-left)
 assert value.min()>-1e-9 and value.max()<1+1e-9
 return np.clip(value,0,1)
def joint(F,G):
 # P(E_6 <= u AND E_7 <= v), u<=v. Subtract exactly six small, six large.
 def coefs(rest):
  a=np.zeros((7,F.shape[1]));a[0,:]=1
  for f,r in zip(F,rest):
   a[1:,:]=a[1:,:]*r+a[:-1,:]*f
   a[0]*=r
  return a
 return 1-coefs(1-F)[:6].sum(axis=0)-coefs(1-G)[6]
def score(grid,bins,t,r,n):
 x=np.linspace(0,2*t,2*n+1)
 full=np.vstack([cdf(grid,lo,hi,np.r_[x,r,t]) for lo,hi in bins])
 F,G=full[:,:n+1],full[:,2*n:n-1:-1]
 # E6 in (u0,u1] requires E7 <= 2t-E6. 2t-u1 suffices, 2t-u0 is necessary.
 A,B=F[:,:-1],F[:,1:];Y,Z=G[:,:-1],G[:,1:]
 low=(joint(B,Z)-joint(A,Z)).sum()
 high=(joint(B,Y)-joint(A,Y)).sum()
 assert -1e-8<=low<=high+1e-8 and high<=1+1e-8
 return dict(median_le=[float(low),float(high)],max_le=float(full[:,-2].prod()),
             mean_count_le_median=float(full[:,-1].sum()))
def shared(grid,t,r,N=65536):
 # All ratios unchanged. The distance to a fixed grid in log mass is 1-Lipschitz.
 # On a cell with stable nearest point, bound the actual relative error via its endpoints.
 # When a cell can cross a log tie use both signs and a Lipschitz bound.
 step=octave/N;h=step/2
 x=z[:,None]+step*(np.arange(N)+.5-N/2)
 er,d=error(grid,x)
 _,dl=error(grid,x-h);_,dr=error(grid,x+h)
 cuts=(grid[1:]+grid[:-1])/2
 changed=np.searchsorted(cuts,x+h)!=np.searchsorted(cuts,x-h)
 under=np.where(changed,-np.expm1(-np.maximum(0,d-h)),np.minimum(error(grid,x-h)[0],error(grid,x+h)[0]))
 under=np.where(d<=h,0,under)
 over=np.where(changed,np.expm1(d+h),np.maximum(error(grid,x-h)[0],error(grid,x+h)[0]))
 assert np.all(under<=er+1e-11) and np.all(er<=over+1e-11)
 return dict(median_le=[float((np.median(v,axis=0)<=t).mean())for v in (over,under)],
     max_le=[float((v.max(axis=0)<=r).mean()) for v in (over,under)],bins=N)
def run():
 result={}
 for label,q,ks in [('phi',p['phi'],p['fib']),('phi_one',p['phi'],[1]),('three_halves',1.5,p['fib'])]:
  grid=basis(q,ks);e,_=error(grid,z)
  t=float(np.median(e));r=float(e.max())
  assert abs(t-p['out'][label]['median'])<1e-12 and abs(r-p['out'][label]['maximum'])<1e-12
  rec=dict(observed_median=t,observed_max=r)
  for name,bins in [('octaves',[(a*octave,(a+1)*octave) for a in np.floor(z/octave)]),
                    ('whole',[(math.log(.5),math.log(200000))]*12)]:
   rec[name]=score(grid,bins,t,r,4096)
   test=score(grid,bins,t,r,128)
   assert test['median_le'][0]<=rec[name]['median_le'][0]+1e-8 and test['median_le'][1]>=rec[name]['median_le'][1]-1e-8
  rec['common_scale']=shared(grid,t,r)
  result[label]=rec
 # analytic sanity check for equal uniforms: E6+E7 in [0,1] with probability 1/2
 x=np.linspace(0,.5,4097); f=np.tile(x,(12,1));g=1-f
 A,B=f[:,:-1],f[:,1:];Y,Z=g[:,:-1],g[:,1:]
 low=(joint(B,Z)-joint(A,Z)).sum();high=(joint(B,Y)-joint(A,Y)).sum()
 assert low<.5<high and high-low<.001
 return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
