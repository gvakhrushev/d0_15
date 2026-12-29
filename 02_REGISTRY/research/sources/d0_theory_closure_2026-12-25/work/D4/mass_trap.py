"""D4. Formation of a trapped round sphere from a regular second preparation.
Only integer, rational and rounded-square-root decisions. No evolution fit.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
from math import comb, isqrt
import numpy as np
from mass_data import sqrt_round, rounded
from mass_rows import ORIGIN, PAIRS, ETA, UNIT, pair_value, shift, cayley, det_adj, all_tests

LENGTH = 4
SQK = F(1,2*LENGTH)
RC, RS = F(20,3), F(7)
TARGET_T, RHO = F(32,5), F(2)


def initial_mass():
    def weighted(k):
        return (RS-RC)*sum(
            F((-1)**j*comb(2*k,j)*comb(2,i), 14*j+i+1)*RC**(2-i)*(RS-RC)**i
            for i in range(3) for j in range(2*k+1))
    return F(3,4)*SQK**2*(2*RC**3/3 + weighted(14) + weighted(15))


def initial_check():
    k = SQK**2
    m = initial_mass()
    assert k*RC**3/2 < m < k*RS**3/2
    assert 1-k*RS**2 == F(15,64)
    print("second ADM lower and upper in units 10^-12:",
          m*10**12//1, m*10**12//1+1)
    z, w = SQK*TARGET_T, SQK*RHO/2
    sinx, cosx = 2*w/(1+w*w), (1-w*w)/(1+w*w)
    tan_total = (z+sinx/cosx)/(1-z*sinx/cosx)
    assert tan_total==F(332,251)
    assert tan_total**2 < F(25,11)
    tan2 = 2*z/(1-z*z)
    plus, minus = -tan2*sinx+cosx,-tan2*sinx-cosx
    assert plus==F(-73,585) and minus==F(-1207,585)
    print("null radial derivatives, 2m/r:", plus, minus, 1+plus*minus)
    assert 1+plus*minus==sinx**2*(1+tan2**2)>1


def coordinates(n):
    M = n**6
    k = SQK**2
    t0 = F(rounded(n*TARGET_T),n)

    def center(x,d=-1):
        p = [F(2*i+int(j==d),2*n) for j,i in enumerate(x)]
        p[0] += t0
        p[1] += RHO
        z, v = p[0]*SQK,p[1:]
        rho2 = sum(t*t for t in v)
        l = 1+k*rho2/4
        # All stencil points are in the old homogeneous domain.
        assert abs(z) < 1
        w = sum(abs(t) for t in v)*SQK/2
        q = 2*w/(1-w*w)
        assert 0 <= z*q < 1 and ((z+q)/(1-z*q))**2 < F(25,11)
        return z, v, l

    @lru_cache(None)
    def node(x, meter):
        z, _, l = center(x)
        a2 = (1-z*z)/(1+z*z)
        N, f = sqrt_round(M*M*a2/(1+z*z)**2),sqrt_round(M*M*a2/l**2)
        ell = sqrt_round(M*M*(1+z)/(1-z))
        y = sqrt_round(16*M*M*k/a2**3)
        return (np.diag(np.array([N,f,f,f],dtype=object)), ell,
                np.array([y,0,0,0],dtype=object))

    @lru_cache(None)
    def angular(x, meter, r):
        z, v, l = center(x,r)
        ratio = (1+z*z)/l
        speed = ratio*SQK*(-2*z/(1-z**4)+1/(1-z*z))
        boost = [speed*int(j==r) for j in (1,2,3)]
        dlog = [-k*t/(2*l) for t in v]
        return [rounded(pair_value(i,j,r,boost,dlog)*(M//n)) for i,j in PAIRS]

    return node,angular


def readings(n,node):
    M = n**6
    def area_radius(v):
        return (RHO+F(v[1],n))*F(node(v,0)[0][2,2],M)
    e = node(ORIGIN,0)[0]
    z = []
    for i in (0,1):
        z.append((area_radius(shift(ORIGIN,i,1))-area_radius(shift(ORIGIN,i,-1)))*
                 F(n*M,2*e[i,i]))
    return z[0]+z[1],z[0]-z[1]


def symmetric(n, data):
    node,angular = data
    M = n**6
    @lru_cache(None)
    def edge(v,a,i,s):
        k = np.zeros((4,4),dtype=object)
        base = v if s>0 else shift(v,i,-1)
        for (l,j), x in zip(PAIRS, angular(base,a,i)):
            k[l,j],k[j,l] = s*x,-s*x*ETA[l]*ETA[j]
        return cayley(k,M)

    @lru_cache(None)
    def word(a,i,j,s,u):
        x = shift(ORIGIN,i,s)
        y = shift(x,j,u)
        e0,ell0,_ = node(ORIGIN,a)
        e1,ell1,_ = node(y,a)
        d,adj = det_adj(e0)
        R1,d1 = edge(ORIGIN,a,i,s)
        R2,d2 = edge(x,a,j,u)
        return (adj@R1@R2@e1)*ell1,d*d1*d2*ell0

    worst, count = F(0),0
    for a in range(2):
        for i,j in permutations(range(4),2):
            for s,u in product((1,-1),repeat=2):
                X,d = word(a,i,j,s,u)
                Y,b = word(a,j,i,-u,-s)
                z = X*b+Y*d-2*d*b*UNIT
                worst = max(worst, F(max(abs(z).flat),d*b))
                count += 1
    assert count==96
    return n*isqrt(n)*worst


if __name__ == "__main__":
    initial_check()
    for n in (64,256,1024,4096):
        data = coordinates(n)
        cut,worst,fail,values = all_tests(n,'trap',data)
        plus,minus = readings(n,data[0])
        s = symmetric(n,data)
        assert plus<0 and minus<0
        print("trap", n, "max e ell K y", *["%.6g"%float(x) for x in worst.values()],
              "failed",len(fail),"of",len(values),"S/h^1.5 %.6g"%float(s),
              "D+ %.7f D- %.7f"%(float(plus),float(minus)),flush=True)
        assert not fail and s<1
    print("D4 formation checks OK")
