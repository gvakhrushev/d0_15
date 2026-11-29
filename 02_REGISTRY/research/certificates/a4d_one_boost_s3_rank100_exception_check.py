#!/usr/bin/env python3
"""Exact rank-100 S3 lower-frame exception for the pinned one-boost owner.

Eight sites admit a nonzero determinant on the mixed kernel, but the other
eight are identically singular on that kernel. The exhibited mixed witness
fails the remaining rot(2,3) channel; this is not a nondegenerate stationary
solution and makes no claim about other lower frames or physical GR.
"""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

import a4d_one_boost_nodewise_sl2_control as base
import a4d_one_boost_s3_plane_exception_check as s3
import a4d_one_boost_all_node_sl2_rank_reduction as reduction

# C2=e0; each consecutive spatial triple is C3 at one lexicographic site.
B = (
    5,5,5, 0,0,1, 0,1,0, 0,6,6,
    1,0,0, 6,0,6, 6,6,0, 6,6,6,
    2,2,2, 0,0,5, 0,5,0, 0,7,7,
    5,0,0, 7,0,7, 7,7,0, 7,7,7,
)
DEAD = (0,1,2,4,8,9,10,12)
LIVE_PAIRS = {3:(22,17), 5:(21,17), 6:(21,17), 7:(25,22),
              11:(22,19), 13:(21,19), 14:(21,19), 15:(25,22)}


def require(name, value):
    if not value:
        raise AssertionError(name)
    print('PASS_'+name, flush=True)


def frames():
    return [[[F(r == 0) for r in range(4)],
             [F(0)]+[F(B[3*x+r]) for r in range(3)]] for x in range(16)]


def containment(c):
    result=[]
    for x in range(16):
        v=c[x][1]
        p=next((r for r in (1,2,3) if v[r]), None)
        if p is None:
            raise ValueError('rank(C) below two')
        for a in (0,1):
            for r in (j for j in (1,2,3) if j != p):
                result.append({8*x+4*a+r:v[p], 8*x+4*a+p:-v[r]})
    return result


def det_at(c, a, x):
    # det([A0;A1;e0;C3]) is the 3x3 spatial determinant below.
    u=a[8*x+1:8*x+4]
    v=a[8*x+5:8*x+8]
    w=c[x][1][1:]
    return (u[0]*(v[1]*w[2]-v[2]*w[1])
            -u[1]*(v[0]*w[2]-v[2]*w[0])
            +u[2]*(v[0]*w[1]-v[1]*w[0]))


def rot23(cells, rows, a):
    result=[]
    for j in range(64):
        total=F(0)
        for column, q in rows[6*j+5].items():
            ci,k=divmod(column,6)
            if base.PAIRS[k] != (0,1):
                raise ValueError('rot(2,3) channel support changed')
            site,face,*_=cells[ci]
            x=base.IDX[site]
            u,v=[h for h in range(4) if h not in face]
            total+=q*(a[8*x+u]*a[8*x+4+v]-a[8*x+v]*a[8*x+4+u])
        result.append(total)
    return result


def add(u,v):
    return [x+y for x,y in zip(u,v)]


def main():
    owner=Path(__file__).with_name('a4d_curved_stationary_sector_check.py')
    require('OWNER_PIN', sha256(owner.read_bytes()).hexdigest()==base.OWNER_SHA256)
    cells,rows=base.build_rows()
    encoded='\n'.join(f'{i}:{j}:{v.numerator}/{v.denominator}'
                      for i,row in enumerate(rows) for j,v in sorted(row.items()))+'\n'
    require('ALL_384_OWNER_CONNECTION_ROWS',sha256(encoded.encode('ascii')).hexdigest()==base.OWNER_CONNECTION_ROWS_SHA256)
    c=frames();L=containment(c);M=base.mixed_rows(cells,rows,c)
    require('S3_EQUIVARIANT_RANK_TWO_LOWER_FRAMES',s3.invariant_s3(c) and base.rank(L)==64)
    require('SOLDER_AND_BOOST01_ZERO',base.solder_check(cells,c) and base.boost01_check(cells,rows,c))
    pivots=base.rank(M,True);basis=list(base.null_vectors(pivots,128))
    require('MIXED_RANK_100_NULLITY_28',len(pivots)==100 and len(basis)==28)
    require('BASIS_IN_MIXED_KERNEL',all(not any(base.apply(M,v)) for v in basis))
    require('AUGMENTED_RANK_112',base.rank(M+L)==112)
    K=reduction.compose(M,reduction.placement(c))
    require('LOWER_WEDGE_REDUCTION_RANK_48',K==reduction.wedge_reduced(cells,rows,c) and base.rank(K)==48)

    # A determinant is quadratic in A. Diagonal and polarized coefficients
    # on the exact nullspace basis prove it vanishes for the *whole* kernel.
    tests=0
    for x in DEAD:
        for i,u in enumerate(basis):
            if det_at(c,u,x):
                raise AssertionError('nonzero basis determinant at singular site')
            tests+=1
            for v in basis[:i]:
                if det_at(c,add(u,v),x):
                    raise AssertionError('nonzero polarization at singular site')
                tests+=1
    require('EIGHT_SITES_SINGULAR_ON_ENTIRE_MIXED_KERNEL',tests==8*(28+28*27//2))

    # At every other site show a concrete nonzero determinant in the kernel.
    require('LIVE_AND_DEAD_PARTITION_ALL_SITES',set(DEAD).isdisjoint(LIVE_PAIRS) and set(DEAD)|set(LIVE_PAIRS)==set(range(16)))
    for x,(i,j) in LIVE_PAIRS.items():
        if not det_at(c,add(basis[i],basis[j]),x):
            raise AssertionError('expected nonzero mixed determinant at site '+str(x))
    require('EIGHT_OTHER_SITES_ADMIT_NONZERO_MIXED_DETERMINANT',True)

    witness=add(basis[22],basis[17])
    require('WITNESS_MIXED_ZERO_AND_NONZERO_AT_SITE_3',not any(base.apply(M,witness)) and det_at(c,witness,3)!=0)
    remaining=rot23(cells,rows,witness)
    require('WITNESS_FAILS_REMAINING_ROT23',sum(bool(v) for v in remaining)==26)
    print('RESULT rank M=100, nullity=28, rank [M;L]=112; reduced rank=48')
    print('RESULT 8 sites identically singular on ker M; 8 sites admit nonzero mixed determinants')
    print('SCOPE mixed witness violates rot(2,3); no nondegenerate stationary or GR result')


if __name__=='__main__':
    main()
