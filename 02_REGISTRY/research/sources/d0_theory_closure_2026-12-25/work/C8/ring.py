"""C8. Test the ten-site obstruction at the critical exponent."""
from itertools import product
import numpy as np
import sympy as sp
from check import BASE, ETA, G, PAIRS, EYE, I, symbol, wedge, site_rows


def pairing(n, C, A, f):
    # Independent map (62) to the 24+4 internal rows.
    u = A.trace()*n-A.T*n
    B = [-2*(wedge(u, EYE[:, i])-wedge(n, A[i, :].T)) for i in I]
    v = C*A.T*n-(C*A).trace()*n+(C-C.trace()*EYE)*n*f
    return sp.Matrix([m[i, j] for m in B for i, j in PAIRS]+list(v))


def angle():
    cases = ([2, 1, 0, 0], [2, -1, 4, 0], [0, 1, -1, 0],
             [sp.Rational(1, 5), sp.Rational(1, 3), sp.Rational(1, 17), 0])
    for t in cases:
        t = sp.Matrix(t)
        C = sp.diag(*(1/(1+x*x) for x in t))
        s = 2*C*t
        H = symbol(G, t)
        L = sp.Matrix.hstack(*(pairing(s, C, EYE[:, i]*EYE[:, j].T, 0)
                               for i, j in product(I, I)),
                             pairing(s, C, sp.zeros(4), 1))
        assert L == H[:17, 1:].T
        n = s/s.norm()
        P = EYE-n*n.T
        d = P*C*n
        b = C.trace()-(n.T*C*n)[0]
        J = P+d*n.T/b
        assert (J*(d-b*n)).applyfunc(sp.simplify).is_zero_matrix
        p = pairing(n, C, n*n.T, 0)
        assert p[:24, :].is_zero_matrix
        assert (p[24:, :]-d).applyfunc(sp.simplify).is_zero_matrix
        for i in I:
            x = EYE[:, i]
            v = pairing(n, C, x*n.T, 0)
            assert v[:24, :].is_zero_matrix
            diff = J*v[24:, :]-d*(n.T-d.T/b)*x
            assert diff.applyfunc(sp.simplify).is_zero_matrix
        # This rank increases by one away from the 13 rays.
        assert L.rank() == 13+int(not d.is_zero_matrix)
    print("Exact: 17 x 28 blocks, ranks 13/14, test nn^t and retained scalar (65)")


def limiting_form():
    metrics = (G, sp.diag(-1, -1, -1, 1),
               sp.Matrix(BASE).applyfunc(sp.Rational).T*sp.diag(1, -1, -1, -1)
               * sp.Matrix(BASE).applyfunc(sp.Rational))
    directions = ([1, 0, 0, 0], [1, 2, 2, 0], [-2, 3, 6, 0], [0, 3, 4, 0])
    for direction in directions:
        n = sp.Matrix(direction)
        n /= n.norm()
        P = EYE-n*n.T
        L = sp.Matrix.hstack(*(pairing(n, EYE, EYE[:, i]*EYE[:, j].T, 0)
                               for i, j in product(I, I)),
                             pairing(n, EYE, sp.zeros(4), 1)).T
        assert L.rank() == 13
        K = sp.Matrix.hstack(*L.nullspace())
        gauge = sp.zeros(28, 6)
        for i in I:
            gauge[6*i:6*i+6, :] = sp.eye(6)*n[i]
        assert (L*gauge).is_zero_matrix and gauge.rank() == 6
        assert gauge[18:, :].is_zero_matrix
        for g in metrics:
            H = symbol(g, [0]*4)[17:, 1:]
            R = K.T*H*K
            assert R.rank() == 9 and (K.T*H*gauge).is_zero_matrix
            sol = K*R.gauss_jordan_solve(-K.T[:, 24:]*P)[0]
            inv = g.inv()
            B = inv-inv*n*n.T*inv/(n.T*inv*n)[0]
            assert sol[24:, :] == -4*B/3
            assert not sol[18:, :].free_symbols
            # B restricted to the two spatial directions transverse to n.
            basis = sp.Matrix.hstack(*n[:3, :].T.nullspace())
            N = -basis.T*B[:3, :3]*basis
            assert N[0, 0] > 0 and N.det() > 0
    # A spacelike inverse block is essential: one plus on the active block.
    n, d = EYE[:, 0], EYE[:, 1]+EYE[:, 2]
    inv = sp.diag(-1, -1, 1, -1)
    B = inv-inv*n*n.T*inv/(n.T*inv*n)[0]
    assert (d.T*B*d)[0] == 0 and not (B*d).is_zero_matrix
    print("Exact: 12 limits, rank 9, 6 frame modes, z=-4 G_n U/3, definite sign")
    print("Control: the sign fails if the active inverse block is indefinite")


def sensor_row():
    rng = np.random.default_rng(713)
    row = rng.normal(size=(4, 4))*.015
    k = np.array([2., 1., -3., 0.])
    L = np.array([1., -3., 4., 0.])
    h = .125

    class Data:
        def e(self, p):
            return BASE+np.cos(3*p@k)[..., None, None]*row

        def phi(self, p, sector):
            return (1 if sector == 0 else -2)*.04*np.sin(2*p@L)

        def K(self, p, r, sector):
            return np.zeros(p.shape[:-1]+(4, 4))

        def y(self, p, sector):
            return np.zeros(p.shape)

    f = Data()
    nodes = h*rng.integers(-3, 4, size=(5, 4))
    gy = site_rows(f, nodes, h, ETA, (0, 15))[-1]
    eye = np.eye(4)

    def formula(i, j):
        total = np.zeros(4)
        for sign in (-1, 1):
            for off, weight in ((-1, 1), (0, 2), (1, 1)):
                p = x+h*(sign*eye[j]+off*eye[i])
                total += sign*weight*np.exp(f.phi(p, sector))*f.e(p)[:, i]
        return total/(8*h)

    for r, x in enumerate(nodes):
        for a, sector in enumerate((0, 15)):
            inv = np.linalg.inv(f.e(x))
            y = np.zeros(4)
            for i, j in product(I, I):
                mat = np.outer(inv[i], inv[j])
                y -= (mat.T-mat)@(formula(i, j)-formula(j, i))
            y *= np.linalg.det(f.e(x))/(8*np.exp(f.phi(x, sector)))
            assert np.linalg.norm(y-gy[a, r]) < 1.e-12
    assert np.max(abs(gy)) > .01
    print("Both sensors: formula (55) matches site_rows for nonconstant e and Phi to 1e-12")


def scale_check():
    # Rational half-angle tangents. Approaches every signed ray with every
    # noncollinear perturbation among the coordinate vectors.
    q_count = 0
    axes = [a for a in product((-1, 0, 1), repeat=3) if a > (0, 0, 0)]
    assert len(axes) == 13

    def pulled(t):
        # d times nu_0 or another component of nu, removing the square root.
        C = sp.diag(*(1/(1+x*x) for x in t))
        s = 2*C*t
        P = EYE-s*s.T/s.dot(s)
        return P*C*(s*s.T/s.dot(s))

    for a in axes:
        v = sp.Matrix([*a, 0])
        for b in EYE[:, :3].columnspace():
            if sp.Matrix.hstack(v, b).rank() != 2:
                continue
            for j in (4, 7, 12):
                tau = sp.Rational(1, 2**j)
                t = tau*(v+tau**2*b)
                fine = pulled(t)
                coarse = pulled(t.applyfunc(lambda z: 2*z/(1-z*z)))
                diff = fine-coarse/4
                assert not fine.is_zero_matrix
                assert fine.norm()**2 >= tau**8/50
                assert fine.norm()**2 <= 20*tau**8
                assert diff.norm()**2 <= 500*tau**4*fine.norm()**2
                assert 2*(fine-coarse).norm()**2 > fine.norm()**2
                q_count += 1
    print("Exact: near-ray factor 1/4 and failure for 1 at", q_count, "dyadic inputs")


def sampling():
    # Fixed dyadic cells; critically rough record plus a deliberately aliased
    # component. Compare the two sampled Fourier coefficients at one physical p.
    for j in range(5, 13):
        n, h = 2**j, 2.**(-j)
        x = np.arange(n)*h
        p = max(1, n//32)
        v = sum(2.**(-m/2)*np.sin(2*np.pi*2**m*x) for m in range(j))
        alias = np.sqrt(h)*np.cos(2*np.pi*(n//2-p)*x)
        phase = np.exp(-2j*np.pi*p*x)

        def difference(a):
            return np.mean(a*phase)-np.mean((a*phase)[::2])

        assert abs(difference(v)) < 1.e-12
        assert abs(abs(difference(v+alias))-.5*np.sqrt(h)) < 1.e-12
        assert abs(difference(v+alias/np.sqrt(h))) > .49
    print("Sampling: a fine alias costs sqrt(h)/2; dropping the modulus gives order one")


if __name__ == "__main__":
    sensor_row()
    angle()
    limiting_form()
    scale_check()
    sampling()
