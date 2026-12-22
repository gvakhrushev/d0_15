"""Check two independent readings, old units, smooth continuations and full prices on the pinned #334 counters."""
from hashlib import sha256
from itertools import combinations_with_replacement
from pathlib import Path
import math
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import sympy as sp

if not __debug__:
    raise SystemExit("Run without -O")

REV = "a1242e6338b8087dc5ffcf5eb1dbdb6517fb5dcd"
ROOT = "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups"
HERE = Path(__file__).resolve().parent


def read_owner(dest):
    # Materialize only the original checker and its ten local imports.
    names = ["affine_source", "boost_source", "car_source", "car_walks",
             "open_routes", "open_solution", "q8_exchange", "q8_source",
             "ruler_loop", "vacuum_source", "gr_execution"]
    for name in names:
        rel = "2026-12-%s/check_%s.py" % (18 if name == "gr_execution" else 17, name)
        p = dest / rel
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(subprocess.check_output(["git", "show", f"{REV}:{ROOT}/{rel}"], cwd=HERE))
    assert sha256(p.read_bytes()).hexdigest() == "0c2420394adfbb2503c5ef66b2d5d796d08bc83624493b555b5cf7fdf33d3f23"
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
            assert packet(chart,choice,theta,True,False)==(0,needed)
            assert packet(chart,choice,theta,True,True)==(needed,0)
        attained[needed]+=1
    assert sum(attained.values())==256 and max(attained)==12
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
    for order in ((0,1,2,3),(0,2,1,3)):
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

    p = Path(c.__file__).with_name("dial.py")
    for mod in (p.parent.parent / "2026-12-17").glob("check_*.py"):
        assert mod.read_bytes() == subprocess.check_output(
            ["git","show",f"{rev}:{ROOT}/2026-12-17/{mod.name}"],cwd=HERE)
    p.write_bytes(subprocess.check_output(
        ["git","show",f"{rev}:{ROOT}/2026-12-18/check_gr_execution.py"],cwd=HERE))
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


def receipt_calibration(c, markers):
    """The active receiver of #334 at the revised unit-step argument."""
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
    def check_clock(turn, tail):
        clock = v.complete_birth([unit,unit,tail],turn,mode="locked")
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
