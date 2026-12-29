"""C6. Local identities (50), (53), (58) and the partial-system wave (60)."""
from itertools import combinations, permutations, product
from pathlib import Path
import sys

import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B4-09"))
from rows import site_rows

# Internal time last, spatial indices 0,1,2. Columns have the same order.
eta = sp.diag(-1, -1, -1, 1)
E = sp.Matrix([[3, 1, 2, 0], [1, 4, 1, 0], [0, 1, 3, 0], [1, -2, 1, 2]])
I = sp.eye(4)
pairs = list(combinations(range(3), 2))


def cross(v):
    a, b, c = v
    return sp.Matrix([[0, -c, b], [c, 0, -a], [-b, a, 0]])


def minors_and_boosts():
    # No assumption on the shift. Test the actual complementary minors.
    U = sp.Matrix(3, 3, sp.symbols("u:9"))
    e = E.copy()
    e[:3, :3] = U
    b = e.inv()
    flux = []
    for i, j in pairs:
        B = (e.det()*(b[i, :].T*b[j, :]-b[j, :].T*b[i, :])).applyfunc(sp.cancel)
        k = 3-i-j
        assert B[3, :] == sp.zeros(1, 4)
        assert B[:3, :3] == -E[3, 3]*sp.LeviCivita(i, j, k)*cross(U[:, k])
        flux.extend(B[a, c] for a, c in pairs)
    assert sp.Matrix(flux).jacobian(list(U)).rank() == 9
    boosts = [U[:, i].col_join(sp.Matrix([0])) for i in range(3)]
    boosts = [u*I[:, 3].T+I[:, 3]*u.T for u in boosts]
    b = E.inv()
    quad = sum((b*(boosts[i]*boosts[j]-boosts[j]*boosts[i])*b.T)[i, j]
               for i, j in permutations(range(3), 2))
    L = E[:3, :3].inv()*U
    assert sp.expand(quad-L.trace()**2+(L*L).trace()) == 0
    assert sp.hessian(quad, list(U)).rank() == 9
    M = sp.Matrix(3, 3, sp.symbols("m:9"))
    v = sp.Matrix(sp.symbols("v:3"))
    J = cross(v)
    assert (M*J+J*M.T-M.trace()*J+cross(M.T*v)).expand() == sp.zeros(3)
    print("exact: ranks of boost block and clover map 9, 9; axial action -M.T")


def plaquettes():
    # Positions in the fine grid, central vertex at the origin.
    o = sp.zeros(2, 1)
    ex, ey = sp.eye(2)[:, 0], sp.eye(2)[:, 1]
    R = {}
    for n, (i, j, r) in enumerate(product(range(-1, 2), range(-1, 2), range(2))):
        z = sp.Matrix([i, j])
        w = z + (ex if r == 0 else ey)
        if max(w) > 1:
            continue
        K = cross(sp.Matrix([((n+5)*a**2+3*n*n) % 17-8 for a in (1, 2, 3)]))/23
        P = (sp.eye(3)-K).inv()*(sp.eye(3)+K)
        R[tuple(z), tuple(w)] = P
        R[tuple(w), tuple(z)] = P.T

    def path(*vertices):
        p = sp.eye(3)
        for x, y in zip(vertices, vertices[1:]):
            p *= R[tuple(x), tuple(y)]
        return p

    # Start on the ray +x. Walk around the square in positive orientation.
    boundary = path(o, ex, ex+ey, ey, ey-ex, -ex, -ex-ey, -ey, ex-ey, ex, o)
    p, bad = sp.eye(3), sp.eye(3)
    for s, u in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        q = path(o, s*ex, s*ex+u*ey, u*ey, o)
        p *= q if s*u == 1 else q.T
        bad *= q
    assert p == boundary and bad != boundary
    # At the linear order each signed edge cancels or occurs once on the boundary.
    print("exact: four noncommuting loops reproduce boundary; unsigned product fails")


def axis(E):
    g = E.T*eta*E
    S = sp.zeros(4)
    for r in (1, 2, 3):
        S[r, 3] = S[3, r] = g[r, 0]
    if S[:, 3].is_zero_matrix:
        S[3, 3] = 1
    for a, b in product((1, 2), repeat=2):
        S[a, b] = (S[a, 3]*g[3, b]+S[3, b]*g[a, 3]-S[3, 3]*g[a, b])/g[3, 3]
    X = [sp.diag(0, -cross(S[1:, j])) for j in range(4)]
    assert X[3] != sp.zeros(4)
    assert sum((X[j][:, j] for j in range(4)), sp.zeros(4, 1)).is_zero_matrix
    full = []
    for r in range(4):
        for m, n in combinations(range(4), 2):
            B = I[:, m]*I[:, n].T-I[:, n]*I[:, m].T
            w = sum((B*g*X[j]-X[j]*g*B)[r, j] for j in range(4))
            if r == 0 or (r < 3 and n == 3):
                assert w == 0
            full.append(w)
    assert any(full)
    return np.array([np.array(E*x*g*E.inv(), dtype=float) for x in X])


class Field:
    def __init__(self, e, k, amplitude=1., rough=False):
        self.E, self.k = np.array(e, dtype=float), k
        self.amplitude, self.rough = amplitude, rough

    def e(self, p):
        result = np.broadcast_to(self.E, p.shape+(4,)).copy()
        if self.rough:
            result[..., :, :3] += .12*np.sin(p[..., :, None]+p[..., None, :3])
            result[..., 3, 3] *= 1+.1*np.cos(p[..., 1])
        return result

    def phi(self, p, a):
        return np.zeros(p.shape[:-1])

    def y(self, p, a):
        return np.zeros_like(p)

    def K(self, p, r, a):
        f = np.cos(1.7*p[..., 0])+.7*np.cos(np.pi*p[..., 0])
        if self.rough:
            f += np.sin(p[..., 2] - .8*p[..., 1])
        return self.amplitude*f[..., None, None]*self.k[r]


def full_stencil():
    pts = np.zeros((7, 4))
    pts[:, 0] = np.arange(7)
    eta_np = np.array(eta, dtype=float)

    def rows(field):
        return site_rows(field, pts, 1., eta_np, (0, 15))

    # Nonconstant tetrad and spatial rotations, unit time link, y=0.
    K = np.zeros((4, 4, 4))
    for r in range(3):
        K[r, :3, :3] = .4*np.array(cross(I[:3, r]), dtype=float)
    grad = rows(Field(E, K, rough=True))[1]
    assert np.max(abs(grad[:, :, :3, 3, :3])) < 1e-12
    K[2, 3, 0] = K[2, 0, 3] = .25
    changed = rows(Field(E, K, rough=True))[1]
    assert np.max(abs(changed[:, :, :3, 3, :3])) > .01
    print("stencil: spatial boost rows vanish for pure rotations; adding boost detected")

    for name, e in (("shift", E), ("orthogonal", I), ("oblique", sp.diag(E[:3,:3], 2))):
        k = axis(e)
        k /= np.max(abs(k))
        eps = 1e-5
        a, b = rows(Field(e, k, eps)), rows(Field(e, k, -eps))
        de, dk, dp, dy = [(A-B)/(2*eps) for A, B in zip(a, b)]
        partial = max(np.max(abs(x)) for x in (de, dp, dy, dk[:, :, 0], dk[:, :, :3, 3, :3]))
        other = np.max(abs(dk))
        assert np.isfinite(partial+other) and partial < 1e-7 and other > .01
        print(f"axis {name}: retained rows < 1e-7, full link max {other:.4f}")


def storage():
    birth = np.zeros(1, dtype=int)
    for j in range(1, 13):
        prev = birth
        birth = np.full(2**j, j)
        birth[::2] = prev
        f = (-1.)**birth
        assert np.array_equal(f[::2], (-1.)**prev)
        assert np.mean(birth**4)**.25 >= .8*j
        if j >= 2:
            assert np.mean((f-np.roll(f, 1))**2) >= 1
    print("storage: 12 levels; growing norm or nonvanishing one-step difference")


def passive_limit():
    # A stationary first jet with a varying shift. Determine the Levi-Civita
    # connection independently, by solving all torsion equations.
    db = [sp.Matrix(4, 4, lambda i, j: ((q+2)*(i+3)+j*j-i*j) % 11-4)
          for q in range(3)]+[sp.zeros(4)]
    variables = sp.symbols("o:24")
    omega = []
    for r in range(4):
        skew = sp.zeros(4)
        for n, (i, j) in enumerate(combinations(range(4), 2)):
            skew[i, j] = variables[6*r+n]
        omega.append(eta*(skew-skew.T))
    constraints = []
    for i, j in combinations(range(4), 2):
        constraints.extend(db[i][:, j]-db[j][:, i]+omega[i]*E[:, j]-omega[j]*E[:, i])
    mat, rhs = sp.linear_eq_to_matrix(constraints, variables)
    solution = dict(zip(variables, mat.inv()*rhs))
    omega3 = omega[3].subs(solution)
    g = E.T*eta*E
    theta = g[:, 3]
    grad = sp.Matrix([2, -3, 7, 0])/15
    W = eta*E.inv().T*grad
    C = (E[:, 3]*W.T-W*E[:, 3].T)*eta
    d = sp.Matrix(4, 4, lambda i, j: (db[i].T*eta*E+E.T*eta*db[i])[3, j])
    dtheta = d-d.T
    extra = theta*grad.T-grad*theta.T
    B = E.inv()*(omega3+C)*E
    assert g*B == -dtheta/2+extra
    assert g*B != dtheta/2+extra and g*B != -dtheta/2-extra
    assert g*E.inv()*(4*W) == 4*grad
    print("exact: stationary shift and matter in (61); both sign reversals fail")


if __name__ == "__main__":
    minors_and_boosts()
    plaquettes()
    full_stencil()
    storage()
    passive_limit()
