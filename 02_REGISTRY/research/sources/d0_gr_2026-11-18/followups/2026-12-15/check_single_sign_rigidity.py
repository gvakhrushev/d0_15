"""Exact support bounds for the two singleton projections of the A12 signs.

Bit k set in a mask means multiplication of sign k by -1. The weights
are a signed measure. At minimum support TV=1 follows from the moments.
The lower bound concerns distinct masks, not gates or full physical price.
"""
from itertools import product

from check_single_sign_source import flip, load, need


def chi(mask, subset):
    return (-1)**bin(mask & subset).count("1")


def prefix(i, j):
    return ((1 << i)-1) | (((1 << j)-1) << 2)


axes = (1 << 0, 1 << 2)
indices = tuple(product(range(3), range(9)))
classes = tuple(product((1, -1), repeat=2))


def support():
    coefficients = load(12, "SELECTOR_COMPILATION")["original_report_coefficients"]
    for table in coefficients.values():
        need(set(table) == {f"{i},{j}" for i, j in indices}
             and all(pair != ["0", "0"] for pair in table.values()), "full A12 prefix support")
    # First, without assuming TV, invert four moments of nu=m0*mu
    # on the classes (m1,m2). Each class has signed nu-mass 1/4.
    # Four points therefore suffice only with absolute weights 1/4.
    subsets = (prefix(1, 0), prefix(2, 0), prefix(1, 1), prefix(2, 1))
    for u, v in classes:
        coeff = (1, u, v, u*v)
        need(sum(a*(s in axes) for a, s in zip(coeff, subsets)) == 1, "class mass times four")
        for m in range(1024):
            total = sum(a*chi(m, s) for a, s in zip(coeff, subsets))
            need(total == 4*chi(m, 1)*((chi(m, 2), chi(m, 4)) == (u, v)),
                 "class indicator without TV")
    # Under TV<=1, for each k, sum |mu|*(1-sign(mu)*m_k) = TV-1 <= 0.
    # The summands are nonnegative. Both slacks must vanish on support.
    for mask, sign in product(range(1024), (1, -1)):
        slacks = [1-sign*chi(mask, axis) for axis in axes]
        need(min(slacks) >= 0 and (sum(slacks) == 0) ==
             (chi(mask, 1) == chi(mask, 4) == sign), "TV saturation")
    # Thus mu=t*P, P a probability. Pull the factor t into every
    # character. Columns j=0,1 force E[t]=E[m1]=E[t*m1]=0.
    for mask in range(1024):
        t, u = chi(mask, 1), chi(mask, 2)
        if chi(mask, 4) != t:
            continue
        for j in range(9):
            q = chi(mask, prefix(0, j) & ~4)
            required = ((t, 1, u) if j == 0 else
                        (1, t, t*u) if j == 1 else (q, t*q, t*u*q))
            need(tuple(t*chi(mask, prefix(i, j)) for i in range(3)) == required,
                 "three equations in each column")
    # H H^T=4I. H P=(1,0,0,0) gives the four class masses exactly 1/4.
    H = tuple(zip(*((1, t, u, t*u) for t, u in classes)))
    for i, j in product(range(4), repeat=2):
        need(sum(a*b for a, b in zip(H[i], H[j])) == 4*(i == j), "class inversion")
    # At support four there is one point per class. Orthogonality of Q_j
    # to 1,t,t*u forces Q_j=d_j*u for every j=2,...,8.
    choices = {q for q in product((1, -1), repeat=4)
               if all(sum(a*b for a, b in zip(q, H[i])) == 0 for i in (0, 1, 3))}
    need(choices == {H[2], tuple(-u for u in H[2])}, "only two suffix columns")


def minimal():
    # Invert the suffix prefix products. Each independent sign d_j
    # specifies one column. The identity mask forces every d_j=+1.
    families = set()
    for d in product((1, -1), repeat=7):
        masks = []
        for t, u in classes:
            q = (1, *(v*u for v in d))
            signs = (t, u, t, *(a*b for a, b in zip(q, q[1:])))
            masks.append(sum((v < 0) << k for k, v in enumerate(signs)))
        for i, j in indices:
            subset = prefix(i, j)
            need(sum(chi(m, 1)*chi(m, subset) for m in masks) == 4*(subset in axes),
                 "all prefix moments at equality")
        families.add(frozenset(masks))
    original = frozenset(flip(0, a, b) for a, b in product(range(2), repeat=2))
    need(len(families) == 128 and {s for s in families if 0 in s} == {original},
         "unique identity-preserving minimum")
    need({frozenset(m ^ k for m in original) for k in range(0, 1024, 8)} == families,
         "all translated minima")
    # A singleton times a later, non-prefix bit need not vanish.
    need(sum(chi(m, 1)*chi(m, 17) for m in original) == 4, "prefix-only control")


def walsh(values):
    out = list(values)
    step = 1
    while step < len(out):
        for i in range(len(out)):
            if not i & step:
                a, b = out[i], out[i+step]
                out[i], out[i+step] = a+b, a-b
        step *= 2
    return out


def full():
    # Each butterfly squares to 2I and different digit stages commute.
    # Full inversion therefore fixes 1024*mu(m)=m0+m2 without a TV bound.
    target = [int(i in axes) for i in range(1024)]
    scaled = walsh(target)
    need(scaled == [chi(m, 1)+chi(m, 4) for m in range(1024)], "full inversion")
    need(walsh(scaled) == [1024*t for t in target], "all 1024 moments")
    need(sum(map(abs, scaled)) == 1024 and sum(bool(v) for v in scaled) == 512,
         "full projection support and TV")


if __name__ == "__main__":
    support()
    minimal()
    full()
    print("A12 prefix minimum 4, 128 translated solutions, one containing I. "
          "Full projection requires 512 masks.")
