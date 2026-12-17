"""Independent finite checks for D0_GR_DISPLACEMENT_RU.md.

The algebraic checks use no fitted response. The numerical experiment takes
a full periodic cell of fast table variations. No empirical task is assumed.
"""
from itertools import product, combinations

import numpy as np
import sympy as sy

axes = range(4)
faces = list(combinations(axes, 2))
marks = list(product((-1, 1), repeat=2))
eye = np.eye(4)
eta = np.diag([1., -1., -1., -1.])
d = eye.astype(int)


def need(val, tag):
    if not val:
        raise ArithmeticError(tag)


def key(z):
    return max(tuple(z), tuple(-z))


def addresses():
    idx = np.empty((4, 4, 4, 4), dtype=int)
    lookup = {}
    for i, j, k in product(axes, repeat=3):
        for l, (a, b) in enumerate(marks):
            z = key(d[i] - a*d[j] + b*d[k])
            idx[i, j, k, l] = lookup.setdefault(z, len(lookup))
    return np.array(list(lookup)), idx


Z, idx = addresses()


def incidence():
    # Build three independent moment operators on 48 formal variables.
    N = len(Z)
    x = sy.Matrix(sy.symbols("f:"+str(N)))
    mom = {}
    for i, j, k in product(axes, repeat=3):
        vals = [x[t] for t in idx[i, j, k]]
        mom[i, j, k] = [
            sum(v*a**r*b**s for v, (a, b) in zip(vals, marks))/4
            for r, s in [(1, 1), (0, 1), (1, 0)]]
    B = {t: -u[0]/2 for t, u in mom.items()}
    for (i, j, k), (_, b, a) in mom.items():
        need(b == 2*B[j, i, k] and a == -2*B[k, j, i], "three roles")
        need(B[i, j, k] == B[i, k, j], "exchange")
    g = {(j, k): sum(B[i, j, k] for i in axes)/4
         for j, k in product(axes, repeat=2)}
    C = sy.Matrix(list(B.values())).jacobian(x)
    G = sy.Matrix(list(g.values())).jacobian(x)
    R = sy.Matrix([v-g[j, k] for (i, j, k), v in B.items()]).jacobian(x)
    parity = sorted({tuple(z % 2) for z in Z})
    c = sy.Matrix([[int(tuple(z % 2) == p) for p in parity] for z in Z])
    basis = sy.Matrix([[int(z[i]*z[j])*(1 if i == j else 2) for i in axes
                        for j in range(i, 4)] for z in Z])
    need(N == 48 and C.rank() == 40 and G.rank() == 10 and R.rank() == 30,
         "rank of all table maps")
    need(c.rank() == 8 and (C*c).is_zero_matrix and (R*basis).is_zero_matrix
         and (G*basis).rank() == 10, "full normal form")
    H = sy.Matrix.hstack(*G.col_join(c.T).nullspace())
    need(H.shape == (48, 30) and basis.row_join(c).row_join(H).rank() == 48,
         "independent raw coordinates")
    print("48 = 10 + 8 + 30, all 64 mixed tests including repeated axes")
    return np.array(c, float), np.array(H, float)


def trees():
    q = sy.Symbol("q")
    z = sy.Rational(1, 2**20)

    def dec(k, closed):
        return sum(q**s.count(1)*(1-q)**s.count(0)
                   for s in product((0, 1), repeat=k) if closed(s))

    agree = [dec(1, lambda s: False), dec(1, lambda s: s[0] == 1),
             dec(1, lambda s: s[0] == 0), 1, 1]
    poly = sy.prod(1-z*t for t in agree)
    need(sy.expand(poly - (1-z)**2*(1-z+z*z*q*(1-q))) == 0, "three replies")
    need(sy.diff((1-z*dec(2, lambda s: True)), q) == 0, "single issuance")
    # One early terminal word, three open, then finish the latter at once.
    poly = (1-z*dec(2, lambda s: s == (1, 1)))*(1-z)**3
    need(sy.diff(poly, q).subs(q, 0) == 0 and
         sy.diff(poly, q).subs(q, sy.Rational(1, 512)) != 0, "small gain")
    # Detect accidental zero for a nonconstant tree at q=1/2.
    poly = 1-z*dec(2, lambda s: s[0] != s[1])
    need(sy.diff(poly, q).subs(q, sy.Rational(1, 2)) == 0, "gain window")
    # Conditional square norm by direct projection on terminal columns.
    u = sy.Rational(3, 10)
    p = sy.Matrix([sy.sqrt(1-u), sy.sqrt(u)])
    v = sy.kronecker_product(p, p)
    for detector in (sy.diag(0, 0, 0, 1), sy.diag(0, 1, 1, 0)):
        chk = (v.T*detector*v)[0]
        need(chk in (u*u, 2*u*(1-u)), "terminal projection")
    print("tree determinant, constant, small-gain and interior-zero controls")


def balance():
    # Unrestricted address and guess on two affine simplices, nonlinear data.
    n = 5
    x = sy.Symbol("x")
    rho, s = sy.Rational(1, 16), sy.Rational(1, 16*4*n)
    b = sy.Matrix([x**i for i in range(1, n+1)])
    u = sy.ones(n, 1)/n
    pi, tau = [sy.Matrix(sy.symbols(f"{key}:{n-1}")) for key in ("p", "t")]
    ps = pi.col_join(sy.Matrix([1-sum(pi)]))
    ts = tau.col_join(sy.Matrix([1-sum(tau)]))
    expected = u.dot(b)
    star = u+s/rho*(sy.ones(n, 1)*expected-b)
    raw = s*ps.dot(b)+rho*ps.dot(ts)
    opt = rho/n+s*expected
    need(sy.expand(raw-opt-rho*(ps-u).dot(ts-star)) == 0, "blind identity")
    ax = list(pi)+list(tau)
    sec = dict(zip(ax, list(u)[:-1]+list(star)[:-1]))
    need(all(sy.expand(raw.diff(a).subs(sec)) == 0 for a in ax),
         "both independent laws")
    need(sy.hessian(raw, ax).rank() == 2*(n-1), "unique on both simplices")
    row = raw.diff(x) + sum(raw.diff(t)*star[i].diff(x) for i, t in enumerate(tau))
    need(sy.expand(row-opt.diff(x)) == 0, "off-section transported row")
    print("free addresses, free guesses and the off-section field lift")


def separate_units():
    vectors = [sy.Matrix(v) for v in [(1, 0), (-1, 0), (0, 1), (0, -1)]]
    need(sum(vectors, sy.zeros(2, 1)).is_zero_matrix, "no linear term")
    moment = sum((v*v.T for v in vectors), sy.zeros(2))/4
    need(moment == sy.eye(2)/2, "independent queried units")
    # At zero kinetic density a null gradient still has a nonzero metric row.
    t = sy.Symbol("t")
    ginv = sy.diag(1+t, -1, -1, -1)
    mat = sy.Matrix([[1, 0], [1, 0], [0, 0], [0, 0]])
    matter = -3*(moment*mat.T*ginv*mat).trace()
    need(matter.subs(t, 0) == 0 and matter.diff(t) == -sy.Rational(3, 2),
         "null source is visible")
    print("four named units, null gradient retains metric response")


def hostile():
    # Hessian of the full 24-coordinate Palatini quadratic, including boosts.
    g = sy.diag(1, -1, -1, -1)
    I = sy.eye(4)
    gen = [g*(I[:, i]*I[:, j].T-I[:, j]*I[:, i].T) for i, j in faces]
    v = sy.symbols("t:24")
    K = [sum((v[6*i+j]*b for j, b in enumerate(gen)), sy.zeros(4))
         for i in axes]
    form = sum(((K[i]*K[j]-K[j]*K[i])*g)[i, j] for i, j in faces)
    hess = sy.hessian(form, v)
    need(hess.rank() == 24, "no free-connection kernel")
    # Independent (a,b) coefficients at one ordered entry yield -1/4
    # times (w_beta,w_alpha) after taking the skew part.
    for pairs, rank in [([(1, j) for j in axes], 2), ([(1, 1)]*4, 1)]:
        jac = sy.diag(*[-sy.Matrix([pairs[j], pairs[i]]).T/4
                        for _ in axes for i, j in faces])
        need(jac.rank() == 24*rank, "reachable relative connection")
        gram = sy.kronecker_product(hess, sy.diag(1, 2))
        need((jac.T*gram*jac).rank() == 24*rank, "nondegenerate pullback")
    print("free role sensitivity, Palatini Hessian det", hess.det(),
          "controlled ranks 48 and 24")


def ranks():
    t = sy.symbols("t", real=True)
    s = sy.sqrt(1-t*t)
    # Columns at three successive powers on a given pair, middle axis first.
    cols = sy.Matrix([[t, 1, t], [-s, 0, s]])
    a = 1/(4*(1-t*t))
    need((cols*sy.diag(a, 1-2*a, a)*cols.T-sy.eye(2)/2).applyfunc(
         sy.simplify).is_zero_matrix, "unpolarized root")
    rng = np.random.default_rng(311)
    U = np.linalg.qr(rng.normal(size=(21, 21)))[0]
    z = 2.**-20

    def price(n):
        return -np.log1p(-z*np.linalg.svd(U[n:, :n], compute_uv=False)**2).sum()
    need(all(abs(price(i+1)-price(i)) <= -np.log1p(-z) for i in range(20)),
         "rank perturbation")
    print("exact root mixture, two-sided excess-rank cost")


def mul(A, B):
    return np.einsum("...ij,...jk->...ik", A, B)


def sharp(A):
    return mul(eta, mul(A.swapaxes(-2, -1), eta))


def polar(A):
    # Newton on a near-identity Lorentz polar factor. No C or Cayley input.
    for _ in range(5):
        A = (A + sharp(np.linalg.inv(A)))/2
    need(np.max(abs(mul(sharp(A), A)-eye)) < 1.e-12, "polar accuracy")
    return A


def mixed(f, h, w, spy=False):
    a, b = np.array(marks).T
    values = f[..., idx]
    if spy:
        # Flat data. The illegal device sees all roles, including both signs.
        prior = (2*eta[:, None, :, None]*b - 2*eta[:, :, None, None]*a)
        values = values-prior
    power = w[:, None, None]*a + w[None, :, None]*b
    return -.125*np.sum(a*b*values*np.exp(h*power), axis=-1)


def experiment(c, H):
    # Every site of a two-periodic 4-D cell is a distinct 48-entry device.
    nodes = np.array(list(product((0, 1), repeat=4)))
    shift = [[np.ravel_multi_index(tuple((x+d[i]) % 2), (2,)*4)
              for x in nodes] for i in axes]
    rng = np.random.default_rng(196)
    noise = rng.normal(size=(2, len(nodes), 38))*.2
    w = np.array([.27, .16, -.22, .09])
    g0 = np.einsum("ni,ij,nj->n", Z, eta, Z)
    base = np.broadcast_to(g0, (len(nodes), 48))
    coeff = -3*np.einsum("i,ij,j->", w, eta, w)
    need(abs(coeff) > .02, "non-null")
    blocked = mixed(base, .0001, w, True)
    need(np.max(abs(blocked-eta)) < 1.e-7, "role leak cancels first jet")

    def density(h, f, u):
        L = polar(mul(eta, mixed(f, 0, w)))
        U = mul(polar(mul(eta, mixed(f, h, u))), sharp(L))
        res = np.zeros(len(nodes), dtype=U.dtype)
        for i, j in faces:
            P = mul(mul(U[:, i], U[shift[i], j]),
                    sharp(mul(U[:, j], U[shift[j], i])))
            res += (P-sharp(P))[:, i, j]*eta[j, j]/(2*h*h)
        return res

    eps = 1.e-18
    errors, local = [], []
    for h in (1/8, 1/16, 1/32, 1/64, 1/128):
        f, df = np.einsum("...j,ij->...i", noise, np.hstack([c, h*H]))
        f = f+base
        # Both raw table perturbations and the material response, off shell.
        u = density(h, f+1j*eps*df, w)
        v = density(h, f, (1+1j*eps)*w)
        errors.append(max(abs(u.mean().real-coeff), abs(u.mean().imag/eps),
                          abs(v.mean().imag/eps-2*coeff)))
        local.append(np.max(abs(u.imag/eps)))
    need(errors[-1] < .16*errors[0] and errors[-1] < .005, "summed response")
    need(local[-1] > .01, "pointwise convergence incorrectly assumed")
    print("summed value and variations", *[f"{i:.5g}" for i in errors])
    print("unsummed largest table response at last step", f"{local[-1]:.5g}")


if __name__ == "__main__":
    c, H = incidence()
    trees()
    ranks()
    balance()
    separate_units()
    hostile()
    experiment(c, H)
    print("declared task only, GR_closed=false")
