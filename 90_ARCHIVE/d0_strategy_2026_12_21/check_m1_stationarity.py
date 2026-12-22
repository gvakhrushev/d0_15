"""Check two independent readings, old units, smooth continuations and full prices on the pinned #334 counters."""
from hashlib import sha256
from itertools import combinations_with_replacement
from pathlib import Path
import math
import sys
from tempfile import TemporaryDirectory

import numpy as np
import sympy as sp

if not __debug__:
    raise SystemExit("Run without -O")

REV = "a1242e6338b8087dc5ffcf5eb1dbdb6517fb5dcd"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "d0_paid_existence_2026_12_21"))
from clock_sources import stage


def read_owner(dest):
    p = stage(dest, REV, "0c2420394adfbb2503c5ef66b2d5d796d08bc83624493b555b5cf7fdf33d3f23")
    sys.path.insert(0, str(p.parent))
    import check_gr_execution as c
    assert Path(c.__file__).resolve() == p.resolve()
    print("Source", REV, sha256(p.read_bytes()).hexdigest())
    return c


def symbols():
    """Full coefficient maps over Z[a,b,c], without a sample of slopes."""
    p = sp.Matrix(sp.symbols("x y z"))
    a, b, c = sp.symbols("a b c")
    eig = sp.diag(a, b, c)
    pairs = list(combinations_with_replacement(range(3), 2))
    for degree in (1, 2):
        mon = [sp.prod(p[i] for i in u)
               for u in combinations_with_replacement(range(3), degree)]
        unknowns = sp.symbols("u:"+str(6*len(mon)))
        T = sp.zeros(3)
        L = len(mon)
        for k, (i,j) in enumerate(pairs):
            T[i,j] = T[j,i] = sp.Matrix(unknowns[k*L:(k+1)*L]).dot(sp.Matrix(mon))
        polys = list(T*p)
        if degree == 2:
            polys.append(sp.trace(eig*T))
        rows = [coef for pol in polys for coef in sp.Poly(pol, *p).coeffs()]
        matrix, zero = sp.linear_eq_to_matrix(rows, unknowns)
        assert zero.is_zero_matrix and matrix.rows == matrix.cols == len(unknowns)
        det = sp.factor(matrix.det(method="domain-ge"))
        assert sp.expand(det**2-(4 if degree == 1 else 256*(a*b*c)**4)) == 0
        print("Degree", degree, "size", matrix.rows, "det", det)
    control = (p.dot(p)*sp.eye(3)-p*p.T)
    assert (control*p).expand() == sp.zeros(3, 1) and control != sp.zeros(3)
    assert sp.trace(sp.zeros(3)*control) == 0
    # At singular k=diag(a,b,0), a,b nonzero, B=diag(a,-b,0)
    # gives a nonzero cross-product symbol with zero k contraction.
    x, y, z = p
    cross = sp.Matrix([[0,-z,y],[z,0,-x],[-y,x,0]])
    singular = cross*sp.diag(a,-b,0)*cross.T
    assert sp.trace(sp.diag(a,b,0)*singular).expand() == 0
    assert (singular*p).expand() == sp.zeros(3, 1)
    assert singular[0,0] == -b*z**2


def geometry():
    # Reconstruct the balance of a general spatial defect. Signature +---,
    # K = q_dot/(2N). Spatial coordinates are normal only at this event.
    N = sp.Symbol("N", positive=True)
    dN = sp.Matrix(sp.symbols("d0:3"))
    pairs = list(combinations_with_replacement(range(3), 2))

    def symmetric(key):
        out = sp.zeros(3)
        for i, j in pairs:
            out[i,j] = out[j,i] = sp.Symbol(f"{key}{i}{j}")
        return out

    K, S = symmetric("k"), symmetric("s")
    g, inv = sp.diag(N**2, -1, -1, -1), sp.diag(N**-2, -1, -1, -1)
    dg = [sp.diag(2*N*sp.Symbol("Nt"), -2*N*K)]
    dg.extend(sp.diag(2*N*u, 0, 0, 0) for u in dN)
    E = sp.diag(0, S)
    deriv = [sp.diag(0, symmetric(f"p{k}")) for k in range(4)]
    ids = range(4)

    def gamma(i, j, k):
        return inv[i,i]*(dg[j][k,i]+dg[k][j,i]-dg[i][j,k])/2

    div = sp.Matrix([sum(inv[i,i]*(deriv[i][i,j]-sum(
        gamma(r,i,i)*E[r,j]+gamma(r,i,j)*E[i,r] for r in ids)) for i in ids) for j in ids])
    dS = sp.Matrix([sum(deriv[i][i,j] for i in (1,2,3)) for j in (1,2,3)])
    want = sp.Matrix([N*sp.trace(K*S), *(-dS-S*dN/N)])
    assert (div-want).applyfunc(sp.simplify) == sp.zeros(4,1)
    # A transverse bent graph has K=t*H at its horizontal point.
    H = symmetric("h")
    Q = H-sp.trace(H)*sp.eye(3)
    assert (Q-sp.trace(Q)*sp.eye(3)/2-H).expand() == sp.zeros(3)
    q = sp.Matrix([Q[i,j] for i,j in pairs])
    assert sp.factor(q.jacobian([H[i,j] for i,j in pairs]).det()) == -2
    t = sp.symbols("t")
    # The Hamiltonian and momentum constraints of a graph at that point.
    intrinsic = t**2*(sp.trace(H*H)-sp.trace(H)**2)
    assert sp.expand(intrinsic+sp.trace(t*H)**2-sp.trace(t*H*t*H)) == 0
    third = {u: sp.Symbol("f"+"".join(map(str,u)))
             for u in combinations_with_replacement(range(3),3)}
    def f(i,j,k):
        return third[tuple(sorted((i,j,k)))]
    assert all(sum(f(i,i,j)-f(j,i,i) for i in range(3)) == 0 for j in range(3))
    print("Bianchi balance, graph at the anchor, six independent lapse defects.")

    # A genuine tangential residual when the genericity test is dropped.
    # The second constraint is preserved wherever this rank-one stress is
    # divergence free and orthogonal to K. Generic variation removes it.
    W = sp.Matrix([[1,0],[0,1],[0,0]])
    pi = sp.Matrix([0,-1])
    J = sp.Matrix([[0,-1],[1,0]])
    w = W*J*pi
    gamma0 = sp.symbols("bending")
    x, y, z = sp.symbols("x y z")
    phi = sp.Matrix([x+gamma0*x*z,y])
    grads = phi.jacobian([x,y,z]).T
    eta = grads[:,0].cross(grads[:,1])
    curve = grads*J*pi
    assert curve.subs({x:0,z:0}) == w
    assert eta.dot(curve.jacobian([x,y,z])*curve).subs({x:0,z:0}) == gamma0
    print("Two matter directions: free mixed Hessian changes the transverse test by", gamma0)


def weights():
    E, A, B, u = sp.symbols("E A B u")
    C = E-sp.Rational(3,2)*(u*A+(2-u)*B)
    Cswap = C.xreplace({A:B, B:A})
    assert sp.expand(C-Cswap+3*(u-1)*(A-B)) == 0
    assert sp.solve(C.subs({A:sp.Rational(1,225), B:sp.Rational(49,225),
                            E:sp.Rational(1,3)}), u) == [1]
    print("One initial comparison: C(A,B)-C(B,A) =", sp.factor(C-Cswap))


def two_fields():
    t = sp.Symbol("t", positive=True)
    v = sp.Matrix([1,7])/15
    jv = sp.Matrix([-7,1])/15
    assert v.dot(jv) == 0 and v.dot(v) == jv.dot(jv) == sp.Rational(2,9)
    for turn in (-1,0,1):
        s = sp.log(t)
        phi = v*s if not turn else v*sp.sin(s)+turn*jv*(1-sp.cos(s))
        vel = phi.diff(t)
        box = (t*vel).diff(t)/t
        assert sp.simplify(3*vel.dot(vel)-sp.Rational(2,3)/t**2) == 0
        assert sp.simplify(vel.dot(box)) == 0
        assert phi.subs(t,1) == sp.zeros(2,1) and vel.subs(t,1) == v
        assert -3*box.subs(t,1) == sp.Matrix([7,-1])*turn/5
    print("At t=1: identical initial data, scalar prices turn*(7/5,-1/5).")


def cosmology(c, turn):
    """Sk40, near t=1. Only the angle of the two scalar velocities changes."""
    v, jv = np.array([1., 7.])/15, np.array([-7., 1.])/15

    def sample(points):
        out = np.zeros((len(points), 74))
        for row, p in zip(out, points):
            t = 1+p[0]
            s = math.log(t)
            assert abs(s) < 1/6
            scale = t**(1/3)
            row[:16] = np.diag([1., scale, scale, scale]).ravel()
            phi, vel = s*v, v/t
            if turn:
                phi = v*math.sin(s)+turn*jv*(1-math.cos(s))
                vel = (v*math.cos(s)+turn*jv*math.sin(s))/t
            row[64:66] = c.a*np.tanh(phi/4)  # stored ell=exp(Phi) under odds
            for a in range(2):
                row[66+4*a] = 4*vel[a]
                for k in range(1, 4):
                    row[16+24*a+6*k+k-1] = scale*(1/(3*t)+vel[a])
        return out

    # B = B0 - Gamma W, while issued_source reports +W.
    expected = np.zeros(74)
    expected[64:66] = -3*turn*jv
    return sample, expected


def prices(c, markers):
    origin = np.zeros((1, 4))
    central = cosmology(c, 0)[0](origin)
    print("turn n    B_ell0       B_ell15      max_error(nodes links)  max_signed_spread")
    for turn in (-1, 0, 1):
        sample, limit = cosmology(c, turn)
        assert np.array_equal(sample(origin), central)
        for n in (8, 16, 32, 64):
            raw = -c.issued_source(n, sample, markers)
            assert raw.shape == (74, 2)
            err = abs(raw-limit[:, None])
            node, link = err[np.r_[0:16,64:74]].max(), err[16:64].max()
            spread = abs(raw[:, 1]-raw[:, 0]).max()
            print("%+2d %2d % .10f % .10f  %.6g %.6g  %.6g" %
                  (turn, n, raw[64, 0], raw[65, 0], node, link, spread), flush=True)
            assert node < 1.2/n**2 and link < .5/n and spread < 2/n**4
            if turn:
                assert np.all(turn*raw[64] > 1.) and np.all(turn*raw[65] < -.1)



def count_at_base(c, markers, *, current=False):
    """At each base use all the owner's thresholded loops, including both
    sectors. Read the part of K tagged by its starting node, before division."""
    import types
    origin = (0,)*4
    pad = {origin: np.zeros(74, dtype=int)}

    def inner(fn, name):
        out, = (f for f in fn.co_consts if isinstance(f, types.CodeType) and f.co_name == name)
        return out

    read = c.issued_differences if current else c.issued_source
    term = inner(inner(read.__code__, "experiment"), "term")

    def count(n, sample):
        counts = {}

        def capture(frame, event, value):
            if event == "return" and frame.f_code is term and value is not None:
                a = frame.f_locals
                if a["x"] == origin and a["inc"] == 0:
                    key = tuple(a[i] for i in ("r","s","t","u","A"))
                    assert key not in counts and isinstance(value, (int,np.integer))
                    counts[key] = int(value)

        m, T = n**6, n**12*(math.isqrt(n) if current else 1)
        opts = {"widths": (m, T)} if current else {}
        assert sys.getprofile() is None
        try:
            sys.setprofile(capture)
            assert read(n, sample, markers, pad, **opts) == 0
        finally:
            sys.setprofile(None)
        assert len(counts) == 4*3*4*2
        return 2*(2*T//m)**3*sum(counts.values())

    return count


def slab_clock(c, markers):
    from fractions import Fraction
    count = count_at_base(c, markers)

    def profile(t):
        x = max(0., min(1., 2*t-.5))
        # Integral of x^6 (1-x)^6 divided by Beta(7,7). C^6 at both ends.
        f = sum(math.comb(13,k)*x**k*(1-x)**(13-k) for k in range(7,14))
        return f, 2*7*math.comb(13,7)*(x*(1-x))**6

    def column(n, j, step, setting):
        def sample(points):
            out = np.zeros((len(points), 74))
            for row, point in zip(out, points):
                t = j/n+point[0]
                f, df = profile(t)
                row[:16] = np.eye(4).ravel()
                if setting in ("L", "M"):
                    # lambda = -basis[3] in the 12-plane. Both groups
                    # rotate. Omit the 0th link correction only in M.
                    co, si = math.cos(step*f), math.sin(step*f)
                    row[5], row[6], row[9], row[10] = co, si, -si, co
                    row[22], row[23] = si/4, co/4
                    row[43] = step*df
                    row[19] = step*df if setting == "L" else 0.
                    continue
                if setting in ("curve", "line"):
                    # Compare a compact change of unit on the turning
                    # trajectory and on the true two-field solution.
                    f = profile(2*min(t,1-t))[0]
                    u, angle = 1+t, math.log1p(t)
                    scale = u**(1/3)
                    row[:16] = np.diag([1., scale, scale, scale]).ravel()
                    v = np.array([1., 7.])/15
                    jv = np.array([-7., 1.])/15
                    phi, vel = angle*v, v/u
                    if setting == "curve":
                        phi = v*math.sin(angle)+jv*(1-math.cos(angle))
                        vel = (v*math.cos(angle)+jv*math.sin(angle))/u
                    phi[0] += step*f
                    row[64:66] = c.a*np.tanh(phi/4)
                    for a in range(2):
                        row[66+4*a] = 4*vel[a]
                        for k in (1,2,3):
                            row[16+24*a+6*k+k-1] = scale*(1/(3*u)+vel[a])
                    continue
                if setting in ("P", "T"):
                    if setting == "P":
                        row[0] += step*df
                    row[64] = c.a*math.tanh((t+step*f)/16)
                    boost = .25
                else:
                    # Uniform log-slope. The two settings agree on both
                    # plateaus and differ only in the transition.
                    row[64] = c.a*math.tanh((t/4+step*f)/4)
                    boost = step*df if setting == "R" else 0.
                row[66] = 4*boost
                for r in (1,2,3):
                    row[16+6*r+r-1] = boost
            return out

        return count(n, sample)

    from scipy.integrate import quad

    def test(t):
        x = math.log1p(t)
        return profile(2*min(t,1-t))[0]*(math.sin(x)+7*math.cos(x))/(5*(1+t))

    limit = quad(test,0,1,points=[.125,.375,.625,.875])[0]
    print("Scalar unit reference on the curved path %.10f" % limit)
    print("n sign    M-L          P-T          R-Y         curve         solution       bar")
    for n in (8, 16, 32, 64):
        values = {}
        for mode in ("P","T","Y","R","M","L","curve","line"):
            # 1/n^3 amplitude, n^3 identical spatial copies per time layer.
            for sign in ((-1,0,1) if mode in ("curve","line") else (-1,1)):
                values[mode,sign] = n**3*sum(column(n,j,sign/n**3,mode) for j in range(n))
        den = 32*n**2*(2*n**12)**4
        bar = 96*n**40*n**6*math.isqrt(n)
        for sign in (-1,1):
            # In units q_mult D2. Compare integers before any division.
            assert values["Y",sign] == 0
            delta = (values["M",sign]-values["L",sign],
                     values["P",sign]-values["T",sign],
                     values["R",sign]-values["Y",sign],
                     values["curve",sign]-values["curve",0],
                     values["line",sign]-values["line",0])
            prices = tuple(Fraction(-d*n**3,den) for d in delta)
            margin = Fraction(bar*n**3,den)
            assert margin == Fraction(3*math.isqrt(n),16*n)
            print("%2d %+2d % .9f % .9f % .9f % .9f % .9f % .7f" %
                  (n,sign,*prices,margin), flush=True)
            for d, v in zip(delta,(1,-1,1,1)):
                assert -sign*d*v > bar
            assert abs(delta[4]) < bar
            targets = (Fraction(1,8),-Fraction(3,32),Fraction(3,4),limit,0)
            assert all(abs(x-sign*y) < 1/n for x,y in zip(prices,targets))


def prediction_sector():
    """One connected metric and two units. Test the joint prediction space
    before assuming the field equations for any other history."""
    from sympy.polys.matrices import DomainMatrix
    from itertools import combinations, permutations, product

    ids = range(4)
    space = range(1,4)
    pairs = list(combinations(ids,2))
    eta = sp.diag(1,-1,-1,-1)
    t, x = sp.symbols('t x', positive=True)
    phi = sp.Matrix([sp.log(t)/4, x**2/4+(t*t-1)/8])
    a = -5*sp.log(t)/32+3*(t**4-1)/128+3*t*t*x*x/16
    A = sp.exp(a)
    scale = [A,A,sp.sqrt(t),sp.sqrt(t)]
    g = sp.diag(*(eta[i,i]*scale[i]**2 for i in ids))

    def d(f, i):
        return sp.diff(f,(t,x)[i]) if i < 2 else sp.S.Zero

    gamma = [[[sp.simplify((d(g[i,j],k)+d(g[i,k],j)-d(g[j,k],i))/(2*g[i,i]))
               for k in ids] for j in ids] for i in ids]

    # Orthonormal components times A for gradients and A^2 for the rest.
    # Start at the metric, with no field-equation substitution.
    def curvature(i,j,k,l):
        r = d(gamma[i][l][j],k)-d(gamma[i][k][j],l)
        r += sum(gamma[i][k][m]*gamma[m][l][j]-gamma[i][l][m]*gamma[m][k][j] for m in ids)
        return sp.simplify(A**2*r*g[i,i]/(scale[i]*scale[j]*scale[k]*scale[l]))

    R = sp.Matrix([[curvature(i,j,k,l) for k,l in pairs] for i,j in pairs])
    V = sp.Matrix(4,2,lambda i,b: sp.simplify(A*d(phi[b],i)/scale[i]))
    H = [sp.Matrix(4,4, lambda i,j: sp.simplify(A**2*(d(d(f,j),i)-sum(
        gamma[m][i][j]*d(f,m) for m in ids))/(scale[i]*scale[j]))) for f in phi]

    def entry(R,i,j,k,l):
        if i == j or k == l:
            return 0
        def base(u,w):
            return pairs.index((min(u,w),max(u,w))), 1 if u<w else -1
        f,u = base(i,j)
        r,v = base(k,l)
        return R[f,r]*u*v

    def residual(R,V,H):
        Ric = sp.Matrix(4,4,lambda j,l: sum(eta[i,i]*entry(R,i,j,i,l) for i in ids))
        T = Ric-3*V*V.T
        return T, sp.Matrix([(eta*z).trace() for z in H])

    T,Z = residual(R,V,H)
    assert T.applyfunc(sp.simplify) == sp.zeros(4) and Z.applyfunc(sp.simplify) == sp.zeros(2,1)
    assert R == R.T and all(z == z.T for z in H)
    assert V == sp.Matrix([[1/(4*t),t/4],[0,x/2],[0,0],[0,0]])
    assert sp.simplify((V.T*eta*V)-sp.Matrix(
        [[1/t**2,1],[1,t*t-4*x*x]])/16) == sp.zeros(2)
    # Check connection coefficients used to set all 48 original link inputs.
    for f in phi:
        for i in ids:
            co = sp.Matrix(4,4,lambda j,k: sp.simplify(
                (scale[j]*gamma[j][i][k]-int(j==k)*d(scale[j],i))/scale[k]))
            col = sp.diag(*scale)[:,i]
            w = eta*sp.Matrix([d(f,j)/scale[j] for j in ids])
            co += (col*w.T-w*col.T)*eta
            assembled = sp.zeros(4)
            if i < 2:
                assembled[0,1] = assembled[1,0] = d(a+f,1-i)
            else:
                assembled[0,i] = assembled[i,0] = sp.sqrt(t)/A*(1/(2*t)+d(f,0))
                assembled[i,1] = sp.sqrt(t)/A*d(f,1)
                assembled[1,i] = -assembled[i,1]
            assert (co-assembled).applyfunc(sp.simplify) == sp.zeros(4)

    def boost(i,sign):
        G = sp.eye(4)
        G[i,i] = G[0,0] = sp.Rational(5,4)
        G[i,0] = G[0,i] = sign*sp.Rational(3,4)
        return G

    def rot(i,j):
        G = sp.eye(4)
        G[i,i] = G[j,j] = sp.Rational(3,5)
        G[i,j] = sp.Rational(4,5)
        G[j,i] = -sp.Rational(4,5)
        return G

    frames = [sp.eye(4)]+[boost(i,u) for i in space for u in (-1,1)]
    frames += [boost(i,u)*boost(j,v) for i,j in permutations(space,2)
               for u,v in product((-1,1),repeat=2)]
    J = rot(1,2)*rot(2,3)*rot(1,3)
    frames += [J*f*J for f in frames]
    assert all(G.T*eta*G == eta and G.det() == 1 and G[0,0]>=1 for G in frames)

    def recorded(R,V,H):
        """Only the two visible blocks. Deliberately blank all 8 answers."""
        assert R[0,5]-R[1,4]+R[2,3] == 0
        R, H = R.copy(), [z.copy() for z in H]
        R[:3,:3] = sp.ones(3)*sp.nan
        for z in H:
            z[0,0] = sp.nan
        known = [R[i,j] for i in range(3,6) for j in range(i,6)]
        known += [R[i,j] for i in range(3) for j in range(3,6) if (i,j)!=(2,3)]
        known += [z[i,j] for z in H for i,j in combinations_with_replacement(ids,2)
                  if (i,j)!=(0,0)]
        assert len(known) == 32 and sp.nan not in known
        return list(V)+known+[u*v for u,v in combinations_with_replacement(list(V),2)]

    def rank(table):
        return DomainMatrix.from_Matrix(table).rank()

    # A(t,x)>0 depends on the point. Split the span of within-point
    # differences into scaled and twice-scaled blocks before dropping A.
    differences = []
    for t0,x0 in ((1,0),(1,sp.Rational(1,4)),(sp.Rational(5,4),0),(1,sp.Rational(1,2))):
        subs = {t:t0, x:x0}
        r,v,z = R.subs(subs), V.subs(subs), [q.subs(subs) for q in H]
        rows = []
        for G in frames:
            B = sp.Matrix([[G[i,k]*G[j,l]-G[j,k]*G[i,l]
                           for k,l in pairs] for i,j in pairs])
            rows.append(recorded(B.T*r*B, G.T*v, [G.T*u*G for u in z]))
        D = sp.Matrix(rows)-sp.ones(len(rows),1)*sp.Matrix([rows[0]])
        assert rank(D)==rank(D[:,:8])+rank(D[:,8:])
        differences.extend(D.tolist())
    D = sp.Matrix(differences)
    assert D.cols == 76 and rank(D[:,:8]) == 8 and rank(D[:,8:]) == 61 and rank(D)==69
    # (1, Gram) adds four rows. For t=1 the columns reduce, up to scale,
    # to exp(3*x^2/8), 1 and x^2. Strict convexity separates three x^2.
    # At t=5/4 the first two Gram entries no longer coincide.
    assert 3*sp.Rational(1,16)/8 > 0 and (sp.Rational(5,4))**-2 != 1
    print("One patch: analytic solution and connection, 4 points,",len(frames),
          "frames. Within-point span 69, full span 69+4=73 of 77.")

    # Check the four functionals on an arbitrary algebraic curvature,
    # not just on one solution. The normal-normal block must disappear.
    free = iter(sp.symbols("r:21"))
    U = sp.zeros(6)
    for i,j in combinations_with_replacement(range(6),2):
        U[i,j] = U[j,i] = next(free)
    U[2,3] = U[3,2] = U[1,4]-U[0,5]
    V0 = sp.Matrix(4,2,sp.symbols("v:8"))
    T0,_ = residual(U,V0,[sp.zeros(4),sp.zeros(4)])
    C = (T0-eta*(eta*T0).trace()/2)[0,:]
    S = sp.Matrix(3,3,lambda i,j: sum(entry(U,k,i+1,k,j+1) for k in space))
    assert sp.expand(C[0]+S.trace()/2+3*sum(b*b for b in V0)/2)==0
    assert sp.simplify(T0[1:,1:]-U[:3,:3]+S+3*V0[1:,:]*V0[1:,:].T)==sp.zeros(3)
    assert all(sp.expand(v).free_symbols.isdisjoint(U[:3,:3].free_symbols) for v in C)
    assert C.jacobian(sorted(U.free_symbols,key=str)).rank() == 4

    # The proper signed permutations average any linear correction
    # from the three normal-spatial constraints to zero.
    group = []
    for p in permutations(range(3)):
        for sgn in product((-1,1),repeat=3):
            G = sp.eye(3)[:,p]*sp.diag(*sgn)
            if G.det()==1:
                group.append(G)
    assert len(group)==24 and sum(group,sp.zeros(3))==sp.zeros(3)
    for i,j in combinations_with_replacement(range(3),2):
        E = sp.zeros(3)
        E[i,j] = E[j,i] = 1
        assert sum((G.T*E*G for G in group),sp.zeros(3))==8*E.trace()*sp.eye(3)
        assert all(sum((G[k,l]*G.T*E*G for G in group),sp.zeros(3))==sp.zeros(3)
                   for k,l in product(range(3),repeat=2))

    # Two opposite tilts leave just the trace.
    z0,z1,z2,z3,b = sp.symbols("z0:4 b")
    stress = sp.diag(z0,b,b,b)
    stress[1:,0] = sp.Matrix([z1,z2,z3])
    stress[0,1:] = stress[1:,0].T
    eqs = []
    for u in (-1,1):
        L = boost(1,u)
        sr = L.T*stress*L
        eqs += [sr[1,1]-sr[2,2],sr[1,2],sr[1,3]]
    assert sp.linsolve(eqs,z0,z1,z2,z3,b)==sp.FiniteSet((-b,0,0,0,b))

    # Independent control for the missing one-number calibration.
    # Flat spatial sections of exp(2Ht), constant units, torsion free.
    h0 = sp.symbols("H",positive=True)
    curvature0 = sp.diag(1,1,1,-1,-1,-1)*h0**2
    T0,Z0 = residual(curvature0,sp.zeros(4,2),[sp.zeros(4),sp.zeros(4)])
    C0 = T0[0,0]-(eta*T0).trace()/2
    assert T0==-3*h0**2*eta and C0==3*h0**2 and Z0==sp.zeros(2,1)
    assert T0[1:,1:] == sp.eye(3)*C0
    print("Four initial constraints recovered. After rotations and opposite tilts T=lambda*g.")
    print("With the initial scalar omitted: lambda=-3H^2, C00=3H^2.")


def transverse_test():
    """Do not read the Q of the calibration. Test what can be inferred for
    any linear response consistent with the alternative cuts of one event."""
    from itertools import combinations

    pairs = list(combinations(range(4),2))
    q = sp.Rational
    ids = range(4)
    eta = sp.diag(1,-1,-1,-1)
    def move(R,G):
        U = sp.Matrix([[G[i,k]*G[j,l]-G[j,k]*G[i,l] for k,l in pairs] for i,j in pairs])
        return (U.T*R*U).expand()

    def slot(i,j):
        return pairs.index(tuple(sorted((i,j)))), 1 if i<j else -1

    def set_pair(R,i,j,k,l,b):
        m,u = slot(i,j)
        n,v = slot(k,l)
        R[m,n] = R[n,m] = u*v*b

    def get_pair(R,i,j,k,l):
        if i==j or k==l:
            return 0
        m,u = slot(i,j)
        n,v = slot(k,l)
        return R[m,n]*u*v

    def ric(R):
        return sp.Matrix(4,4,lambda i,j: sum(eta[k,k]*get_pair(R,k,i,k,j) for k in ids))

    def boost(u):
        G = sp.eye(4)
        G[3,3] = G[0,0] = q(5,4)
        G[0,3] = G[3,0] = u*q(3,4)
        return G

    def pol(v):
        return sp.Matrix([[v[0],v[1]],[v[1],-v[0]]])

    def screen(R,k,l):
        return sp.Matrix(2,2,lambda i,j: get_pair(R,k,i+1,l,j+1))

    def make(A,D,B):
        R = sp.zeros(6)
        for i in (1,2):
            for j in (1,2):
                set_pair(R,3,i,3,j,pol(A)[i-1,j-1])
                set_pair(R,0,i,3,j,pol(D)[i-1,j-1])
                set_pair(R,0,i,0,j,pol(B)[i-1,j-1])
        assert R[0,5]-R[1,4]+R[2,3]==0
        return R

    a = sp.Matrix(sp.symbols("a0:2"))
    d = sp.Matrix(sp.symbols("d0:2"))
    J = sp.Matrix([[0,-1],[1,0]])
    # All transverse maps consistent with the two spatial rotations.
    params = sp.symbols("b:8")
    Aop, Dop = sp.Matrix(2,2,params[:4]),sp.Matrix(2,2,params[4:])
    rot = sp.Matrix([[q(3,5),q(4,5)],[-q(4,5),q(3,5)]])
    spin = (rot.T*pol(a)*rot)[0,:].T.jacobian(a)
    mirror = sp.diag(1,-1)
    cond = (list(Aop*spin-spin*Aop)+list(Dop*spin-spin*Dop)+
            list(Aop*mirror-mirror*Aop)+list(Dop*mirror+mirror*Dop))
    eq, _ = sp.linear_eq_to_matrix(cond,params)
    assert eq.rank()==6
    alpha,beta = sp.symbols("alpha beta",real=True)
    assert eq*sp.Matrix(list(alpha*sp.eye(2))+list(beta*J))==sp.zeros(16,1)
    B = alpha*a+beta*J*d
    R = make(a,d,B)
    assert ric(R)[0,:]==sp.zeros(1,4)
    def disagreement(u):
        tilted = move(R,boost(u))
        A1,D1,B1 = [screen(tilted,k,l)[0,:].T for k,l in [(3,3),(0,3),(0,0)]]
        assert make(A1,D1,B1)==tilted
        return B1-alpha*A1-beta*J*D1
    odd = ((disagreement(1)-disagreement(-1))/(2*q(5,4)*q(3,4))).expand()
    assert (odd-(2-2*alpha+beta**2)*d+beta*(1+alpha)*J*a).expand()==sp.zeros(2,1)
    assert sp.solve([2-2*alpha+beta**2,beta*(1+alpha)],(alpha,beta))==[(1,0)]
    assert disagreement(1).subs({alpha:1,beta:0}).expand()==sp.zeros(2,1)

    # Plane tensors span both five-dimensional spaces. Read only the
    # spatial-spatial and the mixed block. No 0i0j entry is an input.
    one, two, zero = sp.Matrix([1,0]),sp.Matrix([0,1]),sp.zeros(2,1)
    basis = []
    for u in (one,two):
        for R in (make(u,zero,u),make(zero,u,zero)):
            for shift in range(3):
                G = sp.eye(4)[:,[0]+[1+(k+shift)%3 for k in range(3)]]
                E = move(R,G)
                assert ric(E)==sp.zeros(4)
                basis.append(list(E[:,3:]))
    assert sp.Matrix(basis).rank()==10

    # If a flux can be added independently, equivariance forces the
    # hidden block to be zero on the injected vector. Then tilt it.
    def mixed(v):
        R = sp.zeros(6)
        for i in (1,2,3):
            for k,l in combinations((1,2,3),2):
                set_pair(R,0,i,k,l,int(i==k)*v[l-1]-int(i==l)*v[k-1])
        assert R[0,5]-R[1,4]+R[2,3]==0
        assert ric(R)[0,1:]==2*v.T
        return R
    U = mixed(sp.Matrix([1,0,0]))
    trial = move(U,boost(1))
    G = ric(trial)
    assert G[1,3]==q(3,2) and G[0,0]-(eta*G).trace()/2==0
    clean = trial-mixed(G[0,1:].T/2)
    assert sp.Matrix(basis+[list(clean[:,3:])]).rank()==10
    assert ric(clean)[1,3]==q(3,2)
    print("Initial slice alone: transverse law B=A. A free flux gives 0 versus 3/2 after a tilt.")


def measured_patch(c, markers):
    """Test every old directional response where the prediction is calibrated."""
    def prepare(t0, x0):
        def sample(points):
            out = np.zeros((len(points), 74))
            for row, point in zip(out, points):
                t, x = t0+point[0], x0+point[1]
                a = -5*math.log(t)/32+3*(t**4-1)/128+3*t*t*x*x/16
                dt = -5/(32*t)+3*t**3/32+3*t*x*x/8
                dx = 3*t**2*x/8
                A, U = math.exp(a), math.sqrt(t)
                row[:16] = np.diag([A,A,U,U]).ravel()
                phi = np.array([math.log(t)/4, x*x/4+(t*t-1)/8])
                row[64:66] = c.a*np.tanh(phi/4)
                for i,(p,q) in enumerate(((1/(4*t),0), (t/4,x/2))):
                    row[66+4*i:68+4*i] = 4*p/A,-4*q/A
                    K = row[16+24*i:40+24*i].reshape(4,6)
                    K[0,0], K[1,0] = dx+q,dt+p
                    K[2,1] = K[3,2] = U/A*(1/(2*t)+p)
                    K[2,3] = K[3,4] = U/A*q
            return out
        return sample

    print("Inhomogeneous calibration, worst of four locations, 74 rows and two orientations")
    print(" n    frame      link       ell       y")
    for n in (8,16,32,64):
        worst = np.zeros(4)
        for t,x in ((1,0),(1,.25),(1.25,0),(1,.5)):
            answer = abs(c.issued_source(n, prepare(t,x), markers))
            assert answer.shape == (74,2)
            worst = np.maximum(worst, [a.max() for a in np.split(answer, [16,64,66])])
        print("%2d" % n,*(format(z,".8g") for z in worst),flush=True)
        assert np.all(worst < np.array([5,n,5,5])/n**2)


def past_registers():
    """Past-only stencils. Verify every constant, linear and quadratic
    coefficient independently of the four control locations."""
    h = sp.symbols("h")
    v = sp.Matrix(sp.symbols("v:4"))
    W = sp.zeros(4)
    for i,j in combinations_with_replacement(range(4),2):
        W[i,j]=W[j,i]=sp.Symbol(f"w{i}{j}")

    def read(k, offsets=()):
        p = sp.Matrix([-k,0,0,0])
        for i in offsets:
            p[abs(i)] += 1 if i>0 else -1
        assert k==0 and not offsets or k*k>sum(i*i for i in p[1:,:])
        return sp.Symbol("u")+h*v.dot(p)+h*h*p.dot(W*p)/2

    assert sp.expand((3*read(0)-4*read(1)+read(2))/2-h*v[0])==0
    for i in (1,2,3):
        def diff(k):
            return (read(k,[i])-read(k,[-i]))/2
        assert sp.expand(3*diff(2)-2*diff(3)-h*v[i])==0
        assert sp.expand(diff(2)-diff(3)-h*h*W[0,i])==0
        assert sp.expand(read(2,[i])+read(2,[-i])-2*read(2)-h*h*W[i,i])==0
        for j in range(i+1,4):
            assert sp.expand(read(2,[i,j])-read(2,[i])-read(2,[j])+read(2)-h*h*W[i,j])==0

    # The omitted entries are already observable on exactly these same
    # old positions when the inputs to the sums are not withheld.
    hidden = read(0)-2*read(1)+read(2)
    assert sp.expand(hidden-h*h*W[0,0])==0
    entirely_earlier = (read(1)-2*read(2)+(read(3,[1])+read(3,[-1]))/2
                        -(read(2,[1])+read(2,[-1])-2*read(2))/2)
    assert sp.expand(entirely_earlier-h*h*W[0,0])==0
    print("Unmasked inputs to the same stencil recover the omitted 00 term in the strict past.")

    # The two signs may depend on private positions. No operation
    # after receipt is required to be a polynomial in the initial data.
    x,y,p,q = sp.symbols("X Y P Q")
    tab = sp.symbols("a:4")
    def pair(a,b):
        return sum(w*(1+s*a)*(1+t*b)/4 for w,(s,t) in zip(
            tab,((1,1),(1,-1),(-1,1),(-1,-1))))
    d = sp.Poly(pair(h*x+h*h*p,h*y+h*h*q),h)
    assert sp.expand(d.nth(1)-(tab[0]+tab[1]-tab[2]-tab[3])*x/4-
                     (tab[0]-tab[1]+tab[2]-tab[3])*y/4)==0
    mixed = (tab[0]-tab[1]-tab[2]+tab[3])*x*y/4
    assert sp.expand(d.nth(2)-d.nth(1).subs({x:p,y:q})-mixed)==0
    print("Masked stencil: all first and non-normal-normal second terms. Arbitrary pair readout verified.")


def before_reply(c, markers):
    """Test the same-time information available from Sk18-24 on two
    solutions. Keep all threshold positions and both signs."""
    from fractions import Fraction
    import types

    _,i,j,k = c.issued.Q
    assert c.issued.mul(i,j)==k
    for s in (-1,1):
        for u in (-1,1):
            f = c.lost_place(*c.missing((1,s*i,u*j,1),3))
            assert f == s*u*k
            for d in (0,*c.issued.OCTET):
                b = k==d
                new, = [w for w in (False,True) if (b==(k==d))==(w==(k==f))]
                assert new == (s*u==1)
    print("Two old Q8 signs: ordered product recovered for every old loss.")

    def inner(fn, name):
        obj, = (f for f in fn.co_consts if isinstance(f, types.CodeType) and f.co_name == name)
        return obj

    term = inner(inner(c.issued_source.__code__,"experiment"),"term")
    center = (0,)*4
    pad = {center:np.zeros(74,dtype=int)}

    def sample(points,turn):
        result = cosmology(c,0)[0](points)
        if turn < 0:
            result[:,64:74] *= -1
            for row,p in zip(result,points):
                t = 1+p[0]
                for a,vel in enumerate((1/(15*t),7/(15*t))):
                    for d in (1,2,3):
                        row[16+24*a+6*d+d-1] = t**(1/3)*(1/(3*t)-vel)
        return result

    def issued(n,turn):
        columns = {}
        # Inspect the integer columns before taking the determinant.
        def capture(frame,event,value):
            if event == "return" and frame.f_code is term and value is not None:
                data = frame.f_locals
                if data["x"] != center or data["inc"] != 0:
                    return
                r,s,t,u,A = (data[m] for m in ("r","s","t","u","A"))
                for i in (r,t):
                    j, sign = markers[(r,s),(t,u),i]
                    for d in range(4):
                        key = r,s,t,u,A,i,d
                        assert key not in columns
                        columns[key] = sign*int(data["column"][d,j])
        assert sys.getprofile() is None
        try:
            sys.setprofile(capture)
            assert c.issued_source(n,lambda p:sample(p,turn),markers,pad)==0
        finally:
            sys.setprofile(None)
        assert len(columns)==4*3*4*2*2*4
        return columns

    print(" n  max changed fraction  fraction/h^2  slope gap/h  full price max on -")
    for n in (8,16,32,64):
        left, right = issued(n,-1),issued(n,1)
        assert left.keys()==right.keys()
        gap = Fraction(max(abs(right[t]-left[t]) for t in right),16*n**12)
        # Sum over 8 slots with 3,4,1 copies respectively. Inputs are
        # the actual old signed counts for ell_15, not a linear fit to log.
        def slope(turn):
            m = n**6
            r = [round(m*(1-j/n)**(turn*7/15)) for j in (0,1,2)]
            return Fraction(3*r[0]-4*r[1]+r[2],2*m)
        delta = slope(1)-slope(-1)
        raw = abs(c.issued_source(n,lambda p:sample(p,-1),markers))
        print("%2d %.11f %.8f %.8f %.8g" % (n,gap,n*n*gap,n*delta,raw.max()),flush=True)
        assert raw.shape==(74,2)
        assert 0 < n*n*gap < 1
        assert abs(n*delta-Fraction(14,15)) < Fraction(3,n*n)
        assert raw.max()<2/n

    # A revealed threshold distinguishes two mixtures even at first
    # order, although the first two moments are the same.
    A = (-1,-1,-1,-1,1,1,1,1)
    B = (-2,0,0,0,0,0,0,2)
    for r in range(3):
        assert sum(t**r for t in A)==sum(t**r for t in B)
    # T/n is integral. At offsets from 0 through T/n-1, counts
    # are four and one, giving 3h/128 on the joint table.
    assert sum(t>0 for t in A)-sum(t>0 for t in B)==3
    print("Exposing the earlier threshold position leaks at least 3h/128.")



def mixed_symbol(c):
    """Compute the two-window coefficient on every residual, before any
    equation for the matter fields. Include the trace and singular cases."""
    from itertools import product
    from sympy.polys.matrices import DomainMatrix
    eta = sp.diag(1,-1,-1,-1)
    J = [sp.Matrix(b.astype(int)) for b in c.scene.old.bases]
    assert all(A.T*eta+eta*A==sp.zeros(4) for A in J)
    ids = range(4)
    euler = sp.Matrix(sp.symbols("r:74"))

    def coeff(H):
        return [(b.T*H).trace()/2 for b in J]

    # At the test point the first frame parameter is zero with one
    # chosen derivative. The other parameter is constant. For arbitrary
    # e the block T has a right inverse C/3. Here we check e=I.
    def linear(rows):
        M = sp.linear_eq_to_matrix(rows, list(euler))[0]
        return DomainMatrix.from_Matrix(M).rank()

    comm = {}
    for A,B in product(J,repeat=2):
        C = B*A-A*B
        w = coeff(C)
        assert sum((d*b for d,b in zip(w,J)),sp.zeros(4)) == C
        if C != sp.zeros(4):
            comm[tuple(w)] = C
    assert sp.Matrix(list(comm)).rank()==6

    def T(Q):
        return sp.Matrix([sum(Q[i][i,j] for i in ids) for j in ids])

    p = sp.Matrix(sp.symbols("p:4"))
    lift = [sp.eye(4)[:,k]*p.T-(eta*p)*eta[k,:] for k in ids]
    assert T(lift) == 3*p
    frames, traces = [], []
    for a,k in product(range(2),ids):
        r = 16+24*a+6*k
        for C in comm.values():
            z = [C if i==k else sp.zeros(4) for i in ids]
            raw = euler[r:r+6,:].dot(sp.Matrix(coeff(C)))
            paired = sp.Rational(4,3)*eta*T(z)
            frames.append(raw)
            traces.append(raw+euler[66+4*a:70+4*a,:].dot(paired))
    assert linear(frames)==48
    assert linear(frames+traces)==56

    # These next tests are applied only after the 56 rows vanish.
    # M = e^t E_e, with columns indexed by the derivative of X.
    M = euler[:16,:].reshape(4,4)
    I = sp.eye(4)
    def dual(B):
        return B.trace()*M-M*B.T
    def pair(A,B):
        return (A.T*B).trace()
    def order(A,B):
        return pair(dual(B),A)-pair(dual(A),B)
    metric=[]
    for i,j in product(ids,repeat=2):
        B = I[:,i]*I[j,:]
        val = order(I,B)
        assert sp.expand(val-(B.trace()*M.trace()-4*pair(M,B)))==0
        metric.append(val)
    unit = [-4*euler[j] for j in (64,65)]
    scale = [pair(M,I)-pair(dual(I),I)]
    assert sp.expand(scale[0]+2*M.trace())==0
    before = frames+traces+unit+metric
    assert linear(before)==73 and linear(before+scale)==74
    # A cosmological term is invisible to all the other probes.
    for A in [I, *J, I[:,0]*I[1,:]]:
        B=I[:,2]*I[1,:]
        assert order(A,B).subs(dict(zip(euler[:16],list(I))))==0

    # Two different orders of masking are indistinguishable by mixed
    # measurements of *any* potential with no derivatives in the raw
    # chart. This ceases to hold under the trace change of variables.
    y = sp.Matrix(sp.symbols("y:4"))
    potential = (y.T*eta*y)[0]
    Hess = sp.hessian(potential,list(y))
    f = sp.Symbol("f")
    assert (f*I).T*Hess==Hess*(f*I)
    d = eta*T([J[0],sp.zeros(4),sp.zeros(4),sp.zeros(4)])
    assert d.dot(Hess*d)==-2
    print("Mixed response on one history: 48, +8 for the second origin, +15, +2, +1.")
    print("Missing scale: metric trace. Missing change of variables: two free origin covectors.")


def frame_reciprocity(c, markers):
    """Window the first or the second of two common changes of frame.
    Keep the derivative of the actual coframe and both ruler connections."""
    from fractions import Fraction
    from functools import lru_cache
    from itertools import product

    count = count_at_base(c, markers)
    I = np.eye(4)
    eta = np.diag([1.,-1.,-1.,-1.])
    bases = np.asarray(c.scene.old.bases)
    L, G = bases[1], bases[3]
    assert np.array_equal(L@G-G@L, bases[0])
    v = np.array([0.,.25,0.,0.])
    y = -4*eta@v
    omega = np.array([np.outer(eta@v,eta@u)-np.outer(u,v) for u in I])
    assert np.array_equal(np.einsum("iij->j",omega),-3*v)
    assert np.array_equal(y,4/3*eta@np.einsum("iij->j",omega))

    def trial(n, first, anchor, a, b):
        @lru_cache(None)
        def row(k):
            t = (k % (2*n))/(2*n)
            f = math.cos(math.tau*t)
            wave = math.sin(math.tau*t)/math.tau
            df = -math.tau**2*wave
            # The changes are LINEAR in the chart except for the
            # algebraic second terms common to the two mixed differences.
            A,B = (a*f,b) if first else (a,b*f)
            M = A*wave*L+B*G
            dM = A*f*L + (a*df*wave*L if first else b*df*G)
            D = np.linalg.inv(I-M/2)
            R = 2*D-I
            inv = eta@R.T@eta
            assert np.max(abs(inv@R-I))<2.e-14
            star = np.zeros_like(omega)
            star[0] = -D@dM@D@inv
            current = R@omega@inv
            current[0] -= A*f*L
            assert np.max(abs(eta@current+current.transpose(0,2,1)@eta))<2.e-13
            z = np.zeros(74)
            z[:16] = R.ravel()
            for j,conn in enumerate((current,star)):
                coeff = np.einsum("mij,lij->ml",conn,bases)/2
                assert np.max(abs(np.einsum("ml,lij->mij",coeff,bases)-conn))<2.e-13
                z[16+24*j:40+24*j] = coeff.ravel()
            if anchor:
                T = np.einsum("ij,ijl,lm->m",inv,current-star,R)
                z[66:70] = 4/3*R@eta@T
            else:
                z[66:70] = R@y
            return z

        def layer(j):
            def sample(points):
                return np.array([row(j*2+round(float(x[0])*2*n)) for x in points])
            return count(n,sample)
        return n**3*sum(layer(j) for j in range(n))

    print(" n   window exchange: original y chart, trace chart (0, 1/8)")
    for n in (8,16,32,64):
        vals = []
        # t=h. Multiply by the inverse square of the step. The n^2
        # cancels the n^2 in the denominator of the original price.
        den = 4*32*(2*n**12)**4
        for anchor in (False,True):
            delta = sum(s*t*q*trial(n,q>0,anchor,s/n,t/n)
                        for s,t,q in product((-1,1),repeat=3))
            vals.append(Fraction(-delta,den))
        print("%2d % .10f  % .10f" % (n,*vals),flush=True)
        assert abs(vals[0]) < Fraction(1,n*n)
        assert abs(vals[1]-Fraction(1,8)) < Fraction(1,n*n)
        assert abs(vals[0]) < Fraction(1,16) < vals[1]


def archive_overlap(c, markers):
    """Actual complete_birth, including paid detail rows. Test projection
    identities on the full clock, then labeled losses in issued_source."""
    import types
    from scipy import sparse, linalg
    from fractions import Fraction

    def small(matrix):
        assert np.max(np.abs(matrix), initial=0.) < 1.e-10

    print("Return: Q, sum adjacent overlaps, rank delayed, full delay trace")
    dets, scores, first = [], [], []
    for turn in (0, 1):
        a = c.complete_birth([np.arange(4), np.array([0,1+turn,2-turn,3])], turn)
        U = sparse.hstack([a["S"], a["R"] @ a["g"]], format="csr")
        q, = np.nonzero(a["P"].diagonal() == 0)
        p, = np.nonzero(a["P"].diagonal())
        A, B, C, D = [U[x,:][:,y] for x,y in ((p,p),(p,q),(q,p),(q,q))]
        # Root, eight births, five working stages, all retaining the A line.
        sizes = [1+2**j for j in range(9)]+[257]*5
        # Pull back the first sharp right to a common answer, including
        # every erroneous input. Also keep the preimage of a common name.
        head = sum(sizes[:-5])
        w = sizes[-1]
        S0 = U[head+w:head+2*w,head:head+w].toarray()
        P0 = a["P"].diagonal()[head+w:head+2*w]
        picked, = np.nonzero(P0)
        assert len(picked)==17 and picked[0]==0
        small(S0.T.dot(S0)-np.eye(w))
        pre = np.argmax(abs(S0[picked]),axis=1)[1:]-1
        assert np.array_equal(pre%16,np.arange(16))
        assert sorted(pre//16)==list(range(16))
        first.append(pre)
        times = np.repeat(np.arange(len(sizes)), sizes)[q]
        i,j = D.nonzero()
        assert np.all(times[i]-times[j] == 1)

        def response(z):
            z = sparse.diags(z)
            step = D @ z
            G = C
            for _ in range(a["ticks"]):
                G = C + step @ G
            small((C+step@G-G).data)
            S = A+B@z@G
            small((S.conj().T@S-sparse.eye(len(p))).data)
            return G, S.toarray()

        G, S = response(np.ones(len(q)))
        # Each archive address gets its own phase. No such control is
        # required from the experiment. This is a marking identity.
        phases = (1j)**((np.arange(len(q))**2+times)%4)
        _, tagged = response(phases)
        s, t = linalg.det(S), linalg.det(tagged)
        small(np.array([abs(s)-1,abs(t)-1,t-s*np.prod(phases)]))
        dets.append(s)
        gram = (G@G.T).toarray()
        overlap = 0.
        for k in np.unique(times):
            a0 = np.where(times == k)[0]
            b0 = np.where(times == k-1)[0]
            small(gram[np.ix_(a0,a0)]-np.eye(len(a0)))
            pair = gram[np.ix_(a0,b0)]
            small(pair-D[a0,:][:,b0].toarray())
            overlap += np.sum(pair**2)
        rank = a["ones"]+a["middle"]
        singular = np.linalg.svd(S-A.toarray(), compute_uv=False)
        assert np.sum(singular>1.e-9) == rank
        assert singular[rank-1] >= 1-np.sqrt(1-c.p)-1.e-10
        small(np.array([np.trace(gram)-len(q),
                        len(q)-overlap-a["ones"]-a["middle"]*c.p]))
        scores.append((rank, overlap))
        print(len(q), "%.9f" % overlap, rank, "%.9f" % np.trace(gram))
    assert scores[1][0]-scores[0][0] == 4
    small(np.array([dets[1]-dets[0], scores[1][1]-scores[0][1]+4]))
    f0,f1 = first
    loss = int((f0!=f1).sum())
    assert loss==8 and len(set(f0)|set(f1))==16+loss
    k0,k1 = (np.sum(f//16==np.arange(16)) for f in first)
    assert k0-k1==2 and abs(k0-k1)<=loss
    assert scores[1][0]-scores[0][0]==2*(k0-k1)
    print("First deadline, B: 16 places, 24 old preimages across the two orders.")

    # XOR a monomial of r inputs into an occupied bit, using the dirty
    # auxiliary bit twice. Sum the worst-case length of the ANF.
    length = [1,1,1]
    for r in range(3,65):
        length.append(2*length[-1]+2)
        assert sum(math.comb(r,i)*length[i] for i in range(r+1)) <= 3**r
    assert 2*c.p**3 < .5

    def inner(f, name):
        obj, = (g for g in f.co_consts if isinstance(g, types.CodeType) and g.co_name == name)
        return obj

    term = inner(inner(c.issued_source.__code__,"experiment"),"term")
    origin = (0,)*4
    pad = {origin:np.zeros(74,dtype=int)}

    def shear(n, tilted):
        m, T = n**6, n**12
        e = np.eye(4)
        e[1,2] = .5
        e[0,0] += tilted/n**3

        def sample(points):
            z = np.zeros((len(points),74))
            z[:,:16] = e.ravel()
            return z

        parts = {}
        def capture(frame,event,value):
            if frame.f_code is term and event == "return" and value is not None:
                v = frame.f_locals
                if v["x"] != origin or v["inc"]:
                    return
                r,s,t,u,a0 = (v[key] for key in ("r","s","t","u","A"))
                assert value == 0
                for i in (r,t):
                    j,sgn = markers[(r,s),(t,u),i]
                    key = r,s,t,u,a0,i
                    assert key not in parts
                    x = int(sgn*(v["b"][i] @ v["column"][:,j]))
                    parts[key] = 2*(2*T//m)**3*x

        assert sys.getprofile() is None
        try:
            sys.setprofile(capture)
            assert c.issued_source(n,sample,markers,pad) == 0
        finally:
            sys.setprofile(None)
        assert len(parts)==192 and sum(parts.values())==0
        return [parts[1,1,2,1,0,i] for i in (1,2)]

    print(" n   full change   lower bound / (Xi*h^3), retaining two questions")
    for n in (8,16,32,64):
        dx = [x-y for x,y in zip(shear(n,1),shear(n,0))]
        scale = (2*n**12)**4
        assert dx == [scale//(2*n**3),-scale//(2*n**3)]
        ratio = Fraction(n**4*sum(map(abs,dx))*n**3,32*n*n*scale)
        assert ratio == Fraction(n*n,32)
        print("%2d   0             %d" % (n,ratio))


def price_from_prefix(c, markers):
    """Normalized Sk35 on all marked bases in a periodic unit box.
    The smooth and old data specify no finite Euler equations."""
    from fractions import Fraction as Q

    count = count_at_base(c, markers)
    print("1/H n       H^5 link     H^6 node      H^10 flat     H^11 exact nodes")
    for m,n in ((2,8),(4,64),(4,128),(4,256)):
        size = n//m
        den = 32*n*n*(2*n**12)**4
        H = Q(1,m)
        # Old raw K=H*omega has 1/4 of a sign's slack even when the two
        # continuations have opposite angular changes.
        delta = H**5/4
        assert m**6*H*delta == Q(1,4)
        assert n**6*delta/n == int(n**6*delta/n)

        def price(omega=0, dual=True, y=0, pulse=0, wave=False):
            def layer(j):
                def sample(points):
                    x = np.zeros((len(points),74))
                    for row,pt in zip(x,points):
                        i = (2*j+round(2*n*pt[0]))%(2*size)
                        phase = math.pi*i/size
                        row[:16] = np.eye(4).ravel()
                        for a0 in range(2 if dual else 1):
                            for k in range(3):
                                row[22+24*a0+7*k] = float(omega)
                        row[66] = y+float(H**6)*pulse*(1-math.cos(phase))
                        phi = float(H**6)*math.sin(phase)/(2*math.pi) if wave else 0.
                        row[64] = c.a*math.tanh(phi/4)
                        if i==0:
                            assert row[66]==y and row[64]==0
                    return x
                return count(n,sample)

            if pulse or wave:
                raw = sum(layer(j) for j in range(size))*m*n**3
            else:
                raw = layer(0)*n**4
            return Q(-raw,den)

        c0 = Q(1,4)
        linear = (price(c0+delta)-price(c0-delta))/(2*delta)
        angular = (price(delta)+price(-delta)-2*price())/(2*delta**2)
        base = price(-c0,False,-1)
        node = (price(-c0,False,-1,.5)-base)/H**6
        assert price(pulse=-4) == price(wave=True) == price() == 0
        cross = price(pulse=-4,wave=True)/H**11
        print("%2d %3d % .10f % .10f  % .10f  % .10f" %
              (m,n,linear,node,angular,cross),flush=True)
        assert abs(linear-Q(3,2)) < Q(3,n*n)
        assert abs(angular-3) < Q(3,n*n)
        assert abs(node-Q(3,32)) < Q(2,n*n)
        sinc = math.sin(2*math.pi/size)/(2*math.pi/size)
        assert abs(float(cross)-1.5*sinc)<8./m**6
        assert abs(float(cross)-1.5)<11./size**2+8./m**6


def comparison_unit(c, markers):
    """Carry a two-site mixed change from one mesh to the next using the
    original thresholded signs. All other bases cancel pairwise because y
    enters only at the base of a loop. The fine sheet includes a spatial
    margin of one site on the second layer."""
    from fractions import Fraction as Q

    count = count_at_base(c, markers)

    def increment(n, m, frame, v, mode, slope):
        shift = 1/m**3

        def value(a,b):
            def sample(points):
                u = np.zeros((len(points),74))
                u[:,:16] = frame.ravel()
                for row,p in zip(u,points):
                    inds = tuple(round(2*n*t) for t in p)
                    if inds == (0,0,0,0):
                        row[66:70] = a*shift*v
                    bump = slope*inds[0]/(2*n)
                    if inds[0] == 2 and (mode or inds[1:] == (0,0,0)):
                        step = b*shift/(2 if mode == 1 else 1)
                        bump += step
                    row[64] = c.a*math.tanh(math.log1p(bump)/4)
                    assert round(c.scene.old.odds(row[64])*n**6) == (1+bump)*n**6
                return u
            return count(n,sample)
        return value(1,1)-value(1,0)-value(0,1)+value(0,0)

    print("1/H n   slope    old |mixed|    fine |mixed| / (512 n^50 H^9)   no half")
    for m,n in ((2,8),(4,64),(4,256)):
        volume = (n//m)**3
        for tilt,slope in ((False,0),(True,0),(False,.25)):
            e = np.eye(4)
            if tilt:
                e[1,0] = .25
                e[2,2] = 1.25
            v = e[:,0]
            det = Q(5,4) if tilt else Q(1)
            old = -increment(m,m,e,v,0,slope)
            sheet = -volume*increment(n,m,e,v,1,slope)
            wide = -volume*increment(n,m,e,v,2,slope)
            ratio = Q(sheet*m**9,512*n**50)
            print("%2d %3d %4.2f %20d    %s    %s" % (m,n,slope,old,ratio,Q(wide,sheet)),flush=True)
            assert old == det*96*m**41 and sheet == det*Q(96*n**50,m**9)
            assert ratio == Q(3,16)*det and wide == 2*sheet


def paired_inputs():
    """Late verification of the old bit on two delivered positions.
    First allow arbitrary truth tables. Then use only reversible
    corrections and permutations on the full occupied alphabet."""
    from itertools import product
    from collections import Counter

    bit = (0,1)
    names = tuple(product(bit,repeat=3))

    def recovers(pairs):
        outputs = {}
        for key,y in pairs:
            if key in outputs and outputs[key]!=y:
                return False
            outputs[key] = y
        return True

    counts = Counter()
    for table in product(bit,repeat=8):
        for theta in bit:
            answers = dict(zip(names,table))
            def row(b,z,s):
                return b^1^answers[b,z,s],z^theta^s
            broken = 0
            for b,z in product(bit,repeat=2):
                x,y = (b,z,0),(1-b,1-z,1)
                assert row(*x)[1]==row(*y)[1]
                assert (answers[x]!=answers[y])==(row(*x)==row(*y))
                broken += row(*x)==row(*y)
            # With the old relative bit known there are just two
            # candidate inputs for each delivered calibration and parity.
            pair = recovers(((row(b,z,s),b^z),b) for b,z,s in names)
            assert pair==(broken==0)
            imbalance = sum((1-2*s)*answers[b,z,s] for b,z,s in names)
            assert abs(imbalance)<=broken
            bare = recovers((row(b,z,s),b) for b,z,s in names)
            alone = recovers((row(b,z,s)[0],b) for b,z,s in names)
            assert not alone or bare
            assert not bare or pair
            counts.update({"relative":int(pair),"two":int(bare),"one":int(alone)})
    assert counts=={"relative":32,"two":8,"one":4}
    print("Late old bit: all tables and orders, readable on one, two, two plus old parity",
          512,counts["one"],counts["two"],counts["relative"],flush=True)

    # Four marks, last has no successor. An actual letter contains
    # the two binary digits of the mark, b, z, and the submission.
    # All five are occupied pairs. Retain every AA and BB refusal.
    raw = tuple(product(range(4),repeat=5))
    active = {w:tuple(v-1 for v in w) for w in raw if all(v in (1,2) for v in w)}
    order = tuple(range(4))
    def word(u,b,z,s):
        return (1+u//2,1+u%2,1+b,1+z,1+s)
    assert len(raw)==1024 and len(active)==32
    assert set(active)=={word(u,b,z,s) for u in order for b,z,s in names}
    den = {w:sum(2+(a>>1)+(a&1) for a in w) for w in raw}
    E,l = len(raw),3
    N = E**l

    # The first birth is the first letter of the UNCHANGED list. The
    # active word below contains u,b,z,s. Count all 2^60 full names
    # by length, not by a sample of successful answers.
    X = sp.symbols("p")
    den_hist = [Counter(den[w] for w in raw if w[0]>>1==d) for d in bit]
    blocks = [sum(n*X**k for k,n in counts.items()) for counts in den_hist]
    letter = sum(blocks)
    assert sp.expand(letter-(X+X**2)**10)==0
    golden = X**2+X-1
    def red(a):
        return sp.rem(a,golden,X)
    assert N**2==2**60 and red(letter)==1
    reserved = [red(a*red(letter)**(2*l-1)) for a in blocks]
    assert reserved==[X,1-X]
    assert all(int(a.subs(X,1))*E**(2*l-1)==N*N//2 for a in blocks)
    laws = []
    # Exact first-origin comparison before any numerical test.
    # p^(2*BA+1)+p^(2*BB)=p^(2*A+4) in the golden quadratic field.
    powers = [red(X**k) for k in range(38)]
    digits = [(a,b,h) for a in range(1,14) for b in range(3,18)
              for h in range(4,18) if
              sp.expand(powers[2*b+1]+powers[2*h]-powers[2*a+4])==0]
    assert digits==[(a,a+2,a+3) for a in range(1,14)]
    for bb,tail in ((2,0),(1,0),(2,1)):
        # (3,5,6), (3,5,5) or the first case with one extra at g.
        a,b,h = X**5,X**7,X**(4+2*bb)
        late = h*X**(2*(2-bb+tail))
        Z = a*X**(2*tail)+b*X**(2*tail)+late
        assert red(late-Z*X**2*reserved[1])==0
        assert red(Z-X**(4+2*tail))==0
        timely = red(late-X**4*(a+b+late))==0
        # Full Gram: a balanced first B is a scalar column, g is
        # isometric in the unbalanced case. The cross has squared
        # norm p^3 * (p^2 - p^bb)^2 times p^(2*tail).
        cross = red(X**(2*tail+3)*(X**2-X**bb)**2)
        assert cross==red(X**9 if bb==1 else sp.S.Zero)
        exact = red(a+b+h-Z)==0
        assert exact==(timely and cross==0)
        # Same positive times as the first A audit. Reduction is
        # exact, including the waiting child at the first date.
        first_a = red(a-X*(a+b+h))==0
        same_a = red(a+b+h-Z)==0
        assert exact==(first_a and same_a)
        if timely:
            C = X**(2*bb-2)
            assert red(a-X*Z)==red(b-X**3*Z)==0
            assert red(a+b+h-Z-Z*X**2*(C-X**2))==0
            if not exact:
                assert red(a+b+h-Z-Z*X**3)==0
        laws.append(exact)
    assert laws==[True,False,False]
    joint = Counter()

    # Probe the omitted pair coherently on the actual moving list.
    # A distinct invalid pair in EACH stationary letter prevents any
    # disclosure at a joint contact. The middle open turn always issues.
    p = (math.sqrt(5)-1)/2
    G = np.array([[math.sqrt(p),-p],[p,math.sqrt(p)]])
    pair = np.kron(G,G)
    read_aa = np.kron(pair.T[0],pair.T[0])
    equal = np.array([u==v and u in (1,2) for u,v in product(range(4),repeat=2)])
    template = np.kron(pair[:,0],pair[:,0])
    copied = np.diag(pair[:,0]).ravel()
    alt = np.tile([1.,1.,-1.,1.],4)
    signals = {}

    def phase_test(report):
        # All 16 raw input pairs. First resolve the old set of equal
        # admissible pairs, without a record of which value in the set.
        # A persistent public report separates the two phase paths
        # precisely when the report differs on the two submissions.
        if report not in signals:
            assert len(report)==2
            for amp,prob,diff in ((template,2*p**6,4*p**12),(copied,2*p**3,4*p**9)):
                assert abs(amp@amp-1)<1.e-12
                assert abs(amp[equal]@amp[equal]-prob)<1.e-12
                assert abs(amp[~equal]@amp[~equal]-(1-prob))<1.e-12
                def detect(sign,tags):
                    # Joint probability before conditioning. Different
                    # tags add as probabilities, paths within one as amplitudes.
                    entry = ((amp*sign)*read_aa)[equal]
                    return sum(sum(v for v,w in zip(entry,tags) if w==t)**2 for t in set(tags))
                a = detect(1.,report)-detect(alt,report)
                assert abs(a-diff*int(report[0]==report[1]))<1.e-13
                assert detect(1.,(0,1))==detect(alt,(0,1))
            signals[report] = a
        return signals[report]

    # The same A must work against two names with opposite lasting
    # reports, even if the decoder learns the name later. For the
    # numerical control retain both amplitudes within each report
    # (including no report), then allow the best two-outcome decoder.
    # Reading only origin weights instead preserves the p:p^2 ratio.
    def arm_errors(weights):
        assert sum(weights)==1 and min(weights)>=0
        errors = []
        for name in bit:
            # One coherent A arm and the fixed name in each outcome.
            blocks = []
            for i,t in enumerate(weights):
                amp = np.diag([math.sqrt(t),float(name==i)])@G
                block = np.stack([np.outer(col,col) for col in amp.T])
                blocks.append(block)
            assert np.allclose(np.sum(blocks,axis=0).trace(axis1=1,axis2=2),1)
            keep = sum(np.diag(b[0]) for b in blocks)
            assert np.max(abs(keep-[p,p*p]))<1.e-13
            loss = 0.
            for i,(f,g) in enumerate(blocks):
                diff = np.linalg.eigvalsh(f-g)
                loss += (np.trace(f+g)-sum(abs(diff)))/4
                if i!=name:
                    assert np.max(abs(f[1]))==np.max(abs(g[1]))==0.
            assert loss+1.e-13>=p*p*(1-weights[name])/2
            errors.append(loss)
        assert max(errors)+1.e-13>=p*p/4
        return errors
    for a0 in range(9):
        for a1 in range(9-a0):
            arm_errors((a0/8,a1/8,1-(a0+a1)/8))
    absent = arm_errors((0.,0.,1.))
    assert max(abs(x-p*p) for x in absent)<1.e-13
    print("Common A vs both reports: proved lower bound, absent A report",
          round(p*p/4,12),round(max(absent),12),flush=True)

    # One party can open either classical input AFTER the public
    # polarity has been issued. Test equality against the other input.
    # The old pair uses G|m>, G|n>. No sign setting or phase readout.
    choices = ((0,2),(1,3),(0,1),(2,3))
    def opening_trace(F):
        R = pair.T@F@pair
        h = np.array([R[i,j] for i,j in choices])
        assert abs(h[:2].sum()-h[2:].sum()-2*p**1.5*(F[2,2]-F[1,1]))<1.e-12
        return h
    def test_openings(tags):
        # Irreversible issue followed by complete inverse on all words.
        # Ignore the value only after it has split the two subspaces.
        mask = np.equal.outer(tags,tags)
        def issued(j):
            v = pair[:,j]
            return mask*np.outer(v,v)
        h = opening_trace(np.diag(tags))
        errors = []
        for (i,j),v in zip(choices,h):
            # Best binary comparison on all the returned data, supplied
            # with the chosen old answer. On each sector the public bit
            # can be read back, so the block diagonal already includes it.
            delta = issued(i)-issued(j)
            error = .5-.25*abs(np.linalg.eigvalsh(delta)).sum()
            assert v*v<=error*(1-error)+1.e-13
            errors.append(error)
        # Reading two new copies from the single old ready state uses
        # exactly the same returned modes. A common X on both does not
        # affect disagreement. AB and BA are never postselected.
        again = pair.T@issued(0)@pair
        fault = again[1,1]+again[2,2]
        if tags[1]!=tags[2]:
            assert sum(errors)>=p**3-1.e-12 and fault>=p**3-1.e-12
        if len(set(tags))==1:
            assert max(map(abs,errors))<1.e-12 and abs(fault)<1.e-12
        return np.array(errors),fault
    traced = {tags:test_openings(tags) for tags in product(bit,repeat=4)}
    for ab,ba in product(bit,repeat=2):
        F = np.diag([.5,ab,ba,.5])
        F[0,3] = F[3,0] = -.375
        assert min(np.linalg.eigvalsh(F))>=-1.e-12
        assert max(np.linalg.eigvalsh(F))<=1+1.e-12
        opening_trace(F)
    # If the opening side is fixed in advance, its own raw
    # coordinate can carry the public result on the two valid names.
    for tags,skip in (((0,1,0,1),0),((1,1,0,0),2)):
        err = traced[tags][0]
        assert max(abs(err[skip:skip+2]))<1.e-12 and max(err)>.1
    assert traced[(0,0,1,0)][1]>=p**3
    # A basis read on every mode reveals s even on a nominal solution.
    assert abs((pair.T@np.diag(pair[:,0]**2)@pair)[1:3,1:3].trace())>.1

    # A single source on the two existing lists, before choosing the
    # reading. The four complementary words have identical amplitudes.
    # Undo the complement only on the held register. The initial tests
    # compare the words directly and the equality of their two readings.
    def paired_source():
        amp = pair[:,0]
        raw = np.outer(amp,amp)
        comp = np.eye(4)[::-1]
        ready = (raw*comp)@comp
        mass = (ready**2).sum()
        assert abs(mass-4*p**6)<1.e-12
        assert abs(((raw*(1-comp))**2).sum()+mass-1)<1.e-12
        assert np.max(abs(ready-p**3*np.eye(4)))<1.e-12
        parity = pair@np.diag([1.,-1.,-1.,1.])@pair.T
        assert np.min(abs(parity))>.003
        reject = (np.eye(16)-np.kron(parity,parity))/2
        active = np.arange(4)*5
        q = reject[np.ix_(active,active)]
        assert np.linalg.norm(q@np.ones(4))<1.e-12
        assert np.linalg.eigvalsh(q)[1]>.01
        # The incoherent mixture has the same raw words.
        assert np.trace(q)/4>.1
        # The right-hand reading leaves each possible input on the
        # left, with its old status retained by the other party.
        for R in (np.eye(4),pair):
            stage = ready@R
            assert np.max(abs(stage-p**3*R))<1.e-12
            for status in range(4):
                prob = sum(stage[:,status]**2)
                assert abs(prob-p**6)<1.e-12
                assert np.max(abs(R.T@stage[:,status]-p**3*np.eye(4)[:,status]))<1.e-12
        # A measurement dephasing the four raw words before the
        # choice preserves direct agreement but destroys the old test.
        print("Two prior readings: complementary mass, dephased error, joint lower bound",
              *(round(float(v),12) for v in (mass,np.trace(q)/4,p**9)),flush=True)
    paired_source()

    # Three inputs at a single port. No opening or stored copy of
    # the tested pair. Retain both the raw mark and the actual report.
    def parent_return():
        v = pair[:,0]
        u = p**3
        bound = (math.sqrt(2)-1)**2*u/2
        assert np.max(abs(v-[p,math.sqrt(u),math.sqrt(u),p*p]))<1.e-12
        P = np.kron(np.outer(v,v),np.eye(2))
        # Error on the two joint basis tests and on the inverse of
        # the old birth. No promise on the two other input columns.
        def errors(U,out):
            assert np.linalg.norm(U.conj().T@U-np.eye(4))<1.e-12
            a,b = 2+out[0],4+out[1]
            r = U@v
            split = P@r
            early = (np.abs(U[[a,b],[1,2]])**2)
            f = (np.eye(8)-P)@r
            e = float(np.vdot(f,f).real)
            fail = (1.-early).sum()
            if out[0]!=out[1]:
                assert abs(split[a])**2+abs(split[b])**2<=u+1.e-12
                assert math.sqrt(2*u)<=np.linalg.norm(r[[a,b]])+math.sqrt(max(0,fail))+1.e-10
                assert fail+e>=bound-1.e-12
            return fail,e
        for tags in product(bit,repeat=4):
            A = np.eye(8)[:,2*np.arange(4)+tags]
            fail,e = errors(A,tags[1:3])
            q = sum(v[i]**2*tags[i] for i in range(4))
            assert fail==0 and abs(e-2*q*(1-q))<1.e-12
            # Undoing the record or leaving the target in the
            # unmarked, symmetric state gives the same parent back.
            for target in (np.ones(2)/math.sqrt(2),np.array([1.,0.])):
                M = np.kron(np.eye(4),target[:,None])
                C = np.eye(8)[:,[2*i+(k^tags[i]) for i,k in product(range(4),bit)]]
                assert np.array_equal(C@C@M,M)
                if target[1]:
                    assert np.array_equal(C@M,M)
                    assert abs(errors(C@M,tags[1:3])[0]-1)<1.e-12
                else:
                    assert np.array_equal(C@M,A)
        # Reset the old parent on all inputs while reporting
        # opposite names perfectly. Only the raw return catches it.
        restore = np.kron(v[:,None],np.eye(4))
        assert np.linalg.norm(np.kron(np.eye(4)-np.outer(v,v),np.eye(4))@restore)<1.e-12
        assert np.max(abs((restore.T@restore)-np.eye(4)))<1.e-12
        assert abs(abs(restore[5,1])**2-u)<1.e-12
        # With a label naming the type of preparation, the three
        # inputs become orthogonal and every test can pass.
        inp = np.column_stack((np.kron([1,0],np.eye(4)[:,1:3].T).T,
                               np.kron([0,1],v)))
        out = np.column_stack((np.eye(8)[:,[2,5]],np.kron(v,[1.,0.])))
        out = np.vstack((out[:,:]*np.array([1,1,0]),out[:,:]*np.array([0,0,1])))
        assert np.max(abs(out.T@out-np.eye(3)))<1.e-12
        assert np.max(abs(out.T@out-inp.T@inp))<1.e-12
        # All three inputs on one port have a different Gram matrix.
        assert abs(v[1]-math.sqrt(u))+abs(v[2]-math.sqrt(u))<1.e-12
        # Put slight coherent errors into all three returns.
        A = np.eye(8)[:,[0,2,5,6]]
        for r in (.02,.18,.47):
            Z = np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])
            e0,e1 = errors(np.kron(np.kron(Z,Z),Z)@A,(0,1))
            assert min(e0,e1)>1.e-6
        print("One parent: basis and inverse test, universal floor, literal error, reset on one name",
              *(round(float(x),12) for x in (bound,2*u*(1-u),1-u)),flush=True)
    parent_return()

    # Extend the literal word by a previously occupied scratch pair.
    # Keep every filling: invalid scratch blocks never become valid.
    # The single additional instruction reads the actual current b.
    # Run it even on bad presentations, without consulting z.
    def stored(shift,undo,correct):
        image = {}
        wrong = {}
        for w in raw:
            mid = correct[shift[w]]
            assert undo[correct[mid]]==w
            for start in range(4):
                valid = start in (1,2)
                t = mid if valid else w
                r = 3-start if valid and t[2]==2 else start
                end = undo[correct[t]] if r in (1,2) else t
                assert end==w and (start in (1,2))==(r in (1,2))
                assert (r>>1)+(r&1)==(start>>1)+(start&1)
                image[w,start] = r
                if valid:
                    assert (r!=start)==(t[2]==2)
                    wrong[w,start] = 3-start if t[3]==2 else start
        assert all(image[w,image[w,k]]==k for w,k in image)
        return image,wrong

    def classical_questions(shift,undo,correct,mark):
        # Same word and cyclic command as phase_word. The moving
        # operator is independent of the held word. On invalid AA and BB the
        # old m passes unchanged. The preencoding b -> m is uncomputed.
        bad = (0,)*5
        # Even coherent changes on the retained pair cannot affect P.
        fixed = {(bad,bad,(0,0,0,0,a)) for a in range(4)}
        spectator = (1,)*5
        losses = 0
        for u,z in product(order[:-1],bit):
            def old(b):
                return correct[shift[word(u,b,z,0)]][2]-1
            assert old(0)!=old(1)
            for b in bit:
                m = old(b)
                tags = []
                for a in range(4):
                    src = (*word(u,m,z,0)[:-1],a)
                    if a in (1,2):
                        src = word(u,b,z,a-1)
                    state = (shift[src],spectator,bad)
                    for _ in range(3):
                        i,j,k = state
                        state = correct[k],i,j
                        assert state not in fixed
                    tags.append(state[0][2]-1)
                    # A true occupied output pair, both starting
                    # polarities. The inverse uses the NEW scratch value.
                    target = (1+tags[-1],2-tags[-1])
                    assert target==tuple(mark[src,k] for k in (1,2))
                    for _ in range(3):
                        i,j,k = state
                        state = j,k,correct[i]
                        assert state not in fixed
                    # The real exchange g, before the passive folding.
                    left,right = (bad,bad,(0,0,0,0,3-a)),(undo[state[0]],state[1],state[2])
                    assert left in fixed and right==(src,spectator,bad)
                    assert (old(src[2]-1) if a in (1,2) else src[2]-1)==m
                assert tags[0]==tags[1]==tags[3]==m
                err,fault = traced[tuple(tags)]
                prob = sum(v*v*t for v,t in zip(pair[:,0],tags))
                assert abs(2*prob*(1-prob)-2*p**3*(1-p**3)*int(tags[1]!=tags[2]))<1.e-12
                missed = int(tags[1]!=tags[2])
                assert abs(fault-2*p**3*(p**2+p**4)*missed)<1.e-12
                assert int(sum(err)>1.e-12)==missed
                losses += missed
        return losses

    def phase_word(shift,undo,correct,theta):
        bad = (0,)*5
        spectator = (1,)*5
        def forward(t):
            a,b,c = t
            return correct[c],a,b
        def reverse(t):
            a,b,c = t
            return b,c,correct[a]
        erased = 0
        reports = {}
        for u,b,z in product(order[:-1],bit,bit):
            issued,late = [],[]
            for s in bit:
                w = word(u,b,z,s)
                held = (bad,bad,(0,0,0,0,s+1))
                state = (shift[w],spectator,bad)
                original = state
                for k in range(3):
                    state = forward(state)
                    assert state!=held
                B,Z = state[0][2:4]
                assert Z==1+(z^theta^s)
                issued.append(B)
                assert held[0][0]>>1==0
                reports[u,z,s,b] = B
                late.append(int(Z==1+z))
                for k in range(3):
                    state = reverse(state)
                    assert state!=held
                assert state==original and undo[state[0]]==w
                # g interchanges the lists before either is read again.
                left,right = held,(undo[state[0]],state[1],state[2])
                assert left[2][4]==right[0][4]==s+1
            erased += int(phase_test(tuple(issued))==0)
            assert phase_test(tuple(late))==0
            assert phase_test(tuple((B,held[0][0]>>1) for B in issued))==phase_test(tuple(issued))
        for u,z,s in product(order[:-1],bit,bit):
            assert {reports[u,z,s,b] for b in bit}=={1,2}
        return erased

    def audit(chart,choice):
        # u may be readdressed after s. No rewriting b or initial z.
        prep = dict(zip(raw,raw))
        for w,(h,k,b,z,s) in active.items():
            u = 2*h+k
            prep[w] = word(choice[s,z,u],b,z,s)
        inverse = {w:a for a,w in prep.items()}
        assert len(inverse)==E and all(den[prep[w]]==den[w] for w in raw)
        stamps = []
        broken,early_ok,two_ok,phys,erased = [],[],[],[],[]
        for theta in bit:
            actual = dict(zip(raw,raw))
            for w,(h,k,b,z,s) in active.items():
                r = 2*h+k
                actual[w] = word(r,b^1^chart[s][r],z^s^theta,s)
            assert all(actual[actual[w]]==w and den[actual[w]]==den[w] and
                       inverse[actual[actual[prep[w]]]]==w for w in raw)
            stamps.append(stored(prep,inverse,actual))
            erased.append(phase_word(prep,inverse,actual,theta))
            assert classical_questions(prep,inverse,actual,stamps[-1][0])==erased[-1]
            K = sum(actual[w]==w for w in raw)
            # For the three-place cyclic step with gates id,id,actual,
            # a fixed list is exactly (w,w,w) with actual(w)=w.
            assert K==E-32+4*sum(chart[theta])
            # All birth and handoff modes in Sk34. The heat is common
            # because prep is uncomputed after the reverse pass.
            phys.append((N*N//2-1,N*N//2+2*(N*N-N)+(2*l-4)*(N-K)))
            def read(u,b,z,s):
                return actual[prep[word(u,b,z,s)]][2:4]
            faults = 0
            no_late = []
            with_late = []
            for u in order[:-1]:
                for b,z in product(bit,repeat=2):
                    p,q = read(u,b,z,0),read(u,1-b,1-z,1)
                    assert p[1]==q[1]
                    faults += p==q
                for b,z,s in names:
                    o,t = read(u,b,z,s)
                    R = int(t==1+z)
                    assert R==int(s==theta)
                    no_late.append(((u,o),b))
                    with_late.append(((u,o,t),b))
                    # The independent line may use either submission.
                    # True local old/new returns supply the relative
                    # letter, even with no knowledge of the actual order.
                    for other in bit:
                        _,v = read(u,b,z,other)
                        R2 = int(v==1+z)
                        assert (other^R^R2)==s
                        assert (o-1)^1^chart[other^R^R2][choice[other^R^R2,z,u]]==b
            broken.append(faults)
            early_ok.append(recovers(no_late))
            two_ok.append(recovers(with_late))
        assert stamps[0][0]==stamps[1][0] and stamps[0][1]!=stamps[1][1]
        assert phys[0][0]==phys[1][0]
        a0,a1 = (4*sum(v) for v in chart)
        assert phys[1][1]-phys[0][1]==(2*l-4)*(a0-a1)
        assert min(broken)>=max(0,abs(a0-a1)-4)
        assert min(erased)>=max(0,abs(a0-a1)-4)
        return broken,early_ok,two_ok,phys,erased

    packing = Counter()
    def packet(chart,choice,theta,unassign,split):
        # A genuine presentation of the working word at the full turn.
        # If unassign, undo the rank only, with both output signs intact.
        # Thus the inverse assignment must work for every current Z.
        prep = dict(zip(raw,raw))
        gate = dict(zip(raw,raw))
        if unassign:
            assert all(choice[s,0,u]==choice[s,1,u] for s,u in product(bit,order))
        for w,(h,k,b,z,s) in active.items():
            u = 2*h+k
            prep[w] = word(choice[s,z,u],b,z,s)
            gate[w] = word(u,b^1^chart[s][u],z^theta^s,s)
        back = {v:w for w,v in prep.items()}
        assert len(back)==E
        sent,known = {},{}
        tally = [Counter(),Counter()]
        faults = [0,0]
        for w in raw:
            mid = gate[prep[w]]
            letter = back[mid] if unassign else mid
            again = prep[letter] if unassign else letter
            assert back[gate[again]]==w
            assert den[w]==den[letter]==den[mid]
            if w not in active:
                assert letter==mid==w
                continue
            h,k,b,z,s = active[w]
            u = 2*h+k
            m = int((u+b)%4-u==1)
            i,j,B,Z,r = active[letter]
            assert B==b^1^chart[s][choice[s,z,u]] and Z==z^theta^s and r==s
            if unassign:
                assert (i,j)==(h,k)
            # The extra observation is an actual reading of the withheld
            # letter on a precomputable subset of the restored addresses.
            reveal = split and u!=3 and chart[0][choice[0,0,u]]!=chart[1][choice[1,0,u]]
            assert not split or unassign
            y = (*letter[:-1],s if reveal else None)
            assert (s,y) not in sent
            sent[s,y] = w
            known.setdefault(y,set()).add(m)
            tally[s][y] += 1
            faults[s] += int((B==m)!=(B==b))
        assert len(sent)==32 and faults==[2,2]
        excess = len(known)-16
        signal = sum((tally[0]-tally[1]).values())
        assert signal==excess==sum((tally[1]-tally[0]).values())
        conflicts = sum(len(ms)>1 for ms in known.values())
        a,b = (4*sum(v) for v in chart)
        assert abs(a-b)<=4+excess+conflicts
        # Even for inconsistent records the best joint decoder must
        # be wrong once on each two-point collision.
        if not conflicts:
            D = {y:next(iter(ms)) for y,ms in known.items()}
            agree = [sum(D[y]==y[2]-1 for y in t) for t in tally]
            assert abs(agree[0]-agree[1])<=signal
        # A timing bit from a previously held passive letter has zero
        # effect on the complete receiver for either value, including
        # correlations. A timing bit from the old z looks balanced too
        # but, jointly with the current Z, discloses the entire choice.
        if not split:
            assert tally[0]==tally[1]
            for fixed in bit:
                passive = [Counter({(y,fixed):n for y,n in t.items()}) for t in tally]
                assert passive[0]==passive[1]
            old = [Counter(),Counter()]
            for (s,y),w in sent.items():
                z = active[w][3]
                assert s==((y[3]-1)^z^theta)
                old[s][y,z]+=1
            assert [sum(t[y,0] for y in known) for t in old]==[8,8]
            assert sum((old[0]-old[1]).values())==16
            # Every occupied marker, not just the two limiting examples.
            # Keep the output name. Compare the two preimages of the
            # same delivered word, which need not have the same u or b.
            M = {y for y,ms in known.items() if len(ms)>1}
            for slot in range(4):  # two initial address bits, old b, old z
                flags = [Counter(),Counter()]
                distinct, judged = set(),[]
                for (s,y),w in sent.items():
                    h,k,b,z,_ = active[w]
                    u = 2*h+k
                    d = active[w][slot]
                    answer = int((u+b)%4-u==1)
                    flags[s][y,d] += 1
                    distinct.add((y,d,answer))
                    judged.append(((y,d),answer))
                E_d = {y for y in known if active[sent[0,y]][slot]!=active[sent[1,y]][slot]}
                assert sum((flags[0]-flags[1]).values())==len(E_d)
                assert recovers(judged)==(M<=E_d)
                assert len(distinct)==len(known)+len(M|E_d)
                assert (len(distinct)==16)==(not M and not E_d)
                assert slot!=3 or len(E_d)==16
                packing[len(E_d),len(M),len(M|E_d)]+=1
        return excess,conflicts

    attained = Counter()
    for c0,c1 in product(product(bit,repeat=4),repeat=2):
        chart = c0,c1
        a,d = sum(c0),sum(c1)
        common = min(a,d,3)
        choice = {}
        for s,num in enumerate((a,d)):
            target = tuple(int(u<max(common,num-1)) for u in order[:-1])+(int(num>common),)
            assert sum(target)==num
            for old,new in zip(sorted(order,key=target.__getitem__),
                               sorted(order,key=chart[s].__getitem__)):
                assert target[old]==chart[s][new]
                for z in bit:
                    choice[s,z,old] = new
        broken,early,late,_,erased = audit(chart,choice)
        needed = 4*max(0,abs(a-d)-1)
        assert erased==[needed]*2
        assert broken==[needed]*2 and early==late==[not needed]*2
        for theta in bit:
            empty,conflicts = packet(chart,choice,theta,True,False)
            assert (empty,conflicts)==(0,needed)
            # For either fixed passive first-letter value the old
            # verdict must be readable on this exact assignment.
            for j,exact in enumerate(laws):
                joint[j]+=int(exact and not conflicts)
            assert packet(chart,choice,theta,True,True)==(needed,0)
        attained[needed]+=1
    assert sum(attained.values())==256 and max(attained)==12
    assert [joint[i] for i in range(3)]==[2*attained[0],0,0]==[364,0,0]
    print("Golden charges and the earliest A test with either old opening",
          len(digits),[joint[i] for i in range(3)],flush=True)
    print("Same 60 births, 512 assignments, passive first mark, joint passes",
          [joint[i] for i in range(3)],flush=True)
    print("Stored polarity: chart pairs, settings per word, common b-mark and rejected z-mark",sum(attained.values()),4*E,flush=True)
    print("Late old bit: exact minima (pairs, chart pairs), raw letters, full lists",
          sorted(attained.items()),E,N,flush=True)
    balanced = ((1,0,1,0),)*2
    shifted = {(s,z,u):u^z^s for s,z,u in product(bit,bit,order)}
    failed = {(s,z,u):u^s for s,z,u in product(bit,bit,order)}
    good = audit(balanced,shifted)
    bad = audit(balanced,failed)
    assert good[:3]==([0,0],[False,False],[True,True])
    assert bad[:3]==([12,12],[False,False],[False,False])
    assert good[3]==bad[3] and good[3][0]==good[3][1]
    assert good[4]==bad[4]==[12,12]
    print("Phase on held and moving pairs: copied and independent, full return tag, erased in XOR",
          *(round(a,12) for a in (4*p**9,4*p**12)),0,good[4],flush=True)
    print("Old equality: four modes, opening chosen after issue, sum error, two-copy disagreement",
          *(round(float(x),12) for x in (p**3,sum(traced[(0,0,1,0)][0]),traced[(0,0,1,0)][1])),flush=True)
    # Equality across two preparations, independently occupied in z
    # and sigma, needs no information about the correct theta.
    for u,theta,x,y in product(order[:-1],bit,names,names):
        def parity(row):
            b,z,s = row
            rank = shifted[s,z,u]
            return (b^1^balanced[s][rank])^(z^theta^s)
        assert (parity(x)==parity(y))==(x[0]==y[0])
    print("Late old bit: paired conflicts on two equal-price arrangements",
          good[0],bad[0],flush=True)
    # The current rank is available, the old rank becomes readable
    # after disclosing s. Only ranks 0 and 1 exchange. The last stays.
    mixed = {(s,z,u):u^(s if u<2 else 0) for s,z,u in product(bit,bit,order)}
    clash = audit(balanced,mixed)
    assert clash[0]==[8,8] and clash[3]==bad[3]
    for theta in bit:
        assert packet(balanced,mixed,theta,False,False)==(0,0)
        assert packet(balanced,mixed,theta,True,False)==(0,8)
    print("First tag and occupied packet: passive eta 0; old z eta 16 of 16",flush=True)
    assert sum(packing.values())==2064 and {w for d,m,w in packing}=={0,4,8,12,16}
    assert any(0<d<16 and 0<m<16 for d,m,w in packing)
    print("Joint origin and old verdict: placements",sum(packing.values()),
          "distinct counts",sorted({16+w for d,m,w in packing}),flush=True)
    print("Whole packet: sharp extra states and conflicts after erasing one letter",
          sorted(attained.items()),"rank visible vs undone",0,8,flush=True)


def receipt_paths(clock,p):
    """One open g, the true predecessors and all occupied inputs."""
    from scipy import sparse
    V = sparse.block_diag((clock["S"],clock["g"]),format="csr")
    n,m = V.shape[1],V.shape[0]
    L = clock["ticks"]
    assert n==clock["size"] and V.indptr[2]==0
    assert np.all(np.diff(V.indptr)[2:]==1)
    parent = np.r_[0,1,V.indices]
    active = np.r_[clock["P"].diagonal(),np.ones(m-n)].astype(bool)
    assert active[:2].all() and np.all(parent[2:]<np.arange(2,m))
    # Group by the actual stage, with no frozen width before birth.
    depth = np.zeros(m,dtype=int)
    previous = np.arange(m)
    number = np.zeros(m,dtype=int)
    mu = np.r_[p,p*p,V.data**2]
    for y in range(2,m):
        x = parent[y]
        depth[y] = depth[x]+1
        previous[y] = x if active[x] else previous[x]
        number[y] = number[x]+int(active[y])
        mu[y] *= mu[x]
    assert depth[n-1]==L-1 and np.all(depth[n:]==L)
    assert mu.min()>0 and number[n:].min()>=2
    dates,A = np.unique(depth,return_index=True)
    assert np.array_equal(dates,np.arange(L+1))
    assert np.array_equal(number[A],dates) and np.max(abs(mu[A]-p))<1.e-11
    assert parent[4]==1 and depth[4]==1 and not active[4]
    layers = np.split(np.arange(m),A[1:])

    def paid_mass(charge):
        w = np.r_[p,p*p,V.data**2*p**(2*charge[2:])]
        for y in layers[1:]:
            w[y] *= w[parent[y]]
        return w

    return V,parent,active,depth,previous,number,mu,layers,paid_mass


def numbered_receipt(paths,p,turn,*,original=False):
    """Check the preannounced calendar independently of the other probes."""
    V,parent,active,depth,_,number,mu,layers,paid_mass = paths
    m,n = V.shape
    L = len(layers)-1
    b = next(j for j in range(1,L) if active[layers[j]].all())
    # §21. Count every birth up to the FIRST disclosure b. The only
    # subsequent date of this request is the actual g of the last issue.
    # The b-th ticket therefore comes at b or g (including a shortfall).
    E,D = layers[b],layers[L]
    ready = np.zeros(m,dtype=bool)
    ready[E] = number[E]==b
    for y in layers[b+1:]:
        ready[y] = ready[parent[y]]
    share = p+p**(b+1)  # A and B followed by b-1 letters A
    assert ready[E].sum()==2 and abs(mu[D[ready[D]]].sum()-share)<1.e-11

    def calendar(fees):
        w = paid_mass(fees)
        gains = np.bincount(parent[2:],weights=V.data**2*p**(2*fees[2:]),minlength=n)
        assert gains.max()<=1+1.e-12
        a = w[E[ready[E]]].sum()
        u = w[E].sum()
        v = w[D].sum()
        z = w[D[~ready[D]]].sum()
        assert abs(a/u-share)+abs(1-z/v-share)<1.e-11
        assert np.max(abs(w[D]/v/mu[D]-1))<1.e-11
        raw = a/(a+z)
        # Sum each paid column once, on the open interval ending at g.
        x = np.arange(E[0],n)
        loss = np.dot(w[x],1-gains[x])
        assert abs(loss-(u-v))<2.e-11
        assert abs((raw-share)*(a+z)-share*(1-share)*loss)<2.e-11
        return raw

    rates = np.zeros(m,dtype=int)
    first = rates.copy()
    first[2:5] = (2,2,1)
    first[parent==4] = 1
    last = rates.copy()
    last[n:] = 1
    assert abs(calendar(rates)-share)<1.e-11
    assert abs(calendar(first)-share)<1.e-11
    assert calendar(last)>share
    if original:
        assert (n,b,L,len(D))==(61465,13,26,4097)
        # (61л) on #334's two unmodified l=3 clocks. D is the identity
        # at disclosure, the turn and the end. Reprice every open edge.
        hidden = np.unique(depth[(depth>b)&~active])
        work = np.union1d(hidden-1,hidden)
        assert len(hidden)==4 and len(work)==6
        code = np.arange(64)
        for order in ([0,1,2,3],[0,2,1,3]):
            i,j = np.take(order,code//16),code//4%4
            f = ((i%2==0)&np.isin(j,[1,2])).astype(int)-((i%2==1)&(j==3*(i//2)))
            change = np.zeros(m,dtype=int)
            for t in hidden:
                y = layers[t][1:]
                change[y] = np.tile(f,64)*(~active[y])
            fees = 2*np.isin(depth[parent],work)+change-change[parent]
            assert fees.min()==0 and fees.max()>2
            # The fee is constant on all children of any one input.
            # Hence T=U diag(p**fee) with the very same R. The *whole*
            # operator is contractive by complete_birth's unitarity check.
            column = np.zeros(n,dtype=int)
            column[parent[2:]] = fees[2:]
            assert np.array_equal(column[parent[2:]],fees[2:])
            q = calendar(fees)
            assert abs(q-share/(share+(1-share)*p**24))<1.e-11 and q>.99999
        print("Scheduled ticket: order, b, g, early names, late names, old, paid with excess",
              turn,b,L,ready[D].sum(),(~ready[D]).sum(),round(share,12),round(q,12),flush=True)


def ordered_receipts(clock,p,turn):
    """One old binary distinction, from a fixed physical date.
    Keep all refusals and the terminal g, before passive R. The
    repeated request stops at the last exchange if it comes first.
    """
    paths = receipt_paths(clock,p)
    numbered_receipt(paths,p,turn)
    V,parent,active,depth,previous,number,mu,layers,paid_mass = paths
    m,n = V.shape
    L = len(layers)-1
    dates,A = np.unique(depth,return_index=True)
    start = np.flatnonzero(active[:n])
    ends = np.flatnonzero(active & (depth>0))
    out = previous[ends]
    # The last stage stays the answer to any later request; no extra
    # transfer, copied observation, or conditioning on success.
    def stopped(values):
        issued = np.bincount(number[active],values[active],minlength=L+1)
        final = np.bincount(number[n:],values[n:],minlength=L+1)
        issued[1:] += np.cumsum(final[:-1])
        return issued
    assert np.max(abs(stopped(mu)-1))<1.e-10
    late = stopped(mu*(depth>number))
    # For an early terminal node all its repetitions with r<L are
    # strictly late too. At r=L no such strict inequality is used.
    assert min(late[1:L])>=p**4-1.e-11

    def overlap(a,b):
        return abs(math.sqrt(p)*p*(a-b))/np.sqrt((p*a+p*p*b)*(p*p*a+p*b))
    def read(fee):
        # The argument is excess gross work on EACH edge. Endpoint
        # credits remain the literal ones. Kraft holds even on hidden BB.
        assert np.all(fee>=0)
        amplitude = V.data*(p**fee[2:])
        w = np.r_[p,p*p,amplitude**2]
        for y in layers[1:]:
            w[y] *= w[parent[y]]
        Z = w[A]/p
        assert Z[0]==1 and np.all(np.diff(Z)<1.e-11)
        g = Z[1:]/Z[:-1]
        assert np.max(abs(w[n:]/mu[n:]-Z[-1]))<1.e-10
        # Each row of the arrival operator has one previous active
        # source. Distinct columns are orthogonal; their powers need
        # not agree. Compute the actual two output rays at each stage.
        hit = w[ends]/w[out]
        power = np.bincount(out,hit,minlength=n)
        assert np.all(power[start]>0) and np.max(abs(power[A[:-1]]-g))<1.e-11
        local = overlap(g[depth[start]],power[start]).max()
        mass = stopped(w)
        other = (mass-p*Z)/(p*p)
        assert other.min()>0
        repeat = overlap(Z,other)
        # No new golden preparation. Compare actual odds at a stage
        # with the odds of the same origin at its NEXT receipt. At
        # the roots pool the r-th receipts, counting each cutoff once.
        before = w[start]/w[A[depth[start]]]
        after = np.bincount(out,w[ends],minlength=n)[start]/w[A[depth[start]+1]]
        local_odds = after/before
        root_odds = (mass-w[A])/w[A]/p
        assert np.max(abs(local_odds-power[start]/g[depth[start]]))<1.e-10
        assert np.max(abs(root_odds-other/Z))<1.e-10
        assert (local<1.e-10)==(np.max(abs(local_odds-1))<1.e-10)
        assert (repeat.max()<1.e-10)==(np.max(abs(root_odds-1))<1.e-10)
        # Each initial comparison is performed with the actual pair
        # G|0>, G|1>. Dividing each whole output ray by an arbitrary
        # nonzero scalar does not affect its normalized overlap.
        left = np.sqrt(p*Z+p*p*other)
        right = np.sqrt(p*p*Z+p*other)
        numerical = abs(-p*math.sqrt(p)*Z+p*math.sqrt(p)*other)/(left*right)
        assert np.max(abs(numerical-repeat))<1.e-11
        F = stopped(w/Z[depth])
        if local<1.e-10:
            assert np.min(np.diff(F))>-1.e-10 and np.max(abs(F-1))<1.e-10
            # Active names, not all intermediate vertices.
            assert np.max(abs((w[active]/mu[active])-Z[depth[active]]))<1.e-10
            assert np.min(repeat[1:L]-p**3.5*(1-g[1:]))>-1.e-10
        return local,repeat[1:L],Z,F
    rates = np.zeros(m,dtype=int)
    local,root,_,_ = read(rates)
    assert max(local,root.max())<1.e-10
    # Same initial compensation that is included in nested_clock:
    # two extra units at A and BA; at BB one now, one on departure.
    first = rates.copy()
    first[2:5] = (2,2,1)
    first[parent==4] = 1
    local,root,Z,_ = read(first)
    assert max(local,root.max())<1.e-10 and np.max(abs(Z[1:]-p**4))<1.e-10
    # One extra payment at the final exchange leaves every first
    # comparison correct. It cannot pass all ordinal requests.
    last = rates.copy()
    last[n:] = 1
    local,root,_,_ = read(last)
    assert local<1.e-10 and root[-1]>=p**4.5-1.e-10
    stop = root[-1]
    # A fee at the departure after the first actual receipt, whatever
    # its clock date. Every run pays once, including the delayed ones.
    # Every ordinal test from the root passes, a local one fails.
    ordfee = rates.copy()
    ordfee[(number[parent]==1)&active[parent]] = 1
    local,root,_,F = read(ordfee)
    assert root.max()<1.e-10 and local>.1 and F.max()>1.1
    print("Receipt order: turn, ticks, active starts, min late mass, last and ordinal conflicts",
          turn,L,len(start),*(round(float(u),10) for u in (min(late[1:L]),stop,local)),flush=True)


    # First full and actual last, also the first A with the last B.
    # Only the relative reading of this single origin is used here.
    b = next(j for j in dates[1:] if active[layers[j]].all())
    assert b<L
    def old_origin(charge):
        w = paid_mass(charge)
        E,D = layers[b],layers[L]
        a,g = w[E[0]],w[D[0]]
        r,t = w[E[1:]].sum(),w[D[1:]].sum()
        odds = np.array([a/r,a/t,g/t])
        # Unknown fixed response to one origin multiplies all odds.
        assert (np.ptp(odds)<1.e-10)==(np.ptp(odds*p**2)<1.e-10)
        if np.all(charge[depth>b]>=0):
            assert g<=a+1.e-10 and t<=r+1.e-10
            if np.ptp(odds)<1.e-10:
                assert np.all(charge[depth>b]==0)
        return odds,w
    # The very same A test, brought to the first actual output.
    # Do not disclose BB. Its norm must enter the denominator of
    # the binary test, even though it cannot issue a name yet.
    def first_origin(fees):
        old,w = old_origin(fees)
        early,last = layers[1],layers[L]
        a,a_last = w[early[0]],w[last[0]]
        B,B_last = sum(w[early[1:]]),w[last[1:]].sum()
        assert np.array_equal(active[early],[True,True,False])
        q = np.array([a/B,a/B_last,a_last/B_last])
        assert min(q)>0
        scale = p**3
        assert abs(np.sqrt((scale*q[0])/(scale/q[0]))-a/B)<1.e-12
        assert min(q[0],q[2])<=q[1]+1.e-10
        if min(q[0],q[2])>=q[1]-1.e-10:
            assert max(abs(q-q[1]))<1.e-10 and np.all(fees[depth>1]==0)
            if abs(p*q[0]-1)<1.e-10:
                assert np.all(fees[early]==fees[early[0]])
        return old,q
    literal = rates.copy()
    literal[layers[1]] = 2
    old_good,ok = first_origin(literal)
    old_bad,missed = first_origin(first)
    assert np.max(abs(old_good-old_bad))<1.e-10
    assert max(abs(ok*p-1))<1.e-10
    assert abs(missed[0]-1)+abs(p*missed[1]-1)+abs(missed[0]/missed[1]-p)<1.e-10
    assert missed[0]<missed[1] and abs(missed[2]-missed[1])<1.e-10
    _,later = first_origin(last)
    assert later[2]<later[1]
    # A common old-bit sensitivity is not an absolute calibration.
    early_bias = rates.copy()
    early_bias[3] = 1
    _,uncal = first_origin(early_bias)
    assert np.ptp(uncal)<1.e-10 and abs(p*uncal[0]-1)>.1
    print("First A vs old A: turn, ticks, shifted first/mixed, old odds identical",
          turn,L,round(float(missed[0]/missed[1]),12),flush=True)
    # An unbalanced early fee changes even the overall old reading.
    early = rates.copy()
    early[3] = 1
    bias,u = old_origin(early)
    assert np.ptp(bias)<1.e-10 and abs(bias[0]-1/p)>.1
    assert np.ptp(u[n:]/mu[n:])>.1
    # Both individual comparisons are necessary for this inference.
    lateA = rates.copy()
    lateA[n] = 1
    onlyA,_ = old_origin(lateA)
    lateB = rates.copy()
    lateB[n+1:] = 1
    onlyB,_ = old_origin(lateB)
    assert abs(onlyA[0]-onlyA[1])<1.e-10 and onlyA[2]<onlyA[1]-.1
    assert abs(onlyB[2]-onlyB[1])<1.e-10 and onlyB[0]<onlyB[1]-.1
    # With only the aggregate code budget, two B names can exchange
    # their powers at the last payment. This is a relaxation control.
    hi = n+1+np.argmax(mu[n+1:])
    lo = n+1+np.flatnonzero(abs(mu[n+1:]/mu[hi]-p*p)<1.e-10)[0]
    agg = rates.copy()
    agg[hi],agg[lo] = 1,-1
    assert abs(mu[lo]/mu[hi]-p**2)<1.e-10
    code = mu[n:]*np.power(p,agg[n:])
    assert np.isfinite(code).all() and np.all(code>0)
    assert code[hi-n]+code[lo-n]<mu[hi]+mu[lo] and math.fsum(code)<1
    tied,w = old_origin(agg)
    assert np.ptp(tied)<1.e-10
    assert abs(w[lo]/mu[hi]-1)+abs(w[hi]/mu[lo]-1)<1.e-10
    print("One old origin: turn, full stages, unknown common odds, hidden exchange of two B weights",
          turn,int(b),int(L),round(float(bias[0]),10),round(float(w[lo]/mu[lo]),10),flush=True)


def nested_clock(c, markers):
    """First receipts in P, then selected old receipts in Pi <= P.
    The old paid exchange is read at the very next occupied root.
    Test both price terms on the original clock as well as its extension.
    """
    from scipy import sparse as sp

    v = revised_clock(c, markers, "23886b1b47c1e0538ec447f7ddd5b29169397805",
                      "e3a6a63bfd224176038aa9c393ec7be9edb77f69f1dc2e98b12a4aa587e47112")
    p,s,z = v.p,math.sqrt(v.p),v.z
    one,swap = np.arange(4),np.array([0,2,1,3])

    def err(A):
        return np.max(np.abs(A.data),initial=0.)

    def close(a,b):
        assert np.max(abs(a-b),initial=0.)<2.e-11

    def inner(a,b):
        return float(np.einsum("i,i->",a,b))

    def j(x):
        return -np.log1p(-z*x)

    def same_matrix(M):
        M = M.tocsr()
        M.sort_indices()
        return (M.shape,*(sha256(x).digest() for x in (M.data,M.indices,M.indptr)))

    def paid(clock):
        P = clock["P"]
        size = P.shape[0]
        Q = sp.eye(size,format="csr")-P
        tail = clock["R"]@clock["g"]
        U = sp.hstack((clock["S"],tail),format="csr")
        U0 = sp.hstack((clock["bare"],tail),format="csr")
        # Common p^2 in amplitude for A and BA. On BB charge p first
        # and p on the next transmission. No change to the R columns.
        S = clock["S"].tocsr()
        assert S.indptr[2]==0 and np.all(np.diff(S.indptr)[2:]==1)
        h = np.ones(size)
        h[2:5] = [p*p,p*p,p]
        h[np.flatnonzero(S.indices==4)+2] = p
        E0 = sp.diags(h-1)@S
        E = sp.hstack((E0,sp.csr_matrix(tail.shape)),format="csr")
        T = U+E
        G = clock["gauge"]
        assert err(G@E-E)+err(E@G-E)<1.e-12
        assert err(T@G-G@(U0+E))<1.e-12
        # The heat uses T* T, including the cross with the last input.
        cross = U.T@E
        assert err(cross[-tail.shape[1]:,:])>.0001
        change = cross+cross.T+E.T@E-E-E.T
        assert err(change-G@change@G.T)<1.e-12
        tiny = E[:12,:5].toarray()
        assert E[:12,:5].nnz==E.nnz
        norm = np.linalg.norm(tiny,ord=2)
        assert np.array_equal(np.unique(E.indices),[0,1,4])
        J = [0,1,4]
        block = change[J,:][:,J].toarray()
        cols = change[:,J]
        outside = (cols.T@cols).toarray()-np.einsum("ki,kj->ij",block,block)
        lam,V = np.linalg.eigh(outside)
        assert lam.min()>-1.e-12
        Y = np.sqrt(lam.clip(min=0))[:,None]*V.T
        small = np.block([[block,Y.T],[Y,np.zeros_like(Y)]])
        assert np.max(abs(np.linalg.eigvalsh(small)))<4*norm+norm**2
        # The first column from B overlaps a unit terminal image,
        # though each open transmission contracts separately.
        assert err((T[:,1].T@T[:,-tail.shape[1]:]))>.0001
        assert np.max(T.multiply(T).sum(axis=0))<=1+1.e-12
        D = Q@T@P
        gram = D@D.T
        vals = gram.diagonal()
        assert err(gram-sp.diags(vals))<1.e-12
        nominal = Q@U@P
        diag = (nominal@nominal.T).diagonal()
        assert np.array_equal(np.flatnonzero(abs(vals-diag)>1.e-12),[4])
        close(vals[4],p+p**4)
        close(33*(j(vals)-j(diag)).sum(),33*(j(p+p**4)-j(1)))
        return T,D,33*j(vals).sum(),same_matrix(U0+E)

    def turn_pair(old):
        # Two fully disclosed paid stages in the actual clock. The
        # second command undoes the first, before the old reverse pass.
        n,d = old["size"],old["g"].shape[0]
        after = {(1805,257):2,(61465,4097):6}[n,d]
        j = n-after*d
        assert old["P"].diagonal()[j-d:j].all()
        I = sp.eye(d,format="csr")
        x = np.arange(d-1)
        stride = (d-1)//4
        h,k = x//stride,(x//(stride//4))%4
        dest = x+np.where((k==2)&((h==1)|(h==2)),(3-2*h)*stride,0)
        assert np.array_equal(dest[dest],x) and np.count_nonzero(dest!=x)==2*(stride//4)
        assert np.array_equal(np.unpackbits(dest.astype(np.uint8)[:,None],axis=1).sum(axis=1),
                              np.unpackbits(x.astype(np.uint8)[:,None],axis=1).sum(axis=1))
        V = I[np.r_[0,dest+1]]
        G = old["gauge"][j-d:j,j-d:j]
        def two(M,A,B,col):
            assert M[:j,col:].nnz==M[j:,:col].nnz==0
            return sp.block_diag((M[:j,:col],A,B,M[j:,col:]),format="csr")
        R = old["R"]
        step = dict(old,size=n+2*d,ticks=old["ticks"]+2,
                    S=two(old["S"],V,V.T,j-d),bare=two(old["bare"],I,I,j-d),
                    R=sp.vstack((R[:j],sp.csr_matrix((2*d,d)),R[j:]),format="csr"),
                    P=two(old["P"],I,I,j),gauge=two(old["gauge"],V@G,G,j))
        full = sp.hstack((step["S"],step["R"]@step["g"]),format="csr")
        assert err(full@full.T-sp.eye(n+2*d))<1.e-11
        assert err(V@G-G)>.1
        if old['rate'] is not None:
            step['rate'] = np.r_[old['rate'][:j],np.ones(2*d),old['rate'][j:]]
        return step,j

    def check(turn,cmd):
        old = v.complete_birth([one,cmd],turn)
        new = v.complete_birth([one,one],0,old,(11,[one,swap],1))
        T,D,bill,base = paid(old)
        U,H,extended,extended_base = paid(new)
        n,N = old["size"],new["size"]
        g,R = old["g"],old["R"]
        d,m = g.shape[0],new["g"].shape[0]
        S = new["S"].tocsr()
        real = np.arange(n,n+d)
        # The old exchange is a real row block of the continuation.
        assert err(S[n:n+d,n-d:n]-g)==0
        assert err(S[:n,:n-d]-old["S"])==0
        active = new["P"].diagonal().astype(bool)
        assert active[real].all() and active[N-m:].all()
        parent = np.r_[0,1,S.indices]
        ancestors = [real]
        for _ in range(old["ticks"]):
            ancestors.append(parent[ancestors[-1]])
        route = np.stack(ancestors[::-1])
        assert np.array_equal(route[0],np.r_[0,np.ones(d-1)])
        assert np.array_equal(np.unique(route[1]),[2,3,4])
        b = next(j for j in range(1,len(route)) if active[route[j]].all())
        assert 1<b<len(route)-1 and len(np.unique(route[b]))==d
        BA,BB = route[1]==3,route[1]==4
        folded = (R.getrow(3)@g).toarray().ravel()
        cols = route[-2,BB]-(n-d)
        defect = inner(folded[cols],folded[cols])
        assert np.all(folded[cols]!=0)
        close(defect,p**4)
        # The terminal rotation is not a second chronological handoff.
        assert np.all(real!=3)
        A = route[b,0]
        # Marks are on real active slots. No duplicate of a stage in H.
        full = active.copy()
        full[2:n] = False
        start = full.copy()
        start[route[b]] = True
        mixed = full.copy()
        mixed[A] = True
        both = full.copy()
        both[[2,3]] = True
        assert all(np.all(active[mask]) for mask in (start,mixed,both))
        # Stop the source at D upon first exposure, or first at P then
        # group successive P contacts. Causal paths cannot reach the
        # passive tail of the new clock from the two initial columns.
        a = np.array([s,p])
        def probe(mask,step):
            mat = step[:n+d,:n+d].tocsr()
            x = np.zeros(n+d)
            x[:2] = a
            end = mask[:n+d]
            P = active[:n+d]
            def next_hit(y,mark):
                r = np.zeros_like(y)
                for _ in range(old["ticks"]):
                    y = mat@y
                    r[mark] += y[mark]
                    y[mark] = 0
                    if not np.any(y):
                        break
                assert not np.any(y)
                return r
            direct = next_hit(x,end)
            grouped = np.zeros_like(x)
            for _ in range(old["ticks"]):
                x = next_hit(x,P)
                grouped[end] += x[end]
                x[end] = 0
                if not np.any(x):
                    break
            assert not np.any(x)
            close(grouped,direct)
            return direct**2

        raw = probe(full,U)
        assert np.array_equal(np.flatnonzero(raw),real)
        mu = raw[real]/raw.sum()
        close(raw.sum(),p**4)
        close(mu[0],p)
        close(mu[BA].sum(),p**3)
        close(mu[BB].sum(),p**4)
        first = probe(start,U)
        close(first[route[b]],raw[real])
        held = probe(mixed,U)
        close(held[A],first[A])
        close(held[real[1:]],raw[real[1:]])
        close(held[A]/held.sum(),p)
        released = probe(both,U)
        close(released.sum(),p**4)
        close(released[3]/released.sum(),p**3)
        close(released[real[BB]].sum()/released.sum(),p**4)
        # One additional unit at the last actual handoff, before R.
        # Ordinary checks are unchanged. Only the direct mixed answer
        # sees it. Reweighting every date separately misses this defect.
        rate = np.ones(N)
        rate[n-d:n] = p
        debit = U@sp.diags(rate)
        end = probe(full,debit)
        mid = probe(mixed,debit)
        close(probe(start,debit),first)
        close(end[real]/end.sum(),mu)
        excess = mid[A]/mid.sum()
        close(excess,p/(p+(1-p)*p*p))
        assert excess>p
        # Time-local, normalized data can assign p to this very answer.
        close(first[A]/first.sum()+end[real[1:]].sum()/end.sum(),1.)
        # The two other one-sided conditions also matter. With A
        # attenuated only in the prefix and B only at the old g, the
        # mixed and final checks pass but the first check fails.
        rate[0] = p
        rate[n-d] = 1.
        bad = U@sp.diags(rate)
        r,t,q = (probe(mask,bad) for mask in (start,full,mixed))
        close(q[A]/q.sum(),p)
        close(t[real]/t.sum(),mu)
        assert r[A]/r.sum()<p
        # Remove the end check. A fee only on A at g is invisible.
        rate[:] = 1.
        rate[n-d] = p
        bad = U@sp.diags(rate)
        close(probe(mixed,bad),held)
        close(probe(start,bad),first)
        assert abs(probe(full,bad).sum()-raw.sum())>.01
        # Actual old stage embeddings with g present once. The new
        # suffix has four letters per list. Build J from the literal
        # roots by traversing the eight successive birth stages.
        V = sp.eye(N,d,k=-n,format="csr")
        for _ in range(new["ticks"]-old["ticks"]-1):
            V = S@V[:S.shape[1]]
        assert V[:-m].nnz==0 and V.nnz==m
        last = V[-m:]@g
        W = sp.eye(N,n,format="csr")
        lift = sp.block_diag((sp.eye(N-m,n-d,format="csr"),last),format="csr")
        assert err(lift.T@lift-sp.eye(n))<1.e-11
        assert err(U@lift-W@T)+err(U.T@W-lift@T.T)<1.e-11
        assert err(H@lift-lift@D)+err(H.T@lift-lift@D.T)<1.e-11
        assert err(H.T@(H@lift)-lift@(D.T@D))<1.e-11
        # (61ю) distinguishes a literal chronological handoff from
        # continuation of the old final column via the prescribed lift.
        end = np.arange(n-d+1,n)
        earlier = (T[:,1].T@T[:,end]).toarray().ravel()
        actual = (U[:,1].T@U[:,end]).toarray().ravel()
        continued = (U[:,1].T@(U@lift[:,end])).toarray().ravel()
        assert np.all(earlier!=0) and np.all(actual==0)
        # No chronological return from these old terminal inputs can
        # contribute either of the two cells used for C.
        assert U[3,end].nnz==0 and (U[:,end][~active,:]).nnz==0
        close(earlier,continued)
        close(inner(continued,continued),p**9)
        print("B origin, chronological vs embedded old g",len(end),
              "squared overlaps",inner(actual,actual),round(inner(continued,continued),12),flush=True)
        # Pi is NOT the active cut of the medium.
        observ = sp.diags(mixed.astype(float))
        wrong = (sp.eye(N)-observ)@U@observ
        assert err(wrong-H)>.1
        # Each open step contracts by columns with disjoint support.
        # The closing block is isometric, so ||U||^2 <= 2 and
        # z Tr F <= Tr j(F) <= z Tr F / (1-2z) on either cut.
        traces = sorted(float(mat.multiply(mat).sum()) for mat in (wrong,H))
        assert traces[1]>traces[0]/(1-2*z)+10
        print("Nested: old,continued,first stage,names,folded overlap^2,p,mixed with fee",
              n,N,b,d,*(round(float(x),12) for x in (defect,p,excess)),flush=True)
        return bill,extended,base,extended_base

    lo,hi = check(0,one),check(1,swap)
    assert lo[2:]==hi[2:]
    close(hi[0]-lo[0],132*j(1))
    close(hi[1]-lo[1],132*j(1))
    print("Nested: first archive shift and same full price differences",
          *(round(float(x),13) for x in (33*(j(p+p**4)-j(1)),hi[0]-lo[0],hi[1]-lo[1])),flush=True)

    def stamp(old,L):
        # One extra fully open transmission. On this small clock a
        # control BB on the last moving letter exchanges AB/BA on the
        # first. Both bits of the same list travel through the true
        # inverse. The larger literal b-control is tested in stored().
        n,d = old["size"],old["g"].shape[0]
        j = n-(6 if L==3 else 2)*d
        assert old["P"].diagonal()[j-d:j].all()
        I = sp.eye(d,format="csr")
        N = 4**L
        slots = N*N
        assert (d-1)%slots==0
        x = np.arange(d-1)
        h,t = (x%slots)//(slots//4),(x//N)%4
        G = old["gauge"][j-d:j,j-d:j]
        def gate(k):
            dest = x+np.where((t==k)&((h==1)|(h==2)),(3-2*h)*(slots//4),0)
            assert np.array_equal(dest[dest],x)
            assert np.count_nonzero(dest!=x)==len(x)//8
            return I[np.r_[0,dest+1]]
        C = gate(3)
        neutral = (G.T@C@G).tocsr()
        wrong = same_matrix(G.T@gate(2)@G)
        assert err(neutral-I)>.9 and err(neutral@neutral-I)<1.e-13
        def extend(M,B,col):
            assert M[:j,col:].nnz==M[j:,:col].nnz==0
            return sp.block_diag((M[:j,:col],B,M[j:,col:]),format="csr")
        R = old["R"]
        step = dict(old,size=n+d,ticks=old["ticks"]+1,
                    S=extend(old["S"],C,j-d),bare=extend(old["bare"],neutral,j-d),
                    R=sp.vstack((R[:j],sp.csr_matrix((d,d)),R[j:]),format="csr"),
                    P=extend(old["P"],I,j),gauge=extend(old["gauge"],G,j))
        if old['rate'] is not None:
            step['rate'] = np.r_[old['rate'][:j],np.ones(d),old['rate'][j:]]
        # Direct traversal. A canceled record would give I.
        F = step["S"].tocsr()
        prefix = j-d-(6 if L==3 else 2)*d
        U = I
        for r in range(prefix,n,d):
            U = F[r+d:r+2*d,r:r+d]@U
        assert err(U-neutral)<1.e-13
        # The actual incoming coherent column is fixed. No record
        # is asserted on a symmetric, unprepared target.
        letter = np.array([s,p])
        born = np.array([1.])
        for _ in range(4*L):
            born = np.kron(born,letter)
        roots = sp.block_diag((sp.eye(1),sp.kron(sp.eye(len(x)//slots),born[:,None])),format="csr")
        assert err(U@roots-roots)<1.e-13
        assert err(step["g"]@roots-roots)<1.e-13
        assert err(F.T@F-sp.eye(F.shape[1]))<1.e-12
        full = sp.hstack((F,step["R"]@step["g"]),format="csr")
        assert err(full@full.T-sp.eye(n+d))<1.e-11
        _,D,bill,_ = paid(old)
        T,H,amount,common = paid(step)
        J = sp.eye(n,format="csr")
        W = sp.vstack((J[:j-d],sp.csr_matrix((d,n)),J[j-d:]),format="csr")
        assert err(H-W@D@W.T)<1.e-13
        close(bill,amount)
        return step,common,wrong,amount,roots,T,H

    def issued_clock(turn,cmd,L):
        old = (v.complete_birth([one,one,cmd],turn,mode="locked") if L==3 else
               v.complete_birth([one,cmd],turn,mode="released"))
        step,key,bad,bill,_,T,D = stamp(old,L)
        ordered_receipts(step,p,turn)
        if L==3:
            return (key,),(bad,),[bill],(step["size"],)
        # The next release has its own persistent mark. The earlier
        # issued one is carried on the actual old roots, not reset.
        new = v.complete_birth([one,one],0,step,(11,[one,swap],1),"released")
        final,k2,_,price,roots,U,H = stamp(new,L)
        n,N = step["size"],final["size"]
        g = step["g"]
        d,m = g.shape[0],roots.shape[0]
        assert err(U[n:n+d,n-d:n]-g)==0
        W = sp.eye(N,n,format="csr")
        J = sp.block_diag((sp.eye(N-m,n-d,format="csr"),roots@g),format="csr")
        assert err(U@J-W@T)+err(U.T@W-J@T.T)<1.e-11
        assert err(H@J-J@D)+err(H.T@J-J@D.T)<1.e-11
        assert err(H.T@(H@J)-J@(D.T@D))<1.e-11
        return (key,k2),(bad,),[bill,price],(n,N)

    for L in (3,2):
        x,y = issued_clock(0,one,L),issued_clock(1,swap,L)
        assert x[0]==y[0] and x[1]!=y[1] and x[3]==y[3]
        diff = np.subtract(y[2],x[2])
        close(diff,132*j(1) if L==3 else 0.)
        print("Persistent report: l, sizes with one stamp per release, price differences",
              L,*x[3],*(round(float(r),13) for r in diff),flush=True)

    def longer(turn,cmd,long):
        old = (v.complete_birth([one,one,cmd],turn,mode='locked') if long else
               v.complete_birth([one,cmd],turn,mode='released'))
        n = old["size"]
        d = old["g"].shape[0]
        a,delay,bill,_ = paid(old)
        added,pos = turn_pair(old)
        u,new_delay,total,heat = paid(added)
        # The paid input of the reverse pass now starts at the
        # restored turn. The earlier copy has a different successor.
        J = sp.eye(n,format="csr")
        def append_at(t):
            return sp.vstack((J[:t],sp.csr_matrix((2*d,n)),J[t:]),format="csr")
        literal,W = append_at(pos),append_at(pos-d)
        assert err(new_delay-literal@delay@literal.T)>.1
        assert err(new_delay-W@delay@W.T)<1.e-12
        assert err(new_delay-literal@delay@W.T)<1.e-12
        assert err(W.T@W-J)<1.e-12
        close(total,bill)
        assert u.shape[0]-a.shape[0]==2*d
        if long:
            numbered_receipt(receipt_paths(old,p),p,turn,original=True)
            ordered_receipts(added,p,turn)
            return bill,total,heat,old["size"],added["size"]
        new = v.complete_birth([one,one],0,added,(11,[one,swap],1),"released")
        _,_,extended,long_heat = paid(new)
        ordered_receipts(new,p,turn)
        return (total,extended,heat,long_heat,added["size"],new["size"])

    x,y = longer(0,one,True),longer(1,swap,True)
    assert x[2:]==y[2:]
    close(y[0]-x[0],132*j(1))
    close(y[1]-x[1],132*j(1))
    print("Whole packet: open l=3 before and after the two commands, both changes",
          *x[-2:],*(round(float(y[q]-x[q]),13) for q in (0,1)),flush=True)
    x,y = longer(0,one,False),longer(1,swap,False)
    assert x[2:]==y[2:]
    close(y[0]-x[0],0)
    close(y[1]-x[1],0)
    print("Whole packet: open l=2 including continuation, both changes zero",
          *x[-2:],flush=True)


def first_wait(c, markers):
    """One stopped binary probe on the paid input, with the actual
    first two birth places and the full old g (not the passive R)."""
    from scipy import sparse

    v = revised_clock(c, markers, "23886b1b47c1e0538ec447f7ddd5b29169397805",
                      "e3a6a63bfd224176038aa9c393ec7be9edb77f69f1dc2e98b12a4aa587e47112")
    signed_profiles(v, markers)
    flat_interface(v, markers)
    p,s,z = v.p,math.sqrt(v.p),v.z
    nominal = np.array([p,p**3,p**4])

    def check(clock):
        S,g,R,P = (clock[k] for k in ("S","g","R","P"))
        n,f = S.shape
        end = g.shape[0]
        assert f+end==n
        V = sparse.block_diag((S,g),format="csr")
        assert V.indptr[2]==0 and np.all(np.diff(V.indptr)[2:]==1)
        assert np.array_equal(P.diagonal()[2:5],[1,1,0])
        assert np.array_equal(V.indices[:3],[0,1,1])
        assert np.allclose(V.data[:3],[1,s,p],rtol=0,atol=1.e-14)
        # Recover ancestry through the actual handoffs. No dropped
        # errors, uncharged R edges or history copies.
        parent = np.r_[0,1,V.indices]
        path = np.arange(n,n+end)
        before = [path]
        for _ in range(clock["ticks"]):
            path = parent[path]
            before.append(path)
        route = np.stack(before[::-1])
        assert np.all(route[0,:1]==0) and np.all(route[0,1:]==1)
        early = route[1]-2
        assert np.array_equal(np.unique(early),[0,1,2])
        assert len(np.unique(route[-2]))==end
        terminal = route[-2]-f
        assert np.array_equal(terminal,g.indices)
        assert np.array_equal(np.unique(route[2][early==2]),np.where(parent==4)[0])
        # At each delivery use the coarse projector on the entire group.
        def masses(mult):
            entries = np.r_[s,p,V.data]*mult
            weights = np.prod(entries[route]**2,axis=0)
            start = entries[2:5]**2*np.array([p,p*p,p*p])
            finish = np.bincount(early,weights=weights)
            assert np.all(start>=finish-2.e-12)
            total = finish.sum()
            q = finish/total
            mixed = finish[2]/(start[0]+start[1]+finish[2])
            gap = finish[2]*sum(start[:2]-finish[:2])/(total*(sum(start[:2])+finish[2]))
            assert abs(q[2]-mixed-gap)<1.e-12
            return weights,q,mixed

        unit = np.ones(n+end)
        ref,q,r = masses(unit)
        assert abs(r-p**4)<1.e-12 and np.max(abs(q-nominal))<1.e-12
        # A common first payment and the undetected shift into the
        # waiting child give the same stopped and ordinary distributions.
        common = unit.copy()
        common[2:5] = p
        moved = common.copy()
        moved[4] = 1.
        moved[parent==4] = p
        for sample in (common,moved):
            w,q,r = masses(sample)
            assert abs(r-p**4)<1.e-12 and np.max(abs(q-nominal))<1.e-12
            assert np.max(abs(w/ref-p*p))<1.e-12
            raw = V.multiply(sample[:,None])
            assert np.max(raw.multiply(raw).sum(axis=0))<=1+1.e-12

        # A test vector using BA only witnesses failure of contraction.
        # k is the first detail of actual g, on the full final input.
        def inner(a,b):
            return float(np.einsum("i,i->",a,b))
        k = ((-p*R.getrow(3)+s*R.getrow(4))@g).toarray().ravel()
        reached = terminal[early==1]
        assert np.all(k[reached]!=0)
        norm = math.sqrt(inner(k[reached],k[reached]))
        assert abs(norm**2-p)<1.e-12
        e = np.zeros(end)
        e[reached] = k[reached]/norm
        last = R@(g@e)
        assert abs(inner(last,last)-1)<1.e-12
        root = S.getcol(1).toarray().ravel()
        assert abs(inner(last,root))<1.e-12
        root[3] *= p
        assert abs(inner(root,root)-p)<1.e-12
        dot = inner(last,root)
        diff = last+dot*root
        excess = inner(diff,diff)-(1+dot**2)
        assert abs(dot**2-p**8)<1.e-12 and abs(excess-p**7)<1.e-12

        # Omitting each of the three one-sided inequalities separately.
        # All three altered clocks are genuine contractions U diag(t).
        fee = unit.copy()
        fee[n:] = p
        _,q,r = masses(fee)
        assert np.max(abs(q-nominal))<1.e-12 and r<p**4
        assert abs(r-p**6/(1-p**4+p**6))<1.e-12
        # Reception which instead draws from the final addresses passes.
        assert abs(np.sum(ref[early==2]*p**2)/np.sum(ref*p**2)-p**4)<1.e-12
        late = unit.copy()
        late[n+np.flatnonzero(early==2)] = p
        _,q1,r1 = masses(late)
        assert q1[0]>p and q1[2]<p**4 and abs(q1[2]-r1)<1.e-12
        early_A = unit.copy()
        early_A[2] = p
        # One further debit at g only on the proper BBB subcylinder.
        # In the common raw basis these are columns of the last handoff.
        bbb = (early==2)&(P.diagonal()[route[2]]==0)
        assert abs(np.sum(ref[bbb])-p**6)<1.e-12
        early_A[n+np.flatnonzero(bbb)] = p
        _,q2,r2 = masses(early_A)
        assert q2[0]<p and q2[2]>p**4 and abs(q2[2]-r2)<1.e-12
        print("First BB: ticks, exits, BA columns, detail norm^2, excess, mixed after g fee",
              clock["ticks"],end,len(reached),*(round(x,12) for x in (norm**2,excess,r)),flush=True)

        # A has no prescribed fee, even on the same physical comparison.
        # Make its other receipts alternate between one and two extra
        # units, in different phases in the two settings. On B only the
        # very first transfer carries a debit. All powers are nonzero.
        Arows = route[1:,0]
        def odds(data, early_eff, late_eff):
            # One accepted beam at BA, the same occupied set at BB
            # for both questions. Use no per-name correction.
            early_b = data[3]**2*p**3
            spectrum = np.prod((np.r_[s,p,V.data]*data)[route]**2,axis=0)
            late_y,late_z = np.bincount(early,weights=late_eff*spectrum)[1:]
            return np.array([late_z/(early_b*early_eff),late_z/late_y])

        arbitrary = common.copy()
        arbitrary[Arows] = p**(1+np.arange(len(Arows))%2)
        scalar = p**4
        fixed = odds(arbitrary,scalar,scalar*np.ones(end))
        assert np.max(abs(fixed-p))<1.e-12
        # Positive arbitrary efficiencies. The two recovered residuals
        # are exactly the two losses plus the corresponding variances.
        late_eff = scalar*(1+((np.arange(end)%7)-3)/8)
        r1,l1 = odds(arbitrary,scalar,late_eff)
        r2,l2 = odds(arbitrary,scalar**2,late_eff**2)
        var = np.bincount(early,weights=(late_eff/scalar-1)**2*ref/p**3)
        assert min(var[1:])>0
        assert abs(1-2*r1/l1+r2/l2-var[1])<1.e-12
        assert abs(p-2*r1+r2-var[2])<1.e-12
        # Two different receivers. Both factors are responses solely
        # to the second B birth. On every terminal name the joint
        # response is the product. After grouping it need not be a square.
        delayed = P.diagonal()[route[2]]==0
        bad = arbitrary.copy()
        bad[n+1:] *= p
        e = np.where(delayed,1-s,1+p*s)*scalar/p**2
        h = np.where(delayed,1+1/s,1-s)*scalar/p**2
        assert np.all((e>0)&(e<1)&(h>0)&(h<1))
        for eff, base_eff in ((e,scalar),(h,scalar),(e*h,scalar**2)):
            assert np.max(abs(odds(bad,base_eff,eff)-p))<1.e-12
        once,twice = odds(bad,scalar,e),odds(bad,scalar**2,e**2)
        assert 2*once[0]-twice[0]<p
        assert 2*once[0]/once[1]-twice[0]/twice[1]<1
        print("B only: two odds, true BB/BA across dates, two unequal sensors, repeat",
              *(round(float(x),11) for x in (*fixed,odds(bad,1,np.ones(end))[0],
                                             odds(bad,scalar**2,e*h)[0],twice[0])),flush=True)
        # Retain both terms in the comparison of working orders. Only
        # two entrance columns change. In particular the last input is
        # not removed from the first delayed row.
        if end>4097:
            return None
        U = sparse.hstack([S,R@g],format="csr")
        gamma = np.ones(n)
        gamma[:2] = p
        T = U@sparse.diags(gamma)
        base = sparse.hstack([clock["bare"],R@g],format="csr")@sparse.diags(gamma)
        G = clock["gauge"]
        diag = sparse.diags(gamma**2)
        def err(x):
            return np.max(abs(x.data),initial=0.)
        assert err((diag-T-T.T)@G-G@(diag-base-base.T))<1.e-12
        Q = sparse.eye(n)-P
        D = Q@T@P
        gram = D@D.T
        eigen = gram.diagonal()
        assert err(gram-sparse.diags(eigen))<1.e-12
        assert abs(eigen[4]-p-p**4)<1.e-12
        # All of A lies in P, also after g. Its entire variable payment
        # drops from this detector, while remaining in the heat.
        Acols = route[:-1,0]
        assert P.diagonal()[Acols].min()==1
        for phase in (0,1):
            rates = gamma.copy()
            rates[Acols] = p**(1+(phase+np.arange(len(Acols)))%2)
            TT = U@sparse.diags(rates)
            assert err(Q@TT@P-D)<1.e-12
            hh = sparse.diags(rates**2)-TT-TT.T
            delta = hh-(diag-T-T.T)
            assert np.max(abs(delta).sum(axis=1))<=3+1.e-12
            assert np.max(abs(delta).sum(axis=1))>.1
        return base,-33*np.log1p(-z*eigen).sum()

    one = np.arange(4)
    swap = np.array([0,2,1,3])
    a,b = [check(v.complete_birth([one,one,op],t,mode="initial"))
           for t,op in enumerate((one,swap))]
    assert (a[0]-b[0]).nnz==0
    assert abs((b[1]-a[1])+132*math.log1p(-z))<1.e-11
    old = v.complete_birth([one,swap],1,mode="released")
    check(v.complete_birth([one,one],0,old,(11,[one,swap],1),"released"))
    print("First BB: same heat and full price difference",
          "%.12g" % (b[1]-a[1]),flush=True)


def local_endpoints(v, orders):
    """One already occupied pair in each list at two fixed physical gates.
    The gates preserve the types AA, BB, {AB, BA}. Work with the exact
    factor on these pairs (keeping the multiplicity two), not moving gate
    identities when the wiring is changed. Check forward AND backward.
    """
    p, z = v.p, v.z
    tags = np.array([1,0,0,-1])
    lengths = np.array([2,3,3,4])
    B = np.indices((4,)*4).reshape(4,-1)
    N = B.shape[1]
    Z = tags[B]
    V = (Z==0)
    assert N==256

    def f(A, C):
        return V[0,A]*Z[0,C]+Z[1,A]*V[1,C]

    x, y = np.indices((N,N)).reshape(2,-1)
    fees = f(x,y)
    assert np.all(fees[x==y]==0)
    assert set(fees)=={-2,-1,0,1,2}
    total = lengths[B].sum(axis=0)
    lens = total[x]+total[y]
    coeff = np.bincount(lens+2*fees,minlength=37)-np.bincount(lens,minlength=37)
    X = sp.symbols("p")
    assert sp.rem(sum(int(t)*X**i for i,t in enumerate(coeff)),X**2+X-1,X)==0
    assert np.count_nonzero(fees)>0
    # Active to waiting. The removed diagonal always had fee zero.
    # Both fully available to joint cuts have the same sum over all pairs.
    kept, deltas = [],[]
    mu = p**(total[x]+total[y])
    for order in orders:
        sigma = np.empty(4,dtype=int)
        sigma[list(order)] = np.roll(order,-1)
        direct = np.ravel_multi_index(B[np.argsort(sigma)],(4,)*4)
        k = np.count_nonzero(direct==np.arange(N))
        assert k==4 and np.all(total[direct]==total)
        joint = np.zeros(5,dtype=int)
        for moved in (direct,np.argsort(direct)):
            # Check the entire open passage, including when either
            # endpoint is on a full cut. No unavailable flag enters f.
            b = x
            before = np.zeros_like(b)
            gross = np.zeros_like(b)
            for step in range(1,5):
                b = moved[b]
                after = f(b,y) if step<4 else np.zeros_like(b)
                price = 4+after-before
                assert price.min()>=0
                gross += price
                assert np.all(gross[after==0]==4*step)
                assert abs(np.sum(mu*(p**(2*after)-1)))<1.e-12
                before = after
            assert np.all(gross==16)
            vals = f(moved,np.arange(N))
            joint += np.bincount(2+vals, minlength=5)
            assert np.all(vals[moved==np.arange(N)]==0)
        kept.append(joint)
        deltas.append(joint-[0,0,2*k,0,0])
    change = kept[0]-kept[1]
    assert np.array_equal(16*change,N*np.array([1,-2,2,-2,1]))
    assert np.array_equal(change,deltas[0]-deltas[1])
    js = -np.log1p(-z*p**np.arange(4,13,2))
    C = (change@js)/N
    assert C>3*z*p**8/16 and C>3*js[2]/16
    print("Two local endpoints, 65536 pairs; two orders, both passes",
          change.tolist(),"C %.12g, C/j(p^8) %.12g"%(C,C/js[2]),flush=True)


def paired_marginals(v, orders):
    """Same two places and the same rule on both. Preserve each received
    list law separately. Compute by exact multiplicities on the two cuts.
    """
    p, z = v.p, v.z
    # AA=0, AB=1, BA=2, BB=3. Index the types lexicographically,
    # so swapping the two live words cannot change the type.
    words = np.indices((4,)*5).reshape(5,-1).T
    width = len(words)
    lengths = np.array([2,3,3,4])[words].sum(axis=1)
    def classify(w):
        types = np.array([0,1,1,2])[w]
        tags = np.full(len(w),8)
        for length, number, start in [(14,8,0),(15,4,4)]:
            two = (types==2).sum(axis=1)==2
            idx = two & (np.array([2,3,4])[types].sum(axis=1)==length)
            for i, pattern in enumerate(np.unique(types[idx],axis=0)[:number]):
                tags[np.all(types==pattern,axis=1)] = start+(i//2 if length==14 else i)
        return tags
    tag = classify(words)
    sizes = np.bincount(tag)
    assert np.array_equal(sizes,[2]*8+[1008])
    for j in range(5):
        flipped = words.copy()
        flipped[:,j] = np.array([0,2,1,3])[words[:,j]]
        assert np.array_equal(classify(flipped),tag)
    H = np.zeros((9,9),int)
    for i in range(4):
        H[i,(i+1)%4] = H[i,(i-1)%4] = H[i,i+4] = H[i+4,i] = 1
        H[i+4,4+(i^1)] = 1
        H[i,i^2] = H[4+i,4+(i^2)] = -1
    assert np.array_equal(H,H.T) and np.all(H.diagonal()==0)
    assert not np.any(H[8]) and np.any(H)
    # Exact golden polynomials for all rows, including the compensating
    # weights on the unissued names. Columns coincide by symmetry.
    X = sp.symbols("p")
    old = np.bincount(lengths,minlength=23)
    for row in H:
        change = np.bincount(lengths+2*row[tag],minlength=23)-old
        assert sp.rem(sum(int(n)*X**i for i,n in enumerate(change)),X*X+X-1,X)==0
    table = H[tag[:,None],tag]
    joint = p**(lengths[:,None]+lengths+2*table)
    for axis in (0,1):
        assert np.max(np.abs(joint.sum(axis=axis)/p**lengths-1))<1.e-12
    assert not np.all(table==0)
    # Compress 1024^4 choices of the second list to 9^4 signatures.
    # Each gate preserves the signatures; only the wiring changes.
    B = np.indices((9,)*4).reshape(4,-1)
    mult = sizes[B].prod(axis=0,dtype=np.int64)
    N = width**4
    assert mult.sum()==N
    totals = []
    for order in orders:
        sigma = np.empty(4,dtype=int)
        sigma[list(order)] = np.roll(order,-1)
        hist = np.zeros(5,dtype=np.int64)
        for indices in (np.argsort(sigma),sigma):
            L = B[indices]
            f = H[L[0],B[0]]+H[L[1],B[1]]
            assert np.all(f[np.all(L==B,axis=0)]==0)
            np.add.at(hist,2+f,mult)
        assert hist.sum()==2*N
        totals.append(hist)
    change = totals[0]-totals[1]
    # Independent calculation from the variance of the row polynomials.
    g = np.array([np.bincount(1+row[tag],minlength=3) for row in H])
    mean = sizes@g
    variance = width*sum(n*np.convolve(row,row) for n,row in zip(sizes,g))-np.convolve(mean,mean)
    assert np.array_equal(change,2*variance)
    js = -np.log1p(-z*p**np.arange(4,13,2))
    ratio = (change@js)/(N*js[2])
    assert ratio>32*(2/width)**4*(1-p**2)**2>0
    print("Same raw marginals, %d choices, two orders, both passes"%N,
          change.tolist(),"C'/j(p^8) %.12g"%ratio,flush=True)


def occupied_handoff(v):
    """Single-contact capacity, all inputs to the four old Q8 commands,
    and the sharp distinction between a handoff and a full product."""
    # All integer exponents below multiply p in the amplitude. At the
    # boundary of the dimension inequality different scales are possible
    # for any split of the excess input and the changed part of the gate.
    d = 16
    for extra in range(d+1):
        old = np.r_[np.zeros(d,int),np.ones(extra,int)]
        new = np.r_[np.zeros(extra,int),np.ones(d,int)]
        r = np.count_nonzero(new-old)
        assert (d+extra)+r==2*d
        assert np.all(old[:d]==0) and np.all(new[-d:]==1)

    action = v.issued.matrix("XXX")
    ops = np.array([action[i,s] for (i,s) in ((0,1),(0,-1),(2,1),(2,-1))],int)
    assert np.all(np.sort(ops,axis=1)==np.arange(d))
    price = np.zeros(d,dtype=int)
    price[0] = 1
    # Present every old name independently in every occupied position.
    # The second list is untouched and repeats each column d**4 times.
    inputs = np.indices((d,)*4,dtype=int).reshape(4,-1)
    width = inputs.shape[1]
    counts, permutations, charges, tours = [],[],[],[]
    orders = ((0,1,2,3),(0,2,1,3))
    for order in orders:
        dest = np.array([ops[j,inputs[i]] for i,j in enumerate(order)])
        fee = 1+price[inputs]-price[dest]
        assert fee.min()==0 and fee.max()==2
        out = np.roll(dest,1,axis=0)
        perm = np.ravel_multi_index(out,(d,)*4)
        assert np.array_equal(np.sort(perm),np.arange(width))
        # A deliberately biased payment, without end corrections.
        unbalanced = (fee+((dest==1) & (np.arange(4)[:,None]==1))).sum(axis=0)
        assert np.ptp(unbalanced)>0
        charges.append(unbalanced)
        # Keep the paid senders and receivers too. Every excess is
        # nonnegative. At this cut the complete bill is a scalar.
        actual = 4-price[inputs].sum(axis=0)+fee.sum(axis=0)+price[out].sum(axis=0)
        assert np.all(actual==8)
        cycle = np.arange(d)
        for i in order:
            cycle = ops[i,cycle]
        turns = np.count_nonzero(cycle==np.arange(d))
        assert turns==np.count_nonzero(perm==np.arange(width))
        tours.append(cycle)
        counts.append(turns)
        permutations.append(perm)
    assert counts==[16,0]
    local_endpoints(v, orders)
    paired_marginals(v, orders)
    assert charges[0].sum()==charges[1].sum() and np.any(charges[0]!=charges[1])
    assert np.all(tours[0]!=tours[1])
    assert np.array_equal(tours[1][tours[1]],tours[0])
    # One column comparison can change everywhere, while its difference
    # annihilates the uniform sum on the occupied inputs.
    assert np.all(permutations[0]!=permutations[1])
    assert np.all(np.bincount(permutations[0])==np.bincount(permutations[1]))
    # Equal products at two successive stages do not fix the archive.
    # Compare (1,p^4) with (p^2,p^2) in mass, keeping all other slots.
    p = (sp.sqrt(5)-1)/2
    z = sp.Rational(1,2**20)
    advantage = (1-z*p**2)**2-(1-z)*(1-z*p**4)
    assert sp.simplify(advantage-z*(1-p**2)**2)==0 and advantage>0
    print("Full charged Q8 handoff",width,"fixed names",counts,
          "cost changes before restoring ends",np.count_nonzero(charges[0]!=charges[1]),
          "17 sharp capacity splits",flush=True)


def revised_clock(c, markers, rev="fd133d59d829abef4c693de721bfb53c48016a6e",
                  expected="15f4dd3ede4a050c91a8187c21df931b7a3933645698066977f97b935a15b3ed"):
    """Revise only the counter (the ten original imports are byte-identical)."""
    from importlib.util import module_from_spec, spec_from_file_location

    p = stage(Path(c.__file__).parents[1], rev, expected, "dial.py")
    digest = sha256(p.read_bytes()).hexdigest()
    assert digest == expected
    print("Dial",rev,digest,flush=True)
    spec = spec_from_file_location("revised_clock",p)
    dial = module_from_spec(spec)
    spec.loader.exec_module(dial)
    assert dial.literal_retention() == markers
    return dial


def association(dial, markers):
    """Same receipts paired by actual trial vs independent trials, Sk43f-x."""
    from collections import Counter
    from fractions import Fraction as Q
    from itertools import product

    # At fixed f=c=1, rehearse the complete return and the reversible
    # conversion of the sign for every table on four old numbers.
    bits=(0,1)
    tests=0
    for signs in product(bits,repeat=8):
        for tau in bits:
            joint,blind=Counter(),Counter()
            for rank,b,z,sigma in product(range(4),bits,bits,bits):
                d = 1 if signs[4*sigma+rank] else -1
                after = b ^ int(d == 1) ^ 1
                end = z ^ tau ^ sigma
                R,S = int(end==z),int(b==after)
                assert end^sigma^tau==z and after^int(d==1)^1==b
                assert S == signs[4*sigma+rank]
                assert (S ^ ((1-R) & (signs[rank]^signs[rank+4]))) == signs[4*tau+rank]
                joint[R,S]+=1
                blind[R,after]+=1
            length=sum(joint.values())
            assert set(blind.values())=={length//4} and len(blind)==4
            law={(r,s):Q(joint[r,s],length) for r,s in product(bits,repeat=2)}
            mu={s:law[0,s]+law[1,s] for s in bits}
            defect=sum((law[r,s]-mu[s]/2)**2 for r,s in law)
            delta=Q(sum(signs[:4])-sum(signs[4:]),4)
            same=sum((2*r-1)*(2*s-1)*law[r,s] for r,s in law)
            assert same == (-1)**tau*delta and 4*defect==same**2
            assert sum((2*r-1)*(2*s-1)*mu[s]/2 for r,s in law)==0
            def agree(joint_law):
                return sum((2*r-1)*(2*s-1)*(2*u-1)*(2*v-1)*p*q
                           for (r,s),p in joint_law.items()
                           for (u,v),q in joint_law.items())
            assert agree(law) == delta**2
            assert agree({(r,s):mu[s]/2 for r,s in law}) == 0
            tests+=1
    print("All four-place tables, both actual orders, exact masked and unmasked tests",tests)

    # Product affinity between an answer and its reversal. Evaluate the
    # exponent after integer subtraction, never as 1 - a rounded probability.
    print("n   centre    missed   max |d|     L*|bias|    log affinity  L^2 mean bias^2")
    for n in (64,256,1024):
        m,t=n**6,n**12*math.isqrt(n)
        nd=(n//16)**4
        L=16*t
        G=192*3*L**3*nd             # divide both counts by the common q D2
        gain=32*(2*t)**4//n**8
        D=1179648*nd*n**8
        assert D*gain == 16*G*L

        def affine(x):
            v=[0]*74
            for k in (0,5,10,15,64,65):
                v[k]=m
            v[64]+=x[0]*n**5//8
            return tuple(v)

        for label,base in [("affine",affine)]+[
                (name,dial.material_wave(n,[Q(1,5),-Q(1,7)],(0,0,0),vac))
                for name,vac in (("two",False),("removed",True))]:
            counts=dial.issued_differences(n,base,markers,widths=(m,t))
            assert len(counts)==74 and all(len(x)==2 for x in counts)
            missed=set()
            energy=Q(0)
            signed=[]
            extra=0
            peak=Q(0)
            for i,row in enumerate(counts):
                for side,shift in enumerate(row):
                    assert isinstance(shift,int) and shift%16==0
                    d=Q((-1)**side*shift,gain)
                    tau=1-side
                    bias=Q(-shift//16,L*G)
                    assert bias*D==(-1)**tau*d
                    assert (abs(shift)+16*G-1)//(16*G)==math.ceil(L*abs(bias))
                    extra = max(extra,max(0,abs(shift)//16-G))
                    if L*abs(bias)>1:
                        missed.add(i)
                    peak=max(peak,abs(bias))
                    energy+=bias**2
                    signed.append(bias)
            assert missed=={"affine":{66},"two":set(),"removed":{1,5}}[label]
            if label=="affine":
                assert peak*D==Q(3,16) and L*peak==Q(math.isqrt(n),6)
                assert L*L*energy/148==Q(n,36*74)
                assert sum(signed)==0 and energy>0  # erasing the side first loses everything
                assert Q(extra,G)==Q(math.isqrt(n),6)-1
            assert Q(extra,G)==max(0,L*peak-1)
            assert (extra==0)==(label=="two")
            print("Late old bit: min extra pairs in units of G",n,label,Q(extra,G))
            exponent=math.comb(L,2)*math.log1p(-float(peak**2))
            x=float(Q(math.comb(L,2))*peak**2)
            assert -1.00000000001*x <= exponent <= -.99999999999*x
            print("%4d %8s %7s  %.10g  %.10g  %.10g  %.10g" %
                  (n,label,sorted(missed),peak*D,L*peak,exponent,L*L*energy/148),flush=True)


def instrument_on_word(V,active,blocks,H,fees,p,Z):
    """The observer keeps a qubit. Count every first report, even waiting.
    After it, change a later test according to that report. Use the
    actual signed open rows twice: paid as-is, and in operational norm.
    """
    assert np.diff(V.indptr)[2:].min()==np.diff(V.indptr)[2:].max()==1
    assert max(abs(H[:2]-Z))<1.e-12
    # The same preparation on the two branches; the reference is
    # entangled with the origin. No charge for an extra command is
    # inferred here: these are effects on a given paid response.
    initial = np.diag([math.sqrt(p),1j*p])@np.array([[1,1j],[1j,1]])/math.sqrt(2)
    assert np.max(abs(initial@initial.conj().T-np.diag([p,p*p])))<1.e-13
    assert abs(np.linalg.norm(initial)-1)<1.e-12
    # A measured subspace can have more than one supported answer.
    # The control on the reference is coherent inside such a subspace.
    paths = [((),initial,initial)]
    prior = 0
    early = None
    for t,block in enumerate(blocks,1):
        assert block[-1]-block[0]+1==len(block)
        local = V.indices[block-2]-prior
        paid = V.data[block-2]*p**fees[block]
        canonical = paid*np.sqrt(H[block]/H[V.indices[block-2]])
        assert max(abs(canonical-V.data[block-2]))<2.e-12
        h = np.sqrt(H[block]/Z)
        next_paths = []
        for report,raw,op in paths:
            m = paid[:,None]*raw[local]
            u = canonical[:,None]*op[local]
            assert np.max(abs(m*h[:,None]-u))<2.e-12
            assert abs(np.sum(abs(u)**2)-np.sum(abs(op)**2))<1.e-11
            if t==1:
                assert np.array_equal(active[block],[True,True,False])
                prompt = active[block]
                # Compare the calendar answer with a direct prefix
                # normalization of exactly these columns.
                early = np.sum(abs(m[~prompt])**2)/np.sum(abs(m)**2)
                assert abs(np.sum(abs(u[~prompt])**2)-p**4)<1.e-12
                for late in (0,1):
                    mask = (prompt!=late)[:,None]
                    next_paths.append(((late,),m*mask,u*mask))
            elif t==len(blocks)-2:
                # Later choice conditional on the actual old report.
                # Two complex diagonal blocks, both outcomes retained.
                tag = np.where(active[block],1.0,0.0)[:,None]
                b = p*(tag if report[0] else 1-tag)
                for result,k in enumerate((np.sqrt(b),1j*np.sqrt(1-b))):
                    next_paths.append((report+(result,),m*k,u*k))
            elif t==len(blocks)-1:
                # Analyze the independent reference in one of two
                # bases. The second one tests a cross term.
                W = np.array([[1,1j],[1j,1]])/math.sqrt(2) if report[1] else np.eye(2)
                for i in range(2):
                    def measured(v):
                        return v[:,:1]*W[0,i]+v[:,1:]*W[1,i]
                    next_paths.append((report+(i,),measured(m),measured(u)))
            else:
                next_paths.append((report,m,u))
        prior = block[0]
        paths = next_paths
        assert abs(sum(np.sum(abs(u)**2) for _,_,u in paths)-1)<1.e-11
    assert len(paths)==8
    for _,m,u in paths:
        assert np.max(abs(m/math.sqrt(Z)-u))<2.e-11
    mass = sum(np.sum(abs(m)**2) for (i,_,_),m,_ in paths if i)
    assert abs(mass/Z-p**4)<1.e-11
    return early


def local_pair_reply(p):
    """A joint equality effect and a locally stored verdict on BA,BB.
    Test actual origin probabilities, retaining all four pair labels.
    The general unitary case is proved by the two extremal eigenspaces.
    """
    from itertools import permutations
    # Weight of BB relative to BA in the paid suffix of (3,5,5).
    n = np.array([0,1,1,2])
    target = np.array([p*p,p**3,p**3,p**4])
    assert abs(sum(target)-1)<1.e-13
    equal = np.array([1,0,0,1])
    passed = []
    for q in (1.,p*p):
        S = q**n
        initial = target/S
        # The joint test writes nothing into either name and can be
        # read again from both. Its two Kraus blocks are complementary.
        assert np.max(abs(sum(initial*r*S for r in (equal,1-equal))-target))<1.e-13
        total,good,fixed,undo,reverse = 0,0,0,0,0
        for y in permutations(range(4)):
            out = np.array(y)
            # Either output on the first slot is accepted for equality.
            if not (np.array_equal(out//2,equal) or np.array_equal(out//2,1-equal)):
                continue
            total += 1
            # A shared charge drops out; the supplied old pair must
            # still have its original law when the answer is read.
            weights = initial*S[out]
            good += int(max(abs(weights/weights.sum()-target))<1.e-12)
            # If charges can depend on both ends, the same old law is
            # possible even with this stored answer. The difference
            # n(in)-n(out) is an integer. Bound the total below by 0.
            drop = n-n[out]
            powers = 2+drop if q<1 else np.full(4,2)
            assert min(powers)>=0
            compensated = weights*p**(2*powers)
            fixed += int(max(abs(compensated/compensated.sum()-target))<1.e-12)
            # Ordinary undo versus reciprocal payment. In the
            # second, return through the same amplitudes transposed.
            back = 4-powers
            assert min(back)>=0
            undo += int(max(abs(compensated*p**(2*back)*S/S[out]/p**8-target))<1.e-12)
            returned = initial*p**(4*powers)*S
            reverse += int(max(abs(returned/returned.sum()-target))<1.e-12)
        assert undo==8 and reverse==good
        passed.append((total,good,fixed))
    assert passed==[(8,8,8),(8,0,8)]
    print("Two BA/BB registers, local answer: layouts, constant and adjusted charges",passed,flush=True)



def causal_exposure(p, depth, mu, parent, fees, V, active):
    """One raw, positive open history through the last g. Charge each
    edge once, including the attempted transfer to the waiting child.
    Recover all pre-g probabilities from the paid suffix independently.
    """
    L = int(depth[-1])
    edges = np.arange(2,len(mu))
    assert len(fees)==len(mu) and np.all(fees>=0)
    issued = depth==L
    assert issued.sum()==4097
    q = np.zeros(len(mu))
    q[edges] = (mu[edges]/mu[parent[edges]])*p**(2*fees[edges])
    H, raw = issued.astype(float),np.zeros(len(mu))
    raw[:2] = mu[:2]
    blocks = [np.flatnonzero(depth==t) for t in range(1,L+1)]
    for b in blocks:
        raw[b] = raw[parent[b]]*q[b]
    for b in reversed(blocks):
        np.add.at(H,parent[b],q[b]*H[b])
    assert np.all(H>0)
    Z = raw[issued].sum()
    assert np.max(abs(raw*H/(Z*mu)-1))<2.e-12
    K = q[edges]*H[edges]/H[parent[edges]]
    assert np.max(abs(K-mu[edges]/mu[parent[edges]]))<2.e-12
    # Never use the late choice to calculate the next-letter law.
    assert np.max(np.minimum.reduce([abs(K-x) for x in (1.,p,p*p)]))<2.e-12
    a,b,h = raw[blocks[0]]
    # Select the earlier A at each date, all B at the actual last g.
    old_b = np.flatnonzero(issued)[1:]
    for block in blocks:
        S = np.r_[block[0],old_b]
        delivered = raw[S]/raw[S].sum()
        observed = raw[S]*H[S]/Z
        assert abs(observed.sum()-1)<2.e-12 and abs(observed[0]-p)<2.e-12
        assert (np.max(abs(delivered-observed))<2.e-12)==(abs(H[block[0]]-1)<2.e-12)
    r = p**4*Z/(a+b+p**4*Z)
    gap = (a+b+h)/Z-1
    assert gap>=-2.e-12
    assert (gap<2.e-12)==(np.max(abs(H[edges]-1))<2.e-12)
    assert (gap<2.e-12)==(r>=p**4-2.e-12 and h<=p*b+2.e-12)
    instant = instrument_on_word(V,active,blocks,H,fees,p,Z)
    assert abs(instant-h/(a+b+h))<2.e-12
    if H[blocks[0]][2]<H[blocks[0]][1]-1.e-10:
        assert abs(instant-p**2/(1+p**3))<2.e-12
        print("Same adaptive instrument, paid suffix vs raw delay at first clock",
              round(p**4,12),round(instant,12),flush=True)
    else:
        assert abs(instant-p**4)<2.e-12
    # Read only A at each calendar cut, once from each side. On
    # the right the original law of the occupied register, not the
    # biased raw prefix, is used. The terminal exchange is in H.
    loss = []
    for block in blocks:
        mass = mu[block]
        before = raw[block]/mass
        after = H[block]
        ratio = before/before[0]
        assert max(abs(ratio*after/after[0]-1))<2.e-12
        left = raw[block[0]]/raw[block].sum()
        right = mass[0]*after[0]/np.sum(mass*after)
        defect = np.dot(mass,(ratio-1)**2/ratio)
        assert abs(p/left+p/right-2-defect)<3.e-12
        assert (defect<1.e-12)==(max(abs(ratio-1))<1.e-11)
        assert left*right<p*p+2.e-12
        loss.append(defect)
    assert abs(gap+1-p**4*(1-r)/(r*(1-instant)))<3.e-12
    assert (gap<2.e-12)==(instant<=p**4+1.e-12 and r>=p**4-1.e-12)
    assert (max(loss)<1.e-12)==all(max(abs(fees[b]-fees[b[0]]))==0 for b in blocks)

    return H,gap,r


def hidden_bill(v, V, P, U, depth, mu, active, parent, turn):
    """Compare the entire series of P returns, then the actual Q determinant.
    On this small clock a letter of E is one pair, so take two positions
    of the *unchanged* list. The sector calculation below uses the two
    specified pairs within a complete letter of the full word.
    """
    from scipy import sparse
    p, z = v.p, v.z
    n, L = U.shape[0], int(depth[-1])
    Q = sparse.eye(n, format="csr")-P

    def norm(X):
        return np.max(np.abs(X.data), initial=0.)

    def diag(x):
        return sparse.diags(x, format="csr")

    def j(t):
        return -np.log1p(-z*t)

    def feedback(T):
        F = Q@T@P
        gram = F@F.T
        assert norm(gram-diag(gram.diagonal())) < 1.e-12
        return 33*j(gram.diagonal()).sum()

    first = np.unique(depth, return_index=True)[1]
    work = np.flatnonzero(np.bincount(depth[~active], minlength=L+1)==64*63)
    assert work.tolist()==[17,18,20,21]
    paid = np.union1d(work-1, work)
    base = 2*np.isin(depth[:n], paid)
    total = 2*np.r_[0, np.cumsum(np.isin(np.arange(L), paid))]
    T0 = U@diag(p**base)
    J0 = feedback(T0)
    # A global raw call across the paid segment would see the loss.
    mixed = p/(p+(1-p)*p**(2*total[-1]))
    assert mixed > .99 and total[-1]==12

    def closed_code(fees, gross, calibrated):
        # All open edges up to and including g, before R. A leaf of
        # gross cost 1+k has excess p**k. Descendant masses already
        # add to their actual parent, even at a birth.
        rows = depth[2:]-1
        zt = np.bincount(rows,weights=mu[2:]*p**fees[parent[2:]])
        at = p**fees[first[:-1]]
        assert len(zt)==L and min(zt)>0 and max(zt)<1+1.e-12
        final = (depth==L)
        raw = mu[final]*p**(2*gross[final])
        assert np.max(abs(raw/raw.sum()/mu[final]-1))<1.e-12
        assert abs(raw.sum()/np.prod(at)**2-1)<1.e-12
        # The normalized gross code, as opposed to the squared transfer.
        log_density = np.log(p)*fees[parent[2:]]-np.log(zt[rows])
        div = -np.bincount(rows,weights=mu[2:]*log_density)
        cap = np.log(zt/at)
        assert min(div)>-1.e-12 and abs(sum(cap)-sum(div))<1.e-11
        if calibrated:
            assert max(abs(cap))<1.e-12 and max(abs(log_density))<1.e-12
            assert np.prod(at)<1
        else:
            assert min(cap)<-1.e-4 and max(cap)>1.e-4 and sum(cap)>1.e-4
        return np.prod(zt/at)

    def paid_ports(tariff, fix, swap):
        """Use a third retained pair for the invalid marker of (108).
        At a hidden port test BOTH tariffs on noncommuting comparisons.
        The extra probe is charged only in the comparison, never inserted
        into the price of the unmodified clock.
        """
        b = np.arange(64)
        guard = np.isin(b%4, [1,2])
        g = tariff*guard
        assert not np.any(g[(b%4)==0]) and set(g)=={-1,0,1}
        live = np.array([21,42])
        assert np.array_equal(g[live],tariff[live]) and set(g[live])=={0,1}
        f = np.zeros(len(depth),dtype=int)
        for t in work:
            pos = first[t]+1+np.arange(64**2)
            f[pos] = g[np.arange(64**2)%64]*(~active[pos])
        D = p**f
        assert np.max(abs(np.bincount(depth,weights=mu*D**2)-1))<1.e-11
        paid = diag(D[:n])@T0@diag(1/D[:n])
        u,w = U.nonzero()
        fees = base[w]+f[u]-f[w]
        assert np.min(fees)>=0
        assert norm(paid@diag(D[:n])-diag(D[:n])@T0)<1.e-13
        assert norm(P@(paid-T0)@P)<1.e-13 and norm(Q@(paid-T0)@P)>.1
        diff = j(p**(4+2*g))-j(p**4)
        delta = feedback(paid)-J0
        assert abs(delta-33*(2*63*diff.sum()+2*(diff.sum()-diff[fix].sum())))<3.e-13

        def block(M,i):
            return M[first[i+1]:first[i+2],first[i]:first[i+1]]
        def section(M,ids):
            incoming = block(M,16)[ids,:]
            outgoing = (block(M,18)@block(M,17))[:,ids]
            # Compare the same matrix entries in the two runs.
            return incoming[:,sorted(incoming.indices)].toarray(),outgoing[sorted(outgoing.nonzero()[0]),:].toarray()

        # Entire passage from P to P, from full 16 through 17 and 18
        # to full 19. Select four orthogonal inputs, using the actual
        # signed incoming and outgoing gates on their old names.
        assert active[first[16]:first[17]].all() and active[first[19]:first[20]].all()
        cut = np.arange(first[17],first[18])
        ids = np.array([0]+[np.flatnonzero((f[cut]==h)&(~active[cut]))[0] for h in (-1,0,1)])
        d = D[cut[ids]]
        a,c = section(T0,ids)
        b,e = section(paid,ids)
        assert np.max(abs(b-d[:,None]*a))<1.e-13
        assert np.max(abs(c-e*d))<1.e-13
        G = np.array([[math.sqrt(p),-p],[p,math.sqrt(p)]])
        W = np.kron(G,G)
        def at_port(k):
            return d[:,None]*k/d
        assert np.linalg.norm(at_port(W)-W)>.1
        assert np.linalg.norm(at_port(W.T)-at_port(W).T)>.1
        opaque = 0.
        branches = 0
        for i in (0,1):
            for j0 in (0,1):
                complete = np.zeros((4,4))
                for r in (0,1):
                    k = np.diag(np.arange(4)%2==r)@(W if i else W.T)
                    # The second choice may depend on the actual first bit.
                    for s0 in (0,1):
                        l = np.diag(np.arange(4)//2==s0)@(W if j0^r else W.T)
                        kr,lr = p**2*k,p**2*l
                        assert max(np.linalg.norm(at_port(R),2) for R in (kr,lr))<=1+1.e-12
                        old = c@lr@kr@a
                        new = e@at_port(lr)@at_port(kr)@b
                        assert np.linalg.norm(old-new)<1.e-14
                        opaque = max(opaque,np.linalg.norm(old-e@lr@kr@b))
                        full = old/p**10
                        complete += full.T@full
                        branches += 1
                assert np.linalg.norm(complete-np.eye(4))<1.e-12
        assert opaque>1.e-4 and branches==16
        # #461, (24): the two A readers have independent trigger times.
        # Compare counting at g with charging the pair when it is ready.
        Z = p**(2*total[-1])
        arms = np.array([.73,.47])[:,None]*np.array([.41,.37])
        early = arms*p/(1-p)
        collected = early.copy()
        early[0,0] /= Z
        def cross(o):
            prob = o/(1+o)
            odds = prob/(1-prob)
            return odds[0,1]*odds[1,0]/(odds[0,0]*odds[1,1])
        assert abs(cross(collected)-1)<1.e-13
        assert abs(cross(early)/Z-1)<1.e-9
        print("Paid probes on one clock",turn,int(swap),branches,
              "raw fixed-port gap %.9g, determinant shift %.12g, origin ratios 1 vs %.12g" %
              (opaque,delta,cross(early)),flush=True)


    closed_code(base,total[depth],True)
    for swap in (False, True):
        f = np.zeros(len(depth), dtype=int)
        ys = np.arange(64)
        b0, b1 = ys//16, ys//4%4
        if swap:
            b0 = np.array([0,2,1,3])[b0]
        X = (b0%2==0)&np.isin(b1, [1,2])
        Y = (b0%2==1)&(b1==3*(b0//2))
        tariff = X.astype(int)-Y.astype(int)
        assert (X.sum(), Y.sum())==(16,8)
        for t in work:
            pos = first[t]+1+np.arange(64**2)
            f[pos] = tariff[np.arange(64**2)%64]*(~active[pos])
        assert not np.any(f[active])
        credit = p**f
        assert np.max(abs(np.bincount(depth, weights=mu*credit**2)-1)) < 1.e-11
        assert np.max(abs(np.bincount(depth, weights=mu*(~active)*(credit**2-1)))) < 1.e-12
        for t in work:
            take = (depth==t)&(f==1)
            assert mu[take].sum()>0 and not active[take].any()
            assert abs(np.dot(mu[take], credit[take]**2)/mu[take].sum()-p*p)<1.e-12
        T = diag(credit[:n])@T0@diag(1/credit[:n])
        r, c = U.nonzero()
        extra = base[c]+f[r]-f[c]
        assert set(extra)=={0,1,2,3}
        prices = np.full(n, -1)
        prices[c] = extra
        assert np.all(prices>=0) and np.all(prices[c]==extra)
        assert norm(T-U@diag(p**prices)) < 1.e-12
        assert norm(T.T@T-diag(p**(2*prices))) < 1.e-12
        # Open before R. All individual P receipts, with their own times,
        # have the same accumulated gross debit as under T0.
        accumulated = total[depth]+f
        assert np.array_equal(accumulated[2:]-accumulated[parent[2:]], prices[parent[2:]])
        assert np.array_equal(accumulated[active], total[depth[active]])
        H,gap,ratio_late = causal_exposure(p,depth,mu,parent,np.r_[0,0,prices[parent[2:]]],V,active)
        assert np.max(abs(H*p**(2*f)/p**(2*(total[-1]-total[depth]))-1))<2.e-12
        assert gap>0 and ratio_late<p**4
        capacity = closed_code(prices,accumulated,False)
        # Every coefficient on the full clock, including the passive R.
        R, R0 = T@P, T0@P
        for step in range(1,L+1):
            assert norm(P@(R-R0)) < 1.e-12
            R, R0 = T@(Q@R), T0@(Q@R0)
            if not R.nnz and not R0.nnz:
                break
        assert not R.nnz and not R0.nnz
        J = feedback(T)
        # Fixed lists are constant along the first two identity gates.
        fix = np.array([0,21,42,63]) if turn==0 else np.array([0,63])
        paid_ports(tariff,fix,swap)
        d = j(p**(2*(2+tariff)))-j(p**4)
        predicted = 33*(2*63*d.sum()+2*(d.sum()-d[fix].sum()))
        assert abs(J-J0-predicted)<2.e-13
        # Now require the BACKWARD step to be the actual adjoint
        # of the paid forward step. This reverses the sign of f on
        # the second pass. It no longer preserves the total Q mass
        # at both dates, although the full chronological law agrees.
        both = f.copy()
        both[depth>19] *= -1
        D = p**both
        dual = diag(D[:n])@T0@diag(1/D[:n])
        dual_prices = np.full(n, -1)
        dual_prices[c] = base[c]+both[r]-both[c]
        assert np.all(dual_prices>=0)
        assert norm(dual-U@diag(p**dual_prices))<2.e-12
        before = np.bincount(depth,weights=mu*D**2)
        defects = []
        for i in range(3):
            a,b = 16+i,21-i
            fw = dual[first[a+1]:first[a+2],first[a]:first[a+1]]
            bw = dual[first[b+1]:first[b+2],first[b]:first[b+1]]
            assert norm(fw.T-bw)<2.e-12
            assert before[a]*before[b+1]>=1-2.e-12
            mm = depth==a
            defect = np.sum(mu[mm]*(D[mm]-1/D[mm])**2)
            assert abs(before[a]+before[b+1]-2-defect)<2.e-12
            defects.append(defect)
        assert abs(defects[0])<1.e-12 and min(defects[1:])>1.e-3
        causal_exposure(p,depth,mu,parent,np.r_[0,0,dual_prices[parent[2:]]],V,active)
        half = (j(p**(4+2*tariff))+j(p**(4-2*tariff)))/2-j(p**4)
        predicted2 = 33*(2*63*half.sum()+2*(half.sum()-half[fix].sum()))
        observed2 = feedback(dual)-J0
        assert abs(observed2-predicted2)<3.e-13 and observed2>0
        # Same two measured fields as in the linear FLRW solution.
        w0,w1 = j(p**4),(j(p**6)+j(p**2))/2
        delta = (w1-w0)/(w0+w1)
        assert delta>0 and abs(1/3-1.5*((1-delta)*32+(1+delta)*18)/225-7*delta/75)<1.e-14
        print("Mirror payments",turn,int(swap),"two A defect %.9f, delta J %.12g, FLRW gap %.12g" %
              (defects[1],observed2,(-1)**int(swap)*7*delta/75),flush=True)

        # A single-time parent check already sees the difference.
        dispatched = active[:n] & (depth[:n]==work[0]-1)
        ratio = prices[dispatched]-base[dispatched]
        assert set(ratio)=={-1,0,1}
        # Arbitrary changes to *input* Q alone cannot change QTP.
        # This last identity is algebraic, not an admission test.
        other = T0@diag(1+10*(~active[:n]).astype(int))
        assert norm(Q@(other-T0)@P)==0. and norm(other)>1.
        print("Hidden toll",turn,int(swap),n,"all P returns through",step,
              "mixed A %.9f, Q with X %.9f, code product %.12g, delta J %.12g" %
              (mixed,p*p,capacity,J-J0),flush=True)


def flat_interface(v, markers):
    """Charge a retained starting-address bit instead of the meter bit.
    Extract six original integer counts without changing the #334 counter.
    """
    count = count_at_base(v, markers, current=True)
    for n in (64,256,1024,4096):
        M, T = n**6, n**12*math.isqrt(n)
        flat = tuple(M*int(i in (0,5,10,15,64,65)) for i in range(74))
        assert T%M==0 and 2*T < 4*M**3-M
        rows = v.issued_differences(n,lambda _:flat,markers,widths=(M,T))
        assert len(rows)==74 and not any(x for pair in rows for x in pair)
        for sign in (-1,1):
            out = []
            for j in (-1,0,1):
                for t in (0,1):
                    def data(x):
                        row = list(flat)
                        # Common connection displacement. Both actual
                        # positive time links meet the very same vertex.
                        if x==(1-2*t, -2*j, 0, 0):
                            row[16] = row[40] = sign
                        return tuple(row)
                    value = count(n,data)*M
                    q, rem = divmod(value,(2*T)**4)
                    assert rem==0
                    out.append(q)
            assert out==[8*sign,8*sign,0,0,-8*sign,-8*sign]
            for i in (-2,-1,0,1):
                slope = sum(vv*(1 if i+j<0 else -1)
                            for vv,j in zip(out,(-1,-1,0,0,1,1)))
                assert slope==(32*sign if i in (-1,0) else 0)
        print("Flat address",n,"148 zero signs, both boosts, counts",out,
              "two layers survive",flush=True)


def signed_profiles(v, markers):
    """Both submitted challenges in #334 units, using the actual separate
    counts before either sector is charged. Indices start at zero.
    """
    from fractions import Fraction as Q
    from functools import lru_cache
    from mpmath import mp
    p = (sp.sqrt(5)-1)/2
    for t in (p,p**2):
        X, Y = 2*t**5+2*t**6, t**5+t**8
        assert sp.simplify(Y-p**2*X)==0
    lo, hi = Q(618033,10**6), Q(618034,10**6)
    assert lo+lo**2 < 1 < hi+hi**2
    z = Q(1,2**20)
    assert v.z==float(z)
    # z u <= j(u) <= z u/(1-z u), all comparisons are rational.
    lower = (lo**4-hi**6/(1-z*hi**6))/(lo**4+hi**6/(1-z*hi**6))
    upper = (hi**4/(1-z*hi**4)-lo**6)/(hi**4/(1-z*hi**4)+lo**6)
    assert Q(447,1000)<lower<upper<Q(448,1000)
    for n in (64,256,1024,4096):
        M, T, N = n**6, n**12*math.isqrt(n), (n//16)**4
        limit = Q(73728*N*n**8,T)
        gain = Q(32*(2*T)**4,n**8)
        # log(425/359)/(2p^2) < 1. This bound applies even to an
        # arbitrary change of the heat on the whole clock, not per row.
        heat = 1/(gain*33*2*z*lo**6)
        assert heat < Q(1,10**60)
        for kind in ("null","circle","line"):
            @lru_cache(None)
            def base(x):
                if kind=="null":
                    # kappa=3/16, x[1] is in half steps. l = (1,0,0,1).
                    row = [M*int(i in (0,5,10,15,64,65)) for i in range(74)]
                    d, r = divmod(3*x[1]**2*M,128*n*n)
                    assert not r
                    row[0] += d
                    row[3] += d
                    row[12] -= d
                    row[15] -= d
                    k, r = divmod(3*x[1]*M,32*n*n)
                    assert not r
                    for b in (0,1):
                        for j in (0,3):
                            i = 16+24*b+6*j
                            row[i], row[i+4] = k, -k
                    return tuple(row)
                with mp.workdps(70):
                    t = 1+mp.mpf(x[0])/(2*n)
                    s, a, w = mp.log(t), mp.root(t,3), mp.sqrt(2)/15
                    C, S = (mp.cos(s),mp.sin(s)) if kind=="circle" else (1,s)
                    phi = (w*(3*C-4*S),w*(4*C+3*S))
                    vel = (-phi[1]/t,phi[0]/t) if kind=="circle" else (-4*w/t,3*w/t)
                    row = [0]*74
                    row[0] = 1
                    for i in range(1,4):
                        row[5*i] = a
                    for b in (0,1):
                        row[64+b] = mp.exp(phi[b])
                        row[66+4*b] = 4*vel[b]
                        for i in range(1,4):
                            row[16+24*b+6*i+i-1] = a*(1/(3*t)+vel[b])/n
                    return tuple(int(mp.floor(M*y+mp.mpf('.5'))) for y in row)

            dv = v.issued_differences(n, base, markers, widths=(M,T), separate=True)
            assert len(dv)==74 and all(len(pair)==2 for pair in dv)
            rows = [[(Q(int(u))*s/gain,Q(int(w))*s/gain)
                     for (u,w),s in zip(pair,(-1,1))] for pair in dv]
            bad = [i for i,r in enumerate(rows) if max(abs(u+w) for u,w in r)>limit]
            expected = {"null":[0,3,12,15], "circle":[64,65], "line":[]}
            assert bad==expected[kind]
            assert all(min(abs(u+w) for u,w in rows[i])>limit for i in bad)
            if kind=="null":
                assert [-(u+w) for u,w in rows[0]]==[Q(3,16)*(1+Q(s,2*M)) for s in (-1,1)]
            if kind!="null":
                with mp.workdps(70):
                    A = [mp.mpf(i)/M for i in base((0,)*4)[64:66]]
                    radial = [sum(x*mp.log(x)*y.numerator/y.denominator
                                  for x,y in zip(A,r))
                              for r in zip(*[[u+w for u,w in row] for row in rows[64:66]])]
                    target = -mp.mpf(2)/3 if kind=="circle" else 0
                    assert max(abs(val-target) for val in radial)<1/n**2
            print("Signed profile",n,kind,"early bound",limit,"rejected rows",bad,
                  "W radial" if kind!="null" else "price symmetric",
                  "%.10g" % (float(sum(radial)/2) if kind!="null" else 3/16),flush=True)
            if kind!="line":
                continue
            for sign in (-1,1):
                # Compare to the SAME early count threshold. It is not
                # a stationarity theorem for the new weighted price.
                rejected = []
                for i,row in enumerate(rows):
                    for u,w in row:
                        vals = [u+w+sign*d*(u-w) for d in (lower, upper)]
                        low, high = min(vals)-heat, max(vals)+heat
                        if i==0:
                            for d, value in zip((lower, upper), vals):
                                err = abs(value-sign*d*Q(7,75))+heat
                                assert err < Q(1,n**2)
                        if high < -limit or low > limit:
                            rejected.append(i)
                        else:
                            assert -limit < low < high < limit
                assert rejected==([0,0,5,5,10,10,15,15] if n>=1024 else [])
                print("  same early answers, weighted W",sign,"over threshold",rejected,flush=True)


def price_window(v, V, markers, P, U, F, depth, mu, active, parent, turn):
    """Raw charge test on the two real orders. No synthetic closing edge."""
    from fractions import Fraction as Q
    from scipy import sparse
    n = U.shape[0]
    z = v.z
    theta = z/(1-z)
    j = -math.log1p(-z)
    L = int(depth[-1])
    stage = depth[:n]
    # All end names are retained, including A and all failures.
    prior = mu[n:]
    assert abs(prior.sum()-1)<1.e-12 and len(prior)==4097
    assert abs(prior[0]-v.p)<1.e-12
    u = (5+np.arange(len(prior))%17)/24
    a = .37
    def defect(cost, shared=False):
        # The joint receiver charges the history once, its terminal effect twice.
        vals = []
        for r in (1, 2):
            late = prior*cost*u**r
            early = late.copy()
            early[0] = prior[0]*a**r*(cost[0] if shared else 1.)
            late /= late.sum()
            early /= early.sum()
            def odds(x):
                return x[0]/x[1:].sum()
            vals.append((odds(late)/odds(early),late/late[0]*prior[0]/prior))
        x, y = vals
        measured = -(2*math.log(x[0])-math.log(y[0]))-np.dot(
            prior,2*np.log(x[1])-np.log(y[1]))
        if not shared:
            assert abs(measured+np.dot(prior,np.log(cost)))<2.e-12
        return measured

    # Tilt all gross codes on a full output. One cell gains mass,
    # while the sum of gross masses is still exactly one.
    tilt = np.ones(len(prior))
    tilt[1] = 2
    tilt /= np.dot(prior,tilt)
    assert tilt[1]>1 and defect(tilt**2)>0
    for t in (1,2,4,8):
        # Attaching any number of lossless refinements preserves the defect.
        assert abs(defect(np.full(len(prior),.8**t))+t*math.log(.8))<2.e-12
    assert abs(defect(np.full(len(prior),.8),shared=True))<2.e-12
    # Start only after the actual first transfer. Retain its three raw
    # weights separately, including the delayed BB. No shared scale.
    first = np.flatnonzero(depth==1)
    assert len(first)==3 and np.array_equal(active[first],[True,True,False])
    first_mu = mu[first]
    assert np.allclose(first_mu,v.p**np.array([1,3,4]))
    pi = np.arange(n,len(mu))
    for _ in range(L-1):
        pi = parent[pi]
    pi = np.searchsorted(first,pi)
    assert np.max(abs(np.bincount(pi,weights=prior)-first_mu))<1.e-12

    # §7.7с.2, with calls at the first birth and at the actual final
    # delivery only. pi reads the ancestor, not a final bit after g.
    p = v.p
    ba = parent[n:][pi==1]
    assert len(ba)==2048 and len(np.unique(ba))==len(ba)
    assert np.all(stage[ba]==L-1)
    mix = U[first[1:],:][:,ba].toarray()
    assert np.all(np.abs(mix[1])>0)
    assert np.max(abs(math.sqrt(p)*mix[0]+p*mix[1]))<1.e-14
    # One late bit, with NO assumption that the full matrix contracts.
    # Keep the actual A and BA/BB code lengths, including the response
    # of the very next transfer from BB and the actual last handoff g.
    def first_split(extra_bb, at_g):
        extra = np.array([2,2,extra_bb])
        length = np.array([1,3,4])+extra
        waiting = 2-extra_bb
        second = np.ones(n)
        second[first[2]] = p**waiting
        second[n-len(prior):] = p**at_g
        op = (U@sparse.diags(second)).tolil()
        for x,e in zip(first,extra):
            op[x,parent[x]] *= p**e
        op = op.tocsr()
        # Each open path carries its own fee. There is no R on an
        # exposed final measurement. Charge Rg only in the full Gram.
        fee = extra[pi]+waiting*(pi==2)+at_g
        last = prior*p**(2*fee)
        Z = last.sum()
        assert np.max(abs(last/Z/prior-1))<1.e-12
        a,b,h = first_mu*p**(2*extra)
        late = last[pi==2].sum()
        assert abs(late/Z-p**4)<1.e-12 and a>=p*Z-1.e-14
        report = late/(a+b+late)
        debit = np.zeros(len(mu),int)
        debit[first] = extra
        debit[np.flatnonzero(parent[2:]==first[2])+2] = waiting
        debit[n:] = at_g
        H,gap,r = causal_exposure(p,depth,mu,parent,debit,V,active)
        assert abs(report-r)<1.e-12
        assert np.max(abs(H[first]-p**(2*np.array([at_g,at_g,at_g+waiting]))))<1.e-12
        # Only the ordinary root B versus each actual last input B.
        # The clock with R sees the first detail. In the chronological
        # extension the two outputs occupy disjoint stages instead.
        old = parent[n:][pi>0]
        gram = (op[:,1].T@op[:,old]).toarray().ravel()
        overlap = np.sum(gram**2)
        if waiting:
            assert np.all(np.abs(gram)>1.e-14)
        else:
            assert np.max(abs(gram))<1.e-14
        assert abs(overlap-(p**9 if waiting else 0))<1.e-12
        assert (gap<1.e-12)==(report>=p**4-1.e-12 and overlap<1.e-12)
        exact_gap = p**4*(p**(-2*(waiting+at_g))-1)+(1-p**4)*(p**(-2*at_g)-1)
        assert abs(gap-exact_gap)<1.e-12
        print("Causal receipt",turn,"fees",length.tolist(),"g extra",at_g,
              "D* %.10g, squared overlap %.10g"%(gap,overlap),flush=True)
        tariff = int(length[2]-length[1])
        # Read only P at both ends. The Q parent of BBA is unique;
        # terminal columns are permitted here as columns with R.
        r1 = P@op@P
        bba, = np.flatnonzero((parent[2:]==first[2]) & active[2:])+2
        inputs = np.r_[1,old]
        hits = np.stack([r1[first[1],inputs].toarray().ravel(),
                         ((P@op)[bba,:]@(op@P-r1)[:,inputs]).toarray().ravel()])**2
        assert np.min(hits)>0
        def ratios(m):
            return m[1,0]*m[0,1:]/(m[0,0]*m[1,1:])
        C = ratios(hits)
        assert np.max(abs(C-p**(2*tariff)))<1.e-12
        distorted = hits*np.array([[.7],[.4]])*(.2+.03*(inputs%17))
        assert np.max(abs(C-ratios(distorted)))<1.e-12
        # Full raw cycle on A, including its last physical exchange.
        A = np.unique(stage,return_index=True)[1]
        assert np.all(active[A]) and np.allclose(mu[A],p)
        powerA = np.array([float(r1[k,i])**2 for i,k in zip(A,np.roll(A,-1))])
        assert np.min(powerA)>0 and abs(powerA.prod()/Z-1)<1.e-12
        restored = (p*powerA[0]+p*p*hits[0,0]*(1+C/p))/powerA.prod()-1
        assert np.max(abs(restored-gap))<1.e-12
        if not at_g:
            first_only = P@U@sparse.diags(np.r_[p*p,p*p,np.ones(n-2)])@P
            assert norm(r1-first_only)<1.e-12
        print("Two P returns",turn,"g extra",at_g,len(C),"late origins",
              "cross ratio %.10g, D* %.10g"%(C[0],restored[0]),flush=True)
        assert abs(h/b-p**(2*tariff-1))<1.e-11
        assert (h<=p*b+1.e-13)==(tariff>=1)
        cross = np.sum((op[:,1].T@op[:,ba]).data**2)
        if not at_g:
            assert abs(report-p**4)<1.e-12
            if tariff>=1:
                assert abs((a+b+h)/Z-1)<1.e-12
                assert np.array_equal(extra,[2,2,2])
                assert norm(op.T@op-sparse.diags(np.r_[p**4,p**4,np.ones(n-2)]))<1.e-12
            else:
                assert (a+b+h)/Z>1 and cross>0
                assert norm(op[:,ba].T@op[:,ba]-sparse.eye(len(ba)))<1.e-12
        else:
            assert report<p**4 and (a+b+h)/Z>1
        return round(report,10)
    def norm(M):
        return np.max(np.abs(M.data),initial=0.)
    ok = first_split(2,0)
    assert ok==first_split(1,0)
    print("First BB tariff",turn,"late bit at 6 vs 5 and 5 vs 5",ok,
          "extra at g",first_split(2,1),flush=True)

    # All three early probabilities and only the late BB probability.
    def coarse_check(start,last):
        e = first_mu*start
        e[2] = last[pi==2].sum()
        l = np.bincount(pi,weights=last)
        assert max(l[:2]-e[:2])<1.e-12
        early,late = e/e.sum(),l/l.sum()
        assert abs(early[2]-late[2]-(l[2]*(l[:2].sum()-e[:2].sum())/
                                    (l.sum()*e.sum())))<1.e-12
        return early, late[2]
    for r in (.125,.25,.5):
        early,late = coarse_check(np.ones(3),prior*(1-r))
        assert abs(late-p**4)<1.e-12
        assert abs(late-early[2]-(1-p**4)*r*p**4/(1-r*p**4))<1.e-12
    # Control: unequal first B components, then a loss only on BB.
    # Every column has norm at most one. BOTH reports agree, but the
    # complete map fails contractivity against every final BA column.
    start = np.array([.64,.64,.81])
    scales = np.ones(n)
    scales[first[2]] = math.sqrt(start[1]/start[2])
    fake = (U@sparse.diags(scales)).tolil()
    for k,row in enumerate(first):
        col = parent[row]
        fake[row,col] *= math.sqrt(start[k])
    fake = fake.tocsr()
    assert max(fake.multiply(fake).sum(axis=0).A1)<1+1.e-12
    assert np.min(abs((fake[:,1].T@fake[:,ba]).toarray()))>1.e-10
    last = prior*start[pi]*np.where(pi==2,scales[first[2]]**2,1.)
    early,late = coarse_check(start,last)
    assert np.max(abs(early-first_mu))<1.e-12 and abs(late-p**4)<1.e-12
    print("Two calls",turn,"BA witnesses",len(ba),"late BB",round(late,12),
          "one binary late report, fake column contraction rejected",flush=True)

    def after_one(start,tail):
        # Independent unknown response at each time, same complete B
        # in the mixed and late readings. Normalise each report once.
        def report(x):
            return x/x.sum()
        def odds(x):
            return x[0]/x[1:].sum()
        def ratio(x,m):
            return x/x[0]*m[0]/m
        terms = []
        for r in (1,2):
            J = report(first_mu*start*np.array([.5,.4,.9])**r)
            late = prior*start[pi]*tail*u**r
            mixed = late.copy()
            mixed[0] = prior[0]*start[0]*a**r
            Lr,Er = report(late),report(mixed)
            terms.append((odds(Lr)/odds(Er))*ratio(Lr,prior)/ratio(J,first_mu)[pi])
        recovered = terms[0]**2/terms[1]
        assert np.max(abs(recovered-tail))<2.e-12
        return -np.dot(prior,np.log(recovered))

    for start in (np.array([.81,.64,.36]),np.array([.49,.16,.81]),
                  np.array([.49,.64,.64])):
        assert abs(after_one(start,np.ones(len(prior))))<2.e-12
        assert abs(after_one(start,tilt**2)-defect(tilt**2))<2.e-12
        paid = U.tolil()
        for col in (0,1):
            for row in U[:,col].nonzero()[0]:
                paid[row,col] *= math.sqrt(start[np.searchsorted(first,row)])
        paid = paid.tocsr()
        # The complement is supplied by the real last exchange. An
        # unequal split on B creates an off-diagonal Gram block against
        # those isometric columns, so that the full T cannot be contractive.
        gram_error = (paid.T@paid-sparse.eye(n)).tocsr()
        assert np.max(abs(gram_error[2:,2:].data),initial=0.)<1.e-12
        cross = float(np.sum(gram_error[2:,1].data**2))
        expected = v.p**3*(math.sqrt(start[1])-math.sqrt(start[2]))**2
        assert abs(cross-expected)<1.e-12
        assert (cross>1.e-10)==(start[1]!=start[2])
        f = (sparse.eye(n)-P)@paid@P
        jump = np.zeros(n)
        jump[first[-1]] = v.p**2*(start[-1]-1)
        assert np.max(abs((f@f.T-F@F.T-sparse.diags(jump)).data),initial=0.)<1.e-12
    assert z*(1+math.sqrt(3*v.p**-6))**2<1
    print("After the first transfer",turn,"3 uncalibrated names, all",
          len(prior),"tails recovered, split B violates contraction, one delayed row",flush=True)
    # Find the two full -> joint contacts from the actual P and Q,
    # and the following full release, before g.
    full = [bool(np.all(active[depth==k])) for k in range(L+1)]
    width = len(prior)
    entries = [k for k in range(L-1) if full[k] and not full[k+1]
               and np.sum(stage==k)==width]
    assert len(entries)==2
    e = entries[-1]
    out = next(k for k in range(e+1,L-1) if full[k+1])
    assert not full[out]
    def gram(rate):
        return (F@sparse.diags(rate)@F.T).tocsr()
    def diag(a):
        err = a-sparse.diags(a.diagonal())
        assert np.max(np.abs(err.data),initial=0.)<1.e-12
        return a.diagonal()
    base = diag(gram(np.ones(n)))
    mass = diag(gram((stage==e).astype(float)))
    assert np.count_nonzero(mass)==4096-64
    assert np.allclose(mass[mass>0],1) and np.max(abs(diag(gram(
        (stage==out).astype(float)))))==0
    for r in (.125,.25,.5):
        g = np.ones(L)
        g[e],g[out] = 1-r,.5/(1-r)
        assert abs(np.prod(g)-.5)<1.e-15 and np.max(g)<=1
        assert abs(defect(np.full(len(prior),np.prod(g)))-math.log(2))<2.e-12
        paid = U@sparse.diags(np.sqrt(g[stage]))
        assert np.max(abs((paid.T@paid-sparse.diags(g[stage])).data),initial=0.)<1.e-12
        measured = (sparse.eye(n)-P)@paid@P
        new = diag(measured@measured.T)
        assert np.allclose(new,base-r*mass,rtol=0,atol=1.e-12)
        diff = 33*math.fsum(np.log1p(-z*new)-np.log1p(-z*base))
        assert abs(diff-33*4032*math.log1p(theta*r))<1.e-14
    print("Paid split",turn,"input, exit, rank",e,out,4032,
          "one total, three prices, hidden shared intake",flush=True)
    if turn:
        return
    # Signed price density on a regular solution. Use the same raw
    # integer calculation as the unit-step test, not a numerical derivative.
    lam = theta/(32*j)
    # Read the actual old 74-vector generated by #334. Give its function
    # a private globals dictionary so that no other test sees a new issuer.
    from types import FunctionType
    calls = []
    def record_issued(n, base, *args, **kwargs):
        rows = v.issued_differences(n,base,*args,**kwargs)
        if not calls:
            calls.append((base((0,)*4),kwargs["widths"][0],kwargs["frame_width"],rows))
        return rows
    source = v.exact_matter_counts
    FunctionType(source.__code__,dict(source.__globals__,issued_differences=record_issued))(markers)
    word,m,a,rows = calls[0]
    assert rows==[[0,0]]*74 and len(word)==74
    assert sp.Matrix(4,4,word[:16]).det()==a**4
    assert word[66]==word[67]>0 and word[70]==word[71]>0
    def square(y):
        return sum(sign*y[i]**2 for i,sign in enumerate((1,-1,-1,-1)*2))
    assert square(word[66:])==0
    hits = []
    for i in range(74):
        for delta in (-1,1):
            probe = list(word)
            probe[i] += delta
            slope = Q(square(probe[66:]),16*m*delta) if i>=66 else Q(0)
            if i>=66:
                sign = 1 if (i-66)%4==0 else -1
                assert slope == sign*Q(2*word[i]+delta,16*m)
            if abs(slope)>Q(1,32):
                hits.append(i)
    assert hits==[66,66,67,67,70,70,71,71]
    t,x,w = sp.symbols("t x w",positive=True)
    kappa = 3/(3+2*t)
    cost = sp.Rational(3,2)*((x+w)**2-w**2)+t*x**2
    assert sp.cancel(cost-(3+2*t)/2*(x+kappa*w)**2+3*kappa*w**2/2)==0
    assert sp.cancel(sp.diff(cost,x).subs(x,-kappa*w))==0
    print("Matter wave, same central bill, changed slopes",sorted(set(hits)),
          "reduced coefficient",round(4.5/(3+2*lam),12),flush=True)
    for b in (4,16,64,256):
        M, T = b**6, b**12*math.isqrt(b)
        flat = tuple(M if r in (0,5,10,15,64,65) else 0 for r in range(74))
        rows = v.issued_differences(b,lambda _:flat,markers,widths=(M,T))
        assert len(rows)==74
        gain = Q(32*(2*T)**4,b**8)
        mx = max(abs(Q(x)/gain) for pair in rows for x in pair)
        assert mx==0
        # Reduced demonstration of the analytic contrast. eta is
        # an upper scale, not a count of the enormous compiled machine.
        eta = b**(-12)
        def observables(word):
            det = int(sp.Matrix(4,4,word[:16]).det())
            residue = word[0]%4
            return (1+Q(det-M**4,M**4*b**4),Q(1+(0,1,0,-1)[residue],M*b**4))
        original = observables(flat)
        hits = [0,0]
        for i,row in enumerate(rows):
            for sign,x in zip((-1,1),row):
                raw = float(Q(x)/gain)*sign
                word = list(flat)
                word[i] += sign
                diff = [v1-v0 for v1,v0 in zip(observables(word),original)]
                for k in (0,1):
                    v0, dv = original[k], float(diff[k])
                    assert M*b**4*diff[k] == sign*int(i in (0,5,10,15) if k==0 else i==0)
                    u0 = theta*eta*v0
                    shift = math.log1p(theta*eta*dv/(1+u0))*b**10/(32*j*eta*sign)
                    assert abs(shift-lam*bool(dv))<1.e-10
                    assert abs(raw+shift-lam*bool(dv))<=float(mx)+1.e-10
                    hits[k] += int(abs(shift)>.5*lam)
        assert hits==[8,2]
        print("Flat",b,"148 original signs, max",float(mx),
              "volume and mod4 shifts",*hits,"coefficient",round(lam,12),flush=True)


def receipt_calibration(c, markers):
    """The active receiver of #334 at the revised unit-step argument."""
    local_pair_reply((math.sqrt(5)-1)/2)
    from scipy import sparse

    v = revised_clock(c, markers, "0322296df75c39b3622667044f9c62dcd2494076",
                      "1ab5c388eeebd1cff19121d6b5cd759ccaa0a22375259896f30c1ea1a5a65b3c")
    p, z = v.p, v.z
    unit = np.arange(4)
    exact = (sp.sqrt(5)-1)/2
    u = sp.Rational(19,21)**2
    assert sp.simplify(u*(1-(1-u)/exact**2)-exact**2) > 0

    # One local calculation for each old port, with no common
    # adjustable charge. A physical replay can change at both ports
    # between the extremes. Single-port replacements connect them.
    def component(tags):
        edges = {}
        for s, row in enumerate(tags):
            for port in row:
                edges.setdefault(port,set()).add(s)
        seen = {0}
        while True:
            reach = {t for s in seen for x in tags[s] for t in edges[x]}
            if reach==seen:
                return seen
            seen = reach
    pair = [[("A",a),("B",b)] for a,b in [(0,0),(0,1),(1,1)]]
    assert component(pair)=={0,1,2}
    separate = [pair[0],pair[2]]
    assert component(separate)=={0}
    for hardware in (pair,separate):
        # All binary cost laws on these four distinct procedures.
        x = (np.arange(16)[:,None] >> np.arange(4)) & 1
        admitted = np.ones(len(x),dtype=bool)
        for (_,a),(_,b) in hardware:
            admitted &= x[:,a]==x[:,2+b]
        assert np.count_nonzero(admitted)==(2 if len(hardware)==3 else 4)
        assert np.all(x[admitted,0]==x[admitted,1])==(len(hardware)==3)

    occupied_handoff(v)
    port_checks = []
    stage_checks = []
    retained = revised_clock(c,markers,"23886b1b47c1e0538ec447f7ddd5b29169397805",
            "e3a6a63bfd224176038aa9c393ec7be9edb77f69f1dc2e98b12a4aa587e47112")
    assert retained.p==v.p and retained.z==v.z

    def check_clock(turn, tail):
        clock = v.complete_birth([unit,unit,tail],turn,mode="locked")
        current = retained.complete_birth([unit,unit,tail],turn,mode="locked")
        for key in ("P","S","g","R"):
            assert (current[key]-clock[key]).nnz==0
        assert all(current[key]==clock[key] for key in ("ticks","size"))
        print("Same P,S,g,R at 0322296 and 23886b1",turn,flush=True)
        P, S, g = (clock[k] for k in ("P","S","g"))
        L, n = clock["ticks"], clock["size"]
        # Use the actual exchange, not the passive coordinate change R.
        # Only A needs a successor after that exchange for the two probes.
        V = sparse.block_diag((S,g),format="csr")
        m = V.shape[0]
        assert V.shape == (n+g.shape[0],n)
        assert np.all(np.diff(V.indptr[:3])==0) and np.all(np.diff(V.indptr[2:])==1)
        assert np.all(V.indices < np.arange(2,m))
        assert np.all(abs(V.multiply(V).sum(axis=0).A1-1)<1.e-12)
        # Recover the true parent and the most recent active name from
        # every occupied output, including delays and incorrect requests.
        parent = np.r_[0,1,V.indices]
        active = np.r_[P.diagonal(),np.ones(g.shape[0])].astype(bool)
        depth = np.zeros(m,dtype=int)
        before = np.arange(m)
        mu = np.r_[p,1-p,V.data**2]
        for y in range(2,m):
            x = parent[y]
            depth[y] = depth[x]+1
            before[y] = x if active[x] else before[x]
            mu[y] *= mu[x]
        assert depth[-1]==L and np.all(mu>0)
        assert np.allclose(np.bincount(depth,weights=mu),1,rtol=0,atol=1.e-12)
        A = np.unique(depth,return_index=True)[1]
        assert np.allclose(mu[A],p) and np.all(parent[A[1:]]==A[:-1])
        assert A[-1]==n and np.all(active[A])
        ends = np.flatnonzero(active & (depth>0))
        roots = before[ends]
        # Check the actual P/Q waiting rule with sparse *amplitudes*.
        a = sparse.diags(active[:n].astype(float))
        now = V @ a
        collected = sparse.csr_matrix(V.shape)
        for _ in range(L):
            collected += sparse.diags(active.astype(float)) @ now
            now = V @ (sparse.diags((~active[:n]).astype(float)) @ now[:n])
            now.eliminate_zeros()
            if now.nnz==0:
                break
        assert now.nnz==0 and collected.nnz==len(ends)
        measured = collected.multiply(collected).tocsr()
        assert np.array_equal(measured.indices,roots)
        path = mu[ends]/mu[roots]
        assert np.max(abs(measured.data-path)) < 1.e-12
        assert abs(path[(roots==1)&(depth[ends]>1)].sum()-p*p)<1.e-12
        # All one-interval origins and just the required two-interval
        # origins. The first A in the next issue still has one successor.
        starts = np.r_[np.flatnonzero(active[:n]),n]
        twice = np.r_[A[:-1],1]
        support = np.r_[mu,p]
        start_prob = support[starts]/np.sum(support[starts])
        two_prob = support[twice]/np.sum(support[twice])
        def read(fees):
            cumulative = np.r_[1,np.cumprod(fees)]
            paid = path*cumulative[depth[ends]]/cumulative[depth[roots]]
            K = sparse.csr_matrix((np.r_[paid,fees[-1]],
                                   (np.r_[roots,n],np.r_[ends,m])),shape=(m+1,m+1))
            mass = K.sum(axis=1).A1
            assert np.max(abs(mass[A]-fees)) < 1.e-12
            assert mass[1] <= fees[0]*(p+p*p*fees[1])+1.e-12
            assert np.all(mass[starts]>0) and max(mass)<=1+1.e-12
            # Adversarial but passive single terminal efficiencies. The
            # unique previous active name can be decoded at each exit.
            c0 = .5*min(mass[starts])
            b = np.ones(m+1)
            b[ends] = c0/mass[roots]
            b[m] = c0/mass[n]
            assert min(b)>0 and max(b)<=1
            one = K @ b
            two = K @ one
            ratio = two[twice]/c0
            assert np.max(abs(one[starts]/c0-1))<1.e-12
            assert np.max(abs(ratio-mass[twice]))<1.e-12
            assert np.max(abs(start_prob*one[starts]/np.sum(start_prob*one[starts])
                              /start_prob-1))<1.e-12
            recovered = two[twice]/np.sum(two_prob*two[twice])
            # Applying the terminal filter again at the intermediate
            # answer masks every charge, as does normalization per origin.
            clipped = K @ (b*one)
            assert np.max(abs(clipped[twice]/c0**2-1))<1.e-12
            norm = K[starts].multiply((1/mass[starts])[:,None])
            assert np.max(abs(norm.sum(axis=1).A1-1))<1.e-12
            return max(abs(recovered-1)),ratio[-1]
        assert read(np.ones(L+1))[0]<1.e-12
        for i in range(L):
            fees = np.ones(L+1)
            fees[i] = p**2
            distortion,_ = read(fees)
            assert distortion>.1
        # A loss just beyond the observed release is not charged back.
        assert read(np.r_[np.ones(L),p*p])[0] < 1.e-12
        for common in (p*p,.99):
            distortion,slow = read(np.full(L+1,common))
            assert distortion>1.e-3
            assert slow<=common*(p+p*p*common)+1.e-12
        print("One vs two actual receipts",turn,n,L,len(starts),len(ends),
              "single excess at each stage seen, intermediate filter hides it",flush=True)

        # Begin only at the actual first A,B. A terminal receipt may be
        # read once or twice, with no second traversal of the paid word.
        # Branch A is a single ray. B totals need not factorize.
        weights = mu[n+1:]/(1-p)
        assert abs(weights.sum()-1)<1.e-12
        def odds(Z, a, b, B):
            def report(A):
                u = p*np.array(A)
                vB = (1-p)*np.array(B)
                return u/(u+vB)
            early = report(a)
            late = report(Z*np.array(b))
            ratios = late/(1-late)*(1-early)/early
            r, s, j = ratios
            return r*s/j,early,late
        for Z in (1.,.85,p*p):
            a, b = (.53,.92), (.21,.68)
            reading,_,_ = odds(Z,(*a,math.prod(a)),(*b,math.prod(b)),
                               (.2,.6,.17))
            assert abs(reading-Z)<1.e-12
            # One shared cost on early A masks even the paired reading.
            reading,E,D = odds(Z,[Z]*3,[1.]*3,[Z]*3)
            assert abs(reading-1)<1.e-12
            assert np.max(abs(E-p)+abs(D-p))<1.e-12

        # Unknown reception on each name cannot mask a literal charge
        # on B when the same reception is repeated on its returned ray.
        def moments(masses,w,x):
            s1 = np.sum(masses*w*x)
            s2 = np.sum(masses*w*x*x)
            deficit = np.sum(masses*(1-w))
            assert abs(masses.sum()-1)<1.e-12 and np.min(masses)>0
            assert 0<np.min(w)<=np.max(w)<=1.
            assert abs(1-2*s1+s2-deficit-np.sum(masses*w*(x-1)**2))<1.e-12
            return s1,s2,deficit
        w = np.full_like(weights,p*p)
        r1,r2,_ = moments(weights,w,1/w)
        assert abs(r1-1)<1.e-12 and abs(p/(p+(1-p)*r2)-p*p)<1.e-12
        zeta = np.arange(weights.size)
        w = np.where(zeta%3==1,p*p,1.)
        r1,r2,loss = moments(weights,w,1/w)
        assert abs(r1-1)<1.e-12 and r2>1+loss>1.
        moments(weights,w,.3+(zeta%13)/7)

        # m-th actual positive receipt on each path or the last paid
        # delivery if it never gets that far. Include delayed outcomes.
        ordinal = np.zeros(m,dtype=int)
        for y in range(2,m):
            ordinal[y] = ordinal[parent[y]]+int(active[y])
        assert np.array_equal(ordinal[A],np.arange(L+1))
        minimum = 1.
        for j in range(1,L):
            terminal = ((ordinal==j)&active) | ((depth==L)&(ordinal<j))
            assert terminal[A].sum()==1 and terminal[A[j]]
            terminal[A[j]] = False
            B = np.flatnonzero(terminal)
            q = mu[B]/(1-p)
            assert min(depth[B])>=j
            # Each full name has exactly one such prefix.
            hits = terminal.copy().astype(int)
            for t in range(1,L+1):
                ids = np.flatnonzero(depth==t)
                hits[ids] += hits[parent[ids]]
            assert np.all(hits[n+1:]==1) and hits[n]==0
            lag = depth[B]>j
            minimum = min(minimum,q[lag].sum())
            assert q[lag].sum()>=p*p-1.e-12
            # Even a perfectly masking first sensitivity cannot hide a
            # single surplus unit between the j-th and next stages.
            w = np.where(lag,p*p,1.)
            r1,r2,loss = moments(q,w,1/w)
            assert abs(r1-1)<1.e-12 and r2>=1+p-1.e-12
            assert loss>=p*p*(1-p*p)-1.e-12
            # A surplus unit only at the entrance is invisible.
            prefix = np.r_[1.,np.full(L,p*p)]
            w = prefix[depth[B]]/prefix[j]
            assert np.all(w==1.)
        print("One root, repeated terminal reading",turn,len(weights),
              "late stages detected",L-1,"min conditional delay",round(minimum,10),
              "shared initial loss invisible",flush=True)

        # Restore the passive identification for the price only. Scaling
        # every column leaves the heat conjugacy but changes the source.
        U = sparse.hstack((S,clock["R"]@g),format="csr")
        Q = sparse.eye(n,format="csr")-P
        F = Q@U@P
        price_window(v, V, markers, P, U, F, depth, mu, active, parent, turn)
        hidden_bill(v, V, P, U, depth, mu, active, parent, turn)
        G = F@F.T
        diag = G.diagonal()
        assert np.max(abs((G-sparse.diags(diag)).data),initial=0.)<1.e-12
        assert np.count_nonzero(diag>1.e-10)==clock["ones"]+clock["middle"]
        # Arbitrary attenuation of A and a fee on the initial pair
        # cannot alter the extensive work determinant. The first birth
        # row sees both the initial B and the last, full exchange.
        assert np.max(abs(F[:,A[:-1]].data),initial=0.)<1.e-12
        fees = np.ones(n)
        fees[A[:-1]] = np.linspace(.1,.9,L)
        fees[:2] = p
        paidF = F @ sparse.diags(fees)
        change = G-paidF@paidF.T
        delay = np.flatnonzero((depth[:n]==1) & ~active[:n])
        assert delay.size==1
        expected = np.zeros(n)
        expected[delay] = p*p*(1-p*p)
        assert abs(diag[delay[0]]-1)<1.e-12
        assert np.max(abs((change-sparse.diags(expected)).data),initial=0.)<1.e-12
        print("Only first delayed row affected",turn,int(delay[0]),
              round(p+p**4,12),flush=True)
        # Compare only actual, occupied edges. The second path follows
        # the all-A suffix in the B queue (including the invalid format).
        assert np.all(parent[A[1:]+1]==A[:-1]+1)
        assert np.all(active[A+1])
        issued = depth[:n]
        port_checks.append((V,issued))
        HS = np.bincount(issued,weights=F.multiply(F).sum(axis=0).A1)
        W = np.flatnonzero(abs(HS-(60+2*turn))<1.e-8)
        assert W.size==2 and max(HS[W])<=64
        lost = np.flatnonzero(HS>1.e-9)
        empty = np.flatnonzero(HS<1.e-9)
        assert len(empty)>1 and np.all(active[A[empty+1]])
        # Recompute the full loss spectrum on the actual contractions.
        # Heat equality across the two orders uses the common bare clock.
        bare = sparse.hstack((clock["bare"],clock["R"]@g),format="csr")
        gauge = clock["gauge"]
        assert (gauge.T@gauge-sparse.eye(n)).nnz==0
        def ordered(extra):
            amp = p**extra
            field = sparse.diags(amp[issued],format="csr")
            assert (gauge@field-field@gauge).nnz==0
            assert (gauge@bare@field-U@field@gauge).nnz==0
            group = (F@field).tocsr()
            gram = group@group.T
            d = gram.diagonal()
            assert np.max(abs((gram-sparse.diags(d)).data),initial=0.)<1.e-12
            # Each input has the same attenuation within its actual stage.
            out = V@field
            spans = out.multiply(out).sum(axis=0).A1
            assert np.max(abs(spans/amp[issued]**2-1.))<1.e-12
            return 33*math.fsum(-np.log1p(-z*d)),d
        base = np.zeros(L,dtype=int)
        base[W] = (1,12)
        charge, d = ordered(base)
        muted = base.copy()
        muted[empty] += 1
        assert np.array_equal(d,ordered(muted)[1])
        one = base.copy()
        one[0] += 1
        altered,d2 = ordered(one)
        slope = 33*z*HS[0]*(1-p*p)
        assert slope-1.e-14 < charge-altered < slope/(1-z)+1.e-14
        assert np.count_nonzero(abs(d-d2)>1.e-10)==1
        # A common variation on every occupied edge of every stage.
        gradients = np.empty(L)
        for i in range(L):
            dcol = F[:,issued==i]
            row_cost = dcol.multiply(dcol).sum(axis=1).A1
            gradients[i] = 33*z*np.sum(row_cost/(1-z*d))
        assert np.all(gradients>=33*z*HS-1.e-12)
        assert np.all(gradients<=33*z*HS/(1-z)+1.e-12)
        assert np.all(gradients[empty]==0)
        # An extra controlled cost on every path keeps the normalized
        # responses but breaks the comparison by more than the heat bound.
        changed, _ = ordered(base+1)
        assert charge-changed>3/22
        signal = 33*math.fsum(-np.log1p(-z*p**(2*base[W])))
        traceA = (mu[A],mu[A+1],active[A],active[A+1],A)
        stage_checks.append((charge,signal,changed,bare,HS,W,lost,empty,traceA))
        return [33*math.fsum(-np.log1p(-z*r*diag)) for r in (1.,p*p)]
    x, y = (check_clock(t,m) for t,m in enumerate((unit,np.array([0,2,1,3]))))
    for r,lo,hi in zip((1.,p*p),x,y):
        assert abs(hi-lo+4*33*math.log1p(-z*r))<1.e-13
        print("Same heat, complete price difference",round(r,9),round(hi-lo,13),flush=True)

    (x,r,a,U0,H,W,lost,empty,t0),(y,s,b,U1,J,Z,l1,e1,t1) = stage_checks
    assert x<y and abs(y-x-2*r)<1.e-13
    assert np.array_equal(W,Z) and s==r and (U0-U1).nnz==0
    assert np.array_equal(lost,l1) and np.array_equal(empty,e1)
    assert np.max(abs((J-H)-2*np.isin(np.arange(len(J)),W)))<1.e-10
    assert all(np.array_equal(u,w) for u,w in zip(t0,t1))
    assert x-b>3/22 and y-a>3/22
    print("Occupied names at every stage, working inputs",W.tolist(),
          "no loss",empty.tolist(),"per match",round(r,14),
          "raw order gap",round(y-x,14),"common toll changes sign beyond heat",
          round(x-b-3/22,10),flush=True)

    # Work on the actual input before Q. The two settings act differently
    # on these stages only. For each, compute the rank of the difference
    # from the connected components of the relative permutation.
    (V0,age),(V1,ages) = port_checks
    assert np.array_equal(age,ages)
    moved = (V1-V0).tocoo()
    stages = np.unique(age[moved.col])
    assert set(W).issubset(stages)
    ranks = []
    for i in stages:
        xcols = np.flatnonzero(age==i)
        d = len(xcols)
        X,Y = V0[:,xcols],V1[:,xcols]
        assert (X.T@X-sparse.eye(d)).nnz==0
        assert (Y.T@Y-sparse.eye(d)).nnz==0
        rel = (X.T@Y).tocsr()
        assert rel.nnz==d and np.all(rel.data==1)
        assert np.array_equal(np.sort(rel.indices),np.arange(d))
        assert (rel@rel-sparse.eye(d)).nnz==0
        components = sparse.csgraph.connected_components(rel,directed=False,return_labels=False)
        rank = d-components
        assert 0<rank<d and 2*rank==np.count_nonzero(rel.indices!=np.arange(d))
        # A common charge on the second setting changes the rank to d:
        # (I-p*rel)(I+p*rel)=(1-p^2)*I on the whole input.
        control = (sparse.eye(d)-p*rel)@(sparse.eye(d)+p*rel)
        assert np.max(np.abs((control-(1-p*p)*sparse.eye(d)).data),initial=0.)<1.e-12
        ranks.append((int(i),d,int(rank)))
    print("Actual stages (index, occupied width, change rank)",ranks,flush=True)

def reproduce_bit():
    """Independent private decisions and a deliberately shared choice."""
    from fractions import Fraction as Q
    from itertools import product
    for r,s in product([Q(j,16) for j in range(17)],repeat=2):
        same=r*s+(1-r)*(1-s)
        assert (same>Q(1,2)) == ((2*r-1)*(2*s-1)>0)
    p=(sp.sqrt(5)-1)/2
    masses=[p**2,2*p**3,p**4]
    assert sp.simplify(sum(masses))==1 and all(0<w and w<sp.Rational(1,2) for w in masses)
    for j,k in product(range(101),repeat=2):
        if abs(j-k)>=25:
            continue
        hits=[m for m in (25,50,75) if (j>=m)!=(k>=m)]
        assert len(hits)<=1
    print("Shared thresholds, largest disagreement < 1/2",float(max(masses)))
    # Smoothing an exterior derivative of a C^6 coframe with C^6 torsion data.
    assert 6-Q(6,7)==6*Q(6,7)==Q(36,7)
    assert 7<10<Q(72,7)<12


def smooth_saddle(dial, markers):
    """All old readings coincide. Torsion and Sk40 are imposed on the
    smooth centres before the new sign rounding, on a unit torus."""
    from fractions import Fraction as Q
    from functools import lru_cache
    from itertools import combinations

    signature, pairs = (1,-1,-1,-1), list(combinations(range(4),2))
    x = sp.Symbol("x")
    f = (4*x*(1-x))**8
    # These exact end jets ensure C^7 and vanishing values/gradients.
    for j in range(8):
        assert f.diff(x,j).subs(x,0)==f.diff(x,j).subs(x,1)==0
    C = Q(3,128)*Q(sp.integrate(sp.diff(f,x)**2,(x,0,1)))
    print("Unit torus, 56 internal equations at the centres. Matter coefficient", C, float(C))
    count = count_at_base(dial, markers, current=True)

    # Transport one old y sign over the old four-cell, including the
    # changing local ruler. Compare actual integers, no division or fit.
    for b,n in ((4,4),(4,256),(16,65536)):
        m,t=n**6,n**12*math.isqrt(n)
        steps=n//b
        phases=range(steps) if steps<=64 else (0,1,steps//2,steps-1)
        rows=[]
        for j in phases:
            inc=Q(m,b**6)*(1+Q(j,4*n))
            assert inc.denominator==1
            def start(x):
                v=[0]*74
                for k in (0,5,10,15,64,65):
                    v[k]=m
                v[64]+=(2*j+x[0])*n**5//8
                if x==(0,)*4:
                    v[66]=inc.numerator
                return tuple(v)
            d=count(n,start)
            assert abs(d)*b**6==96*n**48
            rows.append(d)
        assert len(set(rows))==1
        assert abs(rows[0])*steps**4*b**10==96*n**52
        print("One old sign transported",b,n,len(rows),"time layers",abs(rows[0])*steps**4*b**10//n**52)

    # Only parallel neighbours transverse to this link can occur in a
    # single loop. Count both boundary types from one isolated jump, and
    # every interior type from the constant array. This is one experiment.
    for b,n in ((4,4),(4,256),(16,16),(16,65536)):
        m,t=n**6,n**12*math.isqrt(n)
        flat=tuple(m if r in (0,5,10,15,64,65,66) else 0 for r in range(74))
        s=n//b
        delta=[0]*74
        delta[22]=s**5    # K in direction 1, boost 01, sector 0
        sole=dial.issued_differences(n,lambda x:flat,markers,
                                     {(0,1,0,0):delta},widths=(m,t))
        fill=tuple(v+w for v,w in zip(flat,delta))
        assert count(n,lambda x:flat)==0
        interior=count(n,lambda x:fill)
        full=s**3*(sole+(s-1)*interior)
        scale=Q(full*b**9,32*n**2*(2*t)**4)
        assert sole==interior
        print("One old angular sign",b,n,"excess over 1/4",scale-Q(1,4))
        assert abs(scale-Q(1,4)) < Q(1,n**2)

    # Shift only the local y. On a non-unit frame the mixed response
    # reads the cofactor, not the reciprocal scale of that frame alone.
    for n in (4,16,64):
        from itertools import combinations
        m,t=n**6,n**12*math.isqrt(n)
        init=[0]*74
        for r in (0,5,10,15,64,65):
            init[r]=m
        init[0]=3*m//2
        init[1]=m//4
        init[5]=3*m//4
        init[10]=5*m//4
        init[66]=m//2
        adj=sp.Matrix(4,4,[Q(v,m) for v in init[:16]]).adjugate()
        hits=0
        peak=Q(0)
        for r in range(4):
            for k,(i,j) in enumerate(combinations(range(4),2)):
                jump=[0]*74
                jump[16+6*r+k]=1
                where=tuple(int(a==r) for a in range(4))
                def change(d=None):
                    base=tuple(v+(m//4 if d is not None and a==66+d else 0) for a,v in enumerate(init))
                    return dial.issued_differences(n,lambda x:base,markers,{where:jump},widths=(m,t))
                normal=change()
                for d,other,sign in ((i,j,1),(j,i,1 if i==0 else -1)):
                    raw=Q((change(d)-normal)*n**9,32*n**2*(2*t)**4)
                    target=sign*Q(adj[r,other])/16
                    peak=max(peak,abs(raw-target))
                    assert abs(raw-target)<Q(1,n**2)
                    hits+=int(target!=0)
        print("Same clock cofactor",n,hits,float(peak),flush=True)

    def nearest(z):
        return (2*z.numerator+z.denominator)//(2*z.denominator)

    def price(b,n,i,frame,side):
        # H=1/b, phase 2*b*x^i. Coordinates of the owner are in half steps.
        m,T=n**6,n**12*math.isqrt(n)
        period=n//(2*b)
        assert n%(2*b)==0
        flat=tuple(m if r in (0,5,10,15,64,65) else 0 for r in range(74))

        @lru_cache(None)
        def record(j):
            s=Q(j,2*period)%1
            a=4*s*(1-s)
            lam=1+side*Q(1,16*b**7)*a**8
            dlog=side*Q(4,b**6)*a**7*(1-2*s)/lam
            out=list(flat)
            if frame:
                for r in range(4):
                    out[5*r]=nearest(m*lam)
            else:
                out[64]=nearest(m*lam)
                out[66+i]=nearest(m*4*signature[i]*dlog)
            for r in range(4):
                if r==i:
                    continue
                k=6*r+pairs.index(tuple(sorted((r,i))))
                coeff=signature[r]*(1 if r<i else -1)*dlog
                out[16+k]=nearest(n**5*coeff)
                if frame:
                    out[40+k]=out[16+k]
            if s==0:
                assert (lam,dlog)==(1,0) and tuple(out)==flat
            return tuple(out)

        assert all(record(j)==flat for j in range(0,2*n+1,n//b))
        charge=sum(count(n,lambda x:record(2*j+x[i])) for j in range(period))
        return -Q(charge*(2*b)*n**3*b**12,32*n**2*(2*T)**4)

    print("1/H   n   field     axis    B- / H^12     B+ / H^12      mean / limit")
    for b,n in ((4,64),(4,256),(4,1024)):
        assert count(n,lambda x:tuple(n**6 if r in (0,5,10,15,64,65) else 0
                                      for r in range(74)))==0
        for frame in (False,True):
            for i in (0,1):
                test=[price(b,n,i,frame,side) for side in (-1,1)]
                target=signature[i]*(-2 if frame else 1)*C
                ratio=sum(test)/(2*target)
                print("%2d %4d %8s %4d % .11g % .11g  %.10g" %
                      (b,n,"frame" if frame else "matter",i,*test,ratio),flush=True)
                assert all(a*target>0 for a in test)
                assert abs(ratio-1)<{64:Q(5,6),256:Q(1,15),1024:Q(1,200)}[n]


if __name__ == "__main__":
    reproduce_bit()
    geometry()
    symbols()
    weights()
    two_fields()
    prediction_sector()
    transverse_test()
    past_registers()
    with TemporaryDirectory() as tmp:
        owner = read_owner(Path(tmp))
        markers = owner.literal_retention()
        dial = revised_clock(owner, markers)
        association(dial, markers)
        receipt_calibration(owner, markers)
        first_wait(owner, markers)
        nested_clock(owner, markers)
        paired_inputs()
        smooth_saddle(dial, markers)
        comparison_unit(owner, markers)
        archive_overlap(owner, markers)
        price_from_prefix(owner, markers)
        mixed_symbol(owner)
        prices(owner, markers)
        slab_clock(owner, markers)
        measured_patch(owner, markers)
        before_reply(owner, markers)
        frame_reciprocity(owner, markers)
    print("Conditional implication only. GR_closed=false.")
