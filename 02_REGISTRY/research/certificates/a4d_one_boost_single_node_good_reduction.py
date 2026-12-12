#!/usr/bin/env python3
"""Exact F_11 control of every one-node SL(2) frame of the pinned C.

The rank certificate lifts to rational SL(2) matrices whose denominators are
not divisible by 11, with all other frames fixed. It does not cover arbitrary
simultaneous frames or rationals with denominators divisible by 11.
Only the Python standard library is used.
"""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random

import a4d_one_boost_nodewise_sl2_control as base
import a4d_one_boost_all_node_sl2_rank_reduction as reduction

P=11


def require(name,condition):
    if not condition:raise AssertionError(name)
    print('PASS_'+name,flush=True)


def residue(value):
    value=F(value)
    return value.numerator*pow(value.denominator,-1,P)%P


def complement():
    out=[{} for _ in range(128)]
    for site in range(16):
        b=base.B[4*site:4*site+4]
        pivot=next(r for r in (1,2,3) if b[r])
        others=[r for r in (1,2,3) if r!=pivot]
        for role in (0,1):
            for h,r in enumerate(others):out[8*site+4*role+r][4*site+2*role+h]=F(1)
    return out


def join_placements(left,right):
    return [{**a,**{j+64:v for j,v in b.items()}} for a,b in zip(left,right)]


def quotient(matrix):
    # Eliminate the first 64 plane columns. Exactly 52 pivot rows are
    # removed; their row operations are identical for all four pencils.
    pivots={};out=[]
    for source in matrix:
        row={k:residue(v) for k,v in source.items() if residue(v)}
        while any(k<64 for k in row):
            col=min(k for k in row if k<64)
            if col not in pivots:
                f=pow(row[col],-1,P)
                pivots[col]={k:v*f%P for k,v in row.items()}
                break
            f=row[col]
            for k,v in pivots[col].items():
                z=(row.get(k,0)-f*v)%P
                if z:row[k]=z
                else:row.pop(k,None)
        else:out.append({k-64:v for k,v in row.items() if k>=64})
    if len(pivots)!=52 or len(out)!=204:raise AssertionError('plane quotient rank')
    return [[r.get(c,0) for c in range(64)] for r in out]


def selected_rows(identity,order):
    pivots={};selected=[]
    for i in order:
        row=identity[i][:]
        for col in sorted(pivots):
            if row[col]:
                f=row[col]
                row=[(x-f*y)%P for x,y in zip(row,pivots[col])]
        if any(row):
            col=next(j for j,v in enumerate(row) if v)
            f=pow(row[col],-1,P);pivots[col]=[f*v%P for v in row]
            selected.append(i)
            if len(selected)==64:return selected
    raise AssertionError('identity quotient is singular')


def inverse_selected(identity,selected):
    matrix=[identity[r][:]+[int(i==j) for j in range(64)]
            for i,r in enumerate(selected)]
    for col in range(64):
        pivot=next((i for i in range(col,64) if matrix[i][col]),None)
        if pivot is None:raise AssertionError('selected minor is singular')
        matrix[col],matrix[pivot]=matrix[pivot],matrix[col]
        f=pow(matrix[col][col],-1,P)
        matrix[col]=[f*v%P for v in matrix[col]]
        for i in range(64):
            if i!=col and matrix[i][col]:
                f=matrix[i][col]
                matrix[i]=[(x-f*y)%P for x,y in zip(matrix[i],matrix[col])]
    return [row[64:] for row in matrix]


def small_pencils(identity,matrices,selected):
    inverse=inverse_selected(identity,selected);result=[]
    for site in range(16):
        basis=[]
        for k in range(4):
            basis.append([[sum(inverse[4*site+i][r]*matrices[k][selected[r]][4*site+j]
                               for r in range(64))%P for j in range(4)] for i in range(4)])
        result.append(basis)
    return result


def nonzero_determinant(basis,g):
    matrix=[[sum(g[k]*basis[k][i][j] for k in range(4))%P
             for j in range(4)] for i in range(4)]
    for col in range(4):
        pivot=next((i for i in range(col,4) if matrix[i][col]),None)
        if pivot is None:return False
        matrix[col],matrix[pivot]=matrix[pivot],matrix[col]
        inverse=pow(matrix[col][col],-1,P)
        for i in range(col+1,4):
            f=matrix[i][col]*inverse%P
            for j in range(col+1,4):matrix[i][j]=(matrix[i][j]-f*matrix[col][j])%P
    return True


def main():
    owner=Path(__file__).with_name('a4d_curved_stationary_sector_check.py')
    require('OWNER_PIN',sha256(owner.read_bytes()).hexdigest()==base.OWNER_SHA256)
    cells,rows=base.build_rows()
    encoded='\n'.join(f'{i}:{j}:{v.numerator}/{v.denominator}'
                      for i,row in enumerate(rows) for j,v in sorted(row.items()))+'\n'
    require('ALL_384_OWNER_CONNECTION_ROWS',sha256(encoded.encode('ascii')).hexdigest()==base.OWNER_CONNECTION_ROWS_SHA256)
    C=base.frames(False);L=base.containment_rows();T=reduction.placement(C);D=complement()
    M=base.mixed_rows(cells,rows,C);K=reduction.compose(M,T)
    require('PLANE_AND_COMPLEMENT_FORM_Q_BASIS',base.rank(join_placements(T,D))==128)
    require('PLANE_AND_COMPLEMENT_BASIS_GOOD_MOD_11',all(
        next(base.B[4*x+r] for r in (1,2,3) if base.B[4*x+r])%P
        for x in range(16)))
    require('LOWER_PLANE_WEDGE_REDUCTION',K==reduction.wedge_reduced(cells,rows,C))
    require('REDUCED_OPERATOR_RANK_52_AND_CONTAINMENT_RANK_64',base.rank(K)==52 and base.rank(L)==64)

    # Verify the quadratic wedge identity as a polynomial. Each column of
    # M(g)T(g) only uses one site's frame, so common-frame interpolation
    # also proves the identity for independent frames at all 16 sites.
    count=0
    for a in range(3):
        for b in range(3-a):
            for c in range(3-a-b):
                for d in range(3-a-b-c):
                    g=(a,b,c,d);cg=reduction.common_frame(C,g)
                    kg=reduction.compose(base.mixed_rows(cells,rows,cg),reduction.placement(cg))
                    if kg!=reduction.scale_rows(K,a*d-b*c):raise AssertionError('wedge polynomial')
                    count+=1
    require('ALL_NODE_FRAME_WEDGE_IDENTITY',count==15)

    matrices=[]
    for g in ((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)):
        cg=reduction.common_frame(C,g)
        md=reduction.compose(base.mixed_rows(cells,rows,cg),D)
        matrices.append(quotient(join_placements(K,md)))
    identity=[[(matrices[0][r][c]+matrices[3][r][c])%P for c in range(64)]
              for r in range(204)]
    gs=[g for g in product(range(P),repeat=4) if (g[0]*g[3]-g[1]*g[2])%P==1]
    require('SL2_F11_ORDER_1320',len(gs)==1320)
    remaining={(s,g) for s in range(16) for g in gs}
    rng=Random(20261129);counts=[]
    # Six independently selected invertible 64-row minors cover all cases.
    # A change at one node replaces only four quotient columns, so the
    # determinant lemma reduces each test to an exact 4-by-4 determinant.
    for _ in range(6):
        order=list(range(204));rng.shuffle(order)
        selected=selected_rows(identity,order)
        pencils=small_pencils(identity,matrices,selected)
        if not all(nonzero_determinant(p,(1,0,0,1)) and
                   not nonzero_determinant(p,(0,0,0,0)) for p in pencils):
            raise AssertionError('minor positive/negative control')
        remaining={(s,g) for s,g in remaining if not nonzero_determinant(pencils[s],g)}
        counts.append(len(remaining))
    require('ALL_21120_SINGLE_NODE_FRAMES_COVERED',not remaining)
    print('COVERAGE remaining after each minor:',counts)
    print('RESULT rank M=116 for any one node and every rational SL2 frame with good reduction mod 11')
    print('SCOPE all other frames fixed; denominator divisible by 11 and simultaneous frames remain OPEN')


if __name__=='__main__':main()
