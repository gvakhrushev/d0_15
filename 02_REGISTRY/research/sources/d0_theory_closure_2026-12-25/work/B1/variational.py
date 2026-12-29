"""Principal symbols, multiplier checks and a single calibration history.
See VARIATION_RU.md. Pure rational algebra without --compare.
"""
import contextlib
from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt
import io
from pathlib import Path
import sys

from calibration import Echelon, eta, pairs

N=74


def symbols():
    # Euler rows of +I. The sign of the price is applied separately.
    # At e=1, y=0, ell=1, omega=0 construct dC_i / dZ_j from the
    # first-derivative coefficients of (Sk36), then antisymmetrize.
    out=[]
    for r in range(4):
        G=[[Q(0)]*N for _ in range(N)]
        for a in range(2):
            for j in range(4):
                u=66+4*a+j
                G[u][64+a]=-Q(3,4)*(j==r)
                for d,q in product(range(4),repeat=2):
                    G[u][4*d+q]=Q((d==r)*(j==q)-(d==q)*(j==r),4)
            for m in range(4):
                for p,(i,j) in enumerate(pairs):
                    # With the raw stored generator J^j_i=1, the skew
                    # matrix L=J eta has L_{ji}=eta_i and L_{ij}=-eta_i.
                    L=[[0]*4 for _ in range(4)]
                    L[j][i]=eta[i]
                    L[i][j]=-eta[i]
                    for d,q in product(range(4),repeat=2):
                        G[4*d+q][16+a*24+6*m+p]=Q(
                            (d==q)*L[r][m]-(r==d)*L[q][m]-(m==d)*L[r][q],2)
        out.append([[G[i][j]-G[j][i] for j in range(N)] for i in range(N)])
    return out


def rank(matrix):
    E=Echelon()
    for row in matrix:
        E.add({i:v for i,v in enumerate(row) if v})
    return E.rank()


def algebra():
    A=symbols()
    assert all(m[i][j]==-m[j][i] for i,j in product(range(N),repeat=2) for m in A)
    graph=[{j for j in range(N) if any(m[i][j] for m in A)} for i in range(N)]
    seen={0}
    while True:
        new=seen.union(*(graph[i] for i in seen))
        if new==seen: break
        seen=new
    assert len(seen)==N
    signs=Echelon()
    for i,row in enumerate(graph):
        for j in row:
            signs.add({i:Q(1),j:Q(-1)})
    assert signs.rank()==N-1
    for r,m in enumerate(A):
        chosen=[66+r,64,70+r,65]
        assert rank([[m[i][j] for j in chosen] for i in chosen])==4
    assert rank([[m[i][j] for m in A] for i,j in combinations(range(N),2)])==4
    # Direct kernel of v -> v wedge A^0; no assumption about stationarity.
    E=Echelon()
    m=A[0]
    for i,j,k in combinations(range(N),3):
        row={a:b for a,b in ((i,m[j][k]),(j,m[k][i]),(k,m[i][j])) if b}
        if row: E.add(row)
    assert E.rank()==N
    print('rows',N,'principal ranks',*[rank(m) for m in A])
    print('edges',sum(map(len,graph))//2,'reached',len(seen),'equality rank',signs.rank())
    print('wedge rank',E.rank(),'independent direction matrices 4')
    # Generic first derivatives with all 74 old Euler rows nonzero.
    # The numbers are exact; this is used in the bounded-domain control.
    p=[[(13*r+17*i+11*i*i+7*r*i+16)%101-50 for i in range(N)] for r in range(4)]
    f=[sum(m[i][j]*p[r][j] for r,m in enumerate(A) for j in graph[i]) for i in range(N)]
    print('bounded control min max',min(map(abs,f)),max(map(abs,f)))
    assert all(f)
    return A,p,f


def history(n,index):
    def prepare(x):
        t=Q(2*index+x[0],2*n)
        row=[0]*N
        row[0]=row[5]=row[10]=row[15]=row[65]=1
        row[64]=1+Q(2,3)*t*t
        return tuple(round(v*n**6) for v in row)
    return prepare


def check(n,ref):
    from readout import literal
    rho=Q(9,8*isqrt(n))
    d=Q(1,isqrt(isqrt(n)))
    result=[]
    for sign in (-1,1):
        index=round(n*rho*(1+sign*d))
        t=Q(index,n)
        assert t<Q(1,32)
        raw=literal(n,history(n,index),ref)
        ideal=t/(1+Q(2,3)*t*t)
        for side in (-1,1):
            val=raw[66,side]
            assert abs(val-ideal)<Q(2,n*n)
            assert (abs(val)<=rho)==(sign==-1)
        result.append((index,round(float(raw[66,1]/rho),10)))
    print('n=%d row 66 (location, fraction) YES %s NO %s'%(n,*result))


def check_jet(A,p,f,n,ref):
    # A separate first-order check, using actual raw displacements at a
    # locally affine e,omega,ell,y centered at the flat state.
    from readout import literal
    def prepare(x):
        row=[0]*N
        row[0]=row[5]=row[10]=row[15]=row[64]=row[65]=1
        for i in range(N):
            u=sum(p[r][i]*x[r] for r in range(4))
            row[i]+=Q(u,256*n*(n if 16<=i<64 else 1))
        return tuple(round(v*n**6) for v in row)
    raw=literal(n,prepare,ref)
    errors=[]
    for (i,side),q in raw.items():
        applied=q/(n if 16<=i<64 else 1)
        ideal=-f[i]/128
        errors.append(abs(applied-ideal))
    print('n=%d all scalar and connection rows, maximum error %.7g'%(n,float(max(errors))))
    assert max(errors)<Q(1,1000)
    assert all(abs(q)>0 for q in raw.values())


if __name__=='__main__':
    A,p,f=algebra()
    if '--compare' in sys.argv:
        here=Path(__file__).resolve().parents[3]
        sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
        import check_gr_execution as c
        with contextlib.redirect_stdout(io.StringIO()):
            ref=c,c.literal_retention()
        for n in (4096,65536,1048576):
            check(n,ref)
        for n in (4096,65536):
            check_jet(A,p,f,n,ref)
