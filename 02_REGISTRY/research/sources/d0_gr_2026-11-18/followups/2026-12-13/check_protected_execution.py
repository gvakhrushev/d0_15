"""7hz. Exact real matrices, parity storage and the independent return test.

This checks finite identities, not the admission of the apparatus or GR.
"""
from collections import Counter
from itertools import combinations, product
import sympy as sp

I = sp.eye(2)
X = sp.Matrix([[0, 1], [1, 0]])
Z = sp.diag(1, -1)
p = (sp.sqrt(5) - 1) / 2
a = sp.sqrt(p)
v = sp.Matrix([a, p])


def require(test, name):
    if not test:
        raise ValueError(name)


def equal(left, right, name):
    diff = left - right
    terms = diff if isinstance(diff, sp.MatrixBase) else [diff]
    for t in set(terms):
        if t != 0 and sp.simplify(sp.expand(t)) != 0:
            raise ValueError((name, t))


def wire(d, j, op):
    return sp.kronecker_product(*[op if t == j else I for t in range(d)])


def cx(d, i, j):
    control = wire(d, i, Z)
    return (sp.eye(2**d) + control + (sp.eye(2**d) - control) * wire(d, j, X)) / 2


def gammas(d):
    return [sp.kronecker_product(*([Z] * j + [X] + [I] * (d-j-1)))
            for j in range(d)]


def check_planes():
    d = 4
    ident = sp.eye(2**d)
    gamma = gammas(d)
    for i, j in combinations(range(d), 2):
        g = gamma[j] * gamma[i]
        equal(g.T, -g, 'skew')
        equal(g * g, -ident, 'square')
        c = cx(d, i, j)
        for t in range(i+1, j):
            c = cx(d, t, i) * c
        equal(c * wire(d, i, X * Z) * c.T, -g, 'CX sign')
        s = (4 * ident + 3 * g) / 5
        for k in range(d):
            target = gamma[k]
            if k == i:
                target = (7 * gamma[i] + 24 * gamma[j]) / 25
            if k == j:
                target = (7 * gamma[j] - 24 * gamma[i]) / 25
            equal(s * gamma[k] * s.T, target, 'half angle')
    G = sp.Matrix([[a, -p], [p, a]])
    equal(G.T * G, I, 'G')
    equal(G.T * v, sp.Matrix([1, 0]), 'second pointer')
    equal((X * G * X) * v, sp.Matrix([1, 0]), 'legal tail')
    for tail in (G * v, X * G * X * v):
        equal(v.dot(tail), a, 'passive tail')
    for power in (-2, 0, 2):
        equal(Z * G**((2-power)//2) * Z * G**((2+power)//2), G**power, 'slots')


def check_storage():
    for n in (2, 3, 4):
        words = [[], []]
        for bits in product(range(2), repeat=n):
            word = tuple(b for s in bits for b in (s, 1-s)*n)
            words[sum(bits) % 2].append(word)
            require(sum(word) == n*n and len(word) == 2*n*n, 'weight')
        for u, w in combinations(words[0]+words[1], 2):
            require(sum(x != y for x, y in zip(u, w)) >= 2*n, 'off diagonal')
        for subset in combinations(range(2*n*n), n-1):
            laws = [Counter(tuple(w[i] for i in subset) for w in block)
                    for block in words]
            require(laws[0] == laws[1], 'diagonal')
        for block in words:
            equal(sum(a**(len(w)-sum(w)) * p**sum(w) for w in block)
                  / sp.sqrt(len(block)), sp.sqrt(2**(n-1)) * (a*p)**(n*n), 'w')


def check_coherent_return():
    d, m = 3, 8
    eye = sp.eye(m)
    gamma = gammas(d)
    first = gamma[0]
    x = sp.eye(d)[:, 0]
    xi = sp.ones(m, 1) / sp.sqrt(m)

    def H(u):
        return sum((t * g for t, g in zip(u, gamma)), sp.zeros(m))

    def pair(u, w):
        return sum(u[i]*w[i] for i in range(m*m))

    # Distinct noncommuting rotations, a genuinely nonconstant event.
    s = eye
    A = sp.eye(d)
    for i, j, k, l, r in [(0, 1, 24, 7, 25), (1, 2, 3, 4, 5)]:
        s = (k*eye + l*gamma[j]*gamma[i]) * s / r
        t = sp.eye(d)
        t[i, i] = t[j, j] = sp.Rational(k*k-l*l, r*r)
        t[j, i] = sp.Rational(2*k*l, r*r)
        t[i, j] = -t[j, i]
        A = t * A
    for col in range(d):
        equal(s * gamma[col] * s.T, H(A[:, col]), 'multiplane')
    # Event j=2. This x has an appreciable nonzero event and positive c.
    zc = wire(d, 2, Z)
    event = sp.diag(0, 0, 1)
    W = A.T * (sp.eye(d) - 2 * event) * A
    O = s.T * zc * s
    y = W * x
    c = x.dot(y)
    Q = (A*x).dot(event*A*x)
    q = p**2 + p**3*Q
    require(0 < Q < sp.Rational(1, 2), 'interior example')
    equal(c, 1-2*Q, 'reflection scalar')
    equal(O * first * O, H(y), 'actual repeated word')
    encoded = s * first * s.T / sp.sqrt(m)
    equal(encoded * encoded.T, eye/m, 'A marginal')
    equal(encoded.T * encoded, eye/m, 'B marginal')
    equal(pair(encoded, zc*encoded*zc), 1-2*Q, 'unprotected pair')
    sectors = [(eye + (-1)**b * zc) / 2 for b in range(2)]
    for i, j, b, f in product(range(d), range(d), range(2), range(2)):
        equal(pair(gamma[i] * sectors[b], gamma[j] * sectors[f]),
              sp.Rational(m, 2) * int(i == j and b == f), 'orthogonal records')
    states = {}
    for h, b in product(range(2), repeat=2):
        # Simulate each real parity copy on its own matrix index.
        left = v[h]*sectors[0] + v[1-h]*sectors[1]
        out = s.T * zc * left * encoded * sectors[b] * zc * s
        states[h, b] = out
        r = h ^ b
        u = ((a+p)*y + (-1)**r*(a-p)*x) / 2
        equal(out, H(u)*s.T*sectors[b]*s/sp.sqrt(m), 'moving mask')
        equal(pair(out, out), (q if r else 1-q)/2, 'joint law')
        equal(pair(first, out)/sp.sqrt(m), x.dot(u)/2, 'post-record amplitude')
    even = sum(states.values(), sp.zeros(m))
    minus = sum(((-1)**(h+b) * t for (h, b), t in states.items()), sp.zeros(m))/2
    equal(even, (a+p)*H(y)/sp.sqrt(m), 'coherent sum')
    equal(minus, (a-p)*first/(2*sp.sqrt(m)), 'independent minus test')
    equal(sum(even), sp.sqrt(m)*(a+p)*c, 'all data passive overlaps')
    equal(sum(O*even*O), sp.sqrt(m)*(a+p), 'screened feedback')
    equal(pair(first, O*minus*O)/sp.sqrt(m), (a-p)*c/2, 'echo fails test')

    plus = even/2
    equal(2*pair(minus, plus), (1-2*q)/2, 'commuting parity joint test')
    equal(pair(plus, plus), (a+p)**2/4, 'plus norm')
    equal(pair(minus, minus), (a-p)**2/4, 'minus norm')
    # A nonlocal processor changing every logical basis sign.
    ell = xi*xi.T
    signs = sp.diag(-1, 1, -1)
    equal(sp.sqrt(m)*pair(ell, H(signs*y)/sp.sqrt(m)), -c, 'basis tests')
    # One legitimate input with a completely general output in the code.
    # Rotate its orthogonal coordinates without changing the first.
    u = sp.Matrix([c, -y[2], y[1]])
    altered = (a+p)*H(u)/(2*sp.sqrt(m))
    equal(pair(altered, minus), pair(plus, minus), 'parity observable')
    equal(sum(altered), sum(plus), 'preserved cold projection')
    require(altered != plus, 'different output')
    # Independent rotations preserving the minus test up to a common sign.
    R = sp.eye(m)
    R[:2, :2] = sp.Matrix([[3, -4], [4, 3]]) / 5
    for sign in (1, -1):
        P = sign*first*R*first
        equal(P*first*R.T, sign*first, 'fixed ray')
        equal(xi.dot(P*H(y)*R.T*xi), sign*c, 'full source preserved')

    # A different real operation preserves all four classical probabilities.
    # The involution below is (O first s.T) zc (s first O).
    basis = O*first*s.T
    H2 = sp.Matrix([[1, 1], [1, -1]]) / sp.sqrt(2)
    R = sp.kronecker_product(H2, H2, H2) * basis.T
    P = first*R*O*first
    equal(R.T*R, eye, 'R')
    equal(P.T*P, eye, 'P')
    equal(xi.dot(P*H(y)*R.T*xi), 1, 'constant return')
    equal(pair(first, P*minus*R.T), 0, 'coherent test detects sign')
    for (_, b), branch in states.items():
        equal(pair(first, P*branch*R.T), (-1)**b*pair(first, branch), 'hidden sign')


def check_old():
    c, t, w = sp.symbols('c t w', real=True)
    skew = X*Z
    first = c*I + t*skew
    equal((first + first.T)/2, c*I, 'symmetric test blind to skew')
    equal(first.T*first, (c**2+t**2)*I, 'changed feedback')
    equal((first-first.T)/2, t*skew, 'second polarization')
    # Isometry of l includes a genuine old operator in the other data row.
    c0, t0, f0 = (sp.Rational(i, 7) for i in (2, 3, 6))
    E0, E1 = (g.reshape(16, 1)/2 for g in gammas(2))
    m = sp.kronecker_product(E0, I)
    l = sp.kronecker_product(E0, c0*I+t0*skew) + sp.kronecker_product(E1, f0*I)
    equal(l.T*l, I, 'extended map')
    equal(m.T*l, c0*I+t0*skew, 'skew witness')
    l = sp.kronecker_product(E0, c0*I) + sp.kronecker_product(E1, sp.sqrt(1-c0**2)*skew)
    equal(l.T*l, I, 'joint old isometry')
    equal(m.T*l, c0*I, 'operator joint test')
    passive = 2*sp.kronecker_product(sp.ones(1, 16)/4, I)
    old = sp.Matrix([[w, t], [0, c]])
    cold = passive*l*old
    equal(cold.T*cold, c0**2*old.T*old, 'full chronological determinant input')


def check_gain():
    z, B, T, u = sp.symbols('z B T u', positive=True)
    val = 1-z + z*B**2*(1-2*u)**2*T
    equal(-sp.diff(sp.log(val), u), 4*z*B**2*(1-2*u)*T/val, 'gain per mode')
    require(1-12*p**7 > 0 and p**2+6*p**10 < sp.Rational(1, 2), 'collar')


if __name__ == '__main__':
    check_planes()
    check_storage()
    check_coherent_return()
    check_old()
    check_gain()
    print('7hz: rotations, storage, four records, cold return, free echo,')
    print('coherent test, independent operations and old memory and classical counterexample OK')
    print('Physical selection and refinement open. GR_closed=false')
