#!/usr/bin/env python3
"""Universal all-node SL(2) rank reduction for one pinned one-boost frame.

Pure stdlib and exact rational arithmetic. For any independent nodewise
SL(2,C) frames, rank([M;L])=116. Containment of the mixed kernel is equivalent
to rank(M)=116. This checker does not establish that last rank everywhere.
"""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import a4d_one_boost_nodewise_sl2_control as base


def require(name, value):
    if not value:raise AssertionError(name)
    print('PASS_'+name,flush=True)


def placement(c):
    # A_x[a,r] = sum_h u_x[a,h] C_x[h,r].
    T=[{} for _ in range(128)]
    for x in range(16):
        for a in (0,1):
            for r in range(4):
                for h in (0,1):
                    v=c[x][h][r]
                    if v:T[8*x+4*a+r][4*x+2*a+h]=v
    return T


def compose(rows,T):
    result=[]
    for row in rows:
        target={}
        for k,value in row.items():
            for j,v in T[k].items():target[j]=target.get(j,F(0))+value*v
        result.append({j:v for j,v in target.items() if v})
    return result


def wedge_reduced(cells,rows,c):
    # On A=u_2 C_2+u_3 C_3, A^C_2=-u_3 W and A^C_3=u_2 W.
    # Thus this is determined by W=C_2^C_3, not by the chosen frame.
    out=[]
    for j in range(64):
        for gen in (1,2,3,4):
            row={}
            for col,q in rows[6*j+gen].items():
                ci,k=divmod(col,6);a,b=base.PAIRS[k]
                if not (a<2<=b):raise AssertionError('mixed support')
                x,face,*_=cells[ci];idx=base.IDX[x]
                u,v=[r for r in range(4) if r not in face]
                W=c[idx][0][u]*c[idx][1][v]-c[idx][0][v]*c[idx][1][u]
                variable=4*idx+2*a+(1 if b==2 else 0)
                factor=-q*W if b==2 else q*W
                row[variable]=row.get(variable,F(0))+factor
            out.append({j:v for j,v in row.items() if v})
    return out


def scale_rows(rows,value):
    return [{j:value*v for j,v in row.items() if value*v} for row in rows]


def common_frame(c,g):
    a,b,d,e=map(F,g)
    return [[[a*u[k]+b*v[k] for k in range(4)],
             [d*u[k]+e*v[k] for k in range(4)]] for u,v in c]


def main():
    owner=Path(__file__).with_name('a4d_curved_stationary_sector_check.py')
    require('OWNER_PIN',sha256(owner.read_bytes()).hexdigest()==base.OWNER_SHA256)
    cells,rows=base.build_rows()
    encoded='\n'.join(f'{i}:{j}:{q.numerator}/{q.denominator}'
                      for i,row in enumerate(rows) for j,q in sorted(row.items()))+'\n'
    require('OWNER_384_ROWS',sha256(encoded.encode('ascii')).hexdigest()==base.OWNER_CONNECTION_ROWS_SHA256)
    c=base.frames(False);L=base.containment_rows();T=placement(c)
    M=base.mixed_rows(cells,rows,c);K=compose(M,T)
    require('L_RANK_64',base.rank(L)==64)
    require('PLANE_PLACEMENT_RANK_64',base.rank(T)==64)
    require('L_ANNIHILATES_PLANE_PLACEMENT',not any(compose(L,T)))
    require('REDUCED_OPERATOR_IS_WEDGE_OPERATOR',K==wedge_reduced(cells,rows,c))
    require('REDUCED_OPERATOR_RANK_52',base.rank(K)==52)
    require('BASE_MIXED_RANK_116',base.rank(M)==116)
    require('BASE_SOLDER_AND_BOOST_CHANNELS_ZERO',base.solder_check(cells,c) and
            base.boost01_check(cells,rows,c))

    # Each output column belongs to one site, so its entries depend on that
    # site's 2x2 frame only. They are quadratic in its four entries. Check
    # the exterior-product identity on a degree-2 unisolvent simplex; it then
    # holds identically for every site and for independent complex matrices.
    count=0
    for a in range(3):
        for b in range(3-a):
            for d in range(3-a-b):
                for e in range(3-a-b-d):
                    g=(a,b,d,e);cg=common_frame(c,g);det=a*e-b*d
                    kg=compose(base.mixed_rows(cells,rows,cg),placement(cg))
                    if kg!=scale_rows(K,det):raise AssertionError('wedge frame identity')
                    count+=1
    require('FRAME_DETERMINANT_IDENTITY_AS_POLYNOMIAL',count==15)
    for cg in (base.frames(True),base.general_frames()):
        require('NONUNIFORM_NODEWISE_FRAME_CHECK',compose(base.mixed_rows(cells,rows,cg),placement(cg))==K)
    print('THEOREM for all independent nodewise g_x in SL(2,C): rank [M;L]=64+52=116')
    print('EQUIVALENCE mixed-kernel containment iff rank M=116')
    print('GENERIC rank M=116 on a nonempty Zariski-open set containing the identity')
    print('SCOPE one explicit C; uniform lower bound on rank M and global NO-GO remain OPEN')

if __name__=='__main__':
    main()
