"""Verify the parity argument and two controls with the original issuer."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

import sympy as s

from check_anti import I, MARKERS, R, WORDS
from check_null_front import compare, predicate, transport


def parity():
    # Both translates of the even lattice, all signed diagonals.
    D = s.Matrix.hstack(I[:, 0]-I[:, 1], I[:, 1]-I[:, 2],
                        I[:, 2]-I[:, 3], I[:, 2]+I[:, 3])
    assert abs(D.det()) == 2
    diagonals = [a*I[:, i]+b*I[:, j] for i, a, j, b in WORDS]
    assert all(d in diagonals for d in D.columnspace())
    assert all(x.is_integer for d in diagonals for x in D.inv()*d)
    for i, j, sign in product(R, R, (-1, 1)):
        if i == j:
            continue
        part = [(i, 1), (j, sign), (j, -sign), (i, 1)]
        pos, reduced = s.zeros(4, 1), []
        for k, (t, u) in enumerate(2*part):
            pos += u*I[:, t]
            if k % 2:
                assert sum(pos) % 2 == 0 and pos == (k//2+1)*I[:, i] + (
                    sign*I[:, j] if k % 4 == 1 else s.zeros(4, 1))
            if reduced and reduced[-1] == (t, -u):
                reduced.pop()
            else:
                reduced.append((t, u))
        assert reduced == [(i, 1)]*4
    print("Index 2. All 24 four-child paths use only even endpoints of diagonal pairs.")


def algebra():
    # Exact third difference of H_i = B(T_i,T_i). Track every mixed pairing.
    # T_- = T0 - D + T0 E0, T_2 = T0 + 2D + (T0+D) E1 in a common frame.
    A, B, C, J = (s.eye(4)[:, i] for i in R)
    G = s.Matrix(4, 4, lambda i, j: s.Symbol(f"b{min(i,j)}{max(i,j)}"))
    inner = lambda x, y: (x.T*G*y)[0]
    norm = lambda x: inner(x, x)
    d3 = norm(A+2*B+J)-3*norm(A+B)+3*norm(A)-norm(A-B+C)
    error = 2*inner(A+2*B, J)+norm(J)-2*inner(A-B, C)-norm(C)
    assert s.expand(d3-error) == 0

    # Interpolate in each lattice coordinate. No use of inverse H at its zeros.
    x = s.Symbol("x")
    p = sum(s.Symbol(f"a{i}")*x**i for i in range(3))
    for scale, parity_bit in product((1, 4), (0, 1)):
        points = [scale*(parity_bit+2*i) for i in range(3)]
        vals = [(k, p.subs(x, k)) for k in points]
        assert s.expand(s.interpolate(vals, x)-p) == 0
    # c_p(n)=c_(1-p)(n+r_i) on each translate makes c_p two-periodic.
    # A reduced rational function fixed by translation has invariant denominator.
    for degree in range(1, 33):
        assert s.Poly((x+2)**degree-x**degree, x).LC() == 2*degree
    g = s.diag(1, -1, -1, -1)
    P = (x-1)**2*g
    for scale in (2, 3):
        child = (x-4)**2*scale**2*g
        ratio = s.cancel((P.T*child.subs(x, 4*x)).trace()/(P.T*P).trace())
        assert ratio == 16*scale**2
        assert P.subs(x, 1) == s.zeros(4)
        assert (child.subs(x, 4*x)-ratio*P).expand() == s.zeros(4)
    print("Third difference with both errors, interpolation and continuation across a zero verified.")


def data(n, layer, zero):
    m = n**6

    @lru_cache(None)
    def read(x):
        t = 3*(layer+x[0]//2)-n
        assert t != 0
        val = [0]*74
        for i in R:
            val[5*i] = m if zero or t > 0 else -m
        val[64] = val[65] = 2 if zero else abs(t)*n**5
        assert all(type(c) is int and abs(c)+1 < 8*m for c in val)
        return tuple(val)
    return read


def controls(n):
    assert n % 3 == 1
    for zero, layer in ((True, 0), (False, n//3), (False, n//3+1)):
        read = data(n, layer, zero)
        rows = compare(n, MARKERS, read)
        bad = predicate(n, rows)
        if zero:
            assert bad == [set(), set()]
        else:
            t = abs(3*layer-n)
            assert bad == [{66, 70}]*2
            val = Q(-9*n, 4*t)
            assert rows[66] == rows[70] == (val, val)
            print(f"n={n} layer={layer} only rows 66 and 70 reject, both signs at {val}.")
        coarse = transport(n, read)
        child = transport(4*n, data(4*n, 4*layer, zero))
        for a in (0, 1):
            for i, u, j, v in WORDS:
                assert coarse(a, ((i, u), (j, v)))+coarse(a, ((j, -v), (i, -u))) == 2*I
            for i in R:
                step = ((i, 1),)
                assert coarse(a, step) == child(a, step*4)
            if not zero and layer == n//3:
                assert coarse(a, ((0, 1),)) == -2*I
    print(f"n={n}  3 x 96 exact S, 3 x 8 exact M, 3 x 148 decisions. Both meters 2/m pass.")


if __name__ == "__main__":
    parity()
    algebra()
    for n in (64, 256, 4096):
        controls(n)
