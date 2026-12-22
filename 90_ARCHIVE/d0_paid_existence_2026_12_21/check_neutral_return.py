"""Do the actual old addresses detect a phase on the last exchange of #334?

No extra mixing, preparation of an unused input, or modification of the
source program. Intermediate diagonal readings are separate controls.
"""
import sys
import numpy as np
from scipy import sparse as sp
from check_paid_recheck import c, p

if not __debug__:
    raise SystemExit("Run without -O")


def near(x, y):
    np.testing.assert_allclose(x, y, atol=3.e-13, rtol=3.e-13)


def mass(x):
    return np.sum(abs(x)**2)


def block(clock, phases):
    # A is unchanged. The diagonal is on the INPUT of g, after the reverse work.
    phase = sp.diags(np.r_[1., phases])
    return sp.hstack([clock["S"], clock["R"] @ (clock["g"] @ phase)], format="csr")


def mask(m, bits):
    return np.all([((np.arange(2**m) >> (m-j)) & 1) == 0 for j in bits], axis=0)


def advance(U, x, n):
    for _ in range(n):
        x = U @ x
    return x


def test(clock, old, index, sign, hostile=False):
    # First test on the actual last B-root, conditional on a previous address.
    # Second test starts by reading only three bits at the last full handoff.
    m, half, gap = 8, 4, 6
    t, r, b = m+gap, m-gap, 2
    offset = old["size"] if old else 0
    final = clock["S"].shape[1]
    last = slice(final+1+index*2**m, final+1+(index+1)*2**m)
    phases = np.ones(clock["g"].shape[0]-1, dtype=type(sign))
    local = phases[index*2**m:(index+1)*2**m]
    local[:] = sign
    if hostile:
        local[0] = -sign
    U = block(clock, phases)
    # Reach the previous address from the original B, no resetting old history.
    x = np.zeros(U.shape[0])
    x[1] = 1
    if old:
        x = advance(U, x, old["ticks"])
        old_prob = x[offset+1+index]**2
        near(old_prob, p**(8+bin(index).count("1")))
        selected = np.zeros_like(x)
        selected[offset+1+index] = x[offset+1+index]
        x = selected/np.sqrt(old_prob)
    x = advance(U, x, t-1)
    weights = p**(m+np.array([bin(i).count("1") for i in range(2**m)]))
    near(x[last], np.sqrt(weights))
    returned = U @ x
    success = mass(returned[:offset]) if old else abs(returned[1])**2
    mean = sum(weights*local)
    near(success, abs(mean)**2)
    near(1-success, sum(weights*abs(local-mean)**2))
    if hostile:
        near(1-success, 4*p**m*(1-p**m))
        print("First check, one changed full name. Probability of leaving the old return %.12g" %
              (1-success))
        return
    near(success, 1.)

    # A fully read old name. The state is conditioned on a positive outcome.
    if not old:
        y = np.zeros_like(x)
        y[final+1] = x[final+1]
        conditional = abs(advance(U, y, 2*gap)[final+1])**2/mass(y)
        near(conditional, abs(sign*p**(gap+2)+sign**2*p**4)**2)
        print("Full name", sign, "probability %.12g" % conditional)

    # Three-bit projection, all other bits left coherent.
    x[last] *= mask(m, (m, half, r+half))
    near(mass(x), p**3)
    read = mask(m, (m, half, r))
    y = advance(U, x, 2*gap)
    actual = mass(y[last][read])/p**3
    base = p**(4+2*b)+p**9+2*p**(7+b)
    near(base-actual, p**(7+b)*abs(1-sign)**2)
    print("Three bits", clock["size"], "old address", index, "phase", sign,
          "conditional %.12g, joint given old B address %.12g" % (actual, actual*p**3))
    if not old:
        # Reading the final stage after g steps distinguishes the two arrivals.
        # Add the resulting probabilities. No renormalisation on a success.
        halfway = advance(U, x, gap)
        ready = np.zeros_like(halfway)
        ready[final:] = halfway[final:]
        split = sum(mass(advance(U, arm, gap)[last][read])
                    for arm in (ready, halfway-ready))/p**3
        near(split, p**(4+2*b)+p**9)
        # Full address dephasing at every step also destroys the sign.
        freq = advance(U.multiply(U.conj()).real, abs(x)**2, 2*gap)
        print("One intermediate time reading %.12g, all names read %.12g" %
              (split, sum(freq[last][read])/p**3))
        return sum(freq[last][read])/p**3


def exact_coefficients():
    # Contract the four nontrivial tensor factors directly, without the
    # closed probabilities as inputs. All other bits are v in both arms.
    from sympy import Matrix, sqrt, eye, simplify, Rational
    phi = (sqrt(5)-1)/2
    a = sqrt(phi)
    e = Matrix([1, 0])
    v = Matrix([a, phi])
    E = e*e.T
    V = v*v.T
    W = eye(2)-V
    for d, ell in [(1, 2), (2, 2), (1, 17), (4, 17)]:
        m, gap = 4*d*ell, 2*ell+2
        j, r = m//2, m-gap
        other = r+j if r < j else r-j
        b = 1+int(j > r)
        initial = {m, j, other}
        observed = {m, j, r}
        assert len(initial | observed) == 4
        terms = [Rational(1)]*3
        # An all-v site outside this set contributes 1 to all three products.
        for k in initial | observed:
            src = e if k in initial else v
            swapped = e if k in observed else v
            proj = E if k in observed else eye(2)
            first = proj @ (W if k == r else V if k > r else eye(2)) @ swapped
            second = proj @ (W if k in (m, j) else eye(2)) @ src
            for i, (x, y) in enumerate(((first, first), (second, second), (first, second))):
                terms[i] *= simplify(x.dot(y))
        for val, power in zip(terms, (4+2*b, 9, 7+b)):
            assert simplify(val-phi**power) == 0
        print("Exact one, two, cross powers of p", (4+2*b, 9, 7+b),
              "for m, g", m, gap)


if __name__ == "__main__":
    exact_coefficients()
    ident = np.arange(4)
    swap = np.array([0, 2, 1, 3])
    clock = c.complete_birth([ident, swap], 1)
    test(clock, None, 0, 1., hostile=True)
    decohered = [test(clock, None, 0, s) for s in (1., -1., 1j)]
    near(decohered, [decohered[0]]*3)
    two = c.complete_birth([ident, ident], 0, clock, (11, [ident, swap], 1))
    for index in (0, 11):
        test(two, clock, index, 1., hostile=True)
        for sign in (1., -1.):
            test(two, clock, index, sign)
    # The source counts used by the full 74-row replay are unchanged.
    assert clock["ones"] == 396 and clock["middle"] == 127
    assert two["ones"] == 100752 and two["middle"] == 32639
    print("Conditional on coherent continuations and fixed growth. GR_closed=false.")
