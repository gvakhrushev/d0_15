"""Exact alternating word checks with positive, noncommuting stage metrics.

At the endpoints a scalar-unitary word has a unique unitary factor. Indeed
U* L is a product of two positive matrices, so it has positive spectrum.
If L=cV, then U* L/|c| is unitary with positive spectrum and equals I.
No individual raw step is required to be proportional to a unitary.
"""
import sympy as sp


def need(test, label):
    if not test:
        raise ArithmeticError(label)


eye = sp.eye(2)
i = sp.I
R = sp.Matrix([[4, -3], [3, 4]])/5


def same(X, Y):
    return (X-Y).expand() == sp.zeros(2)


def positive(S):
    return same(S, S.H) and S[0, 0].expand() > 0 and S.det().expand() > 0


def check(gates, metrics):
    n = len(gates)
    need(len(metrics) == n+1 and all(positive(S) for S in metrics), "stage roots")
    U = dual = ordinary = eye
    for j, gate in enumerate(gates):
        need(same(gate.H*gate, eye), "unitary step")
        before, after = metrics[j:j+2]
        need(not same(before*after, after*before), "noncommuting stage roots")
        A = (after*gate*before).expand()
        gram = (A.H*A).expand()
        need(not same(gram, gram[0, 0]*eye), "nonconformal step")
        U = (gate*U).expand()
        ordinary = (A*ordinary).expand()
        dual = ((A.H.inv() if j % 2 else A)*dual).expand()
        end = after.inv() if j % 2 else after
        need(same(dual, end*U*metrics[0]), "all prefixes telescope")
    return U, dual, ordinary


def conformal(n):
    gates = [sp.Matrix([[3, 4*i], [4*i, 3]])/5, sp.diag(i, 1), R,
             sp.diag(1, (3+4*i)/5)][:n]
    metrics = [sp.Matrix([[2, i], [-i, 3]]), sp.diag(2, 1),
               sp.Matrix([[4, 1], [1, 2]]), sp.diag(1, 3)][:n]
    # Choose only the final root to impose a conformal whole word.
    nominal = sp.prod(reversed(gates)).expand()
    c = 3+4*i
    end = (abs(c)*nominal*metrics[0].inv()*nominal.H).expand()
    metrics.append(end if n % 2 else end.inv())
    U, L, _ = check(gates, metrics)
    V = (L/c).expand()
    need(same(V.H*V, eye), "scalar-unitary word")
    need(same(U, c/abs(c)*V), "recover the physical product including phase")


def controls():
    # Even an exactly orthogonal ordinary product can predict a wrong ray.
    roots = [sp.diag(9, 2), sp.Matrix([[1, 1], [1, 2]]),
             sp.Matrix([[121, -78], [-78, 54]])/90]
    U, L, ordinary = check([eye, eye], roots)
    need(same(ordinary, R) and same(U, eye), "false ordinary rotation")
    need(not same(L.H*L, (L.H*L)[0, 0]*eye), "dual rejects false calibration")

    # Losing unitarity on the complement: radius one and one lossless
    # input do not identify a normalized step, even for rank-one defect.
    S = sp.Matrix([[11, 10], [10, 28]])/(2*sp.sqrt(26))
    V = sp.Matrix([[12, 5], [5, -12]])/13
    T = (S.inv()*V*S.inv()).expand()
    need(positive(S) and same(V.H*V, eye), "raw unitary and positive root")
    need(same(T, sp.diag(1, -sp.Rational(1, 4))), "contractive normalized step")
    need((eye-T.H*T).rank() == 1 and T[:, 0] != V[:, 0], "one-input failure")


if __name__ == "__main__":
    for length in (3, 4):
        conformal(length)
    controls()
    print("Exact dual words n=3,4 recover U. Ordinary product and one-input controls pass.")
