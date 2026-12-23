"""Both active signs from G on three occupied arms. Finite arithmetic
in Z[t]/(t^4+t^2-1), t=sqrt(p). The g and R check is numerical.
"""
from itertools import product
from math import sqrt
from random import Random
import numpy as np
from late import need, close


def add(*xs):
    return tuple(map(sum, zip(*xs)))


def neg(x):
    return tuple(-a for a in x)


def times(x, y):
    v = [0]*7
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            v[i+j] += a*b
    for j in range(6, 3, -1):
        v[j-4] += v[j]
        v[j-2] -= v[j]
    return tuple(v[:4])


Z, U, A, B = (0,)*4, (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0)


def dot(x, y):
    return add(*(times(a, b) for a, b in zip(x, y)))


def mv(x, op):
    k, i, j = op
    y = x.copy()
    if k:
        b = B if k == 1 else neg(B)
        y[i] = add(times(A, x[i]), times(neg(b), x[j]))
        y[j] = add(times(b, x[i]), times(A, x[j]))
    else:
        y[i], y[j] = x[j], x[i]
    return y


def block(minus):
    # Angles on ordered pairs (23,12,13,13,12). The swaps are
    # unconditional on the occupied AA/AB/BA/BB payload.
    normal = (1, 1, -1, 1, -1)
    first = (1, -1, 1, 1, 1) if minus else normal
    second = (-1, 1, 1, -1, -1) if minus else normal
    ops = []
    for (i, j, k), (a, b, c, d, e) in [((1, 2, 3), first), ((1, 2, 0), second)]:
        ops += [(a, j, k), (b, i, j), (c, i, k), (0, i, j), (d, i, k),
                (e, i, j), (0, j, k)]
    return ops


def charge(steps, prefix):
    cur = [prefix+t for t in (2, 3, 3, 4)]
    bills = []
    for k, i, j in steps:
        dest = cur.copy()
        dest[i], dest[j] = cur[j], cur[i]
        for u, v in product(range(4), repeat=2):
            if k and {u, v} <= {i, j}:
                power = 1 if u == v else 2
                need(abs(cur[i]-cur[j]) == 1, "one golden pair on adjacent lengths")
            elif (u not in (i, j) and u == v) or (not k and {u, v} == {i, j}):
                power = 0
            else:
                continue
            c = power+cur[u]+dest[v]
            need(c % 2 == 0 and c > 0, "integral gross cost")
            bills.append((cur[u], dest[v], u, v, power, c//2))
        cur = dest
    need(cur == [prefix+t for t in (2, 3, 3, 4)], "restore endpoint lengths")
    return bills


def program():
    plain, other = block(False), block(True)
    need(len(plain) == len(other) == 14, "same real duration")
    for n in (0, 1, 2, 17, 300001):
        bills = charge(plain, n)
        need(charge(other, n) == bills and len(bills) == 76, "same arrow costs")
    # Every contiguous subword, even with different cuts chosen
    # by the tester. This is for one fixed value of the control.
    count = 0
    for start in range(len(plain)):
        for j in range(4):
            src = [U if i == j else Z for i in range(4)]
            x = y = src.copy()
            for a, b in zip(plain[start:], other[start:]):
                x, y = mv(x, a), mv(y, b)
                need(all(u == v or u == neg(v) for u, v in zip(x, y)), "single-arm powers")
                count += 4
            if not start:
                need(x == src and y == list(map(neg, src)), "same payload channel")
    absolute = [1, 1, -1, -1]
    for a, b in zip(plain, other):
        k, i, j = a
        if k:
            need(k*absolute[i]*absolute[j] == b[0], "transport sign on both orientations")
        else:
            absolute[i], absolute[j] = absolute[j], absolute[i]
    need(absolute == [-1, -1, 1, 1], "the end orientation is opposite")
    # A coherent, partially read rotation can distinguish the
    # devices. Starting with a G column on the two ports suffices.
    x = [Z, A, B, Z]
    l, r = mv(x, plain[1]), mv(x, other[1])
    need(l[2] != Z and r[2] == Z, "coherent access to the second mixing stage")
    return {"length": 14, "arrows": len(bills), "powers": count}


def calibration(p):
    # Finite real words with any number of controlled signs. Include
    # unused arms. No numerical threshold is used for non-orthogonality.
    rnd = Random(30261190)
    for width in (2, 3, 4, 11):
        for _ in range(24):
            x = y = [U]+[Z]*(width-1)
            for _ in range(72):
                i, j = rnd.sample(range(width), 2)
                a = (rnd.choice([-1, 0, 1]), i, j)
                x, y = mv(x, a), mv(y, a)
                if rnd.randrange(2):
                    y[i] = neg(y[i])
            need(dot(x, x) == dot(y, y) == U, "unit program states")
            need(tuple(a % 2 for a in dot(x, y)) == U, "nonzero program overlap")
    # Unlimited retries supply a distinction with no guaranteed duration.
    G = np.array([[sqrt(p), -p], [p, sqrt(p)]])
    for hidden in (1, -1):
        fail = 1.
        for guess in (1, -1):
            z = G.T @ (np.diag([1, guess*hidden]) @ G[:, 0])
            close(z[1]**2, 0 if guess == hidden else 4*p**3, "unambiguous certificate")
            fail *= z[0]**2
        close(fail, p**6, "failure retained")
    return {"finite_words": 96, "retry_failure": p**6}


def optimum(p, r, c):
    """Equal priors on the two preparations and signs. A reference
    supplied to the receiver has overlap c. Full support includes e.
    """
    a, b = sqrt(p), p
    data = []
    for u in (1, -1):
        ref = [sqrt((1+c)/2), u*sqrt((1-c)/2)]
        data.append([np.kron([e, z*sqrt(1-r), u*z*sqrt(r)], ref)
                     for e, z in ((a, b), (-b, a))])
    x, y = np.array(data).transpose(1, 0, 2)
    close(x[0] @ y[1], -2*a*b*r*c, "mixed overlap")
    U, V = x.T @ x/2, y.T @ y/2
    e, Q = np.linalg.eigh(U-V)
    h = np.sign(e)*(np.abs(e) > 1.e-13)
    P = Q @ np.diag((1+h)/2) @ Q.T
    errors = (1-np.sum((x @ P)*x, axis=1) + np.sum((y @ P)*y, axis=1))/2
    choice = sum(t-sqrt(max(0., t*t-4*p**3*r*r*c*c)) for t in (1+c*(1-r), 1-c*(1-r)))/4
    close(choice, (2-sum(abs(e)))/4, "optimal single strategy")
    close(errors, choice, "same risk on both signs")
    return choice


def tests(p):
    grid = list(product((0., 1e-4, .05, .27, .8, 1.), (0., .02, .1, .55, .99, 1.)))
    for r, c in grid:
        e = optimum(p, r, c)
        need((e < 1e-14) == (r*c == 0), "blind unless the program certifies its sign")
    return {**program(), **calibration(p), "decision_tests": len(grid)}

def full(probe, perm, u, v, r):
    """The actual first V may send a word to another address.
    Re-evaluate the controls at that address on the second pass.
    Powers in R are checked *after* the actual final g.
    """
    p = probe.p
    a, b = sqrt(p), p
    n = len(perm)
    need(np.array_equal(u[perm], v) and np.array_equal(v[perm], u), "second pair is reversed")
    G = np.array([[a, -b], [b, a]])
    initial = np.vstack([G[0], np.sqrt(probe.weights[:, None])*G[1]])
    close(initial[:, 0], probe.before, "initial origin zero")
    runs = {}
    for s, t in product((False, True), repeat=2):
        # ± I on the four arms, verified by program(). No memory of
        # the command or of a path between the runs.
        phase = lambda h, on: np.where(h & on, -1, 1)
        x, y = initial[1:].copy(), np.empty((n, 2))
        y[perm] = (phase(s, u)*phase(s, v))[:, None]*x
        x[perm] = (phase(t, u)*phase(t, v))[:, None]*y
        z = np.vstack([initial[0], x])
        need(np.array_equal(abs(z), abs(initial)), "each name and both amplitudes still paid")
        final = probe.origins @ (probe.handoff @ z)
        ans = G.T @ final
        m = r if s != t else 0.
        close(ans, np.eye(2)-2*m*np.outer(G[1], G[1]), "observed sign at both origins")
        close(np.einsum("ti,tj->ij", initial, z), ans, "overlap from the retained inputs")
        close(1.-ans[0, 0]**2, 4*b*b*m*(1-b*b*m), "all wrong answers including refusals")
        residual = 1.-np.sum(ans*ans, axis=0)
        close(residual, 4*m*(1-m)*G[1]**2, "coarse rejection")
        runs[s, t] = ans
    # An independent sign label known at the reader, or one shared
    # orientation on both passes, always defeats the test.
    close(runs[False, False], runs[True, True], "aligned implementations")
    close(runs[True, False], runs[False, True], "relative sign")
    need((r > 0) == (abs(runs[False, True][0, 1]) > 1e-9), "one off-diagonal reading")
    # Positive recalibration preserves the defect.
    no = np.where(u != v, -1, 1)
    w = np.sqrt(probe.weights)
    f = w*(1.1+np.arange(n) % 3)
    z = w*(.6+np.arange(n) % 7)*no
    need(np.dot(f, z) < np.linalg.norm(f)*np.linalg.norm(z), "unequal raw profiles")
    f = w*(1.1+np.arange(n) % 3)
    z = 1.9*f*no
    close(np.sum((1.9*f-z)**2), 4*1.9**2*np.sum(f[u != v]**2), "sum of squares")
    program_error = [float(optimum(p, r, p**(3*j))) for j in range(4)]
    return {"overlap": float(2*a*b*r), "lost_zero": float(4*b*b*r*(1-b*b*r)),
            "wrong_no_refusal": float(4*p**3*r*r), "best": program_error}
