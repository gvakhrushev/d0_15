"""Test the otherwise undetermined scalar C at the old contact of #334.

For every temporal origin in the free window (the data are spatially
constant) compute both actual differences in all 74 directions. All
root comparisons and access decisions use integers.
"""
import argparse
import contextlib
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
import io
import json
from math import isqrt
from pathlib import Path
import sys
from check_wave import KERNEL, require

STUDY = Path("90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py")


def nearest(z):
    z=Q(z)
    return (2*z.numerator+z.denominator)//(2*z.denominator)


def fourth(z):
    """Round the positive fourth root, half up. Never evaluate a radical."""
    z=Q(z)
    require(z>0,"positive radicand")
    k=isqrt(isqrt(z.numerator//z.denominator))
    y=k+int((2*k+1)**4*z.denominator<=16*z.numerator)
    require((2*y-1)**4<=16*z<(2*y+1)**4,"root bracket")
    return y


@lru_cache(None)
def centre(n,j,b):
    # u=1+b*(t-1), t=1+j/(2*n). A single table can represent the
    # node and any outgoing spatial midpoint with the same time.
    u=1+b*Q(j,2*n)
    M=n**6
    r=fourth(M**4*u**3)
    ell=fourth(M**4/u**2)
    shift=nearest(-2*M*b/u)
    boost=fourth((M*b/(4*n))**4/u)
    row=[0]*74
    row[0]=M
    row[5]=row[10]=row[15]=r
    for a in (0,1):
        row[64+a]=ell
        row[66+4*a]=shift
        for i in (1,2,3):
            row[16+24*a+6*i+i-1]=boost
    require(max(map(abs,row))<8*M-1,"interior alphabet")
    return tuple(row)


def compare_study(paper,n):
    with paper.mp.workdps(80):
        node,edge=paper.prepared("extra",n)
        for j in range(-n//16,n//16+1):
            pos=(j,0,0,0)
            raw=centre(n,2*j,Q(1))
            require(raw[:16]+raw[64:]==node(pos),"old study nodes")
            for axis in range(4):
                for a in (0,1):
                    start=16+24*a+6*axis
                    z=centre(n,2*j+int(axis==0),Q(1))
                    require(z[start:start+6]==edge(pos,axis,a),"old study links")


def identities():
    import sympy as s
    t,b=s.symbols("t b",positive=True)
    u=1+b*(t-1)
    a=u**s.Rational(3,4)
    phi=-s.log(u)/2
    H=a.diff(t)/a
    energy=3*H*H-3*phi.diff(t)**2
    stress=-2*H.diff(t)-3*H**2-3*phi.diff(t)**2
    box=phi.diff(t,2)+3*H*phi.diff(t)
    lam=15*b**2/(16*u**2)
    require(all(s.simplify(v)==0 for v in
                (energy-lam,stress+lam,4*lam+6*box,3*box+2*lam,
                 a.diff(t)+a*phi.diff(t)-b*a/(4*u))),"reduced equations")
    # Uniform strict margins at s=9, and a violation at t=1 for s=10.
    require((Q(15,8))**4*Q(17,16)**3<2**4,"scalar upper")
    require(Q(15,16)**4*Q(17,16)<2**4 and
            Q(15,16)**2*Q(16,15)<2**2,"coframe upper")
    require(Q(15,8)>Q(18,10),"scalar lower")


def run(d0,markers,n,d,b,s):
    T=s*n**12
    require(n%(2*d)==0,"centred window")
    U=32*(2*T)**4//n**8
    G=192*3*(16*T)**3*(n//d)**4
    V=Q(73728,d**4)
    require(Q(16*G,U)==V/s,"volume and single-copy units")
    L=n//d-2
    nodes=range(-n//(2*d)+1,n//(2*d)-1)
    require(len(nodes)==L and 0 in nodes,"all free time nodes")
    rejected=0
    signed=0
    mx=0
    first=None
    stamp=sha256()
    for j in nodes:
        def read(pos):
            return centre(n,2*j+pos[0],b)
        raw=d0.issued_differences(n,read,markers,widths=(n**6,T))
        require(len(raw)==74 and all(len(z)==2 for z in raw),"every direction")
        require(all(type(v) is int and v%16==0 for z in raw for v in z),"integer count")
        stamp.update((str(j)+" "+",".join(str(v) for z in raw for v in z)+"\n").encode())
        require(raw[64]==raw[65],"two equal scalar readings")
        mx=max(mx,max(abs(v) for z in raw for v in z))
        refused=[(i,side) for i,z in enumerate(raw) for side,v in zip((-1,1),z) if abs(v)>16*G]
        signed+=len(refused)
        rejected+=bool(refused)
        if j==0:
            scalar=[Q(sign*v,U) for sign,v in zip((-1,1),raw[64])]
            C=Q(15,16)*b*b
            require(max(abs(v+2*C) for v in scalar) <= Q(1,n),"scalar limit")
            require(max(abs(Q(sign*v,U)+C) for sign,v in zip((-1,1),raw[0]))<=Q(1,n),
                    "temporal limit")
            first={"scalar_signed":[str(v) for v in scalar],
                   "C_from_scalar":[str(-v/2) for v in scalar],
                   "C_from_time":[str(-Q(sign*v,U)) for sign,v in zip((-1,1),raw[0])],
                   "refused":refused}
    expect=s*Q(15,8)*b*b>V
    require((rejected>0)==expect,"whole-window outcome")
    require((len(first["refused"])>0)==expect,"central outcome")
    if expect:
        require({(i,k) for i in (64,65) for k in (-1,1)}<=set(first["refused"]),"old scalar refusal")
    return {"n":n,"side":"1/"+str(d),"beta":str(b),"s":s,"C":str(Q(15,16)*b*b),
            "capacity":str(V/s),"peak":str(Q(mx,U)),"central":first,
            "time_points":L,"free_sites":L**4,"refused_sites":rejected*L**3,
            "refused_calls":signed*L**3,"sha256_counts":stamp.hexdigest()}


def replay(root):
    sys.path[:0]=[str((root/KERNEL).parent),str((root/STUDY).parent)]
    import check_gr_execution as d0
    import d0_closure_checks as paper
    require(Path(d0.__file__).resolve()==root/KERNEL,"counter")
    require(Path(paper.__file__).resolve()==root/STUDY,"supplied calculation")
    identities()
    with contextlib.redirect_stdout(io.StringIO()):
        markers=d0.literal_retention()
    out=[]
    for n in (64,256):
        compare_study(paper,n)
        for d,b in ((8,Q(1)),(16,Q(1,4))):
            for s in (1,9,10,isqrt(n)):
                out.append(run(d0,markers,n,d,b,s))
        out.append(run(d0,markers,n,16,Q(1),1))
    return {"cases":out}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[2])
    args=parser.parse_args()
    print(json.dumps(replay(args.repo.resolve()),sort_keys=True,indent=2))
