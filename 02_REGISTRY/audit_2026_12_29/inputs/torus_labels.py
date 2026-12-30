"""Compare two readout rules. Exact arithmetic in Z[r] from the audit package.
The finite computation here checks the witness, possible shifts and clique,
not the cost of exact real access. See refactor.md for all horizons."""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import json,contextlib,io,runpy
from pathlib import Path
from itertools import combinations
with contextlib.redirect_stdout(io.StringIO()):algebra=runpy.run_path(str(Path(__file__).with_name('torus_area.py')))
Z,z,one,r,phi,root=(algebra[k] for k in ('Z','z','one','r','phi','root'))
# |m| <= 2 phi / sqrt(5) < 2, |n| <= phi+r < 3.
assert Z(2)*phi<Z(2)*root and phi+r<Z(3)
lattice={(Z(m)*r+Z(n),Z(m)*phi-Z(n)) for m in (-1,0,1) for n in range(-2,3)}
shifts={(x,y) for x,y in lattice if -phi<=x<=phi and -phi<=y<=phi}
positive={(r,phi),(one,-one),(phi,r)}
assert shifts==positive|{(-x,-y)for x,y in positive}|{(z,z)}
assert r+r>one and r+r+r>phi and r+one==phi
# Images differ by the integral vector (1,0).
a,b=(r*r,-one),(one,r)
assert (b[0]-a[0],b[1]-a[1])==(r,phi)
assert (b[0]+b[1])-(a[0]+a[1])==root
assert (phi*b[0]-r*b[1])-(phi*a[0]-r*a[1])==z
assert r*r*r==r*r*(one-r*r) and r==one-r*r
# All four futures share compatible pasts, with q=-1 and q=r respectively.
words=['001'+'0'*30,'000'+'10'*15,'100'+'0'*30,'010'+'10'*15]
assert all('11' not in w for w in words)
assert all('11' not in v+w for v,w in zip(['01','01','10','10'],words))
assert all(len({w[:h] for w in words})==min(4,h+1) for h in range(1,20))
def rectangles(h):
 out=[]
 def add(s,p,step):
  if len(s)==h:
   out.append((s,p,p+step*(one if s[-1]=='1' else phi),-r*r if s[0]=='1' else -one,r))
   return
  add(s+'0',p,step*r)
  if not s.endswith('1'):add(s+'1',p+step,step*r)
 add('',z,one)
 assert out[0][1]==z and out[-1][2]==phi
 assert all(l<g and lo<hi for _,l,g,lo,hi in out)
 assert all(x[2]==y[1] for x,y in zip(out,out[1:]))
 return out
def meet(v,w):
 _,a,b,u,t=v;_,c,d,p,q=w
 return any(max(a+x,c)<=min(b+x,d) and max(u+y,p)<=min(t+y,q) for x,y in shifts)
blocks=rectangles(4)
conflicts=[(i,j) for i,j in combinations(range(8),2) if meet(blocks[i],blocks[j])]
assert len(conflicts)==26 and all((i,j) in conflicts for i,j in combinations(range(6),2))
assert all([0,1,2,3,4,5,4,5][i]!=[0,1,2,3,4,5,4,5][j] for i,j in conflicts)
tests={}
for h in range(1,14):
 match=set()
 for word,l,u,s,t in rectangles(h):
  if any(l<=a[0]+x<=u and s<=a[1]+y<=t for x,y in shifts):
   match.add(word)
 assert match=={w[:h] for w in words}
 tests[h]=sorted(match)
print(json.dumps({'positive_shifts_Zr':sorted(positive),'torus_representative_pq':[a,b],
                  'blocks_at_one_point':tests,'conflict_edges_at_h4':conflicts},indent=2))
