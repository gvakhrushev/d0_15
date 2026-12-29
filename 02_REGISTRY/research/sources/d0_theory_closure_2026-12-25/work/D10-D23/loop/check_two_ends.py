"""Exact checks of the measured two-endpoint operator, not its limiting argument."""
from itertools import combinations

import sympy as sp

from check_contracted import matrix, price
from check_origin_row import ETA, I, M, N, O, R, T, mixed_data, norm, raw_words
from check_parity import issuer


PAIRS = list(combinations(range(4), 2))
FULL = [(i, j) for i in range(4) for j in range(4)]
H = R(1, N)
DELTA = R(1, M)


def wedge(i, j):
    return I[:, i]*I[:, j].T-I[:, j]*I[:, i].T


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def images(g, i, change):
    first = list(change.T*g+g*change)
    other = []
    for j in range(4):
        if j == i:
            continue
        e = wedge(i, j)
        z = sp.trace(change)*e-change.T*e-e*change
        other.extend(z[a, b] for a, b in PAIRS)
    return sp.Matrix(first+other)


def design(g, i):
    return sp.Matrix.hstack(*(images(g, i, I[:, a]*I[:, b].T) for a, b in FULL))


def pf(m):
    return m[0, 1]*m[2, 3]-m[0, 2]*m[1, 3]+m[0, 3]*m[1, 2]


def complement(i, j):
    k, l = [z for z in range(4) if z not in (i, j)]
    return k, l, sp.LeviCivita(i, j, k, l)


def star(m):
    z = sp.zeros(4)
    for i, j in PAIRS:
        k, l, eps = complement(i, j)
        z += eps*m[i, j]*wedge(k, l)
    return z


def recover(areas):
    d = pf(areas[0, 1]+areas[2, 3])
    assert d > 0

    def unit(i, j):
        k = next(z for z in range(4) if z not in (i, j))
        a, b, eps = complement(k, j)
        return areas[i, k]*(eps*star(areas[a, b]))/d

    diag = unit(0, 1)*unit(1, 0)
    cols = [diag]+[unit(i, 0) for i in range(1, 4)]
    choices = [sp.Matrix.hstack(*(col[:, s] for col in cols)) for s in range(4)]
    mat = max(choices, key=norm)
    assert mat.det() > 0
    return (d*mat.det())**R(1, 4)*mat.inv().T


def geometry():
    # Four null columns, then four null dual columns.
    e = sp.Matrix([[1, 1, 1, 1], [1, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]])
    assert e.det() > 0 and all((e.T*ETA*e)[i, i] == 0 for i in range(4))
    e2 = sp.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [1, 0, 1, 0], [0, 0, 0, 1]])
    k = (wedge(0, 2)/3+wedge(1, 3)/7-wedge(0, 3)/11)*ETA
    a = I-k/2
    b = I+k/2
    rot = a.inv()*b
    assert rot.T*ETA*rot == ETA and rot.det() == 1
    assert (I+rot.inv()).inv()*(rot-rot.inv()) == rot-I
    for frame in (I, e, e.inv().T, e2):
        g = frame.T*ETA*frame
        areas = {(i, j): frame.det()*frame.inv().T*wedge(i, j)*frame.inv()
                 for i, j in FULL if i != j}
        assert recover(areas) in (frame, -frame)
        for i in range(4):
            op = design(g, i)
            assert op.to_DM().rank() == 16
            assert op[:16, :].to_DM().rank() == 10
            assert op[16:, :].to_DM().rank() < 16
        nav = frame.inv()*rot*e2
        assert nav.T*g*nav == e2.T*ETA*e2
        for i, j in PAIRS:
            E = wedge(i, j)
            l = frame.inv()*a.inv()
            r = e2.inv()*b.inv()
            left = frame.det()*l.T*E*l
            right = e2.det()*r.T*E*r
            inside = nav.det()*nav.inv().T*E*nav.inv()-E
            assert right-left == frame.det()*l.T*inside*l
    other = sp.Matrix([[0, -2, 0, 0], [3, 0, 1, 0], [1, 1, 4, 0], [0, 1, -2, 5]])
    assert other.det() > 0
    areas = {(i, j): other.det()*other.inv().T*wedge(i, j)*other.inv()
             for i, j in FULL if i != j}
    assert recover(areas) in (other, -other)
    print("Pfaffian, 4D dual and reconstruction up to sign: five frames OK")
    print("four bases, 16 directed systems: rank 16 with metric, 10 from metric alone")
    print("endpoint equality with signed inverse, determinant and 24 minors: OK")



def first_edge(rec, read, mark, i, sign, directions, probes):
    def tables(point=None, delta=0, idx=0):
        def varied(x):
            fields = list(read(x))
            if x == point:
                fields[idx] += delta
            return tuple(fields)
        _, data = raw_words(rec, varied, mark, 0, rec.late_marker_table(), pivot=i)
        return {j: entry for (j, s, t), entry in data.items() if s == sign and t == 1}

    current = matrix(read, O)
    b = current.inv()
    det = current.det()
    y = sp.Matrix(read(O)[66+4*mark:70+4*mark])/M
    loc = rec.move(O, i, sign)
    index = 16+24*mark+6*i
    k = sum((read(loc)[index+r]*d for r, d in enumerate(directions)), sp.zeros(4))*sign/M
    A = I-k/2
    ai = A.inv()
    central = tables()
    recovered = {j: sp.zeros(4) for j in central}
    rest = {j: sp.zeros(4) for j in central}
    tol = R(512, M**2)+R(64*M, T)
    assert tol < H**5
    for r, X in enumerate(probes):
        lower = tables(loc, -1, index+r)
        upper = tables(loc, 1, index+r)
        for j, (loop, _, _) in central.items():
            Q, shift = loop[:4, :4], loop[:4, 4]
            B = det*b.T*wedge(i, j)*b
            W = ai.T*B*ai
            tang = ai*X*ai.T*ETA
            offset = H*sign*current[:, i]/2
            formula = dot(B, tang*(Q*ETA+(shift-offset)*y.T))
            # Remove the order signs of the loop and of the negative edge.
            issued = sign*(price(current, upper[j][2], i, j, 1, 1)
                           - price(current, lower[j][2], i, j, 1, 1))/(2*DELTA)
            assert abs(issued-formula) < tol
            bias = dot(B, X*ETA*offset*y.T)
            truth = dot(W, X)
            assert abs(issued+bias-truth) < 1024*H**2
            recovered[j] += X*(issued+bias)/2
            rest[j] += X*issued/2
    return recovered, rest, current, 2*ai-I


def observed():
    rec = issuer()
    directions = [sp.Matrix(v.astype(int).tolist()) for v in rec.scene.old.bases]
    probes = [X*ETA for X in directions]
    assert sp.Matrix([[dot(x, y) for x in probes] for y in probes]) == 2*sp.eye(6)
    base = mixed_data()
    i = 1
    # Keep the selected physical edge and translate the second start to the origin.
    step = rec.move(O, i, 2)

    def past(x):
        return base(tuple(p+q for p, q in zip(x, step)))

    for mark in (0, 1):
        F, raw, e, rot = first_edge(rec, base, mark, i, 1, directions, probes)
        G, rev, ep, back = first_edge(rec, past, mark, i, -1, directions, probes)
        assert rot*back == I
        nav = e.inv()*rot*ep
        g, gp = e.T*ETA*e, ep.T*ETA*ep
        A = design(g, i)
        # A nonzero 16 x 16 minor realizes a bounded left inverse on this chart.
        inds = list(A.T.rref()[1])
        left = A[inds, :].inv()

        def estimate(a, b):
            y = list(gp-g)
            for j in sorted(a):
                z = e.T*(b[j]-a[j])*e/e.det()
                y += [z[u, v] for u, v in PAIRS]
            vec = left*sp.Matrix([y[r] for r in inds])
            return sp.Matrix(4, 4, list(vec))

        corrected = norm(I+estimate(F, G)-nav)
        uncorrected = norm(I+estimate(raw, rev)-nav)
        assert corrected < H**2/125
        assert uncorrected > H/6
        print("mark", mark, "N error < h^2/125; without shift correction > h/6")


def jump():
    rec = issuer()
    budget = 16*192*3*(16*T)**3*(N//16)**4
    J = wedge(2, 3)
    assert sp.Matrix(rec.scene.old.bases[5].astype(int).tolist()) == -J
    a = I-J/16
    rot = 2*a.inv()-I
    assert rot.T*ETA*rot == ETA and rot.det() == 1
    diff = a.inv().T*wedge(0, 2)*a.inv()-wedge(0, 2)
    assert diff == (-wedge(0, 2)+16*wedge(0, 3))/257
    rounded = rot.inv().applyfunc(lambda x: sp.floor(M*x+R(1, 2)))
    assert norm(rot*rounded/M-I) < 2*DELTA
    for offset in (0, 1):
        def read(x):
            layer = (x[0]//2+offset) % 2
            row = [int(a) for a in (rounded if layer else M*I)]
            angles = 24*[0]
            angles[5] = (2*layer-1)*(M//8)
            return tuple(row+2*angles+[M, M]+8*[0])
        rows = rec.issued_differences(N, read, rec.late_marker_table(),
                                      widths=(M, T), separate=True)
        assert len(rows) == 74 and all(len(r) == 2 for r in rows)
        assert max(abs(sum(v)) for r in rows for v in r) < budget
    print("alternating frame: both layers 148/148, mismatch (-E02 + 16 E03)/257")


if __name__ == "__main__":
    geometry()
    observed()
    jump()
