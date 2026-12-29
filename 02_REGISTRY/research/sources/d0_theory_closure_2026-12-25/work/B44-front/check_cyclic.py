"""Two adjacent levels and a cyclic change of start after scalar contraction."""
from functools import lru_cache
from math import isqrt

import sympy as sp

from check_corner_price import PAIRS, SKEW, act, cay, scalar, wedge
from check_endpoints import NULL, O, rank
from check_versions import E, GEN, I, Q, R, ZERO, axis, eta, norm

DEGEN = (I+axis[1]*axis[0].T).inv().T


def algebra():
    """Signed field (13), the last skew component (15), and the blind column."""
    total = degenerate = controls = 0
    for e in (I, DEGEN, E, NULL, NULL.inv().T):
        b = e.inv().T
        g = e.T*eta*e
        inv = g.inv()
        for r in (*axis, e.inv()*(axis[0]+axis[1]), sp.Matrix([1, 2, -3, 4])):
            def col(l, v):
                return sp.Matrix([a for i, j in PAIRS for a in
                                l.T*(b[:, i]*r[j]-b[:, j]*r[i])-b[:, i]*v[j]+b[:, j]*v[i]])
            weak = sp.Matrix.hstack(*[col(k, ZERO) for k in GEN], *[col(O, v) for v in axis])
            assert rank(weak) == 10
            controls += 1
        for i, j in PAIRS:
            a = inv*wedge(axis[i], axis[j])
            assert a.T*g+g*a == O and sp.trace(a) == 0
            coords = [k for k in R if k not in (i, j)]
            assert all(a[:, k] == ZERO for k in coords)
            assert all(act(a, y)[i, j] == 0 for y in SKEW)
            target = a*inv
            assert target == -target.T
            assert any(target[k, l] for k, l in PAIRS if (k, l) != tuple(coords))
            if not inv[[i, j], [i, j]].det():
                assert not target[i, j]
                degenerate += 1
            total += 1
    assert degenerate > 0
    print("signed tangent ranks 10/10:", controls, "planes:", total, "degenerate:", degenerate)

    # One Lorentz generator of the unobserved tangent at two old endpoints,
    # five consecutive points of the finer level, and a common change of frame.
    def sequence(length):
        old0, old1, change, *fine = sp.symbols("x z c f0:" + str(length+1))
        equations = [old0+old1, *[p+q for p, q in zip(fine, fine[1:])],
                     fine[0]-old0-change, fine[-1]-old1-change]
        matrix, _ = sp.linear_eq_to_matrix(equations, [old0, old1, change, *fine])
        return [tuple(v[:2]) for v in matrix.nullspace() if any(v[:2])]

    even, odd = sequence(4), sequence(3)
    assert not even and odd
    print("coarse alternating directions, 4 children:", 6*len(even), "3 children:", 6*len(odd))


def delta(i):
    return axis[i]*axis[(i+2) % 4].T/4


def signed(a):
    i = next(i for i in R if a[i])
    assert abs(a[i]) == 1 and a == a[i]*axis[i]
    return i, a[i]


def signed_shift(n):
    """Predict the shifted D3 response from rounded scalar e and ell probes only."""
    from check_d3 import PROFILE, SIGNS, secants
    step, eps, width = Q(1, n), Q(1, n**6), n**12*isqrt(n)
    recovered = []
    for value in PROFILE:
        y = step*value*axis[0]
        def read(z, at_e):
            frame = I+z*axis[1]*axis[0].T if at_e else I
            motion = axis[1] if at_e else (axis[0]+axis[1])
            return scalar(0, 1, frame, I, z*step*motion/2, y, width)
        de, dl = [(read(eps, v)-read(-eps, v))/(2*eps) for v in (True, False)]
        # B is unchanged if the frame is reversed. The ell probe fixes rho.
        assert de == dl and dl != 0
        assert -2*dl/step == y[0]
        recovered.append(-2*dl/step)
    for j in range(4):
        expected = n*(recovered[(j+1) % 4]-recovered[(j-1) % 4])/4
        limit, lines = secants(n, j, 1, 1)
        assert abs(expected) > limit and all(lines['e', 2, 2, s] == expected for s in SIGNS)
    print(f"n={n}: one e and one ell probe at each phase, both shifted e22 sides recovered")


def cycle(n):
    h, theta, eps = Q(1, n), Q(1, n*isqrt(n)), Q(1, n**6)
    width = n**12*isqrt(n)
    turn = [GEN[i]+GEN[(i+2) % 6]/2 for i in R]
    par = [GEN[(i+1) % 6]/2-GEN[(i+3) % 6]/4 for i in R]

    @lru_cache(None)
    def node(x):
        phase = (-1)**(int(sum(x)) % 2)
        f = NULL*(I+h*sum((x[k]*delta(k) for k in R), O))
        value = 1+h*sum((k+1)*x[k]/8 for k in R)
        y = f*sp.Matrix([Q(1, 4), Q(phase, 8), -Q(1, 2), Q(1, 4)])
        assert all((a/eps).is_integer and abs(a) < 8 for a in (*f, value, *y))
        return f, value, y

    def step(x, u):
        i, s = signed(u)
        p = x if s > 0 else x+u
        a = s*(h*turn[i]+(-1)**(int(sum(p)) % 2)*theta*par[i])
        assert all((v/eps).is_integer and abs(v) < 8 for v in a)
        return a

    def probe(x, steps, slot, i, j):
        # Keep the external order i,j even after changing the start.
        sites = [x]
        for u in steps:
            sites.append(sites[-1]+u)
        assert sites[-1] == x
        frames, lengths, origins = zip(*(node(tuple(z)) for z in sites))
        e, y = frames[0], origins[0]
        a = e.inv()
        rho = a*y
        g = e.T*eta*e
        angles = [step(z, u) for z, u in zip(sites, steps)]

        def direct(change):
            p, shift = I, ZERO
            for k, u in enumerate(steps):
                before = p
                p = p*cay(angles[k]+(change if k == slot else O))
                shift += h*(before*frames[k]*lengths[k]+p*frames[k+1]*lengths[k+1])*u/(2*lengths[0])
            return scalar(i, j, e, p, shift, y, width)

        # In normalized coordinates instead of direct multiplication above.
        v = [I]
        for k, angle in enumerate(angles):
            v.append(v[-1]*frames[k].inv()*cay(angle)*frames[k+1])
        c = v[4]-I
        assert c.T*g+g*c+c.T*g*c == O
        suffix = sum((h*v[l]*lengths[l]*steps[k]/(2*lengths[0])
                      for k in R for l in (k, k+1) if l > slot), ZERO)
        m = frames[slot].inv()*(I-angles[slot]/2).inv()
        rows = []
        for gen in SKEW:
            answer = (direct(eps*gen*eta)-direct(-eps*gen*eta))/(2*eps)
            yt = frames[slot].det()*m*gen*m.T
            z = v[slot]*yt*v[slot].T/v[slot].det()
            q = z*g*(I+c)*g.inv()
            w = z*g*suffix*rho.T
            shift = w[i, j]-w[j, i]
            raw = answer-shift
            assert abs(raw-q[i, j]+q[j, i]) < 128/(width*eps)
            error = raw-2*z[i, j]+act(c, z)[i, j]
            assert abs(error) < 4096*theta**2
            rows.append((raw, z, shift))
        return rows, v, c

    common = single = missing = size = 0
    for i, j in PAIRS:
        u, v = axis[i], -axis[j]
        l, t, c = probe(ZERO, (u, v, -u, -v), 1, i, j)
        r, _, d = probe(u, (v, -u, -v, u), 0, i, j)
        assert t[1]*d == c*t[1]
        size = max(size, norm(c))
        for (a, z, s), (b, y, w) in zip(l, r):
            assert z == t[1]*y*t[1].T/t[1].det()
            common = max(common, abs((a-b)-2*(z[i, j]-y[i, j])))
            single = max(single, abs(a-2*z[i, j]))
            missing = max(missing, abs(s-w))
    print(f"n={n}: max |C|/theta={float(size/theta):.6f}, single/theta={float(single/theta):.6f}, "
          f"cyclic/(h theta)={float(common/(h*theta)):.6f}, omitted shift/h={float(missing/h):.6f}")
    assert theta/16 < size < 128*theta and theta/16 < single < 128*theta
    assert common <= 512*h*theta and missing > h/16


if __name__ == "__main__":
    algebra()
    for n in (64, 256, 1024):
        cycle(n)
        signed_shift(n)
