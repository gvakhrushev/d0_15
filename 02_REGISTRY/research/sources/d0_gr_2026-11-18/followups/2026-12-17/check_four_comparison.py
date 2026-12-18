"""Blind orientation from four one-sided tests for differences.

Compute the binary laws on actual signed product inputs, including the
normalization reserve. Sum each local sign pair first (fresh effects),
then enumerate both permutations and all sixteen parity outcomes.
"""
from itertools import combinations, permutations, product
from math import factorial
import numpy as np


def check(ok, what):
    if not ok:
        raise ValueError(what)


def close(actual, expected, what):
    check(np.allclose(actual, expected, rtol=2e-10, atol=2e-15), what)


def parity(order):
    return (-1)**sum(a > b for i, a in enumerate(order) for b in order[i+1:])


masks = np.array(list(product((-1, 1), repeat=2)))
marks = masks.prod(axis=1)
orders = list(permutations(range(4)))
d = 6
eye = np.eye(d)
a = .52*eye[0]
L = .34*eye[:, 1:5]
U = np.array([[1, 2, 0, 1], [1, 0, 1, 1], [0, 1, 1, 0], [1, 0, 1, 2]])/1.5
R = np.array([[2, 1, 0, 0], [1, 2, 0, 1], [0, 0, 2, 1], [0, 0, 1, 2]])/1.5


def prepare(frame):
    v = (L@frame).T
    reserve = np.sqrt(1-a@a-(v*v).sum(axis=1))[:, None]*eye[-1]
    x = np.array([s*a+t*v+reserve for s, t in masks])
    close((x*x).sum(axis=-1), 1, "input norm")
    return x


def mixed(h):
    # Coefficient of t0 t1 t2 t3 in det(sum ti Hi), normalized on repeats.
    return sum((-1)**k*np.linalg.det(sum(group)) for k in range(1, 5)
               for group in combinations(h, k))/factorial(4)


def run(label, effects, positive):
    left, right = prepare(U), prepare(R)
    pair = np.einsum("sxi,tyj->stxyij", left, right).reshape(-1, d*d)
    aa = np.kron(a, L.T)
    laws, forms = [], []
    for effect in effects:
        bounds = np.linalg.eigvalsh(effect)
        check(bounds[0] > -1e-14 and bounds[-1] < 1+1e-14, "effect bounds")
        close(effect, effect.conj().T, "Hermitian")
        close(effect@(np.eye(d*d)+swap), 0, "no false difference")
        q = ((pair@effect)*pair).sum(axis=-1).real.reshape(4, 4, 4, 4)
        check(q.min() >= -1e-14 and q.max() <= 1+1e-14, "probability")
        h = 2*(aa@effect@aa.T).real
        law = np.einsum("s,t,bstxy->bxy", marks, marks,
                        np.stack((1-q, q)))/16
        close(law[1], -U.T@h@R, "odd part of a single difference")
        forms.append(h)
        laws.append(law)

    i, j = np.array(list(product(orders, repeat=2))).transpose(1, 2, 0)
    signs = np.array([parity(x)*parity(y) for x, y in product(orders, repeat=2)])
    paths = np.array(list(product(range(2), repeat=4)))
    mass = np.prod([law[bit[:, None], x, y]
                    for law, bit, x, y in zip(laws, paths.T, i, j)], axis=0)
    signal = ((-1)**paths.sum(axis=1))@mass@signs/len(signs)
    strength = mixed(forms)
    if effects[0] is effects[1] is effects[2] is effects[3]:
        close(strength, np.linalg.det(forms[0]), "repeated detector")
    k = 16*strength/factorial(4)
    close(signal, k*np.linalg.det(U)*np.linalg.det(R), "signed XOR")
    check(k > 1e-9 if positive else abs(k) < 1e-15, "rank test")
    print(f"{label}: k={k:.9g}, signed XOR={signal:.9g}")


swap = np.eye(d*d).reshape(d, d, d*d).swapaxes(0, 1).reshape(d*d, d*d)
wedge = (np.eye(d*d)-swap)/2


def main():
    check(np.linalg.det(U)*np.linalg.det(R) < 0, "opposite orientations")
    p = (np.sqrt(5)-1)/2
    g = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    frame = np.kron(g, np.eye(d*d))
    ctrl = np.kron(np.diag([1, 0]), np.eye(d*d))+np.kron(np.diag([0, 1]), swap)
    out = (frame.T@ctrl@frame)[d*d:, :d*d]
    golden = out.T@out
    close(golden, 4*p**3*wedge, "whole exchange circuit")
    run("golden", [golden]*4, True)

    rng = np.random.default_rng(41738)
    def random_effect():
        f = (rng.normal(size=(26, d*d))+1j*rng.normal(size=(26, d*d)))@wedge
        return (f.conj().T@f)/np.linalg.norm(f, 2)**2

    tests = [random_effect() for _ in range(4)]
    run("one repeated reader", [tests[0]]*4, True)
    run("different readers", tests, True)
    basis = np.sqrt(2)*wedge[:, 1:5]
    parts = [np.outer(v, v) for v in basis.T]
    run("four rank-one readers", parts, True)
    run("overlapping rank-one readers", parts[:3]+parts[:1], False)
    run("rank-three repeated reader", [sum(parts[:3])]*4, False)


if __name__ == "__main__":
    main()
