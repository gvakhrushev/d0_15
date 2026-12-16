"""Finite adversarial checks for KW1–24. No authorization or acceptance flags."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
from math import factorial
import numpy as np


def check(ok, problem):
    if not ok:
        raise ArithmeticError(problem)


def close(left, right):
    np.testing.assert_allclose(left, right, rtol=2e-12, atol=2e-13)


def ordering():
    # Nonzero spatial and temporal slopes in the same material chart.
    def action(width):
        return np.prod(width) * (width[0]**-2 - sum(w**-2 for w in width[1:]))
    c, d = action([.5, 1, 1, 1]), action([1, .5, 1, 1])
    check(c == .5 and d == -5*c, "box factors")
    xs = [F(i, 2) for i in range(-6, 7)]
    for a, b in product(xs, repeat=2):
        check((a <= b) == (a**3 <= b**3), "order")
        check(a**3-b**3 == (a-b)*(a*a+a*b+b*b), "gap")
    check(F(3, 2) < 2 < F(3, 2)**3, "joint comparison")
    # Keep 5 as an exact square and factor sqrt(5) out of row one.
    for t in (F(1, 8), F(1, 32), F(1, 1024)):
        # q/2 = (a^2 - 5*b^2)/2, (a,b)=(sqrt(5),1)
        b1 = 5 + 3*t*t/4
        b2 = -5 * (25 + 75*t*t/4)
        check(b2 + 5*b1 == -100 - 90*t*t, "two lifted directions")
        check(b1*t*t < 6*t*t and abs(b2)*t*t < 127*t*t, "false zero")

    with localcontext() as ctx:
        ctx.prec = 50
        r = D(5).sqrt()
        for t in [D(1)/8, D(1)/32]:
            def value(a, b):
                return (a*a-5*b*b)/2
            a, b = value(r+t, 1), value(r-t, 1)
            u, v = value(r, 1+t), value(r, 1-t)
            for num, target in ((a**3-b**3, r*(5+3*t*t/4)),
                                (u**3-v**3, -5*(25+75*t*t/4))):
                check(abs(num/(2*t**3)-target) < D("1e-39"), "cubic contrast")
        check(100*r/(5*r+125) > D("1.64"), "uniform separation")


def frame_transport():
    # Root 0, nodes 1,2, four terminal addresses 3..6. Exact KW11.
    mass = [F(1), F(2, 5), F(3, 5), F(1, 5), F(1, 5), F(1, 4), F(7, 20)]
    for terminal in ([F(9)]*4, [F(1), F(9), F(4), F(16)]):
        squares = [F(0)]*3 + terminal
        for i in [2, 1, 0]:
            kids = (2*i+1, 2*i+2)
            squares[i] = sum(squares[k]*mass[k] for k in kids)/mass[i]
        new = [s*m/squares[0] for s, m in zip(squares, mass)]
        for i in range(3):
            check(new[i] == new[2*i+1]+new[2*i+2], "conditional isometry")
        check((new == mass) == (len(set(terminal)) == 1), "terminal frames")


p = (np.sqrt(5.)-1)/2
z = 2.**-20
v = np.array([np.sqrt(p), p])
r = 4
I = np.eye(r)

Li = np.kron(np.eye(2), [[0., -1.], [1., 0.]])
X = np.kron(np.diag([1., 0.]), I) + np.kron(np.diag([0., 1.]), Li)
G = np.kron([[np.sqrt(p), -p], [p, np.sqrt(p)]], I)
CX = np.eye(4)[[0, 1, 3, 2]]
jstar = -np.log1p(-z)


def word(address):
    out = np.eye(2*r)
    for s in address:
        out = {"X": X, "G": G}[s] @ out
    close(out.T @ out, np.eye(2*r))
    return out


def mult(*args):
    """Explicit contraction of real matrices, including rectangular birth maps."""
    result = args[0]
    for other in args[1:]:
        result = np.einsum("ij,jk->ik", result, other, optimize=False)
    return result


def jcut(P, U):
    leak = mult(U, P) - mult(P, U, P)
    return -np.log1p(-z*np.linalg.eigvalsh(mult(leak.T, leak))).sum()


def checked_clock(split, inverse=False):
    # KW21: three actual births, ten port operations, two CX. Full G5
    # incidence on the root and all newborn defect slots. Only active
    # columns needed for the Gram of the full leakage operator.
    B = [np.kron(np.eye(2**k), np.kron(v[:, None], I)) for k in range(3)]
    W = []
    for char in "XXGXX" + ("XXGXX" if inverse else "XXXXG"):
        W.append(np.kron(word(char), np.eye(4)))  # [port,Spin,a,b]
    perm = np.arange(8*r).reshape(2, r, 4).transpose(0, 2, 1).ravel()
    W = [w[np.ix_(perm, perm)] for w in W]
    g = np.kron(np.eye(2), np.kron(CX, I))
    calls = B + W + [g, g]
    stages, reached = [], I
    for op in calls:
        stages.append(reached)
        reached = op @ reached
    sign = -1 if inverse else 1
    close(reached, np.kron(np.kron(v*[1, sign], np.kron(v, v))[:, None], I))

    slots = np.cumsum([0] + [x.shape[0] for x in stages])
    def ix(i):
        return slice(slots[i], slots[i+1])
    U = np.zeros((slots[-1], slots[-1]))
    for i, op in enumerate(calls[:-1]):
        U[ix(i+1), ix(i)] = op
    R = np.zeros((slots[-1], 8*r))
    tail = np.eye(8*r)
    for k in [2, 1, 0]:
        R[ix(k+1)] = mult(np.eye(B[k].shape[0]) - mult(B[k], B[k].T), tail)
        tail = mult(B[k].T, tail)
    R[ix(0)] = tail
    U[:, ix(-2)] = mult(R, g)
    close(mult(U.T, U), np.eye(len(U)))
    P = np.zeros_like(U)
    for i, Y in enumerate(stages):
        P[ix(i), ix(i)] = mult(Y, Y.T)
    leaf = stages[-1]
    pieces = []
    for b in [0, 1]:
        proj = np.kron(np.diag([1-b, b]), np.eye(4*r))
        close(mult(g, proj, leaf), mult(proj, g, leaf))
        Y = proj @ leaf
        close(Y.T @ Y, [p, p*p][b]*I)
        pieces.append(Y/np.sqrt([p, p*p][b]))
    if split:
        leaf = np.hstack(pieces)
        P[ix(-2), ix(-2)] = mult(leaf, leaf.T)
    close(mult(P, P), P)
    h = mult(tail, g, leaf)
    close(h @ h.T, I*(p**6 if inverse and not split else 1))
    value = jcut(P, U)
    expected = r*jstar if split else -r*np.log1p(-z*(1-p**6 if inverse else 0))
    close(value/jstar, expected/jstar)
    return U, value


def paid_switch():
    # Logical sector of KR7. This tests the hypotheses on the actual macros,
    # not the enormous regular group realization of KJ6/KR12.
    xx = np.kron(word("XX"), np.eye(2))
    gate = np.kron(G, np.eye(2))
    cx = np.kron(CX, I)
    perm = np.arange(4*r).reshape(2,r,2).transpose(0,2,1).ravel()
    xx, gate = [op[np.ix_(perm, perm)] for op in (xx, gate)]
    close(mult(cx, cx), np.eye(4*r))
    close(xx, np.kron(np.diag([1., -1.]), np.eye(2*r)))
    inlet = np.kron(np.kron(v, v)[:,None], I)
    values = []
    for switch in (False, True):
        blocks = [xx, gate, cx, cx] if switch else [cx, cx, gate, xx]
        Y = mult(*blocks, inlet)
        out = [p**3, -2*p*np.sqrt(p)] if switch else [1., 0.]
        close(Y, np.kron(np.kron(out,v)[:,None], I))
        early = []
        for b in (0, 1):
            proj = np.kron(np.diag([1-b,b]),np.eye(2*r))
            block = mult(proj,Y)
            close(mult(cx,block),mult(proj,cx,Y))
            close(mult(block.T,block),out[b]**2 * I)
            if out[b]:
                early.append(block/out[b])
        both = np.hstack(early)
        values.append((Y.shape[1],both.shape[1]))
    check(values == [(r,r),(r,2*r)], "KW23")
    for s in range(1, 7):
        for m in range(2**s+1):
            L = [sum(values[int(i<m)][k] for i in range(2**s)) for k in [0,1]]
            check(L == [r*2**s, r*(2**s+m)], "KW24")


def time_test():
    vinit = np.kron(v[:, None], I)
    close(word("XXGXX") @ vinit, np.vstack([I, 0*I]))

    close(word("XXXXG") @ vinit, np.vstack([(p-p*p)*I, 2*p*np.sqrt(p)*I]))
    gap = []
    for inverse in (False, True):
        U, late = checked_clock(False, inverse)
        V, early = checked_clock(True, inverse)
        close(U, V)
        gap.append(late - early)
    close((gap[1]-gap[0])/jstar, -r*np.log1p(-z*(1-p**6))/jstar)
    x = F(2, 55)
    limit = F(352, 359)*x**12/factorial(12)/((1-x*x)*(1-x/12))
    check(limit < F(11, 10**27), "heat bound")
    check(z*(1-p**6)-float(limit) > 8.9e-7, "strict price separation")
    # Independent additions to a common early/late centre, KW17.
    rng = np.random.default_rng(9753)
    m = 8
    W = np.linalg.qr(rng.normal(size=(r*2*m, r)))[0].T
    def logpart(mask):
        C = W[:, np.repeat(np.ravel([[1, b] for b in mask]), r).astype(bool)]
        return np.log1p(z*(np.linalg.eigvalsh(mult(C, C.T))-1)).sum()
    for bits in product((0, 1), repeat=m):
        total, start = 0., logpart(bits)
        for i in range(m):
            stop = logpart(bits[:i]+(1-bits[i],)+bits[i+1:])
            total += abs(start-stop)
        check(total <= r*z/(1-z)+1e-14, "sum of corrections")
    print("KW15–17,21: matched channels and full clocks, mixed contrast", gap[1]-gap[0])


def paircount():
    # Independent enumeration for a coherent word on one bit and Spin.
    # Each birth/G contributes a or p. A SourceI on bit one adds phase i.
    with localcontext() as ctx:
        ctx.prec = 75
        pp = (D(5).sqrt()-1)/2
        aa = pp.sqrt()

        for body in ("G", "GG", "XGXG", "GGXXG", "XGXGG", "XXGXX"):
            B = 1 + body.count("G")
            paths = []
            for u in product((0, 1), repeat=B):
                bit, phase, k = u[0], 0, 1
                for letter in body:
                    if letter == "X":
                        phase += bit
                    else:
                        phase += 2*bit*u[k]
                        bit ^= u[k]
                        k += 1
                paths.append((bit, phase, B+sum(u)))
            terms = []
            for (b, h, a), (c, j, d) in product(paths, repeat=2):
                sigma = (b == c == 1)*[1, 0, -1, 0][(h-j) % 4]
                terms.append((sigma, aa**(a+d)))
            Q = sum(s*w for s, w in terms)
            col = (word(body) @ np.kron(v[:, None], I))[r:]
            close(col.T @ col, float(Q)*I)
            for t in [2, 5, 13, 28]:
                M = 2**t
                m = 0
                for s, w in terms:
                    active = int(M*w) if s else 0
                    m += M-active + (2*active if s == 1 else 0)
                check(abs(m-M*(4**B+Q)) <= 4**B, "rounding")
                if t <= 5:
                    literal = sum(int(s > 0) if s and j < int(w*M) else b
                                  for s,w in terms for j,b in product(range(M), range(2)))
                    check(m == literal, "register enumeration")


if __name__ == "__main__":
    ordering()
    frame_transport()
    paircount()
    time_test()
    paid_switch()
    print("KW finite controls passed. GR_closed=false")
