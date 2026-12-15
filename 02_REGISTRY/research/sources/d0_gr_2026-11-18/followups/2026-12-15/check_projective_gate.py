"""Exact two-block reconstruction, HQ5 and the conditional marginal test.

The common projective frame, nonzero transitions and addressed reading
are hypotheses. The calculations allow complex entries throughout.
"""
import sympy as sp


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def equal(left, right, label):
    diff = left-right
    if isinstance(diff, sp.MatrixBase):
        need(all(sp.cancel(z) == 0 for z in diff), label)
    else:
        need(sp.cancel(diff) == 0, label)


t = sp.Symbol("t", complex=True)
I = sp.eye(2)
Z = sp.diag(1, -1)
T = sp.Matrix([[1, -t], [t, 1]])
# First bit i, second bit j. These permutations are their own inverses.
CX = sp.eye(4)[[0, 3, 2, 1], :]
swap = sp.eye(4)[[0, 2, 1, 3], :]


def blocks():
    A, B0, C0, B1, D = sp.symbols("A B0 C0 B1 D", complex=True)
    M0 = sp.Matrix([[1, B0], [C0, 1]])
    M1 = sp.Matrix([[A, B1], [t, D]])
    Gi = sp.kronecker_product(M0, sp.diag(1, 0))+sp.kronecker_product(M1, sp.diag(0, 1))
    Gj = swap*Gi*swap
    # The 00 entry fixes the proportionality factor. C0 is nonzero.
    equal((Gi*Gj)[0, 0], 1, "commuting words: common normalization")
    equal((Gj*Gi)[0, 0], 1, "reversed normalization")
    equal((Gi*Gj-Gj*Gi)[2, 0], C0*(1-A), "00 to 10 forces A=1")
    Gi = Gi.subs(A, 1)
    M1 = M1.subs(A, 1)
    H = Gi*CX*Gi*CX
    CZ = sp.diag(1, 1, 1, -1)
    # The j=0 block is invertible and CZ is the identity there.
    equal(H.extract([0, 2], [0, 2]), M0**2, "CZ scalar fixed on j=0")
    equal((CZ*H-H*CZ)[1, 3], 2*(B1+t), "CZ forces B1=-t")
    M1 = M1.subs(B1, -t)
    equal((M0*Z)**2, (1-B0*C0)*I, "empty block scalar")
    equal(((M1*Z)**2)[1, 0], t*(1-D), "nonzero t forces D=1")
    equal((M1.subs(D, 1)*Z)**2, (1+t*t)*I, "common scalar requires B0*C0=-t^2")
    # This diagonal gauge changes only the all-zero address.
    gauge = sp.diag(C0/t, 1, 1, 1)
    aligned = gauge*Gi.subs({B1: -t, D: 1, B0: -t*t/C0})*gauge.inv()
    equal(aligned, sp.kronecker_product(T, I), "single block on both controls")
    equal(gauge*CX, CX*gauge, "CX survives the gauge")
    equal(gauge*swap, swap*gauge, "same gauge for the other target")


def hq5():
    # Wire 1 is the low bit. Each extra target is toggled by a CX,
    # before and after the local projective rotation I+tJ.
    state = sp.eye(32)[:, 0]
    for wire, targets in ((1, ()), (2, ()), (3, ()), (3, (1, 2)),
                          (4, ()), (5, ()), (5, (1, 2, 3, 4))):
        bit = 1 << (wire-1)
        mask = sum(1 << (j-1) for j in targets)
        order = [x ^ mask if x & bit else x for x in range(32)]
        before = state[order, :]
        rotated = sp.Matrix([before[x]+(t if x & bit else -t)*before[x ^ bit]
                             for x in range(32)])
        state = rotated[order, :]
    equal(state[0], 1-2*t**4-t**6, "HQ5 seven rotations")
    phi = (1+sp.sqrt(5))/2
    p = phi-1
    equal(state[0], T.det()*(p-t*t)*(phi+t*t), "all HQ5 roots")
    equal(T.det().subs(t, sp.I), 0, "t^2=-1 is singular")
    for square in (p, -phi):
        equal(state[0].subs(t, sp.sqrt(square)), 0, "zero alone allows both branches")


def marginal():
    # Chronological G_i^-1, CX, G_i, CX. Remove only one common scalar.
    Gi = sp.kronecker_product(T, I)
    inv = sp.kronecker_product(Z*T*Z, I)
    controlled = CX*Gi*CX*inv/(1+t*t)
    expected = (sp.kronecker_product(I, sp.diag(1, 0))
                +sp.kronecker_product(T.inv()**2*(1+t*t), sp.diag(0, 1)))
    equal(controlled, expected, "conditional inverse double angle")
    before = sp.kronecker_product(I, T)[:, 0]
    after = controlled*before
    c, s = (1-t*t)/(1+t*t), -2*t/(1+t*t)
    equal(after, sp.Matrix([1, t*c, 0, t*s]), "controlled output on G_j e")
    equal(c*c+s*s, 1, "algebraic rotation over C")

    # The two j outcomes have orthogonal addresses. A common diagonal
    # gauge may change the positive weights within j=1. If this block
    # also has a cross term, test both signs of the i=1 amplitude.
    base, x, y = sp.symbols("base x y", positive=True)
    cross = sp.Symbol("cross", real=True)
    original = x*t*sp.conjugate(t)
    shifted = t*sp.conjugate(t)*(x*c*sp.conjugate(c)+y*s*sp.conjugate(s))
    # Compare fractions with their actual total masses before averaging.
    differences = [(shifted+h)*(base+original)-original*(base+shifted+h)
                   for h in (cross, -cross)]
    equal(sum(differences)/2, base*(shifted-original), "normalized j marginals")
    phi = (1+sp.sqrt(5))/2
    for sign in (-1, 1):
        for root, branch in ((sign*sp.sqrt(phi-1), 1), (sign*sp.I*sp.sqrt(phi), -1)):
            u, w = c.subs(t, root), s.subs(t, root)
            change = x*(u*sp.conjugate(u)-1)+y*w*sp.conjugate(w)
            norm = sp.simplify(w*sp.conjugate(w))
            need(norm.is_positive, "nontrivial response")
            equal(change, norm*(y-branch*x), "marginal equality selects real t")
            equal((shifted-original).subs(t, root), root*sp.conjugate(root)*change,
                  "actual branch mass difference")
            if branch == -1:
                need((norm*(x+y)).is_positive, "hyperbolic solution rejected")


if __name__ == "__main__":
    blocks()
    hq5()
    marginal()
    print("Projective blocks, HQ5 and conditional j marginal verified over C")
