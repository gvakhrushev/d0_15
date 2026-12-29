"""Check (895)–(907) by radial algebra and the unexpanded discrete B19 data."""
import numpy as np
import sympy as sy


def algebra():
    u, a, b, t = sy.symbols("U a b t", real=True)
    R = 1/(2*u*(1-u))

    def ds(q):
        return sy.diff(q,u)/(2*R**2)

    ric = sy.diag(-2*ds(ds(R))/R,*([(1-ds(R)**2-R*ds(ds(R)))/R**2]*2))
    assert (ric-sy.diag(-2,1,1)/R**3).applyfunc(sy.factor)==sy.zeros(3)
    n = a*u+b*(1-u)
    k = sy.diag(ds(ds(n)),*([ds(n)*ds(R)/R]*2))-n*ric
    assert (k+(a+b)*ric/2).applyfunc(sy.factor)==sy.zeros(3)
    # Direct derivative of the Dirichlet integrand, dU against dn.
    H = -n**2*ric-sy.diag(ds(n)**2,0,0)
    h0,h1,h2 = sy.symbols("h0 h1 h2")
    g = sy.eye(3)+t*sy.diag(h0,h1,h2)
    principal = (sy.sqrt(g.det())*g.inv()[0,0]).diff(t).subs(t,0)
    J = principal.subs(dict(zip((h0,h1,h2), H.diagonal())))
    W = sy.factor(8*R**4*ds(n)*ds(u)*J)
    V = sy.factor(8*R**4*sy.trace(k*k)*n*u)
    kin,pot = [sy.factor(sy.integrate(term,(u,0,1))) for term in (W,V)]
    assert sy.factor(kin+pot-2*(a+b)**3/5)==0
    assert kin.subs({a:1,b:0})==sy.Rational(-2,35)
    assert pot.subs({a:1,b:0})==sy.Rational(16,35)
    assert sy.factor((kin+pot).subs(b,-a))==0
    assert sy.factor((kin+pot).subs(b,a)-16*a**3/5)==0
    print("895-898: metric/pi=-2/35, potential/pi=16/35, sum/pi=2/5")
    print("906-907: sum/pi=2*(a+b)^3/5; b=a nonzero, b=-a zero")
    # Same answer in normal-transported coordinates, gamma''=2*n*k.
    J0 = -n*k[0,0]
    assert sy.integrate(sy.factor(8*R**4*ds(n)*ds(u)*J0-W),(u,0,1)).expand()==0
    print("903: zero-shift and graph first variations agree after integration")


def local_fields(delta, alpha):
    # Raw f, gradient and Hessian, from every pole. No Taylor expansion.
    r2=np.einsum("...i,...i->...",delta,delta)
    m=alpha[None,:]/(2*np.sqrt(r2))
    f=1.+m.sum(1)
    v=-np.einsum("ij,ijk->ik",m/r2,delta)
    outer=np.einsum("ij,ijk,ijl->ikl",3*m/r2**2,delta,delta)
    Hess=outer-(m/r2).sum(1)[:,None,None]*np.eye(3)
    return f,v,Hess


def integral(n, directions, angles, order):
    h=1./n
    g=np.indices([2*n-1]*3).reshape(3,-1).T-(n-1)
    sites=g[np.sum(g*g,axis=1)<n*n]*h
    alpha=.1*h**3*(1.-np.sum(sites**2,axis=1))**8
    offset=np.array([.25,0,0])-sites
    dist=np.linalg.norm(offset,axis=1)
    pole,=np.flatnonzero(dist==0.)
    dist[pole]=np.inf
    A=1.+np.sum(alpha/(2*dist))
    mass=alpha[pole]*A
    B=alpha[pole]/(2*A)
    # One shell includes both sides of the throat down to the inner infinity.
    end=h**1.5/4
    Umax=end/(end+B)
    U,w=np.polynomial.legendre.leggauss(order)
    U=(U+1.)*Umax/2
    r=B*U/(1.-U)
    weight=r*r*B/(1.-U)**2*w*Umax/2
    speeds=np.array([0.,.375,1.])
    total=np.zeros(len(speeds))
    for R,q in zip(r,weight):
        f,v,Hess=local_fields(offset[None,:,:]+R*directions[:,None,:],alpha)
        v2=(v*v).sum(1)
        vv=np.einsum("ij,ik->ijk",v,v)
        f3=f[:,None,None]
        Ric=-2*Hess/f3+(6*vv-2*v2[:,None,None]*np.eye(3))/f3**2
        grad=-v/f[:,None]**2
        HessU=-Hess/f3**2+(6*vv-2*v2[:,None,None]*np.eye(3))/f3**3
        for j,b in enumerate(speeds):
            # N=b+(1-b)/f when every inner end advances at speed b.
            N=b+(1-b)/f
            dN=(1-b)*grad
            k=(1-b)*HessU-N[:,None,None]*Ric
            H=-N[:,None,None]**2*Ric-np.einsum("ij,ik->ijk",dN,dN)
            P=.5*np.trace(H,axis1=1,axis2=2)[:,None,None]*np.eye(3)-H
            term=np.einsum("ij,ijk,ik->i",dN,P,grad)
            term+=(k*k).sum((1,2))*N/f
            total[j]+=q*np.sum(angles*term/f**2)
    a=(1.+speeds*(A-1.))/A
    prediction=(2*np.pi/5)*(a+speeds)**3/(A*mass)
    return len(sites),total/prediction


def quadrature():
    # Two different solid-angle rules, for a nondistributional check near p.
    axes=np.concatenate([np.eye(3),-np.eye(3)],axis=0)
    axes_w=np.full(6,4*np.pi/6)
    z,w=np.polynomial.legendre.leggauss(4)
    cs=np.arange(8)*np.pi/4
    rot=np.array([[np.sqrt(1-u*u)*np.cos(b),np.sqrt(1-u*u)*np.sin(b),u]
                  for u in z for b in cs])
    rot_w=np.repeat(w,8)*np.pi/4
    print("B19 node (1/4,0,0), exact initial t^2 integrand / target, d=0,.375,1")
    errors=[]
    for n in (4,8,12,16):
        poles,p=integral(n,axes,axes_w,14)
        _,q=integral(n,rot,rot_w,24)
        print(f"n={n:2d} holes={poles:5d}   "+" ".join(f"{x:.10f}" for x in q))
        errors.append(abs(q-1.))
        assert max(abs(p-q))<1.e-6
    assert (np.diff(np.array(errors),axis=0)<0).all()
    print("both quadrature rules agree within 1e-6")


if __name__=="__main__":
    algebra()
    quadrature()
