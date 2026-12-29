"""Separate algebra and radial-grid checks for (908)–(953)."""
import numpy as np
import sympy as s
from scipy.integrate import solve_ivp


def angular_end():
    # Exact Schwarzschild outer end. Harmonic coordinate r*z/(1+M/(2r)).
    q,z,M=s.symbols("q z M",real=True)
    f=1+M*q/2
    b=1/f
    def dr(g):
        return -q**2*s.diff(g,q)
    # gradient squared from radial and tangential components
    a2=((b+dr(b)/q)**2*z**2+b**2*(1-z**2))/f**4
    a1=s.diff(a2,q).subs(q,0)/2
    assert s.simplify(a1+M*(3-z*z)/2)==0
    # II(T,T), Hessian of u on a unit tangent in the azimuthal direction
    II=(q+2*dr(f)/f)/f**2
    Hess=(z*dr(b)+2*dr(f)/f*z*(b+dr(b)/q))/f**4
    edge=((1+a1*q)*II-z*Hess)*f**4
    c2=s.simplify(edge.diff(q,2).subs(q,0)/2)
    assert s.simplify(c2+3*M/2-M*z*z)==0
    flux=-4*s.integrate(a1,(z,-1,1))
    curvature=2*(-2*M-2*s.integrate(c2,(z,-1,1)))
    assert s.simplify(flux+curvature-16*M)==0
    print("918-923: outer flux 32/3 and twice Gaussian integral 16/3 in pi*M")


def contractions():
    # d[i,j,k] = partial_i q_jk; d[i,j,k] symmetric only in j,k
    d=[[[s.Symbol(f"d{i}{min(j,k)}{max(j,k)}") for k in range(3)]
        for j in range(3)] for i in range(3)]
    I=range(3)
    def G(a,i,j):
        return (d[i][a][j]+d[j][a][i]-d[a][i][j])/2
    T=sum(G(a,i,b)*G(b,i,a) for i in I for a in I for b in I)
    norm=sum(d[i][j][a]**2 for i in I for j in I for a in I)
    cross=sum(d[j][a][i]*d[a][i][j] for i in I for j in I for a in I)
    assert s.expand(T+norm/4-cross/2)==0
    for i in I:
        assert s.expand(sum(G(i,j,j)-d[j][i][j]+d[i][j][j]/2 for j in I))==0
    print("937: full quadratic identity -1/4 and +1/2 on 18 independent entries")
    # Nonorthogonal metric: derivative of inverse and exact scalar trace.
    q=s.Matrix([[5,1,2],[1,4,-1],[2,-1,6]])
    qi=q.inv()
    gamma=[[[sum(qi[a,b]*G(b,i,j) for b in I) for j in I] for i in I] for a in I]
    dqi=[-qi*s.Matrix(w)*qi for w in d]
    transfer=-sum(dqi[a][i,j]*gamma[a][i][j] for i in I for j in I for a in I)
    exact=sum(qi[i,j]*gamma[a][i][b]*gamma[b][j][a]
              for i in I for j in I for a in I for b in I)
    assert s.expand(transfer-2*exact)==0
    print("935: inverse-metric differentiation gives 2*T before subtracting T")
    P=[s.I*s.Matrix([[0,1],[1,0]]),s.Matrix([[0,1],[-1,0]]),s.I*s.diag(1,-1)]
    grad=s.symbols("v:3")
    v=sum((g*c for g,c in zip(grad,P)),s.zeros(2))
    assert all((c*v+v*c+2*g*s.eye(2)).applyfunc(s.expand)==s.zeros(2)
               for g,c in zip(grad,P))
    assert sum((P[i]*P[j]*d[0][i][j] for i in I for j in I),s.zeros(2)).applyfunc(
        s.expand)==-s.trace(s.Matrix(d[0]))*s.eye(2)
    print("948: Clifford contraction and anticommutator exact")


def radial():
    # Smooth radial test, solve the continuum ODE (951) without any point masses.
    coeff=np.array([float((-1)**j*s.binomial(8,j))/(2*j+3) for j in range(9)])
    def metric(r):
        m=r**3*np.polynomial.polynomial.polyval(r*r,coeff)
        return 1.+np.pi*(m/r+(1.-r*r)**9/18), -np.pi*m/(r*r)
    def rhs(r,w):
        f,g=metric(r)
        return [w[1],-(4/r+2*g/f)*w[1]-2*g*w[0]/(r*f)]
    sol=solve_ivp(rhs,(1e-7,1.),[1.,0.],rtol=1e-12,atol=2e-13,method="DOP853",
                  dense_output=True)
    assert sol.success
    b,d=sol.y[:,-1]
    f,g=metric(1.)
    # Outside, f*P=r+C/r^2, hence derivative + 2*value=3 at r=1.
    factor=3./((3*f+g)*b+f*d)
    r=np.linspace(1e-7,1.,1001)
    b,d=factor*sol.sol(r)
    assert min(b)>0. and min(b+r*d)>0.
    def field(x):
        r=np.linalg.norm(x,axis=1)
        y=factor*sol.sol(np.maximum(r,1e-7))[0]
        return y[:,None]*x
    return field


def lattice(n,field):
    h=1./n
    X=np.indices([2*n-1]*3).reshape(3,-1).T-(n-1)
    p=h*X[np.sum(X**2,axis=1)<n*n]
    N=len(p)
    alpha=.5*h**3*(1.-np.sum(p**2,axis=1))**8
    # Solve (949) by contraction including each positive pole.
    d2=np.sum(p*p,axis=1)
    R2=np.einsum("ij,kj->ik",p,p)
    R2*=-2.
    R2+=d2[:,None]
    R2+=d2[None,:]
    np.fill_diagonal(R2,np.inf)
    np.sqrt(R2,out=R2)
    Z=np.divide(.5*alpha[None,:],R2,out=R2)
    def apply(c):
        return np.einsum("ij,jk->ik",Z,c)
    reg=1.+Z.sum(1)
    c=p.copy()
    for _ in range(80):
        c=(p+apply(c))/reg[:,None]
        if abs(c*reg[:,None]-p-apply(c)).max()<5e-15:
            break
    err=abs(c*reg[:,None]-p-apply(c)).max()
    assert err<5e-15
    diff=np.max(np.linalg.norm(c-field(p),axis=1))
    # Check full map, not radial symmetry imposed on the finite grid.
    directions=np.array([[1.,2.,-1.],[-2.,1.,1.],[1.,0.,0.]])
    directions/=np.linalg.norm(directions,axis=1)[:,None]
    smallest=1.e9
    for i in np.linspace(0,N-1,min(67,N)).astype(int):
        for v in directions:
            x=p[i]+.125*h*v
            sep=x-p
            q=np.sum(sep*sep,axis=1)
            m=.5*alpha/np.sqrt(q)
            f=1.+m.sum()
            y=(x+np.einsum("j,jk->k",m,c))/f
            grad=(np.eye(3)-np.einsum("ji,j,jk->ik",c-y,m/q,sep))/f
            assert np.linalg.det(grad)>0.
            smallest=min(smallest,np.linalg.eigvalsh(np.einsum("ij,kj->ik",grad,grad)/f**4)[0])
    print(f"n={n:2d} ends={N:4d} residual<5e-15 max|c-Phi|={diff:.8f} "
          f"min probe eig(G)={smallest:.6f}")
    return diff


if __name__=="__main__":
    angular_end()
    contractions()
    sol=radial()
    errors=[lattice(n,sol) for n in (4,6,8,10)]
    assert all(a>b>0 for a,b in zip(errors,errors[1:]))
    print("finite checks at t=0; future coverage not tested")
