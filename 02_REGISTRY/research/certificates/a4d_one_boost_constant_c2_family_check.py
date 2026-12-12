#!/usr/bin/env python3
"""Exact non-S3 constant-C2 family and one all-frame-orbit reduction.

The 15-dimensional space is restricted to C2=e0 and C3[0]=0; it is not the
space of all admissible lower frames. The all-node statement concerns one
explicit nonsymmetric field and is generic in its independent SL2 frames.
"""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

import a4d_one_boost_nodewise_sl2_control as base
import a4d_one_boost_s3_plane_exception_check as s3
import a4d_one_boost_all_node_sl2_rank_reduction as reduction

B=(
    -1,-1,-1, 0,0,-2, 0,-2,0, -3,-3,-3,
    -3,0,0, -4,-3,-3, -4,-3,-3, -1,0,0,
    -2,-1,-2, -1,-1,2, -2,-2,-2, -3,-2,2,
    -1,-1,-1, -2,-3,1, -1,-2,-3, 0,0,3,
)


def require(name, value):
    if not value:
        raise AssertionError(name)
    print('PASS_'+name,flush=True)


def make_frames(spatial):
    return [[[F(r==0) for r in range(4)], [F(0)]+[F(z) for z in spatial[3*x:3*x+3]]]
            for x in range(16)]


def containment(c):
    result=[]
    for x in range(16):
        v=c[x][1];p=next((r for r in (1,2,3) if v[r]),None)
        if p is None:
            raise ValueError('rank(C) below two')
        for a in (0,1):
            for r in (j for j in (1,2,3) if j!=p):
                result.append({8*x+4*a+r:v[p],8*x+4*a+p:-v[r]})
    return result


def family_rank(cells,rows):
    # In this gauge, the solder and boost01 equations are homogeneous and
    # linear in the 48 spatial entries of C3. Reconstruct all coefficients.
    zero=make_frames([0]*48)
    if any(s3.solder_vector(cells,zero)+s3.boost_vector(cells,rows,zero)):
        raise AssertionError('unexpected affine term')
    coeff=[{} for _ in range(320)]
    for k in range(48):
        e=[int(j==k) for j in range(48)]
        c=make_frames(e)
        vector=s3.solder_vector(cells,c)+s3.boost_vector(cells,rows,c)
        for i,v in enumerate(vector):
            if v:
                coeff[i][k]=v
    return base.rank(coeff)


def main():
    owner=Path(__file__).with_name('a4d_curved_stationary_sector_check.py')
    require('OWNER_PIN',sha256(owner.read_bytes()).hexdigest()==base.OWNER_SHA256)
    cells,rows=base.build_rows()
    encoded='\n'.join(f'{i}:{j}:{v.numerator}/{v.denominator}'
                      for i,row in enumerate(rows) for j,v in sorted(row.items()))+'\n'
    require('ALL_384_OWNER_CONNECTION_ROWS',sha256(encoded.encode('ascii')).hexdigest()==base.OWNER_CONNECTION_ROWS_SHA256)
    require('GAUGE_FIXED_48_VARIABLE_FAMILY_RANK_33',family_rank(cells,rows)==33)
    c=make_frames(B);L=containment(c);M=base.mixed_rows(cells,rows,c)
    require('ALL_LOWER_FRAMES_RANK_TWO_AND_NOT_S3',base.rank(L)==64 and not s3.invariant_s3(c))
    require('SOLDER_AND_BOOST01_ZERO',base.solder_check(cells,c) and base.boost01_check(cells,rows,c))
    require('MIXED_AND_AUGMENTED_RANK_116',base.rank(M)==116 and base.rank(M+L)==116)
    T=reduction.placement(c);K=reduction.compose(M,T)
    require('PLACEMENT_SPANS_CONTAINMENT',base.rank(T)==64 and not any(reduction.compose(L,T)))
    require('LOWER_WEDGE_REDUCTION_RANK_52',K==reduction.wedge_reduced(cells,rows,c) and base.rank(K)==52)
    count=0
    for a in range(3):
        for b in range(3-a):
            for d in range(3-a-b):
                for e in range(3-a-b-d):
                    cg=reduction.common_frame(c,(a,b,d,e))
                    kg=reduction.compose(base.mixed_rows(cells,rows,cg),reduction.placement(cg))
                    if kg!=reduction.scale_rows(K,a*e-b*d):
                        raise AssertionError('frame wedge polynomial')
                    count+=1
    require('FRAME_DETERMINANT_IDENTITY_AS_POLYNOMIAL',count==15)
    print('RESULT gauge-fixed linear family dimension 48-33=15, before rank-two restriction')
    print('RESULT one explicit nonsymmetric C has rank M=rank [M;L]=116')
    print('RESULT its independent nodewise SL2(C) orbit has augmented rank 116 and generic containment')
    print('SCOPE exceptional frames, other C and the full stationary/physical problem remain OPEN')


if __name__=='__main__':
    main()
