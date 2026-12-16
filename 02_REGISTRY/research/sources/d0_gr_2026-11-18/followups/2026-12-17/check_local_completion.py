"""LC5 on simultaneous conditional completions; Python standard library only.

Exact rational inequalities and sharp examples are separate from floating
checks of the complex construction and the actual four-dimensional Gram.
The metric on a move is the maximum chord over branches. No admission,
cost neutrality, or physical independence of the branch rotations is assumed.
"""
from fractions import Fraction as Q
from itertools import permutations, product
from math import cos, sin, fsum, isclose, log, log1p, prod, sqrt
from random import Random


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def close(x, y, label, tol=2e-12):
    need(isclose(x, y, rel_tol=tol, abs_tol=tol), (label, x, y))


def exact():
    # Real pairing t increases to u. The second square root is the
    # nonnegative tangent magnitude, even at the antipodal endpoint.
    for t, d in product((Q(i, 20) for i in range(-20, 21)),
                        (Q(0), Q(1, 1024), Q(1, 5), Q(3, 5), Q(1))):
        u = t+d*(1-t)
        h2 = (1-t*t)*(1-u*u)
        bound = (1+t)*(1-u)
        need(h2-bound**2 == 2*bound*(u-t) >= 0 and bound >= 0, "arc")
        need(2*(1-t*u-bound) == 2*(u-t) <= 4*d, "chord bound")
        if t == -1:
            need(2*(1-t*u) == 4*d, "sharp antipode")

    # Exact lower envelope, including empty improvement and mixed zero sets.
    count = 0
    for n in range(1, 5):
        f = [Q(2+i, 3+i) for i in range(n)]
        F = prod(u*u for u in f)
        for ratios in product((Q(0), Q(1, 5), Q(2, 3), Q(1)), repeat=n):
            old = [x*y for x, y in zip(f, ratios)]
            s = prod(t*t for t in old)
            for d in (Q(1, 128), Q(2, 5), Q(1)):
                new = [t+d*(u-t) for t, u in zip(old, f)]
                partial = prod(t*t+d*d*(u*u-t*t) for t, u in zip(old, f))
                after = prod(t*t for t in new)
                need(F >= after >= partial >= s+d**(2*n)*(F-s), "product bound")
                need((after > s) == (F > s), "strictness")
                count += 1
    print("Exact: antipodal chord and", count, "product comparisons")


def sharp():
    # Normalizing an affine step gets stuck for x=+1,-1 with weights 3:1.
    a = Q(1, 4)
    affine = [(1-a)*x+a for x in (1, -1)]
    stuck = sum(w*t/abs(t) for w, t in zip((1-a, a), affine))
    need(stuck == Q(1, 2) < (1-a)*Q(1, 2)+a, "normalized affine step fails")
    # Exact complex pair written in real coordinates, d=3/5.
    for sign in (-1, 1):
        re, im = Q(3, 5), sign*Q(4, 5)
        need(re*re+im*im == 1 and re*re+(im-sign)**2 == 2*(1-abs(im)) < 2*re, "real arc")
    # For each zero block v=1, x=+i,-i with equal weights f_i/2.
    # The two opposite imaginary parts cancel before and after the move.
    # Thus c_i=0 and c'_i=d*f_i exactly. This attains the product bound.
    z, k2, d = Q(1, 2**20), Q(9, 25), Q(1, 128)
    for n in (2, 4, 9):
        f = [Q(i+2, i+3) for i in range(n)]
        F = prod(x*x for x in f)
        new = [d*x for x in f]
        s1 = prod(x*x for x in new)
        need(s1 == d**(2*n)*F > 0, "sharp simultaneous improvement")
        # Even bringing every proper subset of commands to its optimum fails.
        for bits in range(2**n-1):
            need(prod((x if bits & (1 << j) else 0)**2 for j, x in enumerate(f)) == 0,
                 "proper subset move")
        D0, D1 = 1-z, 1-z+z*k2*s1
        # For y>=0, y/(1+y)<=log(1+y)<=y. Lower bound uses D1<=Dstar.
        lower = 4*z*k2*s1/(1-z+z*k2*F)
        left, right = 4*(D1-D0)/D1, 4*(D1-D0)/D0
        need(0 < lower <= left <= right, "log bounds")
        # The comparison costs and the errors at BOTH price endpoints count.
        budget = left/4
        need(left-2*budget-budget > 0, "certified improvement")
        need(right-2*right < 0, "uncertainty can reverse an ordering")
        gain = 4*log1p(float((D1-D0)/D0))
        need(gain > 0 and float(left)*(1-1e-14) <= gain <= float(right)*(1+1e-14),
             "stable logarithm")
        if n >= 4:
            need(float(D0) == float(D1), "ordinary floating subtraction loses the change")
        print("Sharp zero blocks", n, "stable J decrease %.12g" % gain)
    need(1-z+z*0*s1 == 1-z, "zero old factor screens even a joint move")


def inner(v, x):
    return sum((u.conjugate()*w for u, w in zip(v, x)), 0j)


def norm(x):
    return sqrt(fsum(abs(t)**2 for t in x))


def diff(x, y):
    return tuple(u-v for u, v in zip(x, y))


def normalize(x):
    r = norm(x)
    return tuple(t/r for t in x)


def coefficient(block):
    return sum(w*inner(v, x) for w, v, x in block)


def arc(x, y, delta):
    # The unit complex sphere is used as a REAL sphere, not as projective
    # space. Near either pole, project the smaller difference onto y^perp.
    if delta == 0:
        return x
    if delta == 1:
        return y
    t = inner(y, x).real
    tail = tuple(a-b if t >= 0 else a+b for a, b in zip(x, y))
    dot = inner(y, tail).real
    tangent = tuple(a-dot*b for a, b in zip(tail, y))
    if norm(tangent) == 0:
        if t >= 0:
            return x
        tangent = tuple(1j*b for b in y)
    direction = normalize(tangent)
    # (1-u)=(1-d)(1-t) and (1+u)=2d+(1-d)(1+t).
    minus = (1-delta)*norm(diff(x, y))**2/2
    plus = 2*delta+(1-delta)*norm(tuple(a+b for a, b in zip(x, y)))**2/2
    u, h = (plus-minus)/2, sqrt(plus*minus)
    return tuple(u*b+h*c for b, c in zip(y, direction))


def move(block, delta):
    c = coefficient(block)
    phase = c/abs(c) if c else 1+0j
    total = fsum(w for w, _, _ in block)
    need(0 < total <= 1 and all(w > 0 for w, _, _ in block), "weights")
    out = []
    for w, v, x in block:
        y = tuple(phase*t for t in v)
        xx = arc(x, y, delta)
        close(norm(xx), 1, "unit")
        need(norm(diff(xx, x)) <= 2*sqrt(delta)+2e-12, "maximum chord")
        close(inner(y, xx).real, (1-delta)*inner(y, x).real+delta, "real projection")
        out.append((w, v, xx))
    after = coefficient(out)
    expected = (1-delta)*abs(c)+delta*total
    close((phase.conjugate()*after).real, expected, "common phase")
    need(abs(after)+2e-12 >= expected, "completion")
    return out


def matmul(A, B):
    return [[fsum(s*t for s, t in zip(row, col)) for col in zip(*B)] for row in A]


def spin(c):
    x, y = c.real, c.imag
    return [[x, -y, 0, 0], [y, x, 0, 0], [0, 0, x, -y], [0, 0, y, x]]


def paid(blocks, z, k):
    # Realification c -> Re(c) I + Im(c) L_i with L_i=diag(J,J).
    C = spin(k*(0.6+0.8j))
    s = 1
    for block in blocks:
        c = coefficient(block)
        C = matmul(spin(c), C)
        s *= abs(c)**2
    gram = matmul(list(zip(*C)), C)
    A = [[(1-z)*(i == j)+z*gram[i][j] for j in range(4)] for i in range(4)]
    det = fsum((-1)**sum(sigma[i] > sigma[j] for i in range(4) for j in range(i+1, 4))
               *prod(A[i][sigma[i]] for i in range(4)) for sigma in permutations(range(4)))
    close(-log(det), -4*log(1-z+z*k*k*s), "LC5 determinant", 1e-10)
    return -log(det), s


def perturb(blocks, theta):
    # A phase error on only one branch per block, preserving its exact norm.
    phase = complex(1, theta)/abs(complex(1, theta))
    return [[(w, v, tuple(t*phase for t in x) if i == 0 else x)
             for i, (w, v, x) in enumerate(block)] for block in blocks]


def numerical():
    rng = Random(178)
    def unit(n):
        return normalize(tuple(complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
                               for _ in range(n)))
    p = (sqrt(5)-1)/2
    v = (1+0j,)
    special = [
        [(0.75, v, (1j,)), (0.25, v, (-1j,))],  # phase i and a real antipode
        [(0.5, v, (1j,)), (0.5, v, (-1j,))],   # exactly zero
        [(0.5, v, (1+0j,)), (0.5, v, (-1+0j,))],
        [(0.75, v, v), (0.25, v, normalize((-1+1e-11j,)))],
        [(0.25, v, v), (0.75, v, v)],
    ]
    for block in special:
        for d in (0, 1e-12, 0.125, 0.75, 1):
            move(block, d)
    for n in (1, 2, 5):
        blocks = []
        for i in range(n):
            q = p*p+p**3*(0.05+0.02*i)
            weights = [sqrt(p*(1-q)), p*sqrt(p*q)]
            blocks.append([(w, unit(i+1), unit(i+1)) for w in weights])
        F = prod(fsum(w for w, _, _ in b)**2 for b in blocks)
        for z in (2**-20, 0.55, 0.99):
            k = 0.75
            before, s = paid(blocks, z, k)
            for d in (0.025, 0.5, 1):
                improved = [move(block, d) for block in blocks]
                after, s1 = paid(improved, z, k)
                floor = 4*z*k*k*d**(2*n)*(F-s)/(1-z+z*k*k*F)
                need(before-after+1e-12 >= floor, "finite J gain")
                need(s1+1e-12 >= s+d**(2*n)*(F-s), "finite product")
                # Uniform branch errors give |s_tilde-s|<=2F sum eps_i.
                # Check the stronger local interval and both-endpoint budget.
                budget = 0
                observed = []
                for clean, value in ((blocks, before), (improved, after)):
                    noisy = perturb(clean, 1e-5)
                    reading, actual_s = paid(noisy, z, k)
                    observed.append(reading)
                    eps = [max(norm(diff(x, y)) for (_, _, x), (_, _, y) in zip(B, T))
                           for B, T in zip(clean, noisy)]
                    bounds = [(abs(coefficient(B)), fsum(w for w, _, _ in B), e)
                              for B, e in zip(clean, eps)]
                    lo = prod(max(0, c-f*e)**2 for c, f, e in bounds)
                    hi = prod(min(f, c+f*e)**2 for c, f, e in bounds)
                    need(lo-1e-12 <= actual_s <= hi+1e-12, "perturbed product interval")
                    error = 8*z*k*k*F*fsum(eps)/(1-z)
                    need(abs(reading-value) <= error+1e-12, "price accuracy")
                    budget += error
                need(observed[0]-observed[1]+budget+1e-12 >= floor, "two endpoints")
    print("Numerical: real arcs on complex inputs, LC5 4x4 determinant and both endpoints")



def envelope():
    """LB135-142. Full variation along independent block and old axes."""
    p = (sqrt(5)-1)/2
    rng = Random(456)
    count = 0
    for M, scale in product((1, 3, 8), (0., 1e-4, 0.45, 2.3)):
        qs = [p*p+p**3*(.05+.42*rng.random()) for _ in range(M)]
        theta = [[scale*rng.uniform(-1, 1) for b in range(2)] for i in qs]
        d = .04
        for z in (2**-20, .7):
            k = .71
            zero = [0.] * (1+5*M)

            def data(h, v, snap=False):
                items, weights = [], []
                for i, q in enumerate(qs):
                    q += h*v[5*i]
                    w = (sqrt(p*(1-q)), p*sqrt(p*q))
                    weights.append(w)
                    block = []
                    for b in range(2):
                        t = theta[i][b]+h*v[5*i+1+b]
                        s = h*v[5*i+3+b]
                        block.append((w[b], (cos(s),sin(s)), (cos(t),sin(t))))
                    if snap:
                        c = coefficient(block)
                        phase = c/abs(c) if c else 1
                        updated = []
                        for weight, y, x in block:
                            goal = tuple(phase*j for j in y)
                            xp = goal if 1-inner(goal, x).real <= 2*d else arc(x, goal, d)
                            need(norm(diff(xp, x)) <= 2*sqrt(d)+2e-12, "LB137 radius")
                            updated.append((weight, y, xp))
                        block = updated
                    items.append(block)
                sstar = prod(sum(w)**2 for w in weights)
                old = k+h*v[-1]
                j, s = paid(items, z, old)
                loss = j+4*log(1-z+z*old*old*sstar)
                lam = z*old**2*sstar/(1-z+z*old**2*sstar)
                e = 1-s/sstar
                close(loss, -4*log1p(-lam*e), "loss formula")
                return loss, max(e,0), lam, weights, j

            loss,e,lam,weights,j = data(0, zero)
            _,ee,_,_,jj = data(0, zero, True)
            nu = min(min(w)/sum(w) for w in weights)
            need(e-ee+1e-13 >= d**(2*M)*e, "snapped lower bound")
            need(j-jj+1e-12 >= 4*lam*(e-ee), "actual comparison")
            if e <= 2*d*nu:
                need(ee <= 1e-13, "snap to every target")
            for idx in range(len(zero)+1):
                v = ([float(i==idx) for i in range(len(zero))] if idx < len(zero)
                     else [rng.uniform(-1,1) for i in zero])
                K, L2, old_grad = 0., 0., 2*v[-1]/k
                for i, q in enumerate(qs):
                    m = weights[i]
                    pi = [w/sum(m) for w in m]
                    dl = [-.5*v[5*i]/(1-q), .5*v[5*i]/q]
                    avg = sum(w*t for w,t in zip(pi, dl))
                    old_grad += 2*avg
                    for b in range(2):
                        K = max(K, abs(dl[b]-avg))
                        L2 += pi[b]*(abs(v[5*i+1+b])+abs(v[5*i+3+b]))**2
                bound = 4*lam/(1-lam*e)*(2*sqrt(e*L2)+e*(K+(1-lam)*abs(old_grad)))
                t = 2e-5
                lp, ep, _, _, _ = data(t, v)
                lm, em, _, _, _ = data(-t, v)
                need(abs(ep-em)/(2*t) <= e*K+2*sqrt(e*L2)+2e-8, "full defect variation")
                need(abs(lp-lm)/(2*t) <= bound+3e-8, "full price variation")
                need(abs(lp-lm) <= max(lp,lm)+1e-12, "two endpoint loss")
                count += 1
    print("Numerical: LB136, snapped target and", count, "full derivative directions")


if __name__ == "__main__":
    exact()
    sharp()
    numerical()
    envelope()
