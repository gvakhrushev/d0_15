"""Bind the finite AF/GNS data to existing providers and test proposed Dirac data."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product as cartesian
from pathlib import Path
import sys
from types import ModuleType

from exact import (ONE, ZERO, combine, compose, diagonal, difference, golden, identity,
                   in_shape, minus, pair, positive, product, scale, times, trace, transpose)
from inputs import ROOT, TOWER, read, require


def providers(root=ROOT):
    """Compile only pinned source bytes. Never reuse a loaded module or cached bytecode."""
    sources = {path: read(root, path) for path in TOWER}
    saved = {}
    modules = {}
    try:
        for path, raw in sources.items():
            name = Path(path).stem
            saved[name] = sys.modules.get(name)
            mod = ModuleType(name)
            mod.__file__ = str(root / path)
            modules[name] = sys.modules[name] = mod
            exec(compile(raw, mod.__file__, "exec"), mod.__dict__)
    finally:
        for name, old in saved.items():
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old
    return modules


@dataclass(frozen=True)
class Stage:
    n: int
    a: int
    b: int
    units: tuple
    gram: dict
    inverse: dict
    one: dict
    inclusion: dict

    @property
    def size(self):
        return len(self.units)


def dense_unit(size, i, j):
    mat = [[0]*size for _ in range(size)]
    mat[i][j] = 1
    return mat


def basis(a, b):
    return tuple(ij for block in (range(a), range(a, a+b)) for ij in cartesian(block, repeat=2))


def diagonal_entries(a, b):
    return [i for i, (r, s) in enumerate(basis(a, b)) if r == s]


def model_image(t, a, b):
    """The image of a single matrix unit under (A,B) -> (diag(A,B), A)."""
    i, j = t
    return (t, (a+b+i, a+b+j)) if i < a else (t,)


def multiplication(units, images):
    """Compare all products and adjoints, including the zero products."""
    for i, j in units:
        require({(s, r) for r, s in images[i, j]} == set(images[j, i]), "adjoint")
        for k, l in units:
            result = sorted((r, s) for r, u in images[i, j] for v, s in images[k, l] if u == v)
            require(result == (sorted(images[i, l]) if j == k else []), "matrix-unit product")


def stages(modules, depth=4):
    levels = modules["vp_inductive_spectral_triple_isometric_leg"].levels
    extend = modules["vp_inductive_spectral_triple_tower"].extend
    tau = modules["vp_vnext_perron_gns_tower"].trace
    a, b = 1, 1
    out = []
    for n, (xs, ys) in enumerate(levels(depth)):
        require((len(xs), len(ys)) == (a, b), "Bratteli sizes")
        if n == 0:
            require((xs, ys) == (["0"], ["1"]), "initial words")
        else:
            require((xs, ys) == (next_x, next_y), "wrong branches")
        next_x = [w+"0" for w in xs+ys]
        next_y = [w+"1" for w in xs]
        units = basis(a, b)
        target = {v: k for k, v in enumerate(basis(a+b, a))}
        weights, inverses, images, emb = [], [], {}, {}
        for k, (i, j) in enumerate(units):
            unit = dense_unit(a+b, i, j)
            exponent = n+1+int(i >= a)
            weight = golden(-exponent)
            actual = pair(tau(unit, a, n))
            require(actual == (weight if i == j else ZERO), "Perron trace on units")
            # E_ij* E_ij = E_jj. All other pairs give zero trace.
            gram_kk = pair(tau(dense_unit(a+b, j, j), a, n))
            require(positive(gram_kk) and gram_kk == weight, "positive GNS weight")
            weights.append(gram_kk)
            inverses.append(golden(exponent))
            if n == depth:
                continue
            image = extend(unit, a)
            require(len(image) == 2*a+b and all(len(row) == 2*a+b for row in image),
                    "inclusion shape")
            require(all(type(x) is int and x in (0, 1) for row in image for x in row),
                    "matrix-unit image entries")
            cols = tuple((r, s) for r, row in enumerate(image) for s, x in enumerate(row) if x)
            require(cols == model_image((i, j), a, b), "inclusion on matrix unit")
            images[i, j] = cols
            for rs in cols:
                emb[target[rs], k] = ONE
        if n < depth:
            multiplication(units, images)
        G = diagonal(weights)
        inv = diagonal(inverses)
        one = {(k, 0): ONE for k in diagonal_entries(a, b)}
        require(product(G, inv) == identity(len(units)), "inverse Gram")
        require(compose(transpose(one), G, one) == identity(1), "trace of identity")
        if n:
            prev = out[-1]
            inc = prev.inclusion
            require(in_shape(inc, len(units), prev.size), "GNS inclusion shape")
            require(product(inc, prev.one) == one, "unit preservation")
            require(compose(transpose(inc), G, inc) == prev.gram, "trace isometry")
        out.append(Stage(n, a, b, units, G, inv, one, emb))
        a, b = a+b, a
    require(len(out) == depth+1, "missing AF level")
    return out


def weighted_adjoint(m, s):
    return compose(s.inverse, transpose(m), s.gram)


def squared_norm(v, s):
    require(in_shape(v, s.size, 1), "vector on wrong carrier")
    return compose(transpose(v), s.gram, v).get((0, 0), ZERO)


def left(s, x):
    """The faithful representation x -> L_x on the same GNS space."""
    require(in_shape(x, s.size, 1), "left multiplier on wrong carrier")
    lookup = {u: k for k, u in enumerate(s.units)}
    result = {}
    for (r, _), value in x.items():
        i, j = s.units[r]
        for col, (k, l) in enumerate(s.units):
            if j == k:
                result[lookup[i, l], col] = value
    require(product(result, s.one) == x, "cyclic vector")
    return result


def filtration(levels):
    """I_{j,N}, projections onto the embedded subalgebras and the trace line."""
    end = levels[-1]
    maps, projections = [None]*len(levels), [None]*len(levels)
    inc = identity(end.size)
    for s in reversed(levels):
        if s is not end:
            inc = product(inc, s.inclusion)
        require(in_shape(inc, end.size, s.size), "wrong GNS carrier")
        require(compose(transpose(inc), end.gram, inc) == s.gram, "GNS inclusion")
        maps[s.n] = inc
        proj = compose(inc, s.inverse, transpose(inc), end.gram)
        require(trace(proj) == (s.size, 0) and product(proj, proj) == proj, "GNS projector")
        require(weighted_adjoint(proj, end) == proj, "projection adjoint")
        projections[s.n] = proj
    scalar = compose(end.one, transpose(end.one), end.gram)
    require(product(scalar, scalar) == scalar and trace(scalar) == ONE, "trace line")
    for i, p in enumerate([scalar] + projections):
        for q in projections[i:]:
            require(product(q, p) == p == product(p, q), "filtration not nested")
    return maps, projections, scalar


@dataclass(frozen=True)
class Dirac:
    """Candidate on matrix units. The initial treatment of the vector 1 matters."""
    basis: tuple
    gram: dict
    initial: str
    increments: tuple
    scales: tuple
    operator: dict


class MissingInput(ValueError):
    pass


def increments(projections, scalar, initial):
    if initial not in ("entire_A0", "separate_unit"):
        raise MissingInput("D_AF: specify P[-1] = 0 or the projection onto the unit")
    prev = {} if initial == "entire_A0" else scalar
    return tuple(difference(p, before) for p, before in
                 zip(projections, [prev] + projections[:-1]))


def concrete(levels, projections, scalar, scales, initial):
    delta = increments(projections, scalar, initial)
    d = combine(*(scale(x, m) for x, m in zip(scales, delta)))
    s = levels[-1]
    return Dirac(s.units, s.gram, initial, delta, tuple(scales), d)


def check_dirac(levels, proposed):
    """Independently reconstruct each subspace and check the action on all summands."""
    if not isinstance(proposed, Dirac):
        raise MissingInput("D_AF: missing GNS operator, P[-1], difference projections and scales")
    s = levels[-1]
    require(proposed.basis == s.units, "wrong GNS basis")
    require(in_shape(proposed.gram, s.size, s.size) and proposed.gram == s.gram,
            "wrong GNS weights")
    if not proposed.increments or len(proposed.increments) != len(levels):
        raise MissingInput("D_AF: missing difference projection")
    if not proposed.scales or len(proposed.scales) != len(levels):
        raise MissingInput("D_AF: missing scale")
    if proposed.operator is None:
        raise MissingInput("D_AF: missing operator")
    d = proposed.operator
    require(in_shape(d, s.size, s.size), "operator shape")
    require(weighted_adjoint(d, s) == d, "self-adjointness")
    _, projections, scalar = filtration(levels)
    delta = increments(projections, scalar, proposed.initial)
    require(proposed.increments == delta, "wrong filtration increments")
    covered = {}
    if proposed.initial == "separate_unit":
        require(not product(d, scalar), "unit must have eigenvalue zero")
        covered = scalar
    previous = ZERO
    for mu, proj in zip(proposed.scales, delta):
        require(positive(minus(pair(mu), previous)), "positive and increasing scales required")
        require(in_shape(proj, s.size, s.size) and product(proj, proj) == proj,
                "difference projection")
        require(not product(covered, proj), "nonorthogonal increments")
        require(product(d, proj) == scale(mu, proj), "operator and scale disagree")
        previous = mu
        covered = combine(covered, proj)
    require(covered == identity(s.size), "incomplete decomposition")


def from_passport(root=ROOT):
    """Inspect the pinned payload in the original program. Never turn a flag into a matrix."""
    import ast
    from inputs import Q
    tree = ast.parse(read(root, Q))
    blocks = [v for v in tree.body if isinstance(v, ast.FunctionDef) and v.name == "main"]
    require(len(blocks) == 1, "ambiguous metric passport entry point")
    data = [stmt.value for stmt in blocks[0].body if isinstance(stmt, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "internal" for t in stmt.targets)]
    require(len(data) == 1, "cannot identify the internal payload")
    return ast.literal_eval(data[0]).get("D_AF")


def eigenvalues(modules, count):
    owner = modules["vp_vnext_canonical_dirac_scale_selection"]
    seq = tuple(pair(owner.powphi(k)) for k in range(count))
    other = tuple((2**k, 0) for k in range(count))
    require(seq == tuple(golden(k) for k in range(count)), "Perron scale")
    require(owner.refinement(seq, {"base", "Perron ratio"}) and
            not owner.refinement(other, {"base", "Perron ratio"}) and
            not owner.refinement(seq, {"base"}), "scale without inheritance")
    return {"phi": seq, "two": other}


def commutator(d, x):
    return difference(product(d, x), product(x, d))


def test_states(end, p, q):
    """The two normalized state functionals, as rows on *all* matrix units."""
    g = end.gram
    omega = scale(golden(1), product(transpose(p), g))
    eta = scale(golden(2), product(transpose(q), g))
    require(product(omega, end.one) == identity(1) == product(eta, end.one), "state units")
    require(product(omega, p) == identity(1) and not product(eta, p), "state contrast")
    centered = difference(p, scale(golden(-1), end.one))
    require(squared_norm(centered, end) == golden(-3), "variance")
    require(product(transpose(centered), g) == scale(golden(-3), difference(omega, eta)),
            "state bound on every unit")
    return centered


def verify_finite(modules):
    levels = stages(modules)
    ladders = eigenvalues(modules, len(levels))
    reports = []
    previous = {}
    for n, end in enumerate(levels):
        part = levels[:n+1]
        maps, projections, line = filtration(part)
        p = product(maps[0], {(0, 0): ONE})
        q = difference(end.one, p)
        lp = left(end, p)
        require(weighted_adjoint(lp, end) == lp and product(lp, lp) == lp, "projection p")
        require(squared_norm(p, end) == golden(-1) and squared_norm(q, end) == golden(-2),
                "states of p and 1-p")
        require(product(lp, p) == p and not product(lp, q), "distinct vector states")
        centered = test_states(end, p, q)
        if n:
            # Self-adjoint off-diagonal matrix unit sum in M_2 at level 1.
            x = product(maps[1], {(1, 0): ONE, (2, 0): ONE})
            lx = left(end, x)
            require(weighted_adjoint(lx, end) == lx and not product(projections[0], x)
                    and product(projections[1], x) == x, "first new direction")
            require(squared_norm(x, end) == scale_pair(2, golden(-2)), "new direction norm")
        row = {"N": n, "words": end.a+end.b, "GNS": end.size}
        for initial in ("entire_A0", "separate_unit"):
            split = initial == "separate_unit"
            for label, seq in ladders.items():
                proposal = concrete(part, projections, line, seq[:n+1], initial)
                check_dirac(part, proposal)
                d = proposal.operator
                key = initial, label
                if n:
                    j = levels[n-1].inclusion
                    require(product(d, j) == product(j, previous[key]), "Dirac intertwining")
                    dx = product(commutator(d, lx), end.one)
                    gap = seq[1] if split else minus(seq[1], seq[0])
                    require(dx == scale(gap, x), "first scale not visible")
                    row[initial+"_"+label+"_x_squared"] = squared_norm(dx, end)
                previous[key] = d
                dp = commutator(d, lp)
                require(bool(dp) == split, "wrong kernel for initial projection")
                defect = squared_norm(product(dp, end.one), end)
                require(defect == (golden(-3) if split else ZERO), "p commutator")
                require(product(d, centered) == centered, "wrong initial increment")
                require(product(d, end.one) == ({} if split else end.one), "wrong unit energy")
                # C* C is positive. Nonzero and B²=v B gives ||C||²=v exactly.
                b = product(weighted_adjoint(dp, end), dp)
                require(bool(b) == split and product(b, b) == scale(golden(-3), b),
                        "sharp commutator norm")
                row[initial+"_p_squared"] = defect
        reports.append(row)
    return levels, reports


def scale_pair(k, x):
    return times((k, 0), x)


def audit(root=ROOT):
    levels, results = verify_finite(providers(root))
    print("Conditional finite controls, squared norms on the unit in the basis 1, phi")
    for row in results:
        print(row)
    try:
        check_dirac(levels, from_passport(root))
    except MissingInput as gap:
        print("MISSING_INPUT", gap)
        return str(gap)
    raise ValueError("passport payload changed, re-evaluate the recorded scope")


if __name__ == "__main__":
    audit()
