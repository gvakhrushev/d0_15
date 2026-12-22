"""Reproduce the constraint propagation and four comparison tests using the untouched #334 price."""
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



def slab_clock(c, markers):
    """At each base use all the owner's thresholded loops, including both
    sectors. Read the part of K tagged by its starting node, before division."""
    import types
    from fractions import Fraction
    origin = (0,)*4
    pad = {origin: np.zeros(74, dtype=int)}

    def inner(fn, name):
        out, = (f for f in fn.co_consts if isinstance(f, types.CodeType) and f.co_name == name)
        return out

    term = inner(inner(c.issued_source.__code__, "experiment"), "term")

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

        counts = {}

        def capture(frame, event, value):
            if event == "return" and frame.f_code is term and value is not None:
                a = frame.f_locals
                if a["x"] == origin and a["inc"] == 0:
                    key = tuple(a[i] for i in ("r","s","t","u","A"))
                    assert key not in counts and isinstance(value, (int,np.integer))
                    counts[key] = int(value)

        assert sys.getprofile() is None
        try:
            sys.setprofile(capture)
            assert c.issued_source(n, sample, markers, pad) == 0
        finally:
            sys.setprofile(None)
        assert len(counts) == 4*3*4*2
        m, T = n**6, n**12
        return 2*(2*T//m)**3*sum(counts.values())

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


if __name__ == "__main__":
    geometry()
    symbols()
    weights()
    two_fields()
    with TemporaryDirectory() as tmp:
        owner = read_owner(Path(tmp))
        markers = owner.literal_retention()
        prices(owner, markers)
        slab_clock(owner, markers)
    print("Conditional implication only. GR_closed=false.")
