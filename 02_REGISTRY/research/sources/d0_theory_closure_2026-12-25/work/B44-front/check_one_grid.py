"""One-grid S criterion. Exact algebra and observation of the original integer checker."""
from itertools import combinations, product
import sys

import sympy as sp

from check_anti import I, R, WORDS, issue, old, sums, verdict
from check_versions import E, Record, ZERO, axis

P = list(combinations(R, 2))
SIGNED = [(i, j, s) for i, j in P for s in (1, -1)]
MARKS = [(0, 1, 1), (1, 2, 1)]


def connected(edges):
    seen = {0}
    for _ in range(3):
        for i, j, _ in edges:
            if i in seen or j in seen:
                seen.update((i, j))
    return len(seen) == 4


def balanced(edges):
    return any(all(f[i] == -s*f[j] for i, j, s in edges)
               for f in product((1, -1), repeat=4) if f[0] == 1)


def graph():
    """Exact finite checks. No sampling of a continuous family of matrices."""
    # Every possible missing plus family after changing axis signs forces
    # the image of the spanning sums to lie in the difference hyperplane.
    plus = sp.Matrix.hstack(*(axis[i]+axis[j] for i, j in P))
    minus = sp.Matrix.hstack(*(axis[i]-axis[j] for i, j in P))
    assert plus.rank() == 4 and minus.rank() == 3
    B = sp.Matrix(4, 4, sp.symbols("b:16"))
    blocks = set()
    for f in product((1, -1), repeat=4):
        if f[0] < 0 or min(f) > 0:
            continue
        constraints = []
        for i, j, s in SIGNED:
            if f[i] != f[j]:
                u, v = axis[i], s*axis[j]
                w = B*(u+v)
                constraints.extend(w[k] for k in R if k not in (i, j))
                constraints.append(w.dot(u+v))
        M, _ = sp.linear_eq_to_matrix(constraints, list(B))
        basis = M.nullspace()
        assert len(basis) == 1
        T = basis[0].reshape(4, 4)
        assert T/T[0, 0] == sp.diag(*f)
        if T.det() > 0:
            assert sum(f) == 0
            blocks.update((f, tuple(-a for a in f)))
    assert len(blocks) == 6

    # A connected unbalanced signed graph contains a determinant-two basis:
    # the three tree edges and an edge incompatible with its signs.
    def minor(E):
        used = {0: 1}
        selected = []
        for _ in range(3):
            for i, j, s in E:
                if (i in used) != (j in used):
                    if j in used:
                        i, j = j, i
                    used[j] = -s*used[i]
                    selected.append(axis[i]+s*axis[j])
                    break
        i, j, s = next((i, j, s) for i, j, s in E if used[i] == s*used[j])
        return abs(sp.Matrix.hstack(*selected, axis[i]+s*axis[j]).det())

    # Check all four-column bases, then use containment to cover all masks.
    bases = []
    for idx in combinations(range(12), 4):
        E = [SIGNED[i] for i in idx]
        if connected(E) and not balanced(E):
            assert minor(E) == 2
            bases.append(sum(1 << i for i in idx))
    covered = 0
    for mask in range(4096):
        E = [edge for i, edge in enumerate(SIGNED) if mask & (1 << i)]
        if connected(E) and not balanced(E):
            assert any(mask & m == m for m in bases)
            covered += 1
    for f in blocks:
        good = [(i, j, s) for i, j, s in SIGNED if f[i] == f[j]]
        assert not connected(good) and connected(good+MARKS)
        assert minor(good+MARKS) == 2
    print(f"cuts=7, exceptional normalized matrices={len(blocks)}, "
          f"det-2 bases={len(bases)}, connected unbalanced masks={covered}")
    return sorted(blocks)

def square():
    rec = Record(64)
    e = E
    g = e.T*sp.diag(1, -1, -1, -1)*e
    assert g[0, 0] == 0
    D = e.inv()
    f0, fu, fv, fa = sp.symbols("f0 fu fv fa")
    for i, si, j, sj in WORDS:
        u, v = si*axis[i], sj*axis[j]
        a, q = u+v, v-u
        Ru, Rv = rec.rot[i, si], rec.rot[j, sj]
        assert Ru*Rv != Rv*Ru
        M = lambda r, z: D*r*e*(rec.meter(z)/rec.meter(ZERO))
        U, V, W = M(Ru, u), M(Rv, v), M(Ru*Rv, a)
        # Direct edge products on the shifted base, before and after a
        # symbolic scalar rescaling at every vertex, including the base.
        T = rec.prefixes((j, -sj, i, si))
        z = [v, ZERO, u, a, v]
        f = [fv, f0, fu, fa, fv]
        shift = sp.zeros(4, 1)
        for k, step in enumerate((-v, u, v, -u)):
            for b in (k, k+1):
                shift += T[b]*e*step*(rec.meter(z[b])*(f[b]-fv))
        lhs = V*D*shift/rec.meter(v)
        rhs = W*q*(fa-f0)-(W-I)*q*(fv-f0)+U*a*(fu-fv)
        assert (lhs-rhs).expand() == ZERO
    print(f"shifted identity on {len(WORDS)} ordered signed squares, symbolic ratios")
    # Sum of (5) and its inverse, with matrices, to first order.
    s = sp.symbols("s")
    A, C, L, J = (sp.Matrix(4, 4, sp.symbols(name+":16")) for name in "ACLJ")
    B, D = (sp.Matrix(4, 4, sp.symbols(name+":16")) for name in "BD")
    y, h, k, l, m, n, t = sp.symbols("y h k l m n t")
    a, q = axis[0]+axis[1], axis[1]-axis[0]
    W = I+s*C+s**2*B
    Rw = I-s*C+s**2*D
    x = W*q*s*h-(W-I)*q*(y+s*k)+(A+s*L)*a*s*l
    z = Rw*q*s*m-(Rw-I)*q*(y+s*n)-(A+s*J)*a*s*t
    err = (x+z-s*(q*(h+m)+A*a*(l-t))).expand()
    assert all(not w.coeff(s, 0) and not w.coeff(s, 1) for w in err)
    print("opposite-word identity to second-order error, all 16 matrix entries")


def sample(n, signs, phase, alt, scaled):
    m = n**6
    def read(x):
        p, q = phase
        for a, v in zip(signs, x):
            if a > 0:
                p += v//2
            else:
                q += v//2
        odd = (p+q) % 2
        factor = 2 if scaled and odd else 1
        e = tuple((m//factor)*(signs[i] if odd else 1)*(i == j) for i in R for j in R)
        ell = m*factor
        return e+(0,)*48+(ell, ell+alt*(p % 2)*(ell//4))+(0,)*8
    return read


def observed(n, read, inspect):
    # Collect the exact outputs of report() in the original implementation,
    # keyed by the version and sector. The program under test is unchanged.
    seen = {}
    def trace(frame, event, arg):
        if event != "return" or frame.f_code.co_name != "term":
            return
        if frame.f_code.co_filename != old.issued_differences.__code__.co_filename:
            return
        loc = frame.f_locals
        if "column" not in loc:
            return
        version = frame.f_back.f_locals
        key = (version["k"] if version["inc"] else None, version["inc"], loc["key"])
        seen[key] = tuple(loc["column"].flat)
    previous = sys.getprofile()
    try:
        if inspect:
            sys.setprofile(trace)
        rows, db = issue(n, read)
    finally:
        if inspect:
            sys.setprofile(previous)
    assert rows == [[0, 0] for _ in range(74)]
    if inspect:
        assert {(k, z) for k, z, _ in seen if z} == set(product(range(74), (-1, 1)))
    return seen, db

def fillings(blocks):
    # Diagonalize (9) at zero error for periodic arrays on (Z/2)^4.
    # At the six constant normalized blocks, scales may differ by
    # a further Walsh character. The fixed list detects exactly it.
    for signs in blocks+[(1,)*4]:
        kernel, augmented = set(), set()
        for f in product((1, -1), repeat=4):
            for i, j in P:
                # Components i and j of (9) on a character of unit amplitude.
                v = f[i]*f[j]-1
                if (-v+signs[i]*(f[i]-f[j]), v+signs[j]*(f[i]-f[j])) != (0, 0):
                    break
            else:
                kernel.add(f)
                if all(f[i]*f[j] == 1 for i, j, _ in MARKS):
                    augmented.add(f)
        assert augmented == {(1,)*4, (-1,)*4}
        assert kernel == augmented | {tuple(-k for k in signs)}
    print("linear fillings on 16 parities: dimension 2 at I, 3 at each block, 2 with the list")


def witnesses(n, blocks):
    values = set()
    single_misses = set()
    measured = cases = 0
    for scaled, f, phase in product((0, 1), blocks, product((0, 1), repeat=2)):
        p, q = phase
        # Check the unchanged columns for a representative of every
        # parity and frame regime. Run the integer price for every block.
        look = f == (1, 1, -1, -1)
        for alt in (0, 1):
            read = sample(n, f, phase, alt, scaled)
            cols, delivery = observed(n, read, look)
            if not alt:
                origin = cols
            else:
                assert origin == cols
                measured += len(cols)
            theta0 = sp.Matrix(4, 4, read((0,)*4)[:16])/n**6
            assert theta0.det() > 0
            assert all(A == sp.zeros(4) for A in sums(n, read, delivery, 0).values())
            S = sums(n, read, delivery, 1)
            for w in WORDS:
                i, si, j, sj = w
                # Compute the two independent half-step shifts directly.
                s = ZERO
                offset = ZERO
                for step in (si*axis[i], sj*axis[j], -si*axis[i], -sj*axis[j]):
                    for z in (offset, offset+step):
                        raw = read(tuple(int(t) for t in 2*z))
                        s += sp.Matrix(4, 4, raw[:16])*step*raw[65]
                    offset += step
                assert s == ZERO
                eigenvalue = (sp.Rational(-2, 5) if p else sp.Rational(1, 2))
                val = eigenvalue if alt and f[i] != f[j] else 0
                assert S[w] == val*I
                values.add(val)
                if alt and not val:
                    single_misses.add(w)
            c = sum((S[i, 1, j, 1]*axis[i] for i, j, _ in MARKS), ZERO)
            refused = verdict(n, c, k=3, verify=look and not scaled and not q)
            expected = [i ^ 1 for i, j, _ in MARKS if alt and f[i] != f[j]]
            assert refused == sorted(expected)
            assert bool(refused) == bool(alt)
            cases += 1
    assert single_misses == set(WORDS)
    print(f"n={n}, classes={cases}, all 148 raw changes zero, scalar S={sorted(values)}")
    print(f"equal rounded 4x4 reports={measured} across matching versions, k=3 list separates")
    print(f"single ordered words admitting a missed refusal={len(single_misses)}")


if __name__ == "__main__":
    square()
    blocks = graph()
    fillings(blocks)
    witnesses(1024, blocks)
