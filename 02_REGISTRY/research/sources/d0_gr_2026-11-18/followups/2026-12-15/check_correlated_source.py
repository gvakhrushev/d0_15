"""KG. Exact selector arithmetic and hostile finite controls for KG5–15."""
from itertools import product
from math import asin, exp, fsum, log, sin, sqrt

from check_return_selection import ge
from check_single_sign_clock_gauge import a, add, mul, need, neg, one, p, power
from check_zero_action import rot_power


def exact():
    s = rot_power((a, p), 512)[1]
    lam = mul(power(p, 10), mul(s, s))
    need(ge(mul((200, 0, 0, 0), lam), one), "lambda floor")
    need(ge(one, mul((125, 0, 0, 0), lam)), "lambda ceiling")
    need(ge(one, mul((2, 0, 0, 0), add(power(p, 2),
                 mul(lam, add((4, 0, 0, 0), power(p, 7)))))), "upper band")
    targets = (3, 5, 6, 9, 10, 12, 17, 18)
    pairs = ((0, 2), (1, 3), (0, 3), (1, 2), (4, 6), (5, 3), (4, 3), (5, 6))
    for side in (1, -1):
        indices = range(7) if side > 0 else (1, 0, 2, 3, 5, 4, 6)
        for word in product(range(2), repeat=7):
            chi = ((word[0]-word[1])*(word[2]-word[3])
                   + (word[4]-word[5])*(word[6]-word[3]))
            score = sum((word[indices[j]] & word[indices[k]]) ^ (i % 4 >= 2)
                        for i, (j, k) in enumerate(pairs))
            need(score == 4+side*chi, "bank polarity")
        gates = cx = source = 0
        for i, t in enumerate(targets):
            label = t if side > 0 else 31-t
            need(bin(label).count("1") == (2 if side > 0 else 3), "selector mass")
            accept = [label*16+b for b in range(16) if (b == 15) ^ (i % 4 >= 2)]
            row = [sum((-1)**(bin(x & y).count("1")) for x in accept) for y in range(512)]
            for step in (1 << j for j in range(9)):
                # Unnormalised Walsh transform is its own inverse up to 512.
                if step == 1:
                    gates += sum(map(abs, row))
                    cx += len(row)
                    source += 4*sum(x < 0 for x in row)
                for k in range(512):
                    if not k & step:
                        u, v = row[k], row[k+step]
                        row[k], row[k+step] = u+v, u-v
            need(row == [512*int(x in accept) for x in range(512)], "all columns")
        need((gates, cx, source) == (5888, 4096, 8192), "inventory")


P = (sqrt(5)-1)/2
L = P**10*sin(512*asin(P))**2
X0 = P**7
D = 4*P**2*L


def q(sign, x):
    return P**2+L*(4+sign*x)*(1 if sign == 1 else P)


def response(weights, signs, x):
    probs = [q(sign, x) for sign in signs]
    rows = []
    for bits, m in weights.items():
        branch = [v if bit else 1-v for bit, v in zip(bits, probs)]
        amp = exp(0.5*fsum(map(log, branch)))
        slopes = [L*(1 if s == 1 else -P)*(2*bit-1)/(2*b)
                  for s, bit, b in zip(signs, bits, branch)]
        rows.append((m*amp, slopes))
    f = fsum(t for t, _ in rows)
    grad = [-fsum(t*r[i] for t, r in rows)/f for i in range(len(signs))]
    curvature = fsum(t*(2*fsum(v*v for v in r)-fsum(r)**2)
                     for t, r in rows)/f+fsum(grad)**2
    return -log(f), grad, curvature


def choose(weights, size):
    signs = [1]*size
    while True:
        base = response(weights, signs, X0)[0]
        for i in range(size):
            signs[i] *= -1
            if response(weights, signs, X0)[0]-base > 3*D*D/32:
                break
            signs[i] *= -1
        else:
            return signs


def verify(masses, size):
    signs = choose(masses, size)
    for j in range(-8, 9):
        x = X0*j/8
        _, grad, second = response(masses, signs, x)
        slope = fsum(grad)
        need(slope >= 0.5*size*P**3*L**2, "signed sum")
        need(slope >= P**5*L*fsum(map(abs, grad)), "absolute comparison")
        need(second <= size*L**2/(2*P**4), "variance sign")
        delta = 0.00002
        diff = (response(masses, signs, x+delta)[0] -
                response(masses, signs, x-delta)[0])/(2*delta)
        need(abs(diff-slope) < 2e-8, "independent slope sum")
    return signs


def history(size):
    # The old and current addresses are fully coupled, including within labels.
    old = [0.03, 0.8, 0.5]
    scale = sqrt(fsum(t*t for t in old))
    old = [t/scale for t in old]
    labels = list(product(range(2), repeat=size))
    cur = [(w, j) for w in labels for j in range(2+w.count(0))]
    b = {(o, y): exp(0.7*((7*i+5*o+i*o) % 23)-9)
         for o in range(3) for i, y in enumerate(cur)}
    scale = sqrt(fsum(t*t for t in b.values())+0.2)  # keep unused mass
    b = {key: t/scale for key, t in b.items()}
    projected = {y: fsum(t*b[o, y] for o, t in enumerate(old)) for y in cur}
    m = {w: sqrt(fsum(projected[y]**2 for y in cur if y[0] == w)) for w in labels}
    signs = verify(m, size)
    amp = {w: exp(0.5*fsum(log(q(s, 0) if bit else 1-q(s, 0))
                            for bit, s in zip(w, signs))) for w in labels}
    v = {y: projected[y]/m[y[0]] for y in cur}
    f = fsum(m[w]*amp[w] for w in labels)
    need(abs(f-exp(-response(m, signs, 0)[0])) < 1e-12, "overlap")
    z = 0.73
    delta = (1j, 0.6+0.8j, -1)
    def cold(h, current):
        return sum(t*b[o, y]*(1+h*delta[o])*amp[y[0]]*v[y] *
                   exp_phase(current*(y[1]+1))
                   for o, t in enumerate(old) for y in cur)
    eps = 1e-5
    def price(c):
        return -log(1-z+z*abs(c)**2)
    need(abs(cold(0, 0)-f) < 1e-12, "past Gram")
    for t in (eps, -eps):
        need(abs(cold(t, 0)-f) <= abs(t)*f, "complex old control")
        need(abs(price(cold(t, 0))-price(f)) <=
             z/(1-z)*f*f*abs(t)*(2+abs(t)), "old secant")
        need(0 < price(cold(0, t))-price(f) <=
             2*z/(1-z)*f*f*(size+2)**2*t*t, "complex conditional rotations")
    for w in labels:
        need(fsum(old[o]**2*b[o, y]**2 for o in range(3)
                  for y in cur if y[0] == w) <= m[w]**2, "handoff")
    # Marginals alone do not supply the conditional normal.
    checker = fsum((-1)**sum(w)*m[w]/amp[w] for w in labels)
    need(abs(checker) > 1e-6, "parity perturbation changes f")


def exp_phase(x):
    from cmath import exp as cexp
    return cexp(1j*x)


def hostile():
    # Branch weights fixed at the reference, then allowed to track the program.
    size = 5
    def matching(signs):
        return {bits: exp(0.5*fsum(log(q(s, 0) if bit else 1-q(s, 0))
                                    for bit, s in zip(bits, signs)))
                for bits in product(range(2), repeat=size)}
    fixed = matching([1]*size)
    verify(fixed, size)
    for signs in product((-1, 1), repeat=size):
        need(max(map(abs, response(matching(signs), signs, 0)[1])) < 1e-14,
             "program-dependent prices must defeat KG")
    # Extreme dependence, almost all mass on just two words.
    for n in (2, 5, 8):
        verify({bits: 1 if sum(bits) in (0, n) else 1e-40
                for bits in product(range(2), repeat=n)}, n)


if __name__ == "__main__":
    exact()
    for width in (2, 3, 5):
        history(width)
    hostile()
    print("KG: selector identities, coupled return, past rows and negative controls OK")
