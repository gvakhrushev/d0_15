"""Independent derivations for D0_GR_RULER_LOOP_RU.md.

Exact rational/symbolic local identities, full small clock, independent
continuum expressions against the 42 derivatives of a four-edge observable.
No construction of a macroscopic clock or empirical input is claimed.
"""
from itertools import combinations, product
import numpy as np
import sympy as sy

axes = range(4)
faces = list(combinations(axes, 2))
signs = list(product((-1, 1), repeat=2))
choices = list(product((-1, 0, 1), repeat=2))
eta = np.diag([1.,-1.,-1.,-1.])
eye = np.eye(4)
p = (np.sqrt(5)-1)/2
z = 2.**-20


def need(x, why):
    if not x:
        raise ArithmeticError(why)


def mul(*args):
    out = args[0]
    for b in args[1:]:
        out = np.einsum("ij,jk->ik",out,b)
        need(np.isfinite(out).all(),"finite matrix entry")
    return out


def algebra():
    # Keep a null frame, no positive-definite substitution.
    g = sy.Matrix([[0,1,0,0],[1,0,0,0],[0,0,-1,0],[0,0,0,-1]])
    E = sy.eye(4)
    V = sy.Matrix(sy.symbols("v:4"))
    C = [E[:,i]*V.T-g*V*E[:,i].T*g for i in axes]
    for i in axes:
        need((C[i].T*g+g*C[i]).is_zero_matrix, "Lorentz")
    for i,j in faces:
        need(C[i][:,j]-C[j][:,i] == E[:,i]*V[j]-E[:,j]*V[i], "closure")
    # Independent 24 by 24 homogeneous operator on all skew components.
    basis = [g*(E[:,i]*E[:,j].T-E[:,j]*E[:,i].T) for i,j in faces]
    columns = []
    for mu, A in product(axes,basis):
        columns.append(sy.Matrix.vstack(*[
            int(mu==i)*A[:,j]-int(mu==j)*A[:,i] for i,j in faces]))
    det = sy.Matrix.hstack(*columns).det()
    need(det!=0, "homogeneous response")
    L = sum(((C[i]*C[j]-C[j]*C[i])*g)[i,j] for i,j in faces)
    norm = (V.T*g*V)[0]
    need(sy.expand(L+3*norm)==0, "commutator sign")
    # Independently expand the signed average with algebraic matrices.
    T = sy.Matrix(sy.symbols("u:4"))
    op = sy.Matrix(sy.symbols("a:4"))
    def replace(vec):
        return L.subs(dict(zip(V,vec)), simultaneous=True)
    total = sum(replace(op+s*V+t*T) for s,t in signs)/4
    need(sy.expand(total-replace(op)+3*(norm+(T.T*g*T)[0]))==0,
         "two clocks, no cross or linear terms")
    # Dropping the reversed unit choices gives a different answer.
    need(sy.expand(replace(op+V+T)-total)!=0, "unbalanced label")
    # Independent readings on each ruler. Marginal biases remain free.
    m,n,q = sy.symbols("m n q")
    mass = {k:sy.Integer(0) for k in (-1,0,1)}
    for l,r,t in product((-1,1), repeat=3):
        mass[t*(l-r)//2] += (1+l*m)*(1+r*n)/8
    for i,ref in [(1,0),(2,(1-m*n)/2)]:
        need(sy.expand(sum(v*k**i for k,v in mass.items())-ref)==0, "odd/even")
    action = -3*q*(mass[-1]+mass[1])
    need(sy.simplify(sy.hessian(action,(m,n)).det()+9*q*q/4)==0, "reader block")
    # Same marginals with a connected pair have an independent, nonzero row.
    corr = sy.Symbol("corr")
    need(sy.diff(-3*q*(1-corr)/2,corr)==3*q/2, "forbidden correlation")
    print("exact chord rank 24, determinant",det,"kinetic term",sy.expand(L))


def clock():
    # Complete spin-one copy in transported frame. 8 terminal records
    # (c,b,f), 8 invisible directions, plus all hidden cuts in the cycle.
    rng = np.random.default_rng(413)
    D = 16
    I = np.eye(D)
    records = list(product(range(2),repeat=3))
    G = I[:,:8]
    # The incoming root preimage occupies coordinate 8, not a record.
    hidden = []
    for r in (0,3,6,2,7,5):
        h = np.linalg.qr(rng.normal(size=(8,8)))[0][:,:r]
        hidden.append(mul(I[:,8:],h,h.T,I[:,8:].T))
    hidden_spectra = []
    for q in (.041,.13,.236):
        probs = np.array([np.prod([a if b else 1-a for a,b
                                   in zip((p*p,q,p*p),w)]) for w in records])
        root = G@np.sqrt(probs)
        ref = I[:,8]
        # Householder maps a fixed root to the actual coherent column
        # while fixing the predecessor. Conjugate the same pair clock.
        d = I[:,0]-root
        R = I-2*np.outer(d,d)/(d@d)
        M = np.zeros_like(I)
        order = [0,2,4,6,10,12,14,8]
        for j,k in enumerate(order):
            l = order[(j+1)%len(order)]
            M[l:l+2,k:k+2] = ([[p**3,-2*p**1.5],[2*p**1.5,p**3]]
                                if j == 0 else np.eye(2))
        M = mul(R,M,R.T)
        need(np.linalg.norm(M.T@root-ref)<1e-12, "predecessor")
        powers = [root]
        for _ in range(D-1):
            powers.append(M@powers[-1])
        need(np.linalg.matrix_rank(np.stack(powers))==D, "whole clock")
        E = []
        for n in (0,0,1,2,3,3):
            proj = np.zeros_like(I)
            for a in product(range(2),repeat=n):
                if n==3 or (n==2 and a[0]!=a[1]):
                    continue
                r = np.sqrt(probs)*np.array([w[:n]==a for w in records])
                v = G@r/np.linalg.norm(r)
                proj += np.outer(v,v)
            E.append(proj)
        cuts = [e+h for e,h in zip(E,hidden)]
        for t,n in enumerate((0,0,1,2,3,3)):
            for idx,w in enumerate(records):
                a = cuts[t][idx,idx]
                subset = sum(x for x,u in zip(probs,records) if u[:n]==w[:n])
                expected = 0 if n==3 or (n==2 and w[0]!=w[1]) else probs[idx]/subset
                need(abs(a-expected)<1e-12, "fresh conditional continuation")
        violation = E[2]+np.outer(G[:,0]-E[2]@G[:,0],G[:,0]-E[2]@G[:,0])/(1-E[2][0,0])
        need(violation[0,0]>.999 and E[2][0,0]<.95,"reverse test detects extension")
        def spectrum(layers):
            out = []
            for j,P in enumerate(layers):
                U = I if j+1<len(layers) else M
                B = mul(I-layers[(j+1)%len(layers)],U,P)
                out.extend(np.linalg.eigvalsh(mul(B.T,B)))
            return np.array(sorted(y for y in out if y>1e-10))
        actual = spectrum(cuts)
        rhs = np.sort(np.r_[spectrum([E[0]]+hidden[1:]),q,1-q,1,1])
        # First block of the hidden-only chain is zero; only the last
        # target sees the root. Remove the isolated initial root loss.
        rhs = rhs[:-1]
        need(np.max(abs(actual-rhs))<2e-12,"all eigenvalues")
        masked = [-np.log1p(-z*actual).sum()+np.log1p(-z*np.array([1.,1.,q,1-q])).sum()]
        hidden_spectra.append(masked[0])
    need(np.ptp(hidden_spectra)<1e-18,"hidden cost across endpoints")
    print("full small clock, replay and hidden cost separated")


def order_gate():
    # Keep one orthogonal failure port for each of the six contractions.
    K, L = 2., 2.
    a,b = eye[:,2]/L,eye[:,3]/L
    rotation = eye.copy()
    rotation[2:,2:] = [[.8,-.6],[.6,.8]]
    p0 = np.zeros(28)
    p0[0] = 1
    def gate(block):
        u,d,v = np.linalg.svd(block)
        c = np.sqrt(1-d*d)
        return np.block([[block,mul(u*c,u.T)],[mul(v.T*c,v),-block.T]])
    def run(path):
        state = p0.copy()
        for i,A in enumerate([np.outer(b,eye[:,0])]+[m/K for m in path]+
                             [np.outer(eye[:,0],eta@a)]):
            G = gate(A)
            need(np.linalg.norm(mul(G.T,G)-np.eye(8))<1e-12,"all Julia columns")
            j = list(range(4))+list(range(4*i+4,4*i+8))
            state[j] = G@state[j]
        need(abs(state@state-1)<1e-13,"complete tags")
        splitter = np.array([[np.sqrt(p),-p],[p,np.sqrt(p)]])
        arms = mul(splitter,np.array([p0,np.zeros_like(p0)]))
        arms[1] = p*state
        output = mul(splitter.T,arms)
        need(abs(np.sum(output**2)-1)<1e-13,"no discarded probability")
        return output[0]@output[0]
    direct = run([eye,eye,eye,rotation])
    reverse = run([rotation.T,eye,eye,eye])
    base = a@eta@(rotation-rotation.T)@b/K**4
    need(abs(direct-reverse-2*p**3*base)<1e-14 and abs(base)>.01, "order comparison")
    print("order measured with all failure flags, difference",direct-reverse)


def curved():
    # Independent Einstein tensor for the flat-slice model, signature +---.
    u = sy.Symbol("u",positive=True)
    lapse = (2*u)**(-sy.Rational(1,2))
    scale = (2*u)**sy.Rational(1,6)
    H = sy.diff(scale,u)/(scale*lapse)
    q = (sy.diff(sy.log(2*u)/6,u)/lapse)**2
    need(sy.simplify(3*H**2-3*q)==0,"00")
    need(sy.simplify(-2*sy.diff(H,u)/lapse-3*H**2-3*q)==0,"spatial block")
    need(sy.simplify(sy.diff(scale**3/lapse/(6*u),u))==0,"both wave equations")
    need(sy.simplify(q-1/(18*u))==0, "positive kinetic term")


def fields():
    gen = np.random.default_rng(1701)
    def rand(*shape):
        return gen.normal(size=shape)
    B = np.array([eta@(np.outer(eye[i],eye[j])-np.outer(eye[j],eye[i]))
                  for i,j in faces])
    state = np.r_[(eye+.08*rand(4,4)).ravel(), .13*rand(24), .08*rand(2)]
    derivatives = .08*rand(4,42)
    derivatives[:,40:] = [[.12,.15],[.02,.03],[.01,-.02],[-.03,.01]]
    # Measured data are the original two CAR amplitudes, not their logs.
    def decode(a):
        e = a[:16].reshape(4,4)
        A = np.einsum("ij,jkl->ikl",a[16:40].reshape(4,6),B)
        return e,A,a[40:42]
    de = [decode(a)[1] for a in derivatives]
    E,W,psi = decode(state)
    def point(a,x):
        return decode(a[:42]+x@derivatives)
    def odds(b):
        return ((np.sqrt(p)+b)/(np.sqrt(p)-b))**2
    def sharp(A):
        return eta@A.T@eta
    def cay(A):
        return np.linalg.solve(eye-A/2,eye+A/2)
    def edge(a,x,h):
        e,A,b = point(a,x)
        R = odds(b)
        w = []
        for i in axes:
            s = odds(point(a,x+h*eye[i])[2])
            w.append(2*(s-R)/(h*(s+R)))
        k = []
        for v in np.asarray(choices)@np.array(w).T:
            u = eta@np.linalg.solve(e.T,v)
            blocks = []
            for i in axes:
                d = np.outer(e[:,i],u)@eta
                rot = cay(h*(d-sharp(d)))
                base = cay(h*point(a,x+h*eye[i]/2)[1][i])
                blocks.append(rot@base)
            k.append(blocks)
        return np.array(k)
    def loop(a,h):
        A = edge(a,np.zeros(4),h)
        shifts = [edge(a,h*eye[i],h) for i in axes]
        tag = eta@np.linalg.inv(decode(a)[0].T)
        answer = 0
        means = a[42:]
        def weight(k):
            return np.prod([(1-means[2*b]*means[2*b+1])/4 if c else
                            (1+means[2*b]*means[2*b+1])/2
                            for b,c in enumerate(choices[k])])
        for k,(i,j) in product(range(9),faces):
            P = A[k,i]@shifts[i][k,j]@sharp(shifts[j][k,i])@sharp(A[k,j])
            answer += weight(k)*(tag[:,i].T@eta@(P-sharp(P))@tag[:,j])
        return answer/(2*h*h)
    def palatini(a):
        e,A,b = decode(a)
        inv = np.linalg.inv(e)
        curvature = 0
        for i,j in faces:
            F = de[i][j]-de[j][i]+A[i]@A[j]-A[j]@A[i]
            curvature += inv[i,:]@F@eta@inv[j,:]
        dphi = derivatives[:,40:]*(4*np.sqrt(p)/(p-b*b))
        matter = np.trace(dphi.T@inv@eta@inv.T@dphi)
        scale = np.linalg.det(e)**(-.5)
        co = e*scale
        need(abs(np.linalg.det(co)*np.trace(dphi.T@np.linalg.inv(co.T@eta@co)@dphi)
                 -matter)<1e-11, "true material metric")
        u = a[42:].reshape(2,2)
        q = np.diag(dphi.T@inv@eta@inv.T@dphi)
        return curvature-1.5*np.sum(q*(1-u[:,0]*u[:,1]))
    state = np.r_[state, [.11,-.23,.37,.09]]
    def bundle(fn):
        return np.array([fn(state)]+[fn(state+1.e-19j*v).imag/1.e-19 for v in np.eye(46)])
    ref = bundle(palatini)
    need(np.min(abs(ref[1:]))>1.e-7,"nonzero rows")
    errors = []
    for j in (5,6,7,8,9):
        x = bundle(lambda a: loop(a,2.**-j))
        errors.append(np.max(abs(x-ref)))
    need(all(.42<y/x<.58 for x,y in zip(errors,errors[1:])), "first variations")
    print("off-shell value + 16+24+2 and 4 reader rows, max absolute errors",*[f"{v:.5g}" for v in errors])


if __name__=="__main__":
    algebra()
    curved()
    order_gate()
    clock()
    fields()
    print("declared ruler task only; GR_closed=false")
