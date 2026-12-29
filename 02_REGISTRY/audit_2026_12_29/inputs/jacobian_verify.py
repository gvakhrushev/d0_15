"""Independent, standard-library rank and determinant check of the exported rational matrices."""
from pathlib import Path
import json,sys
from hashlib import sha256
from fractions import Fraction as Q
from math import lcm

if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE. Verification needs assertions.")

def eliminate(mat):
    B,scale=[],1
    for row in mat:
        d=lcm(*(x.denominator for x in row))
        scale*=d
        B.append([int(d*x) for x in row])
    n,m=len(B),len(B[0])
    rank,last,sign=0,1,1
    for j in range(m):
        k=next((i for i in range(rank,n) if B[i][j]),None)
        if k is None:continue
        if k!=rank:
            B[rank],B[k]=B[k],B[rank];sign*=-1
        p=B[rank][j]
        for i in range(rank+1,n):
            for t in range(j+1,m):
                x,r=divmod(p*B[i][t]-B[i][j]*B[rank][t],last)
                assert not r
                B[i][t]=x
            B[i][j]=0
        rank+=1;last=p
        if rank==n:break
    return rank,Q(sign*last if rank==n else 0,scale) if n==m else None
assert eliminate([[Q(0),Q(1,3)],[Q(2,5),Q(4)]])==(2,Q(-2,15))
assert eliminate([[Q(1,7),Q(2,3)],[Q(2,7),Q(4,3)]])==(1,Q(0))
source=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('degree_jacobian.json')
def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs), 'duplicate JSON key'
    return result

D=json.loads(source.read_text(), object_pairs_hook=unique)
assert D['revision'] == '1cc7a6992de75eafaacb1e1072604421b3f9aca2'
assert D['input'] == ('02_REGISTRY/research/certificates/'
                      'a4d_resolved_curved_stationary_e2_stationarity_deg_reduce_check.py')
names = ('forward_step_1_50', 'rational_exact', 'cleared_exact', 'reduced_exact')
assert set(D['matrices']) == set(names)
assert D['selected_internal'] == list(range(8))
assert {k: Q(v) for k, v in D['point'].items()} == {
    f'f{i}': Q(1,7) + Q(i,11) for i in range(14)
}
# A change outside the 8+6 minor can leave every rank and determinant intact.
# Pin the full published export, ignoring whitespace and object key order.
canonical = json.dumps(D, sort_keys=True, separators=(',', ':')).encode()
assert sha256(canonical).hexdigest() == (
    'd3d70044829165783eacc083991be3bb5d59fcb542d659d3a17664f6ea931e4f'
), 'different E(2) export'

A={}
for name in names:
    M = D['matrices'][name]
    L=A[name]=[list(map(Q,row)) for row in M['rows']]
    assert len(L)==20 and all(len(row)==14 for row in L)
    ranks=[]
    for mat in [L[:14],L[14:],L[:8]+L[14:],L]:
        r,det=eliminate(mat)
        ranks.append(r)
        if mat==L[:8]+L[14:]:assert det==Q(M['determinant_8p6'])
    assert ranks==M['rank_internal_transverse_selected_all']
    print(name,ranks,'selected determinant exactly matched')
R=A['rational_exact']
assert all(R[i][j]==R[j][i] for i in range(14) for j in range(14))
for name,L in A.items():
    diff=[(i,j) for i in range(20) for j in range(14) if L[i][j]!=R[i][j]]
    print(name,'entries differing from rational derivatives',len(diff))
    if diff:
        i,j=diff[0]
        print('first difference',i,j,float(L[i][j]),'vs',float(R[i][j]))
# Multiplication of output rows by a chart unit need not preserve rank at a nonzero residual.
# r(x)=1, u(x)=1+x. At x=0, (ur)'=1 and r'=0.
def product_at(u,du,r,dr):return (u*r,du*r+u*dr)
assert product_at(Q(1),Q(1),Q(1),Q(0))==(1,1)
assert product_at(Q(1),Q(1),Q(0),Q(0))==(0,0)
# At x=0 the first forward difference of x² is 1/50, while the derivative is zero.
h=Q(1,50)
assert (h*h-0)/h!=product_at(0,1,0,1)[1]
