"""Scalar contributions after the minor, before summing words. Exact rational controls."""
from itertools import combinations, permutations
from math import isqrt

import sympy as sp

from check_versions import D, E, GEN, I, Q, R, WORDS, ZERO, Record, axis, eta, norm, rounded

PAIRS = list(combinations(R, 2))
SKEW = [g*eta for g in GEN]


def wedge(a, b):
    return a*b.T-b*a.T


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cay(k):
    return 2*(I-k/2).inv()-I


def act(a, b):
    return a*b+b*a.T


def ranks(e):
    """Unknown frame plus four arbitrary outgoing K. Repeat with a local section."""
    b = e.inv().T
    outputs = [(i, wedge(b[:, i], b[:, j])) for i, j in permutations(R, 2)]

    def column(h, direction=None, l=None):
        z = sp.trace(h)*I/2-h.T
        values = []
        for i, biv in outputs:
            a = act(z+l if direction == i else z, biv)
            values.extend(a[p, q] for p, q in PAIRS)
        return sp.Matrix(values)

    unit = [r*s.T for r in axis for s in axis]
    free = sp.Matrix.hstack(*[column(h) for h in unit])
    section = sp.Matrix.hstack(*[column(eta*(axis[i]*axis[j].T+axis[j]*axis[i].T))
                                for i in R for j in range(i, 4)])
    rotations = sp.Matrix.hstack(*[column(sp.zeros(4), i, g.T/2) for i in R for g in GEN])
    def rank(matrix):
        return matrix.to_DM().rank()

    assert rank(rotations) == 24
    assert rank(section.row_join(rotations)) == rank(free.row_join(rotations)) == 34
    for g in GEN:
        z = sp.trace(g)*I/2-g.T
        assert z*eta+eta*z.T == sp.zeros(4)
        assert all(act(z+g.T, biv) == sp.zeros(4) for i, biv in outputs)
    # A regular Cayley edge away from zero. Rank for each choice of the common line.
    k = GEN[1]/2+GEN[3]-GEN[5]/4
    inverse = (I-k/2).inv()
    for i in R:
        cols = []
        for g in GEN:
            a = inverse.T*g.T/2
            vals = []
            for j, biv in outputs:
                if i == j:
                    c = act(a, inverse.T*biv*inverse)
                    vals.extend(c[p, q] for p, q in PAIRS)
            cols.append(sp.Matrix(vals))
        assert rank(sp.Matrix.hstack(*cols)) == 6


def scalar(i, j, e, p, s, y, width):
    a = e.inv()
    v = (p*eta+s*y.T)*a.T
    if width:
        v = rounded(v, width)
    w = a*v
    return e.det()*(w[i, j]-w[j, i])


def cases(n):
    data = Record(n)
    d = E.det()
    delta, h = Q(1, data.m), Q(1, n)
    first = [h*(GEN[i]+GEN[(i+2) % 6]/2) for i in R]
    scale = Q(data.m, data.width)
    wrong, nonzero = 0, 0
    coefficients = {}
    for word in WORDS:
        i, sign, j, other = word
        u, v = sign*axis[i], other*axis[j]
        values = [data.meter(z) for z in (ZERO, u, u+v, v, ZERO)]
        b = d*wedge(D[i, :].T, D[j, :].T)
        k, m = sign*first[i], other*first[j]
        a, c = I-k/2, I-m/2
        prefix = data.prefixes(word)
        p, s = data.loop(ZERO, word)
        assert prefix[1] == cay(k) and prefix[2] == cay(k)*cay(m)
        assert scalar(i, j, E, p, s, data.y, None) == dot(b, p*eta+s*data.y.T)
        steps = (u, u+v, v-u, -u-v, -v)
        pieces = [h*prefix[l]*E*steps[l]*values[l]/(2*values[0]) for l in range(5)]
        assert sum(pieces, ZERO) == s
        two = s-pieces[0]-pieces[1]
        one = s-pieces[0]
        vi = E*u
        assert one == s-h*vi/2

        def measured(e=E, rotation=p, shift=s, y=data.y):
            return scalar(i, j, e, rotation, shift, y, data.width)

        def test(fun, exact):
            dif = (fun(delta)-fun(-delta))/(2*delta)
            assert abs(dif-exact) < 32*scale
            return dif

        # (4), (9), (10), (15), derivative with respect to y.
        grad = []
        for z in axis:
            exact = sign*h*dot(b, z*data.y.T)/2
            test(lambda t: measured(E+t*z*axis[i].T, shift=s+t*sign*h*z/2), exact)
            grad.append(test(lambda t: measured(y=data.y+t*z), dot(b, s*z.T)))
        assert norm(sp.Matrix(grad)-b.T*s) < 32*scale
        full = D*(p*eta+s*data.y.T)*D.T
        skew = full-full.T
        for l in set(R)-{i, j}:
            # Add single-letter tests AFTER rounding. No multi-letter version.
            answers = sp.Matrix([(measured(E+delta*z*axis[l].T)-measured(E-delta*z*axis[l].T))
                                 /(2*delta) for z in axis])
            assert abs(answers.dot(E[:, l])-d*skew[i, j]) < 32*scale
            assert abs(answers.dot(E[:, i])+d*skew[l, j]) < 32*scale
            assert abs(answers.dot(E[:, j])+d*skew[i, l]) < 32*scale
        for l in (1, 2, 3):
            z = axis[(l+i) % 4]
            ds = h*steps[l][i]*prefix[l]*z*values[l]/(2*values[0])
            test(lambda t: measured(shift=s+t*ds), dot(b, ds*data.y.T))
        move = prefix[1]*E*(u+v)*h/(2*values[0])
        line = D*prefix[1]*E*(u+v)
        row = sp.Matrix([[-line[j], line[i]]])
        coeff = (row*data.rho[[i, j], :])[0]/values[0]
        assert 2*dot(b, move*data.y.T)/(h*d) == coeff
        val = test(lambda t: measured(shift=s+t*move), coeff*h*d/2)
        coefficients[i, sign, j, other] = row, 2*val/(h*d)

        # Exact gauge identity (6). The recorded first edge goes back from the corner.
        for x in SKEW:
            g = x*eta
            left = (I+k/2)*x*(I+k/2).T
            right = c*x*c.T
            rev = a.inv()*left*a.inv().T*eta
            f_u = dot(b, rev*(p*eta+one*data.y.T))
            next_h = prefix[1]*c.inv()*right*c.inv().T*eta*prefix[1].inv()
            f_v = dot(b, next_h*(p*eta+two*data.y.T))
            frame = prefix[1]*g*prefix[1].inv()*pieces[1]
            f_e = dot(b, frame*data.y.T)
            assert -f_u+f_v+f_e == 0
            wrong += int(f_u+f_v+f_e != 0)
            nonzero += int(f_e != 0)

            # (11), and an independent second-edge derivative. Read after the minor.
            for edge, raw, base, tail in ((1, k, I, one), (2, m, prefix[1], two)):
                def varied(t):
                    change = base*cay(raw+t*g)*cay(-raw)*base.inv()
                    return measured(rotation=change*p, shift=s+(change-I)*tail)

                inv = (I-raw/2).inv()
                direct = base*inv*x*inv.T*eta*base.inv()
                target = dot(b, direct*(p*eta+tail*data.y.T))
                test(varied, target)
                if edge == 1:
                    leading = dot(b, direct*eta)
                    assert leading == dot(inv.T*b*inv, x)
    for i, sign, j, other in WORDS:
        if other == 1:
            r1, l1 = coefficients[i, sign, j, 1]
            r2, l2 = coefficients[i, sign, j, -1]
            mat = r1.col_join(r2)
            assert abs(mat.det()) > 1
            answer = mat.inv()*sp.Matrix([l1, l2])
            assert norm(answer-data.rho[[i, j], :]/data.meter(ZERO)) < 128*scale/h
    assert wrong and nonzero
    print(f"n={n}, words={len(WORDS)}, gauge={6*len(WORDS)}, wrong sign detected={wrong}, moving frame term={nonzero}, two signs={len(coefficients)//2}")


def separation(n):
    """One contracted change before adding all old words separates the D3 pair."""
    h, delta = Q(1, n), Q(1, n**6)
    width = n**12*isqrt(n)
    out = []
    for bit in (0, 1):
        y = bit*h*axis[0]

        def f(t):
            return scalar(0, 1, I+t*axis[1]*axis[0].T, I, t*h*axis[1]/2, y, width)

        out.append((f(delta)-f(-delta))/(2*delta))
    assert out == [0, -h**2/2]
    print(f"D3 n={n}, signed derivative of one old contribution={out}")


if __name__ == "__main__":
    null = sp.Matrix([[1, 1, 1, 1], [-1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    assert null.det() > 0 and not any((null.T*eta*null).diagonal())
    for frame in (I, E, null, null.inv().T):
        ranks(frame)
    print("4 frames including four null axes and four null dual axes: K rank 24, with e 34/40, in a section 34/34")
    for size in (64, 1024):
        cases(size)
        separation(size)
