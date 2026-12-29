"""All 21 coefficients on the six selected real directions at L=2.
Read only the two supplied vectors per sector. Reconstruct Lie brackets
and the pairing independently with unbounded Python integers.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import ast,hashlib,itertools,math,json
from pathlib import Path
import numpy as np
p=Path('02_REGISTRY/research/certificates/a4d_checkerboard_nonlinear_lift_obstruction_check.py')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='df07c0caaab739c90ec856f40c196a4ac1865d67179287ff3c8c86d581b6fc30'
d,=[a.value for a in ast.parse(p.read_text()).body if isinstance(a,ast.Assign)
    and isinstance(a.targets[0],ast.Name) and a.targets[0].id=='PHYSICAL']
def twice(a):
    if isinstance(a,ast.UnaryOp) and isinstance(a.op,ast.USub):return -twice(a.operand)
    if isinstance(a,ast.Constant) and type(a.value) is int:return 2*a.value
    assert isinstance(a,ast.Call) and ast.unparse(a)=='sp.Rational(1, 2)'
    return 1
M=[]
for k,v in zip(d.keys,d.values):
    signs=ast.literal_eval(k)
    assert signs[0]==-1 and signs.count(-1)==2
    for b in v.elts:
        assert ast.unparse(b.func)=='sp.Matrix'
        vec=[twice(z) for z in b.args[0].elts]
        assert len(vec)==40
        M.append((signs,vec))
assert len(M)==6
R=range(4);pairs=list(itertools.combinations(R,2))
eta=[1,-1,-1,-1]
Z=lambda *shape:np.zeros(shape,dtype=object)
I=np.eye(4,dtype=object)
def sign(seq):return (-1)**sum(u>v for u,v in itertools.combinations(seq,2))
def comp(i,j):return [a for a in R if a not in (i,j)]
def pair(X):
    # X eta is the upper-index bivector. G2 star gives minus the
    # complementary pair, with the orientation of the permutation.
    Q=Z(4,4)
    for a,b in pairs:
        i,j=comp(a,b)
        Q[a,b]=-sign((i,j,a,b))*eta[j]*X[i,j]
        Q[b,a]=-Q[a,b]
    return Q
h=Z(6,16,4,4);L=Z(6,16,4,4,4)
for i,(sig,vec) in enumerate(M):
    for x in range(16):
        f=math.prod(sig[j] for j in R if x>>j&1)
        for r in R:
            h[i,x,r]=[f*w for w in vec[4*r:4*r+4]]
            for j,(a,b) in enumerate(pairs):
                val=f*vec[16+6*r+j]
                L[i,x,r,a,b]=val
                L[i,x,r,b,a]=-eta[a]*eta[b]*val
def source(ids,chart=False):
    H=sum(h[i] for i in ids);G=sum(L[i] for i in ids)
    out=Z(16,4,4)
    for x in range(16):
        for r,s in pairs:
            a,b=comp(r,s)
            edges=((x,r,1),(x^(1<<r),s,1),(x^(1<<s),r,-1),(x,s,-1))
            Y=[t*G[y,j] for y,j,t in edges]
            Q1=pair(sum(Y))
            Q2=pair(sum(A@B-B@A for A,B in itertools.combinations(Y,2)))
            if chart:
                # The exponential coordinate t A + t^2 C,
                # with C the 01 boost on one link and zero elsewhere.
                C=Z(4,4);C[0,1]=C[1,0]=1
                Q2+=8*sum(t for y,j,t in edges if y==j==0)*pair(C)
            orient=sign((r,s,a,b))
            out[x,a]+=orient*(Q2@I[b]+2*Q1@H[x,b])
            out[x,b]+=orient*(Q2.T@I[a]+2*Q1.T@H[x,a])
    # 8 times the quadratic gradient at each site. All data are integral.
    return out
pure=[source([i]) for i in range(6)]
for i,q in enumerate(pure):
    j=M[i][0].index(-1,1)
    wanted=16*np.outer(I[j]-I[0],I[j]+I[0])
    assert (q==wanted).all()
mixed=[]
for i,j in itertools.combinations(range(6),2):
    cross=source([i,j])-pure[i]-pure[j]
    assert not cross.sum(axis=0).any()
    mixed.append([i,j,max(map(abs,cross.flat))])
assert any(t[2]>0 for t in mixed)
all6=source(list(range(6)))
test=source(list(range(6)),chart=True)
assert (test!=all6).any() and not (test-all6).sum(axis=0).any()
assert all6[:,0,0].sum()==-12*8*16
print(json.dumps(dict(basis_labels=[sig for sig,_ in M],
    pure_average_00=[int(q[:,0,0].sum())//128 for q in pure],
    mixed_pairs_max_abs_times_8=mixed,vanishing_mixed_means=15,
    all_six_average_00=-12,one_link_second_order_shift_local_max_times_8=max(map(abs,(test-all6).flat)),
    one_link_second_order_shift_mean_zero=True),indent=2))
