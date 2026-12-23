"""Timelike geodesics through one event. Book 07, §07.56.

Read two squared proper times per chord, outer radius first. Field pairs
are in order (-r, -r/2, r/2, r) on the first five geodesics. SymPy is
used only for arithmetic and small matrices. No count or field equation
enters the reconstruction.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product

from sympy import Matrix as M, Rational as Q, diag, zeros

G = diag(1, -1, -1, -1)
V = [M([1, 0, 0, 0]), *(M([2, x, y, x*y]) for x, y in product((1, -1), repeat=2)),
     M([3, 2, 2, 0]), M([3, 0, 2, 2])]
W = [5, *[Q(-1, 4)]*4]
PLANES = list(combinations(range(4), 2))
UPPER = list(combinations_with_replacement(range(6), 2))
LINKS = list(combinations(range(7), 2))
CORE = list(combinations(range(5), 2))


def exact(x):
    return Q(Fraction(str(x)))


def blade(i, j):
    u, v = V[i], V[j]
    return M([u[a]*v[b]-u[b]*v[a] for a, b in PLANES])


@lru_cache(None)
def operator():
    rows = []
    for i, j in LINKS[:-1]:
        z = blade(i, j)
        rows.append([z[a]*z[b]*(1 if a == b else 2) for a, b in UPPER])
    # R_0123 - R_0213 + R_0312 = 0.
    rows.append([{(0, 5): 1, (1, 4): -1, (2, 3): 1}.get(p, 0) for p in UPPER])
    return M(rows)


@lru_cache(None)
def inverse():
    return operator().inv()


def curvature(sections):
    values = inverse()*M([*(sections[p] for p in LINKS[:-1]), 0])
    full = zeros(6)
    for (i, j), x in zip(UPPER, values):
        full[i, j] = full[j, i] = x
    # R_ij = sum_a g^aa R_aiaj. Orient each index pair before lookup.
    def component(a, i, j):
        if a in (i, j):
            return 0
        x, y = (PLANES.index(tuple(sorted((a, k)))) for k in (i, j))
        return full[x, y] if (a < i) == (a < j) else -full[x, y]
    ric = M(4, 4, lambda i, j: sum(G[a, a]*component(a, i, j) for a in range(4)))
    return full, ric


def read(radius, chords, fields):
    """Return exact ratios at this radius. Only their limits have tensor meaning."""
    r = exact(radius)
    if r <= 0 or len(fields) != 5:
        raise ValueError("expected a positive outer radius and five field histories")
    if set(chords) not in (set(CORE), set(LINKS[:-1]), set(LINKS)):
        raise ValueError("expected the 10, 20 or 21 specified chords")
    sections, errors = {}, []
    for (i, j), pair in chords.items():
        outer, inner = map(exact, pair)
        if min(outer, inner) <= 0:
            raise ValueError("expected positive squared proper times")
        sections[i, j] = 4*(4*inner-outer)/r**4
        gram = (16*inner-outer)/(6*r*r)-1
        errors.append(abs(gram-V[i].dot(G*V[j])))

    wave, differential = zeros(2, 1), zeros(4, 2)
    j0 = tr = 0
    for i, (w, data) in enumerate(zip(W, fields)):
        if len(data) != 4 or any(len(x) != 2 for x in data):
            raise ValueError("expected two fields at -r, -r/2, r/2 and r")
        a, b, c, d = [M(list(map(exact, x))) for x in data]
        q = (d-a)/(2*r)
        wave += w*4*(a+d-b-c)/(3*r*r)
        differential += w*G*V[i]*q.T
        if i == 0:
            j0 = q.dot(q)
        tr += w*q.dot(q)
    u = sum(W[j]*sections[0, j] for j in range(1, 5))
    scalar = 2*sum(W[i]*W[j]*sections[i, j] for i, j in CORE)
    out = {"gram_error": max(errors), "R": scalar, "Ric_uu": u, "J_uu": j0,
           "tr_J": tr, "E_uu": u-scalar/2-3*(j0-tr/2),
           "lambda": (3*tr-scalar)/4, "wave": wave}
    if len(chords) > len(CORE):
        full, ric = curvature(sections)
        m = ric-3*differential*differential.T
        out.update(Riemann=full, Ricci=ric, dPhi=differential, E=m-G*(G*m).trace()/2)
        if LINKS[-1] in sections:
            z = blade(*LINKS[-1])
            out["last_error"] = sections[LINKS[-1]]-z.dot(full*z)
    return out
