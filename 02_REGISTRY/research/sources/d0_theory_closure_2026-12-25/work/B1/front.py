"""Arithmetic in the comparison of two rows in FRONT_RU.md.

Exact rational witnesses of the strict margins. This program does not
approximate the new functional or attempt a numerical continuum limit.
"""
from fractions import Fraction as Q
from itertools import combinations, product

from variational import algebra, rank


def direction(a,b,A):
    # Orient both Euler rows and x_r as in (F6)-(F7).
    # I/J approaches b/a from below. Reverse orientation is tested separately.
    assert min(a,b,A)>0
    for gap in (Q(1,2),Q(1,65536)):
        I=b*(1-gap)
        J=a
        left,right=a/(A*J),b/(A*I)
        u=(2*left+right)/3
        s=(left+2*right)/3
        width=(1/s+1/u)/2
        # Smooth the constant k' of integral one over a smaller interval.
        # Nonnegative smoothing kernels do not increase its maximum.
        shorter=(width+1/s)/2
        # Smooth l' of height u on a larger interval; add mass outside.
        longer=(width+1/u)/2
        assert 1/shorter<s and width<longer and 0<u*longer<1
        assert a-A*J*u<0 and b-A*I/shorter>0
        assert J*b-I*a>0
        # For I/J above b/a there is no interval of this type.
        opposite=b*(1+gap)
        assert b/(A*opposite)<left
        # (F6) instead allows arbitrarily large I/J.
        for speed in (b,65536*b):
            assert b+A*speed/shorter>0 and a-A*J*u<0
        # A strictly positive row i and an opposite row j fail (F6)
        # when the speed compensates even a large opposite coefficient.
        assert -65536*b*a-J*(-65535*b)<0


def restricted(A,F):
    # Basis of F-perp formed by v_i=e_i - F_i/F_k e_k.
    k=next(i for i,g in enumerate(F) if g)
    indices=[i for i in range(len(F)) if i!=k]
    M=[]
    for i,j in combinations(indices,2):
        M.append([B[i][j]-F[j]*B[i][k]/F[k]-F[i]*B[k][j]/F[k] for B in A])
    return rank(M)


def main():
    A,p,F=algebra()
    n=len(F)
    edges=set()
    count=0
    # Perturb the two relevant derivatives of the same jet and verify
    # the two diagonal derivative coefficients vanish for (F3).
    for r,B in enumerate(A):
        for i,j in product(range(n),repeat=2):
            if not B[i][j]:
                continue
            assert i!=j and B[i][j]==-B[j][i]
            assert not B[i][i] and not B[j][j]
            edges.add(tuple(sorted((i,j))))
            count+=1
            a,b=abs(F[i]),abs(F[j])
            direction(a,b,abs(B[i][j]))
            for new_i,new_j in product((-a,a),(-b,b)):
                now=list(p[r])
                now[j]+=(new_i-F[i])/B[i][j]
                now[i]+=(new_j-F[j])/B[j][i]
                for row,target in ((i,new_i),(j,new_j)):
                    assert (F[row]+sum(B[row][s]*(now[s]-p[r][s])
                                       for s in (i,j)))==target
    assert len(edges)==200
    print('oriented nonzero entries',count,'edges',len(edges),
          'all four sign pairs reachable; strict margins on both sides')
    reached={64}
    while True:
        after=reached.union(*(set(e) for e in edges if set(e)&reached))
        if reached==after:
            break
        reached=after
    assert len(reached)==n
    # Cutting out an entire row must not silently pass a connectivity check.
    reduced={64}
    for _ in range(n):
        reduced=reduced.union(*(set(e) for e in edges
                                if 66 not in e and set(e)&reduced))
    assert 66 not in reduced and len(reduced)==n-1
    test=[F]
    for k in (0,16,64,66,73):
        test.append([Q(i==k) for i in range(n)])
    ranks=[restricted(A,f) for f in test]
    assert ranks==[4]*len(test)
    print('from row 64 reached',len(reached),'restricted ranks',*ranks)
    # Without a second sector the retained two-by-two block cannot
    # alone certify the lower bound four used in the paper.
    for r,B in enumerate(A):
        one=(64,66+r)
        two=one+(65,70+r)
        assert rank([[B[i][j] for j in one] for i in one])==2
        assert rank([[B[i][j] for j in two] for i in two])==4
    # Worst-case staircase offsets, in units of delta.
    for eps,e1,e2 in product((-1,1),repeat=3):
        assert 0<=eps*(e1+2*eps)<=eps*(e2+4*eps)<=5
    print('staircase bounds 0, 5; one-sector minor 2, both sectors 4')


if __name__=='__main__':
    main()
