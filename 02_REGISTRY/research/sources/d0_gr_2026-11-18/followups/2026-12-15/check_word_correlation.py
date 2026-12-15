"""Exact Cesaro correlations for one live port, G and SourceI (IF28-29).

Average over independent full-support letters first, then over lengths.
All fixed spaces and spectral projections below use the quartic field,
not floating point eigenvalue thresholds.
"""
from itertools import product

import sympy as sp
from sympy.polys.matrices import DomainMatrix


def need(test, label):
    if not test:
        raise ArithmeticError(label)


a = sp.Symbol("a", real=True)
field = sp.QQ.algebraic_field(sp.sqrt((sp.sqrt(5)-1)/2))
rat = sp.Rational
eye = sp.eye(2)
X = sp.Matrix([[0, 1], [1, 0]])
Y = sp.Matrix([[0, -sp.I], [sp.I, 0]])
Z = sp.diag(1, -1)
pauli = [eye, X, Y, Z]
G = sp.Matrix([[a, -a**2], [a**2, a]])
S = sp.diag(1, sp.I)
v = G[:, 0]
born = v*v.H
P = (eye-Z)/2
weights = (rat(2, 5), rat(3, 5))


def number(expr):
    """Substitute positive a with a^4+a^2=1 after cancelling imaginary parts."""
    coeffs = sp.Poly(sp.expand(expr), a, domain=sp.QQ).all_coeffs()
    val = field.zero
    for c in coeffs:
        val = val*field.unit+field.convert(c)
    return val


def exact(M):
    return DomainMatrix([[number(x) for x in row] for row in M.tolist()], M.shape, field)


def same(A, B, label):
    need((A-B).is_zero_matrix, label)


def coordinates(rho):
    return sp.Matrix([(s*rho).trace().expand() for s in pauli])


def functional(E):
    return coordinates(E).T/2


def conjugation(U):
    same(exact(U.H*U), exact(eye), "unitary generator")
    return sp.Matrix.hstack(*(coordinates(U*s*U.H)/2 for s in pauli))


def transfer(physical):
    # The scalar ideal coordinate is removed by centering, but the unknown
    # device retains its entire affine column, including nonunital drift.
    pieces = [sp.kronecker_product(conjugation(U)[1:, 1:], channel)
              for U, channel in zip((G, S), physical)]
    return exact(weights[0]*pieces[0]+weights[1]*pieces[1])


def cesaro(T, expected):
    """Power-bounded transfer: project along ran(I-T) using both kernels."""
    delta = exact(sp.eye(T.shape[0]))-T
    right = delta.nullspace().transpose()
    left = delta.transpose().nullspace()
    need(right.shape[1] == left.shape[0] == expected, "fixed-space dimensions")
    if expected == 0:
        need(delta.rank() == T.shape[0], "no fixed vector")
        return T-T
    pairing = left*right
    need(pairing.rank() == expected, "no Jordan chain at one")
    projection = right*pairing.inv()*left
    same(T*projection, projection, "right fixed space")
    same(projection*T, projection, "left fixed space")
    same(projection*projection, projection, "Cesaro idempotent")
    return projection


def direct(gates, rho, E, n):
    # Independent word-by-word check of the scalar transfer convention.
    value = 0
    for word in product(range(2), repeat=n):
        ideal, actual, prob = born, rho, 1
        for letter in word:
            U, V = (G, S)[letter], gates[letter]
            ideal = (U*ideal*U.H).expand()
            actual = (V*actual*V.H).expand()
            prob *= weights[letter]
        value += prob*((P*ideal).trace()-rat(1, 2))*(E*actual).trace()
    return exact(sp.Matrix([[value]]))


def main():
    need(number(a**4+a**2-1) == field.zero, "golden identity")
    # A common complex change of basis, a mixed input with a transverse
    # component, and a weak tilted test. Neither endpoint is the ideal one.
    frame = S*sp.Matrix([[1, 1], [1, -1]])/sp.sqrt(2)
    strength = rat(1, 7)
    rho = (frame*(born/2+eye/4+Y/8)*frame.H).expand()
    E = (frame*(eye+strength*(3*Y-4*Z)/5)*frame.H/2).expand()
    need(number(rho.det()) == number(rat(11, 64)), "mixed input")
    need(number(E.det()) == number((1-strength**2)/4), "strict binary effect")
    initial = exact(sp.kronecker_product(coordinates(born)[1:, :], coordinates(rho)))
    reader = exact(sp.kronecker_product(functional(P)[:, 1:], functional(E)))
    target = exact(sp.Matrix([[strength/30]]))
    zero = target-target

    for conjugate in (False, True):
        gates = [(frame*(U.conjugate() if conjugate else U)*frame.H).expand()
                 for U in (G, S)]
        channels = [conjugation(V) for V in gates]
        T = transfer(channels)
        limit = cesaro(T, 1)
        same(reader*limit*initial, target, "nonzero persistent weak correlation")
        state = initial
        for length in range(3):
            same(reader*state, direct(gates, rho, E, length), "i.i.d. word law")
            state = T*state

    # Leave G unchanged, replace only the phase i by -1 on port one.
    mismatch = transfer([channels[0], conjugation(frame*Z*frame.H)])
    same(reader*cesaro(mismatch, 0)*initial, zero, "mismatched phase")
    # Nonunital CPTP: after either letter reset to |0> with probability 1/8.
    reset = coordinates((eye+Z)/2)*sp.Matrix([[1, 0, 0, 0]])
    noisy = transfer([(7*C+reset)/8 for C in channels])
    same(reader*cesaro(noisy, 0)*initial, zero, "nonunital noise")

    # For any finite horizon N the depolarizing error can be made small.
    # At length n the traceless output scales by (1-eps)^n, so the change
    # in correlation is <= n eps/2. The infinite Cesaro limit is still zero.
    N, tolerance = 10**6, rat(1, 10**6)
    eps = tolerance/N
    damp = sp.diag(1, *([1-eps]*3))
    transient = transfer([damp*C for C in channels])
    same(reader*cesaro(transient, 0)*initial, zero, "weak depolarization")
    same(transient, exact(sp.kronecker_product(sp.eye(3), damp))*T,
         "exact contraction of traceless coordinates")
    # Certify a strictly positive finite average without enumerating words.
    # The matched T is a convex combination of orthogonal matrices. Solve
    # (I-T)y=(I-limit)initial, so the Cesaro remainder telescopes to
    # reader (I-T^N)y/N. Each quartic basis monomial has modulus <= 1.
    identity = exact(sp.eye(12))
    y = (identity-T+limit).inv()*initial
    same((identity-T)*y, (identity-limit)*initial, "telescoping equation")
    def upper(scalar):
        return sum(abs(sp.QQ.to_sympy(c)) for c in scalar.to_list())

    need(upper((y.transpose()*y).to_list()[0][0]) < 9, "norm of y below 3")
    need(upper((reader*reader.transpose()).to_list()[0][0]) < 1, "reader norm below 1")
    error = rat(6, N)+(N-1)*eps/4
    need(rat(1, 210)-error > rat(47, 10000), "large finite noisy correlation")
    # A one-dimensional device has only the constant channel.
    same(cesaro(transfer([sp.eye(1)]*2), 0), exact(sp.zeros(3)), "scalar device")
    print("Exact d=2 Cesaro correlation 1/210 for both frames, "
          "zero for mismatch, noise and scalar device. Noisy mean > .0047 "
          "for the first million lengths. GR_closed=false")


if __name__ == "__main__":
    main()
