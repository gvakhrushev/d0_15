"""Reconstruct the 136 x 99 augmented polynomial system for the #232 test.
Requires the original source. Uses its physical stencil builder, not its
elimination, minors or verdict. Bounds degrees as in the source (four links).
Run from the pinned D0 checkout with Python 3.11+, SymPy and python-flint.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import sys, hashlib, json, subprocess, math
from pathlib import Path
from flint import fmpz_poly as P
from fractions import Fraction as Q
from functools import lru_cache
base=Path('02_REGISTRY/research/certificates').resolve()
src=base/'a4d_y232_designated_warp_amplitude_generic_check.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='8d234c28cc734d4f8dcafd56255ebdbbe550ec878b09a61721ba4e8507aae66c'
sha='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()==sha
assert not subprocess.check_output(['git','status','--porcelain','--',str(base)])
sys.path.insert(0,str(base))
import a4d_y232_designated_warp_amplitude_generic_check as owner
def sample(z):
    m,b,_=owner.full_system(z)
    assert m.shape==(136,98) and b.shape==(136,1)
    d=4+3*z*z
    return {(i,j):Q(int(v.p),int(v.q))*d**4 for (i,j),v in m.row_join(b).todok().items()}
S=list(range(-4,5))
T=[-9,9]
points={}
for x in S+T:
    points[x]=sample(x)
    print('source at',x,len(points[x]),flush=True)
den=math.lcm(*(v.denominator for x in S for v in points[x].values()))
# Newton interpolation at successive integers, independent of inverse Vandermonde.
scale=math.factorial(8)
polys=[]
q=P([1])
for i,x in enumerate(S):
    polys.append(q*(scale//math.factorial(i)))
    q*=P([-x,1])
@lru_cache(maxsize=None)
def interpolate(values):
    ans=P()
    for poly in polys:
        ans+=poly*values[0]
        values=tuple(b-a for a,b in zip(values,values[1:]))
    return ans
ix=sorted(set().union(*(set(m) for m in points.values())))
out=[]
for ij in ix:
    ints=tuple(den*points[x].get(ij,0) for x in S)
    assert all(a.denominator==1 for a in ints)
    p=interpolate(tuple(int(a) for a in ints))
    assert 0<=p.degree()<=8
    for x in S+T: assert int(p(x))==scale*den*points[x].get(ij,0)
    out.append([*ij,list(map(int,p.coeffs()))])
g=math.gcd(*(a for _,_,v in out for a in v))
for _,_,v in out:v[:]=[a//g for a in v]
O=Path(__file__).resolve().parent/'warp-system.json'
result=dict(sha=sha,dimensions=[136,99],entry_scale=str(Q(den*scale,g)),points=S,additional=T,nonzero=out)
O.write_text(json.dumps(result,separators=(',',':'))+'\n')
print('scale',result['entry_scale'],'entries',len(out),'unique polynomials',interpolate.cache_info().currsize)
print('SHA256',hashlib.sha256(O.read_bytes()).hexdigest())
