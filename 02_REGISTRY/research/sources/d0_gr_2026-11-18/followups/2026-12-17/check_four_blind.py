"""Blind orientation game. Enumerate the full physical challenge for a dense
joint effect on eight ports. The rank-one observer need not split by port.
Use a low tensor rank decomposition of the effect to avoid a 7**16 matrix.
"""
from itertools import permutations, product
from math import comb, factorial
import numpy as np


def check(test, why):
    if not test:
        raise ValueError(why)


def parity(order):
    return (-1)**sum(x > y for i, x in enumerate(order) for y in order[i+1:])


def contracts(columns, testers):
    # Each input carries a constant, a vector, and two garbage coordinates.
    # Garbage depends on the vector. It is not assumed rotationally invariant.
    x = columns.T
    z = np.zeros((4, 7), dtype=x.dtype)
    z[:, 0] = .44
    z[:, 1:5] = x/3.2
    z[:, 5] = .15 + x[:, 1]**2/9 + x[:, 2]/14
    z[:, 6] = np.sqrt(1-(z*z).sum(axis=1))
    masks = np.array(list(product((-1, 1), repeat=2)))
    inp = np.repeat(z[:, None, :], 4, axis=1)
    inp[:, :, 0] *= masks[None, :, 0]
    inp[:, :, 1:5] *= masks[None, :, 1:2]
    check(np.max(abs((inp*inp).sum(axis=-1)-1)) < 1.e-14, "norm")
    # Tester a is a sum of product bras. Interference between all a,b kept.
    v = np.einsum("aik,jsk->ijsa", testers, inp)
    idx = np.array(list(product(range(4), repeat=4)))
    mark = np.prod(np.prod(masks, axis=1)[idx], axis=1)
    cross, even, bad = (np.zeros((len(testers), len(testers)), dtype=x.dtype)
                         for _ in range(3))
    for order in permutations(range(4)):
        amp = np.prod([v[i, j, idx[:, i], :] for i, j in enumerate(order)], axis=0)
        signed = parity(order)*mark
        cross += (amp.T*signed)@amp
        even += amp.T@amp
        bad += (amp.T*(signed * (idx[:, 0] == 0)))@amp
    n = 4**4*factorial(4)
    return cross/n, even/n, bad/n


def test():
    rng = np.random.default_rng(248071)
    arms = rng.normal(size=(6, 8, 7))
    arms /= np.linalg.norm(arms, axis=2)[:, :, None]
    # rank-one effect |sum arms/6><sum arms/6| has norm <= 1.
    ident = np.eye(4)
    left = lambda u: contracts(u, arms[:, :4])
    right = lambda u: contracts(u, arms[:, 4:])
    def couple(a, b):
        return (a*b).sum()/36
    l0, _, _ = left(ident)
    r0, _, _ = right(ident)
    k = couple(l0, r0)
    check(abs(k) > 1.e-23, "nonzero mixed contrast")
    e = ident+.19*rng.normal(size=(4, 4))
    rot = rng.normal(size=(4, 4))
    shift = rng.normal(size=4)
    eta = np.diag([1, -1, -1, -1])
    # Hold real homogeneous test height free on the three replacements.
    d = rng.normal(size=4)
    def experiment(e, d, m, t):
        b = np.linalg.inv(e)
        u = e.copy()
        u[:, 1] = m@eta@b[2] + t*d[2]
        l, unmarked, bias = left(u)
        r, normal, _ = right(e)
        expected = np.linalg.det(e)**2*(b[1]@u[:, 1])
        first = couple(l, r)/k
        second = couple(bias, r)/k
        check(abs(couple(unmarked, normal)) < 1, "effect")
        return first, expected, second
    args = [e, d, .09*rot, .05*shift]
    a, b, wrong = experiment(*args)
    check(abs(a-b) < 3.e-10 and abs(a-wrong) > 1.e-4, "orientation or leakage")
    for i, x in enumerate(args):
        perturbed = [a.astype(complex) for a in args]
        perturbed[i] += 1.e-16j*rng.normal(size=x.shape)
        r, s, _ = experiment(*perturbed)
        check(abs((r-s).imag/1.e-16) < 5.e-9, "derivative")
    singular = e.copy()
    singular[:, 0] = e[:, 1]
    check(np.max(abs(left(singular)[0])) < 1.e-18, "duplicate input")
    # Signed tuples on each side are assigned to equal-weight golden words.
    n = (24*4**4)**2
    p = (np.sqrt(5)-1)/2
    m = 4
    while max(comb(m, w) for w in range(m+1)) < n:
        m += 1
    mu = sum((comb(m, w)//n)*n*p**(m+w) for w in range(m+1))
    check(0 < mu <= 1 and p+p*p == 1, "positive mass")
    print(f"{n} pairs, contrast {k:.7g}, scaled answer {a:.9g}, biased {wrong:.9g}")
    print(f"whole masks at m={m}, retained mass {mu:.7g}, four joint derivatives")
    print("PASS blind joint four-report test")


if __name__ == "__main__":
    test()
