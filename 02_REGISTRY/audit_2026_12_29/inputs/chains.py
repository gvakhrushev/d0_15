"""Exact shared-sample covariance of chain fractions for Books 06 and 07.
Independent of D0 scripts. Assumes iid volume-uniform events in a flat diamond.
Two controls: total order, and the product order (all permutations for N=4..7).
"""
import itertools,math,json
from functools import lru_cache
from fractions import Fraction as Q
if not __debug__: raise RuntimeError('Run without -O')
fact=math.factorial
def c4(k): return Q(12**k,fact(2*k)*fact(2*k+1))
def c2(k): return Q(1,fact(k)**2)
def c1(k): return Q(1,fact(k))
def falling(n,k): return math.prod(n-i for i in range(k))
def split(n,parts):
 if parts==1:
  yield (n,)
 else:
  for r in range(n+1):
   for tail in split(n-r,parts-1):
    yield (r,)+tail
@lru_cache(None)
def overlap(c,k,l,r):
 # Given common anchors in increasing order, gaps are independent diamonds.
 # Two prescribed orderings in a gap are not required to interleave.
 return c(k+l-r)*sum(math.prod(c(x)*c(y)/c(x+y) for x,y in zip(a,b))
      for a in split(k-r,r+1) for b in split(l-r,r+1))
def moment(c,n,k,l):
 assert n>=max(k,l)
 return sum(falling(n-k,l-r)*overlap(c,k,l,r) for r in range(min(k,l)+1))/falling(n,l)
def cov(c,n,k,l):
 return moment(c,n,k,l)/(c(k)*c(l))-1
def first(c,k,l):
 return overlap(c,k,l,1)/(c(k)*c(l))-k*l
def brute(n):
 # Order in the first null coordinate. The second coordinate is a permutation.
 raw=[]
 for p in itertools.permutations(range(n)):
  w=[1]*n; row=[]
  for k in I:
   w=[sum(w[j] for j in range(i) if p[j]<p[i]) for i in range(n)]
   row.append(sum(w))
  raw.append(row)
 for k in I:
  assert sum(r[k-2] for r in raw)==fact(n)*falling(n,k)*c2(k)
  for l in I:
   ordered=sum(r[k-2]*r[l-2] for r in raw)
   assert moment(c2,n,k,l)==Q(ordered,fact(n)*falling(n,k)*falling(n,l))
   assert cov(c1,n,k,l)==0
 return len(raw)
I=(2,3,4)
checks=sum(brute(n) for n in range(4,8))
assert checks==5904
assert [c4(k) for k in I]==[Q(1,20),Q(1,2100),Q(1,705600)]
C=[[first(c4,k,l) for l in I]for k in I]
def scalar(x,y,m=C):
 return sum(a*b*m[i][j] for i,a in enumerate(x) for j,b in enumerate(y))
def det(m):
 if not m:return Q(1)
 return sum((-1)**i*x*det([r[:i]+r[i+1:] for r in m[1:]]) for i,x in enumerate(m[0]))
minors=[det([r[:i] for r in C[:i]]) for i in range(1,4)]
assert all(d>0 for d in minors)
for n in (4,5,10,100,1000,10**6,10**10):
 assert cov(c4,n,2,2)==Q(4*(n-2)+18,n*(n-1))
 for k in I:
  for l in I:
   assert cov(c4,n,k,l)==cov(c4,n,l,k)
assert C[0][0]==4
u=(Q(2,315),Q(4,315),Q(28,1485))
v=(Q(6,315),Q(14,315),Q(108,1485))
r=(Q(2205,2),-Q(945,2),0); uu=(-315,Q(315,2),0)
z=(70,-84,33)
def dot(x,y):return sum(a*b for a,b in zip(x,y))
for x,a,b in [(r,1,0),(uu,0,1),(z,0,0)]:assert (dot(x,u),dot(x,v))==(a,b)
def row(x):
 shift=scalar(x,z)/scalar(z,z)
 y=[a-shift*b for a,b in zip(x,z)]
 assert dot(x,u)==dot(y,u) and dot(x,v)==dot(y,v) and scalar(y,z)==0
 assert scalar(y,y)<=scalar(x,x)
 N=10**6; tau=Q(1,4)
 m=[[cov(c4,N,k,l) for l in I] for k in I]
 return dict(vector=list(map(str,x)),lead_variance=str(scalar(x,x)),cov_z=str(scalar(x,z)),
             asymptotic_sd=math.sqrt(scalar(x,x)),exact_flat_sd_N1M_tau_quarter=math.sqrt(scalar(x,x,m))/float(tau**2),
             subtract_z=str(shift),decorrelated=list(map(str,y)),new_variance=str(scalar(y,y)),
             new_asymptotic_sd=math.sqrt(scalar(y,y)),fraction_saved=float(1-scalar(y,y)/scalar(x,x)))
print(json.dumps(dict(flat_permutations_checked=checks,flat_4d_C=[list(map(str,x)) for x in C],
 principal_minors=list(map(str,minors)),test_z=row(z),R=row(r),Ruu=row(uu),P=row((Q(315,2),0,0)),
 cross_R_uu=str(scalar(r,uu))),indent=2))
