#!/usr/bin/env python3
"""Exact S3-symmetric one-boost control and a row-containment counterexample.

For one explicit rank-two lower frame C, the 256 mixed equations have rank
104, but adjoining the plane-containment equations increases the rank to 112.
An explicit fully degenerate joint Euler-zero witness defeats the stronger
claim row(A_x) subset row(C_x). Every determinant nevertheless vanishes on
this example's *entire* mixed kernel, checked as a quadratic identity.
No universal S3-family, arbitrary-frame, full-affine or GR claim is made.
"""
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import a4d_one_boost_nodewise_sl2_control as base
import a4d_one_boost_all_node_sl2_rank_reduction as reduction

B=(0,1,1,1, 0,0,0,-3, 0,0,-3,0, 0,-1,-2,-2,
   0,-3,0,0, 0,-2,-1,-2, 0,-2,-2,-1, 0,-1,-1,-1,
   0,8,8,8, 0,8,8,-3, 0,8,-3,8, 0,3,-3,-3,
   0,-3,8,8, 0,-3,3,-3, 0,-3,-3,3, 0,2,2,2)


def require(name, value):
    if not value:raise AssertionError(name)
    print('PASS_'+name,flush=True)


def frame():
    return [[[F(r==0) for r in range(4)],[F(B[4*x+r]) for r in range(4)]]
            for x in range(16)]


def containment_rows():
    out=[]
    for x in range(16):
        b=B[4*x:4*x+4];pivot=next((r for r in (1,2,3) if b[r]),None)
        if pivot is None:raise ValueError('C rank below two')
        for a in (0,1):
            for k in (r for r in (1,2,3) if r!=pivot):
                out.append({8*x+4*a+k:F(b[pivot]),8*x+4*a+pivot:F(-b[k])})
    return out


def invariant_s3(c):
    for perm in permutations((1,2,3)):
        for x in base.SITES:
            y=[x[0],0,0,0]
            for old in (1,2,3):y[perm[old-1]]=x[old]
            cx=c[base.IDX[x]];cy=c[base.IDX[tuple(y)]]
            for h in (0,1):
                if cx[h][0]!=cy[h][0]:return False
                for old in (1,2,3):
                    if cx[h][old]!=cy[h][perm[old-1]]:return False
    return True


def solder_vector(cells,c):
    result=[F(0)]*256
    for x,face,keys,inv,mats,pp,pi in cells:
        q=base.dual_coeff(base.scale(base.plus(pp,pi,-1),F(1,2)),face)
        if any(v and base.PAIRS[k]!=(2,3) for k,v in enumerate(q)):
            raise ValueError('solder curvature support changed')
        u,v=[t for t in range(4) if t not in face];j=base.IDX[x]
        for k,value in enumerate(q):
            if not value:continue
            a,b=base.PAIRS[k]
            for aa,bb,sgn in ((a,b,1),(b,a,-1)):
                result[16*j+4*u+aa]+=sgn*value*c[j][bb-2][v]
                result[16*j+4*v+bb]+=sgn*value*c[j][aa-2][u]
    return result


def boost_vector(cells,rows,c):
    result=[]
    for j in range(64):
        total=F(0)
        for col,value in rows[6*j].items():
            ci,k=divmod(col,6)
            if base.PAIRS[k]!=(2,3):raise ValueError('boost channel support changed')
            x,face,*_=cells[ci];u,v=[t for t in range(4) if t not in face]
            total+=value*base.bivector(c[base.IDX[x]],2,3,u,v)
        result.append(total)
    return result


def s3_family_rank(cells,rows):
    # Gauge-fix C2=e0 and C3[0]=0. A spatially S3-equivariant C3
    # has 12 coordinate classes (x0, spatial Hamming weight, x_j).
    classes=sorted({(x[0],sum(x[1:]),x[j])
                    for x in base.SITES for j in (1,2,3)})
    if len(classes)!=12:raise AssertionError('unexpected S3 orbit count')
    zero=[[[F(r==0) for r in range(4)],[F(0)]*4] for _ in base.SITES]
    if any(solder_vector(cells,zero)+boost_vector(cells,rows,zero)):
        raise AssertionError('nonlinear S3 family baseline')
    coefficients=[{} for _ in range(320)]
    for k,cls in enumerate(classes):
        c=[[[F(r==0) for r in range(4)],
            [F(0)]+[F((x[0],sum(x[1:]),x[j])==cls) for j in (1,2,3)]]
           for x in base.SITES]
        vector=solder_vector(cells,c)+boost_vector(cells,rows,c)
        for i,value in enumerate(vector):
            if value:coefficients[i][k]=value
    return base.rank(coefficients)


def q(v):return v[0]*v[3]-v[1]*v[2]


def changed(c,mode):
    out=[]
    for x,(u,v) in enumerate(c):
        if mode=='shear':g=((F(1),F(x%5-2)),(F(0),F(1)))
        else:
            a=F((1,2,-1)[x%3]);b=F(x%3-1);z=F((x//3)%3-1)
            g=((a,a*b),(z*a,z*a*b+1/a))
        if g[0][0]*g[1][1]-g[0][1]*g[1][0]!=1:raise ValueError('not SL2')
        out.append([[g[0][0]*u[k]+g[0][1]*v[k] for k in range(4)],
                    [g[1][0]*u[k]+g[1][1]*v[k] for k in range(4)]])
    return out


def main():
    owner=Path(__file__).with_name('a4d_curved_stationary_sector_check.py')
    require('OWNER_PIN',sha256(owner.read_bytes()).hexdigest()==base.OWNER_SHA256)
    cells,rows=base.build_rows()
    encoded='\n'.join(f'{i}:{j}:{v.numerator}/{v.denominator}'
                      for i,row in enumerate(rows) for j,v in sorted(row.items()))+'\n'
    require('ALL_384_OWNER_CONNECTION_ROWS',sha256(encoded.encode('ascii')).hexdigest()==base.OWNER_CONNECTION_ROWS_SHA256)
    C=frame();L=containment_rows();M=base.mixed_rows(cells,rows,C)
    require('EXPLICIT_FRAME_S3_EQUIVARIANT',invariant_s3(C))
    require('ALL_C_PLANES_RANK_TWO',base.rank(L)==64)
    require('S3_LOWER_FRAME_FAMILY_HAS_SEVEN_PARAMETERS',s3_family_rank(cells,rows)==5)
    require('SOLDER_AND_BOOST01_ZERO',base.solder_check(cells,C) and base.boost01_check(cells,rows,C))
    pivots=base.rank(M,True);basis=list(base.null_vectors(pivots,128))
    require('MIXED_RANK_104_NULLITY_24',len(pivots)==104 and len(basis)==24)
    require('CONTAINMENT_AUGMENTED_RANK_112',base.rank(M+L)==112)
    require('COMPUTED_BASIS_IN_MIXED_KERNEL',all(not any(base.apply(M,v)) for v in basis))
    witness=basis[8];projection=base.apply(L,witness)
    require('EXACT_ROW_CONTAINMENT_COUNTEREXAMPLE',projection[4]==-8 and not any(base.apply(M,witness)))
    require('WITNESS_AT_0001_HAS_TRANSVERSE_A_ROW',witness[8:12]==[F(0),F(8,3),F(8,3),F(0)] and
            C[1]==[[F(1),F(0),F(0),F(0)],[F(0),F(0),F(0),F(-3)]])
    require('LAST_UPPER_ROW_ZERO',all(witness[8*x+4+r]==0 for x in range(16) for r in range(4)))
    require('ROT23_CHANNEL_ONLY_B01',all(base.PAIRS[k%6]==(0,1)
            for j in range(64) for k in rows[6*j+5]))
    # Last row A1=0 makes every B01 vanish, so rot23 also vanishes;
    # boost01, the mixed channels and solder were checked above.
    require('DEGENERATE_WITNESS_FULL_EULER_ZERO',not any(base.apply(M,witness)))

    # For each site the four projection coordinates are two linear forms
    # on each upper row in a basis of ker(C). Their 2x2 determinant vanishes
    # exactly when the four coframe rows are dependent. Its restriction to
    # ker M is a quadratic polynomial in the 24 nullspace coordinates.
    # Check each diagonal coefficient and every polarization coefficient.
    tests=0
    for x in range(16):
        pp=[base.apply(L[4*x:4*x+4],v) for v in basis]
        for i,u in enumerate(pp):
            if q(u):raise AssertionError('nonzero determinant on basis')
            tests+=1
            for v in pp[:i]:
                if q([a+b for a,b in zip(u,v)]):
                    raise AssertionError('nonzero polarized determinant')
                tests+=1
        # Negative control: two independent quotient directions must not be
        # mistaken for a dependent 4x4 coframe.
        b=B[4*x:4*x+4];p=next(j for j in (1,2,3) if b[j]);r,s=[j for j in (1,2,3) if j!=p]
        sample=[F(0)]*128;sample[8*x+r]=1;sample[8*x+4+s]=1
        if not q(base.apply(L[4*x:4*x+4],sample)):
            raise AssertionError('determinant negative control')
    require('ALL_SITE_DETERMINANTS_ZERO_ON_ENTIRE_MIXED_KERNEL',tests==4800)

    # The following reduction is independent of the choice of SL(2) frame
    # at each site: the reduced operator depends only on C2 wedge C3.
    T=reduction.placement(C);K=reduction.compose(M,T)
    require('PLANE_PLACEMENT_RANK_64',base.rank(T)==64)
    require('PLANE_PLACEMENT_IN_CONTAINMENT_KERNEL',not any(reduction.compose(L,T)))
    require('REDUCED_OPERATOR_IS_WEDGE_OPERATOR',K==reduction.wedge_reduced(cells,rows,C))
    require('REDUCED_OPERATOR_RANK_48',base.rank(K)==48)
    count=0
    for a in range(3):
        for b in range(3-a):
            for d in range(3-a-b):
                for e in range(3-a-b-d):
                    cg=reduction.common_frame(C,(a,b,d,e));det=a*e-b*d
                    kg=reduction.compose(base.mixed_rows(cells,rows,cg),reduction.placement(cg))
                    if kg!=reduction.scale_rows(K,det):raise AssertionError('wedge frame identity')
                    count+=1
    require('FRAME_DETERMINANT_IDENTITY_AS_POLYNOMIAL',count==15)
    for mode in ('shear','general'):
        c=changed(C,mode);mat=base.mixed_rows(cells,rows,c)
        require('CHANGED_FRAME_'+mode.upper()+'_SOLDER_BOOST_ZERO',base.solder_check(cells,c) and base.boost01_check(cells,rows,c))
        require('CHANGED_FRAME_'+mode.upper()+'_CONTAINMENT',base.rank(mat)==112 and base.rank(mat+L)==112)
        require('CHANGED_FRAME_'+mode.upper()+'_REDUCED_INVARIANT',reduction.compose(mat,reduction.placement(c))==K)
    print('RESULT rank M=104, rank [M;L]=112, so row containment fails at identity')
    print('RESULT nevertheless all 16 determinants vanish identically on its whole mixed kernel')
    print('RESULT for all nodewise SL2(C) frames rank [M;L]=64+48=112')
    print('RESULT generic frames have rank M=112 and mixed-kernel containment')
    print('SCOPE one explicit S3 plane family member; arbitrary exceptional frames and other C remain OPEN')

if __name__=='__main__':
    main()
