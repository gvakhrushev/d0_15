"""Second differences at a vacuum and first differences with matter.

The symbolic calculation uses neither the issued integer program nor an
asymptotic fit. It differentiates the one affected Cayley factor in every
oriented face that contains the old x link. The integer run uses the original
forward and reverse paths, rounding and readout of the pinned program.
"""
import argparse
import contextlib
import io
import json
import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt
from pathlib import Path
from check_wave import KERNEL, require, spin


def unrounded(axis):
    import sympy as m
    h, a, step = m.symbols("h a step", real=True)
    zero = m.zeros(4, 1)
    axes = [m.eye(4)[:,j] for j in range(4)]
    e0, e1, ex, ey = axes
    light = e0 + e1
    eta = m.diag(1,-1,-1,-1)
    B = e0*axes[axis].T + axes[axis]*e0.T
    require(B.T*eta+eta*B == m.zeros(4), "boost generator")
    for sign in (-1,1):
        R = (m.eye(4) - sign*step*B/2).inv() * (m.eye(4) + sign*step*B/2)
        require(R.diff(step,2).subs(step,0) == B**2, "both signs of the varied link")
    def L(x):
        return x*light.T*eta + light*x.T
    Fx = L(2*a*ex+2*ey)
    coeff = (ex.T*(B**2*Fx+Fx*B**2)*light)[0]/2
    target = a if axis == 2 else 0
    require(coeff == target, "coefficient from the curvature")
    def frame(p):
        x,y = p[2],p[3]
        f = 2*x*y + a*(x*x-y*y)
        return m.Matrix.hstack((e0-e1)/2+f*light, light, ex, ey)
    def transport(p, j, s):
        if j != 0:
            return m.eye(4)
        x,y = p[2],p[3]
        v = s*h*((2*y + 2*a*x)*ex + (2*x - 2*a*y)*ey)
        return m.eye(4)+L(v)+L(v)**2/2

    total = m.Integer(0)
    rows = 0
    for transverse, is_first, s, t, shift in product((0,1,3),(True,False),
                                                     (-1,1),(-1,1),(0,1)):
        start = (1-s)*h*ex/2 - t*shift*h*axes[transverse]
        r, u = (2,transverse) if is_first else (transverse,2)
        i, j = (s,t) if is_first else (t,s)
        p = start
        mat = m.eye(4)
        hits = 0
        for direction,sg in ((r,i),(u,j),(r,-i),(u,-j)):
            q = p + sg*h*axes[direction]
            if direction == 2 and (p == zero or q == zero) and (p == h*ex or q == h*ex):
                mat = mat * B**2
                hits += 1
            else:
                mat = mat * transport(p,direction,sg)
            p=q
        require(hits == 1 and p == start, "one actual use of the link")
        E = frame(start)
        inv = E.inv()
        z = inv*mat*eta*inv.T
        total += i*j*E.det()*(z[r,u]-z[u,r])
        rows += 1
    require(rows == 48, "all positions and signs")
    d = m.factor(total/(32*h*h))
    require(m.simplify(d-target)==0, "exact unrounded Hessian on the analytical vacuum")
    return {"faces":rows, "component":27+axis, "coefficient":str(coeff),
            "d2_W_over_h4":str(d)}


def state(n,b,c,source,tidal):
    """Affine data from the analytic lift (Ск40), in the signed order.
    Replace exp along u by the rational ratio with its own log slope.
    The sampled link tends to the connection of the same smooth solution.
    """
    h=Q(1,n)
    m=n**6
    @lru_cache(None)
    def read(x):
        z,w=[Q(x[t],2)*h for t in (2,3)]
        f=2*z*w+source*z*z+tidal*(z*z-w*w)
        v=[Q(0)]*74
        v[0],v[4]=Q(1,2)+f,-Q(1,2)+f
        v[1]=v[5]=v[10]=v[15]=1
        for a,u in enumerate((b,c)):
            k=16+24*a
            gx=h*(2*w+2*(source+tidal)*z)
            gy=h*(2*z-2*tidal*w)
            v[k:k+5]=[-h*u,gx,gy,-gx,-gy]
            v[k+13],v[k+15]=h*u,-h*u
            v[k+20],v[k+22]=h*u,-h*u
            v[64+a]=((2+h*u)/(2-h*u))**(x[0]//2)
            v[66+4*a]=v[67+4*a]=4*u
        return tuple(round(t*m) for t in v)
    return read


def experiment(d0,markers,n,s,b=Q(0),c=Q(0),source=Q(0),tidal=Q(0)):
    m=n**6
    T=s*n**12
    U=32*(2*T)**4//n**8
    G=192*3*(16*T)**3*(n//8)**4
    require(U*n**8 == 32*(2*T)**4 and Q(16*G,U)==Q(18,s), "gain")
    raw=d0.issued_differences(n,state(n,b,c,source,tidal),markers,widths=(m,T))
    require(len(raw)==74 and all(len(row)==2 for row in raw), "all signs")
    require(all(type(v) is int and v%16==0 for row in raw for v in row), "raw discrepancies")
    r=2*source-3*(b*b+c*c)
    rows={1:-r,5:r}
    err=max(abs(Q(sg*value,U)-rows.get(i,0)) for i,row in enumerate(raw)
            for sg,value in zip((-1,1),row))
    peak=max(abs(Q(v,U)) for row in raw for v in row)
    even=Q(sum(raw[29])*m,U)
    refused=[[i,j] for i,row in enumerate(raw)
             for j,v in zip((-1,1),row) if abs(v)>16*G]
    require(bool(refused)==(peak*s>18), "independent tests")
    require(err <= Q(1,n), "signed full response")
    return {"n":n, "s":s,"matter":[str(b),str(c)],"a":str(source),"d":str(tidal),
            "target_uu":str(r),"error":str(err),"peak":str(peak),
            "pair29":[str(Q(v,U)) for v in raw[29]],"M_times_even29":str(even),
            "M_times_even28":str(Q(sum(raw[28])*m,U)),
            "s_times_peak":str(s*peak),"refused":refused}


def replay(root):
    symbolic=[unrounded(axis) for axis in (1,2)]
    require([t["component"] for t in symbolic]==[28,29],"ordered generator indices")
    path=(root/KERNEL).resolve()
    sys.path.insert(0,str(path.parent))
    import check_gr_execution as d0
    require(Path(d0.__file__).resolve()==path,"integer program path")
    with contextlib.redirect_stdout(io.StringIO()):
        markers=d0.literal_retention()
    matter=[]
    for n in (64,1024,16384):
        for b,c in ((Q(0),Q(0)),(Q(1,4),Q(0)),(Q(1,4),Q(-1,8))):
            values=[Q(0),Q(3,2)*(b*b+c*c)] if b else [Q(0),Q(3,32)]
            for alpha in values:
                row=experiment(d0,markers,n,isqrt(n),b,c,alpha)
                require(bool(row["refused"]) == (abs(Q(row["target_uu"]))*isqrt(n)>18),
                        "one-field and two-field controls")
                matter.append(row)
    high=[]
    for n in (64,256,1024):
        for multiplier in (0,35,36,37,64):
            s=multiplier*n**6 if multiplier else isqrt(n)
            row=experiment(d0,markers,n,s,tidal=Q(1))
            if multiplier:
                require(row["M_times_even29"]=="1", "second difference after rounding")
                require(row["M_times_even28"]=="0", "neighboring boost control")
                require(Q(row["s_times_peak"])==Q(multiplier,2), "exact peak on this stencil")
            require(len(row["refused"])==(32 if multiplier>36 else 0), "sharp local cut")
            high.append(row)
    flat=[spin(d0,markers,n,s,0) for n,s in ((64,1),(256,37*256**6),(1024,1024**20))]
    return {"symbolic":symbolic,"wave":matter,"large":high,"flat":flat}

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[2])
    args=parser.parse_args()
    print(json.dumps(replay(args.repo.resolve()),indent=2,sort_keys=True))
