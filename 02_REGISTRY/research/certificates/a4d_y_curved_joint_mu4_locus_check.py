#!/usr/bin/env python3
# D0_CI_TIMEOUT_SECONDS=600
"""Exact quarter-wave torsion locus of the full curved z=1 joint Bloch symbol.

Builds the literal 96 connection rows and 40 phase-resolved metric rows from
the current curved-Y face Hessian owners, compiles their finite Laurent
stencil once, then evaluates all 256 characters of mu_4^4. All ranks are
exact over Q(i).

This is deliberately a mu_4^4 certificate, not an all-Bloch theorem.
"""
from __future__ import annotations
from collections import defaultdict
from itertools import product
from math import isqrt
import sympy as sp
import a4d_y_curved_response_quotient_check as B
import a4d_y_curved_normaljet_compatibility_check as C

ROOTS=(sp.Integer(1),sp.I,sp.Integer(-1),-sp.I)

def ck(n,c):
    if not c: raise AssertionError(n)
    print("PASS_"+n,flush=True)

def mon(lam,d):
    out=sp.Integer(1)
    for r,e in enumerate(d): out*=lam[r]**e
    return out

def compile_stencil():
    """Build the literal full joint symbol as exact Laurent coefficient maps."""
    _H,labels,faces0=B.action_connection_hessian(sp.Integer(1))
    faces=C.with_base_phases(faces0)
    idx={x:i for i,x in enumerate(labels)}
    unit=[B.I4[:,j] for j in range(4)]
    aterms=defaultdict(lambda:sp.zeros(96))
    qterms=defaultdict(lambda:sp.zeros(40,96))

    for phase,a,b,locs,local,Hloc,factors in faces:
        shifts=[(0,0,0,0),tuple(int(r==a) for r in range(4)),
                tuple(int(r==b) for r in range(4)),(0,0,0,0)]
        slot=[]
        for shift in shifts: slot += [shift]*6
        for ii,(_pi,_gi,gi) in enumerate(local):
            for jj,(_pj,_gj,gj) in enumerate(local):
                d=tuple(slot[jj][r]-slot[ii][r] for r in range(4))
                aterms[d][gi,gj]+=Hloc[ii,jj]
        u,v=[j for j in range(4) if j not in (a,b)]
        darea=[]
        for qa,qb in B.SYM:
            dS=B.metric_lift(qa,qb)
            darea.append(B.wedge(dS[:,u],unit[v])+B.wedge(unit[u],dS[:,v]))
        for pos,(q,role,inverse) in enumerate(locs):
            for g,X in enumerate(B.GEN):
                dFfactor=-X*factors[pos] if inverse else factors[pos]*X
                dP=B.I4
                for n,F in enumerate(factors):
                    dP=dP*(dFfactor if n==pos else F)
                dF=(dP-B.linv(dP))/2
                dFb=B.biv(dF)
                gi=idx[(q,role,g)]
                for mi,area in enumerate(darea):
                    val=sp.cancel(B.orientation(a,b)*(area.T*B.G2*B.STAR*dFb)[0])
                    qterms[shifts[pos]][10*phase+mi,gi]+=val
    return aterms,qterms

def joint_symbol(lam,aterms,qterms):
    A=sum((mon(lam,d)*M for d,M in aterms.items()),sp.zeros(96))
    Cmat=sum((mon(lam,d)*M for d,M in qterms.items()),sp.zeros(40,96))
    return A.col_join(Cmat)

def exact_rank(M):
    return M.to_DM(extension=True).rank()

def has_diagonal_mu4_covariance(terms,row_phase,col_phase):
    """Check the exact phase-weight congruence for each Laurent coefficient."""
    for d,M in terms.items():
        degree=sum(d)
        for (r,c),value in M.todok().items():
            if value and (degree-(col_phase(c)-row_phase(r)))%4:
                return False
    return True

def diagonal_mu4_transport(omega):
    """Unitary row/column phase actions implementing Q(omega*lambda)=R Q(lambda) D."""
    R=sp.zeros(136)
    D=sp.zeros(96)
    for row in range(136):
        phase=row//24 if row<96 else (row-96)//10
        R[row,row]=omega**(-phase)
    for col in range(96):
        D[col,col]=omega**(col//24)
    return R,D

def check_transport_identity(aterms,qterms,lam,omega):
    Q=joint_symbol(lam,aterms,qterms)
    shifted=joint_symbol(tuple(sp.simplify(omega*x) for x in lam),aterms,qterms)
    R,D=diagonal_mu4_transport(omega)
    return (shifted-R*Q*D).applyfunc(sp.simplify)==sp.zeros(136,96)

def lipschitz_frobenius_upper(aterms,qterms,scale=10**6):
    """Rational L with ||Q(theta)-Q(theta0)||_F <= L ||theta-theta0||_inf."""
    L=sp.Integer(0)
    for d in set(aterms)|set(qterms):
        entries=list(aterms.get(d,sp.zeros(96)))
        entries+=list(qterms.get(d,sp.zeros(40,96)))
        assert all(x.is_Rational for x in entries)
        squared_norm=sum(x*x for x in entries)
        p,q=map(int,sp.fraction(squared_norm))
        n=isqrt((p*scale*scale)//q)
        while n*n*q<p*scale*scale: n+=1
        norm_upper=sp.Rational(n,scale)
        assert norm_upper**2>=squared_norm
        L+=norm_upper*sum(abs(x) for x in d)
    return sp.factor(L)

def run():
    aterms,qterms=compile_stencil()
    ck("JOINT_SHAPE",joint_symbol(ROOTS,aterms,qterms).shape==(136,96))
    ck("DIAGONAL_MU4_STENCIL_COVARIANCE",
       has_diagonal_mu4_covariance(aterms,lambda r:r//24,lambda c:c//24)
       and has_diagonal_mu4_covariance(qterms,lambda r:r//10,lambda c:c//24))
    lam_test=(sp.Integer(1),sp.I,sp.Integer(-1),-sp.I)
    ck("FULL_MATRIX_DIAGONAL_MU4_TRANSPORT",
       all(check_transport_identity(aterms,qterms,lam_test,omega)
           for omega in (sp.I,-sp.Integer(1),-sp.I)))
    R,D=diagonal_mu4_transport(sp.I)
    ck("DIAGONAL_MU4_TRANSPORT_UNITARY",
       R.conjugate().T*R==sp.eye(136) and D.conjugate().T*D==sp.eye(96))
    ck("HOSTILE_SHIFTED_METRIC_PHASE_REJECTED",
       not has_diagonal_mu4_covariance(qterms,
           lambda r:(r//10+1)%4,lambda c:c//24))
    lip=lipschitz_frobenius_upper(aterms,qterms)
    ck("EXACT_GLOBAL_ANGULAR_LIPSCHITZ_BOUND",lip>0)
    print("L_ANGLE_LE",lip,flush=True)
    print("L_CAYLEY_CHART_LE",sp.factor(2*lip),flush=True)

    folded=[]; regular=0
    for ids in product(range(4),repeat=4):
        lam=tuple(ROOTS[i] for i in ids)
        rank=exact_rank(joint_symbol(lam,aterms,qterms))
        if rank<96:
            folded.append((ids,rank))
            ck("SINGULAR_IS_DIAGONAL_"+"".join(map(str,ids)),
               len(set(ids))==1 and rank==95)
        else:
            regular+=1

    ck("MU4_EXACT_SINGULAR_SET",
       folded==[((j,j,j,j),95) for j in range(4)])
    ck("MU4_REGULAR_COUNT_252",regular==252)

    for ids,rank in folded:
        # Exact rank 95 of a 136x96 matrix is already nullity one.
        ck("FOLDED_NULLITY_ONE_"+str(ids[0]),rank==95 and 96-rank==1)

    print("TERMINAL A4D-Y-CURVED-JOINT-MU4-LOCUS-CERTIFIED")
    print("SCOPE exact mu_4^4 torsion grid only; no all-Bloch zero-locus claim")

if __name__=="__main__":
    run()
