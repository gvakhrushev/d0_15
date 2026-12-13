"""Finite controls for IE1–17. No identification of the physical price."""
from itertools import product
from math import asin, log, prod, sin, sqrt

import numpy as np

p = (sqrt(5)-1)/2
ell = -log(p)
selected = (3,5,6,9,10,12,17,18,20,24)
pairs = ((0,2),(1,3),(0,3),(1,2),(4,6),(5,3),(4,3),(5,6))
def need(test, label):
    if not test:
        raise ArithmeticError(label)


def z(key, n):
    return prod((0,1,-1,0)[key >> (2*i) & 3] for i in range(n))


def transform(table):
    v = table.copy()
    k = 1
    while k < len(v):
        a = v.reshape(-1, 2*k)
        lo, hi = a[:, :k].copy(), a[:, k:].copy()
        a[:, :k], a[:, k:] = lo+hi, lo-hi
        k *= 2
    return v


def predicate(j, four, sign):
    bit = (int(four == 15) ^ ((j >> 1) & 1)) if j < 8 else 1
    return bit if sign == 1 else (1-bit if sign == -1 else int(j < 5))


def controls():
    need(set(selected)=={i for i in range(32) if bin(i).count("1")==2}, "selectors")
    for w in product((0,1), repeat=7):
        four = [15 if w[a]*w[b] else 0 for a,b in pairs]+[0,0]
        chi = (w[0]-w[1])*(w[2]-w[3])+(w[4]-w[5])*(w[6]-w[3])
        for sign in (-1,0,1):
            count = sum(predicate(j,r,sign) for j,r in enumerate(four))
            need(count == 5+sign*(1+chi), "IE2 truth table")
    # n=1. Propagate actual Gray flips and exponents on every control word.
    # Negative exponents use Z G^k Z. Account for both pairs of SourceI.
    d = 11
    ids = np.arange(1 << d, dtype=np.int64)
    gray = ids ^ (ids >> 1)
    counts = np.zeros(3,dtype=np.int64)
    for j,word in enumerate(selected):
        values = np.array([int(i >> 6 == word)*predicate(j,i >> 2 & 15,z(i,1))
                           for i in range(1 << d)],dtype=np.int64)
        walsh = transform(values)
        need(not np.any(walsh % 2), "IE3 integer coefficients")
        coeffs = walsh[gray]//2
        angle = np.zeros_like(ids)
        flip = np.zeros_like(ids)
        for k,coeff in enumerate(coeffs):
            if coeff < 0:
                angle = -angle
            angle += abs(coeff)
            if coeff < 0:
                angle = -angle
            mask = gray[k] ^ gray[(k+1)%len(gray)]
            need(bin(int(mask)).count("1") == 1, "Gray cycle")
            change = (ids & mask) != 0
            angle[change] *= -1
            flip ^= change
        need(not np.any(flip) and np.array_equal(angle,1024*values), "IE3 all columns")
        counts += [np.abs(coeffs).sum(),len(gray),4*(coeffs < 0).sum()]
    print("IE1–3 forward comparison only, G/CX/SourceI", counts.tolist())


def entropy(q):
    return -(q*log(q)+(1-q)*log(1-q))/ell


def register(n, turns):
    l = p**10*sin(turns*asin(p))**2
    c, d = p*p+5*l, 1.13*l
    need(0<c-d<c+d<.5, "collar")
    keys = range(4**n)
    signs = np.array([z(k,n) for k in keys])
    pi = np.array([p**(2*n+bin(k).count("1")) for k in keys])
    beta = (2*p**3)**n
    need(abs(pi.sum()-1)<1e-13 and abs(pi@abs(signs)-beta)<1e-13, "IE1")
    q = c+d*signs
    dist = pi[:,None]*np.stack([1-q,q],axis=1)
    deriv = np.outer(pi*signs,[-1,1])
    need(abs(dist[:,1].sum()-c)<1e-13 and np.linalg.norm(deriv.sum(0))<1e-13,
         "IE4 frozen late distribution")
    for i in range(n):
        # Marginal over any one pair kills the derivative, even given all others.
        need(np.linalg.norm(deriv.reshape([4]*n+[2]).sum(i))<1e-13, "missing pair")
    b = beta/2*log((c+d)*(1-c+d)/((c-d)*(1-c-d)))/ell
    h = -np.log(dist)/ell
    need(abs((deriv*h).sum()+b)<1e-13 and b>=4*beta*d/ell, "IE5–7 sign")
    cost = np.zeros_like(dist)
    cost[signs==-1,1] = 2*b/beta
    need(abs((deriv*cost).sum()+b)<1e-13, "IE8 full access cancellation")
    for alpha in (.5,1.):
        charge = 17+(1+alpha)*h
        need(abs((deriv*charge).sum()+(1+alpha)*b)<1e-13, "IE12 joint cost")
        need(abs((deriv*(charge-h)).sum()+alpha*b)<1e-13, "IE13 orientation")
    need(dist.argmax()==0 and deriv.flat[0]==0 and p>p*p*dist.max(), "IE14–15")
    print("IE4–8 and IE11–15",n,turns,"c,d,b",*(round(u,9) for u in (c,d,b)))


def spectral(x, fn):
    eig, v = np.linalg.eigh(x)
    need(eig.min()>0, "support")
    return (v*fn(eig)) @ v.T


def cq():
    # Direct branch spectra for a correlated full-rank input.
    rho = np.array([[.25,.08,.03],[.08,.5,.06],[.03,.06,.25]])
    root = spectral(rho,np.sqrt)
    a = root@np.diag([1.,0.,-1.])@root
    c,d = .42,.007
    b,c0 = c*rho+d*a,(1-c)*rho-d*a
    need(np.linalg.norm(a@rho-rho@a)>.01, "noncommuting input")
    grad = np.trace(a@(spectral(b,np.log)-spectral(c0,np.log)))
    sym = sum(np.trace((x-y)@(spectral(x,np.log)-spectral(y,np.log)))
              for x,y in ((b,c*rho),(c0,(1-c)*rho)))
    need(abs(d*grad-sym)<1e-14 and sym>=d*d*np.linalg.norm(a,ord="nuc")**2/(c*(1-c)),
         "IE10 derivative bound")
    bell = np.array([1.,0.,0.,1.])/sqrt(2)
    proj = np.outer(bell,bell)
    need(np.linalg.norm(proj@np.diag([1.,1.,-1.,-1.])@proj)<1e-15, "pure control")
    print("IE9–10 conditional entropy and a pure input with mixed key")


if __name__ == "__main__":
    controls()
    register(1,512)
    register(1,1024)
    register(3,2**14)
    cq()
    print("Admission, primary price and physical GR remain open.")
