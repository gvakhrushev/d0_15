"""An exact alternative to the large Bareiss polynomial determinant in Y232.
Run after warp_extract.py, or on the included system. No import of source D0 code.
No field arithmetic at any exceptional root. No numerical thresholds.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import hashlib,json,math,sys
from pathlib import Path
from flint import fmpz_mat as M, fmpz_poly as P
from functools import reduce
here=Path(__file__).resolve().parent
src=here/'warp-system.json'
system=json.loads(src.read_text())
assert system['sha']=='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
R,C=system['dimensions']
assert (R,C)==(136,99)
X=P([0,1]); D=P([4,0,3])
A=[[P() for _ in range(C)] for _ in range(R)]
for i,j,c in system['nonzero']:
    assert not A[i][j] and 0<=i<R and 0<=j<C and len(c)<=9
    A[i][j]=P(c)
def mat(z,rows,cols):
    return M([[A[i][j](z) for j in cols] for i in rows])
def piv(m):
    B,den,r=m.rref()
    p=[next(j for j in range(B.ncols()) if B[i,j]) for i in range(r)]
    assert len(set(p))==r and p==sorted(p)
    return p
Z=mat(0,range(R),range(C))
assert Z.rank()==90 and all(Z[i,98]==0 for i in range(R))
print('source SHA256',hashlib.sha256(src.read_bytes()).hexdigest(),flush=True)
# Find a primitive relation among the 98 source-free columns. A relation
# verified in Z[t] persists at every specialization after common factors go.
def relation():
    # Try first the constant intersection of all coefficient kernels.
    stack=M([[A[i][j][k] for j in range(98)] for i in range(R) for k in range(9)])
    vectors,n=(stack.transpose()*stack).nullspace()
    if n:
        print('constant relations',n,flush=True)
        return [P([vectors[i,0]]) for i in range(98)]
    import sympy as sy
    from sympy.polys.matrices import DomainMatrix
    t=sy.Symbol('t')
    K=sy.QQ.frac_field(t)
    F=sy.MutableSparseMatrix(R,98,{(i,j):sum(sy.Integer(a)*t**k for k,a in enumerate(c))
           for i,j,c in system['nonzero'] if j<98})
    basis=DomainMatrix.from_Matrix(F).convert_to(K).nullspace().to_Matrix()
    assert basis.shape==(1,98)
    v=list(basis)
    common=sy.lcm([sy.denom(q) for q in v])
    ps=[sy.Poly(sy.cancel(common*q),t,domain=sy.QQ) for q in v]
    dt=math.lcm(*(int(a.q) for p in ps for a in p.all_coeffs()))
    return [P([int(dt*a) for a in reversed(p.all_coeffs())]) for p in ps]
def g(values):return reduce(lambda x,y:x.gcd(y),values,P())
def divide(p,q):
    v,r=divmod(p,q)
    assert not r
    return v
v=relation()
div=g(v);assert div
v=[divide(p,div) for p in v]
assert g(v).degree()==0
assert all(not sum(A[i][j]*v[j] for j in range(98)) for i in range(R))
print('primitive relation degree',max(p.degree() for p in v),'support',sum(bool(p) for p in v),flush=True)
def without(p,f):
    assert p
    k=0
    while p.degree()>=f.degree():
        q,r=divmod(p,f)
        if r:break
        p=q;k+=1
    return p,k
def to_list(p):return list(map(int,p.coeffs()))
def reduced(det):
    p,a=without(det,X);q,b=without(p,D)
    return divide(q,P([q.content()])),a,b
def mul(ps):return math.prod(ps,start=P([1]))
def primitive_rows(B):
    factors=[];rows=[]
    for row in B:
        d=g(row)
        assert d
        factors.append(d);rows.append([divide(p,d) for p in row])
    return rows,mul(factors)
def transpose(B):return [list(b) for b in zip(*B)]
def interpolate(xs,ys):
    # Consecutive integer nodes. Delta^i p(x0) is divisible by i! for integral p.
    result=P();term=P([1]);diff=ys[:]
    for k,x in enumerate(xs):
        c,rem=divmod(diff[0],math.factorial(k))
        assert not rem
        result+=term*c
        term*=P([-x,1])
        diff=[b-a for a,b in zip(diff,diff[1:])]
    assert all(result(z)==v for z,v in zip(xs,ys))
    return result
def determinant(rows,cols):
    B=[[A[i][j] for j in cols] for i in rows]
    assert len(B)==len(B[0])==98 and 98 in cols
    B,p=primitive_rows(B)
    B,q=primitive_rows(transpose(B))
    # Each determinant term uses exactly one entry in each row and column.
    bound=min(sum(max(z.degree() for z in row) for row in H) for H in (B,transpose(B)))
    print('removed degrees',p.degree(),q.degree(),'remaining degree bound',bound,flush=True)
    xs=list(range(-(bound//2),bound+1-(bound//2)))
    def evaluate(z):
        return M([[entry(z) for entry in row] for row in B]).det()
    ys=[]
    for x in xs:
        ys.append(evaluate(x))
        if len(ys)%100==0:print('  integer determinants',len(ys),flush=True)
    det=p*q*interpolate(xs,ys)
    # Independent direct checks beyond the interpolation nodes.
    for z in [1,xs[0]-1,xs[-1]+1]:
        assert det(z)==mat(z,rows,cols).det()
    assert det(1)
    return det,bound
def which(rev):
    r=list(range(R))[::(-1 if rev else 1)]
    c=list(range(C))
    b=mat(1,r,c)
    i=[r[k] for k in piv(b.transpose())]
    j=piv(b)
    assert len(i)==len(j)==98 and 98 in j
    return i,j
records=[];common=P()
for rev in [False,True]:
    rows,cols=which(rev)
    det,bound=determinant(rows,cols)
    f,a,b=reduced(det)
    print('reverse',rev,'degree',det.degree(),'powers t,D',a,b,'remainder',f.degree(),flush=True)
    common=common.gcd(f)
    records.append(dict(rows=rows,cols=cols,degree=det.degree(),reduced_bound=bound,
       power_t=a,power_D=b,rest=to_list(f),at_one=str(det(1))))
    if common.degree()==0:break
print('gcd of remaining factors',common,flush=True)
assert common.degree()==0
out=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),minors=records,constant_gcd=to_list(common),
         relation=[[j,to_list(p)] for j,p in enumerate(v) if p],zero_rank=90)
(here/'warp-proof.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
print('Only t=0 compatible in the specified first-slow polynomial system')
