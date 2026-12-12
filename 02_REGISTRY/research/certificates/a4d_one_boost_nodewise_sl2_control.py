#!/usr/bin/env python3
"""Exact control for nodewise transverse SL(2) on the one-boost star action.

Reconstructs the 384 connection-Euler rows from the pinned one-boost owner,
using only fractions.  It checks one explicit all-site-rank-two C, two
nonconstant nodewise SL(2) changes, and the full mixed linear systems.  It
also proves containment for every complex parameter of one node's unipotent
subgroup, with all other nodes fixed.  It does NOT quantify over all C or g.
The input action here is naked S_star on L=2, not an independently established
full four-channel affine stationary solution.
"""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

OWNER_SHA256 = 'a2f8e9aa1b70654dc7d42850c06091bbafef542520da76eb0283501988d9cdfd'
OWNER_CONNECTION_ROWS_SHA256 = '5ddb4aaf8906c06f845119777396969277405e6544833163aadaa64979937aec'
PAIRS = list(combinations(range(4), 2))
SITES = list(product(range(2), repeat=4))
IDX = {x:i for i,x in enumerate(SITES)}
STAR = {(0,1):((2,3),-1), (0,2):((1,3),1),
        (0,3):((1,2),-1), (1,2):((0,3),1),
        (1,3):((0,2),-1), (2,3):((0,1),1)}
ETA = (1,-1,-1,-1)
B = (3,-5,-5,-5, -3,0,0,4, -3,0,-2,0, -4,-4,-7,-1,
     2,2,0,0, 1,-3,-4,-1, 4,-3,-7,-4, -1,1,-3,3,
     -1,-2,7,3, 3,-7,-1,-4, 0,-6,-6,-5, 1,-4,2,4,
     4,-3,3,-2, -1,2,2,1, 2,1,-2,-3, 1,-1,-1,2)

def require(name, condition):
    if not condition:
        raise AssertionError(name)
    print('PASS_' + name, flush=True)

def mm(a,b):
    return [[sum((a[i][k]*b[k][j] for k in range(4)), F(0))
             for j in range(4)] for i in range(4)]

def plus(a,b,sign=1):
    return [[a[i][j]+sign*b[i][j] for j in range(4)] for i in range(4)]

def scale(a,c):
    return [[c*v for v in row] for row in a]

def ident():
    return [[F(i==j) for j in range(4)] for i in range(4)]

def multiply_all(mats):
    ans=ident()
    for m in mats:
        ans=mm(ans,m)
    return ans

def advance(x,r):
    y=list(x); y[r] ^= 1
    return tuple(y)

def orientation(face):
    rest=[i for i in range(4) if i not in face]
    seq=list(face)+rest
    return (-1)**sum(seq[i]>seq[j] for i in range(4) for j in range(i+1,4))

def dual_coeff(x,face):
    # This is orientation(face) * (G2 * STAR * bivector(x * eta)).
    result=[F(0)]*6
    for a,b in PAIRS:
        (c,d),sgn=STAR[(a,b)]
        result[PAIRS.index((c,d))] += orientation(face)*ETA[c]*ETA[d]*sgn*x[a][b]*ETA[b]
    return result

def generators():
    out=[]
    for a in (1,2,3):
        x=[[F(0) for _ in range(4)] for _ in range(4)]
        x[0][a]=x[a][0]=F(1);out.append(x)
    for a,b in ((1,2),(1,3),(2,3)):
        x=[[F(0) for _ in range(4)] for _ in range(4)]
        x[a][b]=F(1);x[b][a]=F(-1);out.append(x)
    return out

def build_rows():
    one=ident(); boost=ident(); bi=ident()
    boost[0][0]=boost[1][1]=bi[0][0]=bi[1][1]=F(5,3)
    boost[0][1]=boost[1][0]=F(4,3);bi[0][1]=bi[1][0]=F(-4,3)
    links={(x,r):(boost if x==SITES[0] and r==0 else one) for x in SITES for r in range(4)}
    inverses={(x,r):(bi if x==SITES[0] and r==0 else one) for x in SITES for r in range(4)}
    cells=[]; incidence={key:[] for key in links}
    for x in SITES:
        for r,s in PAIRS:
            keys=[(x,r),(advance(x,r),s),(advance(x,s),r),(x,s)]
            inv=[False,False,True,True]
            mats=[inverses[k] if inverse else links[k] for k,inverse in zip(keys,inv)]
            imats=[links[k] if inverse else inverses[k] for k,inverse in zip(keys,inv)]
            pp=multiply_all(mats);pi=multiply_all(list(reversed(imats)))
            cell=(x,(r,s),keys,inv,mats,pp,pi)
            n=len(cells);cells.append(cell)
            for pos,key in enumerate(keys): incidence[key].append((n,pos))
    rows=[]
    for x in SITES:
        for r in range(4):
            key=(x,r)
            for X in generators():
                dl=mm(X,links[key]); row={}
                for ci,pos in incidence[key]:
                    cx,face,keys,inv,mats,pp,pi=cells[ci]
                    dm=scale(mm(mm(inverses[key],dl),inverses[key]),-1) if inv[pos] else dl
                    modified=mats[:]; modified[pos]=dm
                    dp=multiply_all(modified)
                    dc=scale(plus(dp,mm(mm(pi,dp),pi)),F(1,2))
                    q=dual_coeff(dc,face)
                    for k,v in enumerate(q):
                        if v: row[ci*6+k]=row.get(ci*6+k,F(0))+v
                rows.append({k:v for k,v in row.items() if v})
    return cells,rows

def rank(rows, return_pivots=False):
    pivots={}
    for source in rows:
        row={k:F(v) for k,v in source.items() if v}
        while row:
            col=min(row)
            if col not in pivots:
                factor=row[col];pivots[col]={k:v/factor for k,v in row.items()}
                break
            factor=row[col]
            for k,v in pivots[col].items():
                z=row.get(k,F(0))-factor*v
                if z: row[k]=z
                else: row.pop(k,None)
    return pivots if return_pivots else len(pivots)

def null_vectors(pivots,n):
    for free in range(n):
        if free in pivots:continue
        x=[F(0)]*n;x[free]=F(1)
        for col in sorted(pivots,reverse=True):
            x[col]=-sum((v*x[j] for j,v in pivots[col].items() if j!=col),F(0))
        yield x

def independent_rows_and_columns(rows):
    pivots={}; selected={}
    for number,source in enumerate(rows):
        row={k:F(v) for k,v in source.items() if v}
        while row:
            col=min(row)
            if col not in pivots:
                factor=row[col]
                pivots[col]={k:v/factor for k,v in row.items()}
                selected[col]=number
                break
            factor=row[col]
            for k,v in pivots[col].items():
                value=row.get(k,F(0))-factor*v
                if value: row[k]=value
                else: row.pop(k,None)
    columns=sorted(pivots)
    return [selected[k] for k in columns],columns

def determinant_minor(rows,selected,columns):
    positions={v:k for k,v in enumerate(columns)}
    data=[{positions[k]:v for k,v in rows[i].items() if k in positions and v}
          for i in selected]
    result=F(1);size=len(columns)
    for col in range(size):
        pivot=next((i for i in range(col,size) if data[i].get(col,0)),None)
        if pivot is None:return F(0)
        if pivot != col:
            data[col],data[pivot]=data[pivot],data[col]
            result=-result
        divisor=data[col][col];result*=divisor
        for i in range(col+1,size):
            if not data[i].get(col):continue
            factor=data[i][col]/divisor
            for k,v in data[col].items():
                if k<col:continue
                value=data[i].get(k,F(0))-factor*v
                if value:data[i][k]=value
                else:data[i].pop(k,None)
    return result

def apply(rows,vec):
    return [sum((v*vec[k] for k,v in row.items()),F(0)) for row in rows]

def frames(sheared):
    out=[]
    for j in range(16):
        c2=[F(r==0) for r in range(4)]
        c3=[F(B[4*j+r]) for r in range(4)]
        if sheared:
            s=F(j%5-2)
            c2=[c2[r]+s*c3[r] for r in range(4)]
        out.append([c2,c3])
    return out

def general_frames():
    # g_x = L(v_x) D(d_x) U(u_x), with three local factor parameters
    # and determinant exactly 1. This is one explicit 16-tuple, not a
    # universal quantification over all g_x.
    out=[]
    for j,(a,b) in enumerate(frames(False)):
        u=F(j%3-1);v=F((j//3)%3-1);d=F((1,2,-1)[j%3])
        g=((d,d*u),(v*d,v*d*u+1/d))
        if g[0][0]*g[1][1]-g[0][1]*g[1][0] != 1:
            raise ValueError('frame change not in SL(2)')
        out.append([[g[0][0]*a[k]+g[0][1]*b[k] for k in range(4)],
                    [g[1][0]*a[k]+g[1][1]*b[k] for k in range(4)]])
    return out

def bivector(c,a,b,u,v):
    return c[a-2][u]*c[b-2][v]-c[a-2][v]*c[b-2][u]

def boost01_check(cells, rows, c):
    for j in range(64):
        total=F(0)
        for col,q in rows[6*j].items():
            ci,k=divmod(col,6)
            if PAIRS[k]!=(2,3): return False
            x,face,*_=cells[ci];u,v=[t for t in range(4) if t not in face]
            total+=q*bivector(c[IDX[x]],2,3,u,v)
        if total:return False
    return True

def solder_check(cells,c):
    # Evaluate the full linear solder Euler vector for A=0; only the (2,3)
    # curvature channel is allowed, so this also checks independence from A.
    out={}; curved=0
    for x,face,keys,inv,mats,pp,pi in cells:
        q=dual_coeff(scale(plus(pp,pi,-1),F(1,2)),face)
        if any(q):curved+=1
        if any(v and PAIRS[k]!=(2,3) for k,v in enumerate(q)):return False
        u,v=[t for t in range(4) if t not in face];j=IDX[x]
        for k,value in enumerate(q):
            if not value:continue
            a,b=PAIRS[k]
            for aa,bb,sgn in ((a,b,1),(b,a,-1)):
                out[(j,aa,u)]=out.get((j,aa,u),F(0))+sgn*value*c[j][bb-2][v]
                out[(j,bb,v)]=out.get((j,bb,v),F(0))+sgn*value*c[j][aa-2][u]
    return curved==6 and not any(out.values())

def mixed_rows(cells,rows,c):
    out=[]
    for j in range(64):
        for gen in (1,2,3,4):
            row={}
            for col,q in rows[6*j+gen].items():
                ci,k=divmod(col,6);a,b=PAIRS[k]
                if not (a<2<=b):raise ValueError('mixed channel support changed')
                x,face,*_=cells[ci];idx=IDX[x];u,v=[h for h in range(4) if h not in face]
                left=8*idx+4*a+u; right=8*idx+4*a+v
                row[left]=row.get(left,F(0))+q*c[idx][b-2][v]
                row[right]=row.get(right,F(0))-q*c[idx][b-2][u]
            out.append({k:v for k,v in row.items() if v})
    return out

def containment_rows():
    # ker C is spanned by two rational vectors on the spatial coordinates;
    # each row tests one A covector on one such vector.
    out=[]
    for j in range(16):
        b=B[4*j:4*j+4];p=next((r for r in (1,2,3) if b[r]),None)
        if p is None:raise ValueError('rank C below 2')
        for a in (0,1):
            for k in (r for r in (1,2,3) if r!=p):
                out.append({8*j+4*a+k:F(b[p]),8*j+4*a+p:F(-b[k])})
    return out

def origin_shear(cells,rows,t):
    c=frames(False)
    c[0][0]=[c[0][0][k]+t*c[0][1][k] for k in range(4)]
    return mixed_rows(cells,rows,c)

def certify_all_origin_shears(cells,rows,m,L):
    """Prove the exact inclusion for *all* complex t, not only samples.

    M(t) is affine in t; only the eight A columns at the origin can vary.
    Every 117-minor of [M(t); L] has degree <= 8.  Exact rank <= 116 at
    nine distinct values makes every such minor identically zero.  A specific
    116-minor has the displayed polynomial, verified by the same degree bound
    and nine values. Its four roots are then checked separately over Q.
    Consequently rank M(t) = rank [M(t); L] = 116 for all t in C.
    """
    selected,columns=independent_rows_and_columns(m)
    if len(columns)!=116:raise AssertionError('origin shear initial rank')
    initial=determinant_minor(m,selected,columns)
    if initial!=10440446835724373949454472970240000000000:
        raise AssertionError('origin shear initial minor')
    changed=origin_shear(cells,rows,F(1))
    affected={col for a,b in zip(m,changed) for col in set(a)|set(b)
              if a.get(col,F(0))!=b.get(col,F(0))}
    if not affected.issubset(set(range(8))):
        raise AssertionError('origin shear degree bound')
    for t in map(F,range(9)):
        mt=origin_shear(cells,rows,t)
        for base,one,current in zip(m,changed,mt):
            for col in set(base)|set(one)|set(current):
                expected_entry=base.get(col,F(0))+t*(one.get(col,F(0))-base.get(col,F(0)))
                if current.get(col,F(0))!=expected_entry:
                    raise AssertionError('origin shear affine dependence')
        if rank(mt+L)!=116:raise AssertionError('augmented rank interpolation')
        expected=initial*(5*t-1)*(7*t-1)*(11*t+1)*(13*t+1)
        if determinant_minor(mt,selected,columns)!=expected:
            raise AssertionError('minor interpolation')
    for t in (F(1,5),F(1,7),F(-1,11),F(-1,13)):
        if rank(origin_shear(cells,rows,t))!=116:
            raise AssertionError('exceptional minor root')

def main():
    owner=Path(__file__).with_name('a4d_curved_stationary_sector_check.py')
    require('PINNED_OWNER_SHA256',sha256(owner.read_bytes()).hexdigest()==OWNER_SHA256)
    cells,rows=build_rows()
    require('FULL_CONNECTION_ROW_COUNT',len(rows)==384 and len(cells)==96)
    encoded='\n'.join(f'{i}:{j}:{q.numerator}/{q.denominator}'
                      for i,row in enumerate(rows) for j,q in sorted(row.items()))+'\n'
    require('ALL_384_OWNER_ROWS_EXACT',sha256(encoded.encode('ascii')).hexdigest()==OWNER_CONNECTION_ROWS_SHA256)
    c=frames(False);s=frames(True);g=general_frames()
    require('ALL_16_C_HAVE_RANK_TWO',len(containment_rows())==64)
    require('SHEARS_ARE_NODEWISE_SL2_AND_NONCONSTANT',len({j%5-2 for j in range(16)})>1)
    require('SOLDER_EULER_ZERO_ALL_FRAMES',all(solder_check(cells,h) for h in (c,s,g)))
    require('BOOST01_EULER_ZERO_ALL_FRAMES',all(boost01_check(cells,rows,h) for h in (c,s,g)))
    m=mixed_rows(cells,rows,c); ms=mixed_rows(cells,rows,s)
    mg=mixed_rows(cells,rows,g); L=containment_rows()
    piv=rank(m,True);r0=len(piv);r1=rank(ms);rg=rank(mg);rstack=rank(m+ms)
    require('MIXED_RANKS_116',r0==116 and r1==116 and rg==116)
    require('CONTAINMENT_ON_ALL_MIXED_KERNELS',rank(m+L)==r0 and rank(ms+L)==r1 and rank(mg+L)==rg)
    require('UNRELATED_CONSTRAINT_IS_NOT_MISTAKEN_FOR_CONTAINMENT',rank(m+[{0:F(1)}])==117)
    require('MIXED_KERNELS_CHANGE_UNDER_NODEWISE_SHEAR',rstack==122)
    require('GENERIC_FRAME_HAS_TRIVIAL_COMMON_MIXED_KERNEL',rank(m+mg)==128)
    witness=next((v for v in null_vectors(piv,128) if any(apply(ms,v))),None)
    require('EXPLICIT_FIXED_A_LOSES_STATIONARITY',witness is not None and not any(apply(m,witness)) and any(apply(ms,witness)))
    require('WITNESS_ROWS_REMAIN_IN_C_PLANE',not any(apply(L,witness)))
    certify_all_origin_shears(cells,rows,m,L)
    print('PASS_ALL_COMPLEX_PARAMETERS_FOR_ORIGIN_SHEAR')
    print('RANKS mixed=116 in all 3 frames; stacks before/shear=122 before/general=128')
    print('SCOPE one rational C; all one-node shears plus two nodewise changes; arbitrary SL2 and global NO-GO remain OPEN')
    print('ACTION naked S_star, L=2; no full-affine or GR conclusion')

if __name__=='__main__':
    main()
