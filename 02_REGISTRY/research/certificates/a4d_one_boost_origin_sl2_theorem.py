#!/usr/bin/env python3
"""All SL(2,C) changes at the origin for one pinned one-boost lower frame.

Pure stdlib. The 15 other frames and the explicit C carrier stay fixed.
A polynomial-minor argument certifies the entire group, not sampled g.
It does not prove the analogous statement for simultaneous 16-node changes.
"""
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from pathlib import Path

import a4d_one_boost_nodewise_sl2_control as base


def require(name, condition):
    if not condition:
        raise AssertionError(name)
    print('PASS_' + name, flush=True)


def matrix_for(cells, rows, g, augmented):
    c = base.frames(False)
    u, v = c[0]
    a,b,d,e = map(F,g)
    c[0] = [[a*u[k] + b*v[k] for k in range(4)],
            [d*u[k] + e*v[k] for k in range(4)]]
    result = base.mixed_rows(cells, rows, c)
    return result + base.containment_rows() if augmented else result


def residual_pencil(cells, rows, augmented):
    """Eliminate the 120 unchanged columns using only constant pivots.

    Each residual entry is a 5-tuple of coefficients of 1,a,b,c,d.
    The row operations are invertible and independent of these parameters.
    """
    m0 = matrix_for(cells, rows, (0,0,0,0), augmented)
    basis = [matrix_for(cells, rows, g, augmented) for g in
             ((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1))]
    pivots = {}; residuals = []
    for i, source in enumerate(m0):
        constant = {j:v for j,v in source.items() if j >= 8 and v}
        unknown = [[source.get(j,F(0))] +
                   [m[i].get(j,F(0)) - source.get(j,F(0)) for m in basis]
                   for j in range(8)]
        for m in basis:
            if any(m[i].get(j,F(0)) != source.get(j,F(0))
                   for j in set(source) | set(m[i]) if j >= 8):
                raise AssertionError('non-origin column changed')
        while constant:
            col = min(constant)
            if col not in pivots:
                pivot = constant[col]
                pivots[col] = ({j:v/pivot for j,v in constant.items()},
                               [[v/pivot for v in e] for e in unknown])
                break
            old, old_unknown = pivots[col]
            factor = constant[col]
            for j,value in old.items():
                x = constant.get(j,F(0)) - factor*value
                if x: constant[j] = x
                else: constant.pop(j,None)
            unknown = [[unknown[j][k] - factor*old_unknown[j][k] for k in range(5)]
                       for j in range(8)]
        else:
            if any(any(v for v in entry) for entry in unknown):
                residuals.append(unknown)
    return len(pivots), residuals


def ev_pencil(pencil, g):
    values = (F(1),) + tuple(map(F,g))
    out=[]
    for row in pencil:
        new={}
        for j,e in enumerate(row):
            value=sum((x*y for x,y in zip(e,values)), F(0))
            if value:new[j]=value
        out.append(new)
    return out


def p_add(a,b):
    out=dict(a)
    for exp,value in b.items():
        out[exp]=out.get(exp,F(0))+value
        if not out[exp]:del out[exp]
    return out


def p_mul(a,b):
    out={}
    for ea,va in a.items():
        for eb,vb in b.items():
            key=tuple(x+y for x,y in zip(ea,eb))
            out[key]=out.get(key,F(0))+va*vb
    return {k:v for k,v in out.items() if v}


def p_scale(a,value):return {k:value*v for k,v in a.items() if value*v}


def p_linear(entry):
    result={}
    for j,value in enumerate(entry):
        if value:
            key=[0]*4
            if j:key[j-1]=1
            key=tuple(key);result[key]=result.get(key,F(0))+value
    return {k:v for k,v in result.items() if v}


def minor4(pencil, selected_rows, selected_cols):
    result={}
    for perm in permutations(range(4)):
        inversions=sum(perm[i]>perm[j] for i in range(4) for j in range(i+1,4))
        term={(0,0,0,0):F((-1)**inversions)}
        for i in range(4):
            term=p_mul(term,p_linear(pencil[selected_rows[i]][selected_cols[perm[i]]]))
        result=p_add(result,term)
    return result


def specialize_b0_d1(poly,a):
    # Substitute (a,b,c,d)=(a,0,t,1), returning coefficients in Q[t].
    result=[F(0)]*5
    for (ea,eb,ec,ed),value in poly.items():
        if eb==0:result[ec]+=value*a**ea
    while len(result)>1 and not result[-1]:result.pop()
    return result


def gcd_univariate(a,b):
    def trim(p):
        while p and not p[-1]:p.pop()
        return p
    a=trim(a[:]);b=trim(b[:])
    while b:
        r=a[:]
        while len(r)>=len(b) and r:
            factor=r[-1]/b[-1];shift=len(r)-len(b)
            for j,value in enumerate(b):r[j+shift]-=factor*value
            trim(r)
        a,b=b,r
    return [v/a[-1] for v in a] if a else []


def main():
    owner=Path(__file__).with_name('a4d_curved_stationary_sector_check.py')
    require('PINNED_OWNER',sha256(owner.read_bytes()).hexdigest()==base.OWNER_SHA256)
    cells,rows=base.build_rows()
    encoded='\n'.join(f'{i}:{j}:{q.numerator}/{q.denominator}'
                      for i,row in enumerate(rows) for j,q in sorted(row.items()))+'\n'
    require('ALL_OWNER_CONNECTION_ROWS',sha256(encoded.encode('ascii')).hexdigest()==base.OWNER_CONNECTION_ROWS_SHA256)
    rank_m, m = residual_pencil(cells,rows,False)
    rank_aug, aug = residual_pencil(cells,rows,True)
    require('CONSTANT_BLOCK_RANKS_112',rank_m==rank_aug==112)
    require('EXPECTED_RESIDUAL_SHAPES',len(m)==94 and len(aug)==158)
    require('MIXED_PENCIL_IS_HOMOGENEOUS',all(not e[0] for row in m for e in row))

    # A 5-minor of the residual augmented pencil has total degree <= 5 in
    # (a,b,c,d). The lattice {nonnegative integers with sum <= 5} is a
    # unisolvent interpolation set: in the falling-factorial basis its
    # evaluation matrix is triangular with nonzero diagonal.
    count=0
    for a in range(6):
        for b in range(6-a):
            for c in range(6-a-b):
                for d in range(6-a-b-c):
                    if base.rank(ev_pencil(aug,(a,b,c,d)))>4:
                        raise AssertionError('augmented five-minor interpolation')
                    count+=1
    require('ALL_AUGMENTED_FIVE_MINORS_VANISH_IDENTICALLY',count==126)

    # Two homogeneous degree-four minors show b=0 and then a=2d or 3a=2d
    # at every possible lower-rank point. On SL(2), b=0 implies a*d=1,
    # so d != 0 and scale d to 1. The next two minors have coprime
    # univariate specializations for each remaining branch.
    cols=(1,2,5,6)
    p0=minor4(m,(6,7,14,15),cols)
    factors=((0,1,5,0,-2),(0,1,7,0,-2),
             (0,3,11,0,-2),(0,3,13,0,-2))
    expected={(0,0,0,0):F(-625,729)}
    for factor in factors:expected=p_mul(expected,p_linear(factor))
    require('FIRST_FOUR_MINOR_FACTORIZATION',p0==expected)
    pb=minor4(m,(0,1,2,3),cols)
    require('B_FOURTH_POWER_MINOR',pb=={(0,4,0,0):F(-10000,9)})
    p3=minor4(m,(6,14,32,33),cols)
    p4=minor4(m,(14,6,32,36),cols)
    for a in (F(2),F(2,3)):
        if gcd_univariate(specialize_b0_d1(p3,a),specialize_b0_d1(p4,a)) != [F(1)]:
            raise AssertionError('exceptional branch has common complex root')
    require('EXCEPTIONAL_BRANCH_MINORS_HAVE_NO_COMMON_ROOT',True)
    require('BASE_SOLDER_AND_BOOST_CHANNELS_ZERO',base.solder_check(cells,base.frames(False)) and
            base.boost01_check(cells,rows,base.frames(False)))
    print('THEOREM all g in SL(2,C) at the origin: rank M = rank [M;L] = 116')
    print('SCOPE explicit C; remaining 15 sites fixed; simultaneous nodewise SL2 and global NO-GO OPEN')

if __name__ == '__main__':
    main()
