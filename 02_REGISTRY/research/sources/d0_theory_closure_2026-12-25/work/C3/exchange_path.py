"""Checks of the end geometry, time comparison and exact B19 mass sums."""
import numpy as np
import sympy as s
from scipy.fft import rfftn, irfftn, next_fast_len


def algebra():
    q,a,A=s.symbols("rho alpha A",positive=True)
    r=a*a/(4*q)
    f=A+a/(2*r)
    assert s.simplify(f**4*r.diff(q)**2-(1+a*A/(2*q))**4)==0
    assert s.simplify(f**4*r**2-q**2*(1+a*A/(2*q))**4)==0
    w=A/f
    J=-4*s.pi*q**2*(1+a*A/(2*q))**2*w.diff(q)
    assert s.simplify(J-2*s.pi*a*A)==0
    print("959-960: Kelvin metric and initial inward end capacity 2*pi*m exact")
    # Local consistency of the one-sided cutoff used to establish (961).
    x,y,z=s.symbols("x y z",real=True)
    p,q=s.symbols("p q",positive=True)
    U=s.Matrix([x,y,z])
    V=s.Matrix(s.symbols("v:3",real=True))
    # Multiply both sides of the chord formula by (p+q)^2.
    lhs=(q*U+p*V).dot(q*U+p*V)
    rhs=p*q*((p+q)**2-(U-V).dot(U-V))
    assert s.expand(lhs-rhs-(p+q)*(q*(U.dot(U)-p**2)+p*(V.dot(V)-q**2)))==0
    print("962: exact chord identity for arbitrary unit-scale triangle")
    # Radial traversal under d rho / dt <= C m / rho.
    m,T,C,L=s.symbols("m T C L",positive=True)
    b=L*(m+s.sqrt(T*m))
    cost=s.expand(((4*b)**2-(2*b)**2)/(2*C*m))
    assert s.simplify(cost-6*L**2*(m+2*s.sqrt(T*m)+T)/C)==0
    v=s.symbols("v",nonnegative=True)
    assert s.expand(2*v**2+2*(1-v)**2-1-(2*v-1)**2)==0
    print("964,973: minimum crossing time >= 6*L^2*T/C; residual (2*sqrt(J)-1)^2")


def grid(n):
    # Exact finite convolution at all sites, with self term removed.
    h=1./n
    i=np.arange(1-n,n)
    r2=i[:,None,None]**2+i[None,:,None]**2+i[None,None,:]**2
    sel=r2<n*n
    density=np.where(sel,.1*np.maximum(1.-r2/n**2,0.)**8,0.)
    alpha=h**3*density
    length=next_fast_len(2*len(i)-1)
    j=np.minimum(np.arange(length),length-np.arange(length))
    sq=j[:,None,None]**2+j[None,:,None]**2+j[None,None,:]**2
    kernel=1./(2*h*np.sqrt(np.maximum(sq,1)))
    kernel[0,0,0]=0.
    # The side length ensures each physical difference is strictly < half the period.
    pad=(length,)*3
    F=irfftn(rfftn(kernel)*rfftn(alpha,pad),pad)[:len(i),:len(i),:len(i)]
    if n<=8:
        p=np.argwhere(sel)*h
        aa=alpha[sel]
        approx=F[sel]
        for idx in range(len(aa)):
            radius=np.linalg.norm(p-p[idx],axis=1)
            radius[idx]=np.inf
            assert abs(approx[idx]-np.sum(.5*aa/radius))<1.e-13
    assert np.min(F)>0
    m=(1.+F[sel])*alpha[sel]
    T=.125
    extras=np.sum((m+np.sqrt(T*m))**3)
    leading=np.sum(m**1.5)
    assert leading<=np.sqrt(m.max())*m.sum()
    assert extras<=4*(np.sum(m**3)+T**1.5*leading)
    print(f"n={n:2d} holes={len(m):6d} sum(m^1.5)={leading:.9f} "
          f"sum/h^1.5={leading/h**1.5:.8f} sum(b^3)/L^3={extras:.10f}")
    return extras


if __name__=="__main__":
    algebra()
    print("970: profile 0.1*(1-r^2)^8, T=1/8; all positive nodes included")
    seq=[grid(n) for n in (4,8,12,16,24,32)]
    assert all(a>b>0 for a,b in zip(seq,seq[1:]))
    print("regular parts compared with direct sums for n=4,8; error <1e-13")
