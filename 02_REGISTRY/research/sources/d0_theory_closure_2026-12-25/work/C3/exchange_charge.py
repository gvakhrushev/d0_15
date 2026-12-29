"""Independent local calculations for the electric dipole of B19."""

import sympy as s

I = range(3)
Id = s.eye(3)
eps = s.LeviCivita


def zero(M):
    for x in M:
        y = s.cancel(s.expand(x))
        if y != 0:
            raise AssertionError(y)


def forms():
    # Arbitrary scalar jet at one point. The third derivative is symmetric.
    f = s.symbols("f", positive=True)
    b = s.Matrix(s.symbols("b0:3"))
    d2 = s.symbols("h0:5")
    H = s.Matrix([[d2[0], d2[1], d2[2]], [d2[1], d2[3], d2[4]],
                  [d2[2], d2[4], -d2[0]-d2[3]]])
    def t(i,j,k):
        return s.Symbol("t"+"".join(map(str,sorted((i,j,k)))))
    def deriv(expr, k):
        return (s.diff(expr,f)*b[k] + sum(s.diff(expr,b[i])*H[i,k] for i in I)
                + sum(s.diff(expr,z)*t(i,j,k) for z,(i,j) in
                      zip(d2,((0,0),(0,1),(0,2),(1,1),(1,2)))))
    # Enforce harmonicity on the third derivative as well.
    harmonic = {t(2,2,j): -t(0,0,j)-t(1,1,j) for j in I}
    u = -2*f*H+6*b*b.T-2*b.dot(b)*Id
    a = (8*b*b.T-2*b.dot(b)*Id)/f**4  # -K_t
    def conn(p,k,j):
        return 2*(Id[p,k]*b[j]+Id[p,j]*b[k]-Id[k,j]*b[p])/f
    def curl(T, curved):
        def one(i,j):
            z = 0
            for k in I:
                for l in I:
                    if not eps(i,k,l):
                        continue
                    val = deriv(T[l,j],k)
                    if curved:
                        val -= sum(conn(p,k,l)*T[p,j]+conn(p,k,j)*T[l,p] for p in I)
                    z += eps(i,k,l)*val
            return z.subs(harmonic)
        return s.Matrix(3,3,one)
    zero([sum(deriv(u[i,j],i) for i in I).subs(harmonic) for j in I])
    v, cu = curl(a, True), curl(u, False)
    zero(cu-cu.T)
    zero(f**4*v-cu)
    numeric = {f:2, **dict(zip(b,(1,2,3))), **dict(zip(d2,(1,-2,0,4,5)))}
    bad = (f**4*v+cu).subs(numeric)
    assert bad[0,0] != 0
    print("harmonic jet: div(U)=0; f^4 V_t = +curl(U); opposite sign residual 00:", bad[0,0])


def poles():
    x = s.Matrix(s.symbols("x0:3", real=True))
    a = s.Matrix(s.symbols("a0:3"))
    d = x.dot(x)
    r = s.sqrt(d)
    n = x/r
    C = (Id-3*n*n.T)/r**3
    A = (a.dot(n)*(n*n.T-Id)+a*n.T+n*a.T)/(2*r**2)
    B = (a.dot(n)*(5*n*n.T-Id)-a*n.T-n*a.T)/(2*r**4)
    # The bilinear part of (680) from f1=1/(2r), f2=-(a.x)/6.
    g = -x/(2*r**3)
    v = -a/6
    zero(-a.dot(x)*C/6 + 6*(g*v.T+v*g.T) - 4*g.dot(v)*Id - A)
    zero(sum((C.diff(x[k])*a[k] for k in I),s.zeros(3))-6*B)
    def lap(T):
        return sum((T.diff(y,2) for y in x),s.zeros(3))
    for T in (C,A,B):
        zero([T.trace()]+[sum(T[i,j].diff(x[i]) for i in I) for j in I])
    zero(lap(A)+2*B)
    zero(lap(B))
    zero(lap(C))
    zero([sum(eps(i,k,l)*B[l,j].diff(x[k]) for k in I for l in I)
          for i in I for j in I])
    print("pole: trace and divergence zero; Lap(J)=-2D, Lap(D)=0, curl(D)=0, (a.grad)C=6D")


def angular_test():
    # Integrate polynomial tensor fields on the sphere exactly, with 3/4pi.
    x = s.Matrix(s.symbols("x0:3", real=True))
    R = s.Symbol("R",positive=True)
    n = s.Matrix(s.symbols("n0:3"))
    def avg(q):
        result = 0
        for powers, value in s.Poly(q,*n).terms():
            if any(p%2 for p in powers):
                continue
            num = s.prod(s.factorial2(p-1) for p in powers)
            result += 3*value*num/s.factorial2(1+sum(powers))
        return result
    def angular(V):
        return V.applyfunc(avg)
    def sphere(Z):
        return Z.subs(dict(zip(x,R*n)))
    def a(Z):
        return R**2*angular(sphere(Z).T*n)/2
    def P(Z):
        return R**4*angular(n*n.dot(sphere(Z)*n))
    def M(Z):
        return R**3*angular(n.cross(sphere(Z)*n))
    def curl(Z):
        return s.Matrix(3,3,lambda i,j: sum(eps(i,k,l)*Z[l,j].diff(x[k]) for k in I for l in I))
    # Nonzero divergence is intentional.
    X,Y,Z = x
    u = s.Matrix([[X+Y**3, X*Z**2+Z, Y*X+Z**3],
                  [X*Z**2+Z,Y+X**2, Y*Z+X**3],
                  [Y*X+Z**3,Y*Z+X**3,-X-Y**3-Y-X**2]])
    div = s.Matrix([sum(u[i,j].diff(x[i]) for i in I) for j in I])
    dn = sphere(div)
    zero(a(u).diff(R)-R**2*angular(dn)/2)
    zero(P(u).diff(R)-2*R*a(u)-R**4*angular(n*n.dot(dn)))
    zero(a(curl(u)))
    zero(P(curl(u))-M(u))
    zero(M(curl(u))-2*a(u)+R**3*angular(dn-n*n.dot(dn)))
    assert not all(s.expand(z)==0 for z in M(curl(u))-2*a(u))
    print("angular test: (682), (684) exact on a non-solenoidal polynomial")


if __name__ == "__main__":
    forms()
    poles()
    angular_test()
