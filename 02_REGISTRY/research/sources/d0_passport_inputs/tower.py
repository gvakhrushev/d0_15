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
