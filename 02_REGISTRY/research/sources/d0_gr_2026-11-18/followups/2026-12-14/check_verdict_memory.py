"""IP1–51. Finite checks, independent recurrences and hostile controls.

These checks do not select the task, its physical calibration or its action.
Run with python3 -B from a checkout containing the pinned A90 checks.
"""
from fractions import Fraction as F
from itertools import product
from math import asin, atanh, cosh, exp, log, prod, sin, sinh, sqrt, tanh
from pathlib import Path
import sys

import numpy as np

from check_absolute_comparison import BASE, I, angle, bounds, prior
from check_common_reader import G, a, close, mul, need, p, power, proj, v

for path, sha in [
    ("check_absolute_comparison.py", "308ad521895c646ccadfebb86785201e239f0d0c"),
    ("check_common_reader.py", "89b6b2261dfe45ed684ac1dbe30a5ffa02eafa63"),
    ("../2026-12-13/check_registered_price.py", "288e44dacd276a068e3eacac3b7c8c3b4e947a22"),
]:
    need(prior.blob(Path(__file__).parent / path) == sha, path)
sys.path.insert(0, str(BASE / "2026-12-13"))
from check_registered_price import pairs, selected, transform, z as key_sign

PAIR = tuple(product((0, 1), repeat=2))
ell = -log(p)


def j(b):
    return b[0]-b[1]


def probabilities(x, y):
    return {b: (x if b[0] else 1-x)*(y if b[1] else 1-y) for b in PAIR}


def entropy(x):
    return -(x*log(x)+(1-x)*log(1-x))/ell


def threshold():
    x, y = F(7, 15), F(2, 5)
    plus, minus = probabilities(x, y), probabilities(y, x)
    odds = x*(1-y)/(y*(1-x))
    for m in range(1, 6):
        eps = 1/(1+odds**m)
        levels = range(1-m, m)
        for k in levels:
            need(1/(1+odds**abs(k)) > eps, "IP3 uncertified")
        live = {0: (F(1), F(1))}
        stopped = {s: [F(0), F(0)] for s in (-m, m)}
        for n in range(3*m+2):
            if n == m-1:
                need(set(live) == set(levels), "IP6 finite memory")
            nxt = {}
            for k, (r, s) in live.items():
                need(r == odds**k*s, "posterior on every word")
                for b in PAIR:
                    h = k+j(b)
                    d = stopped if abs(h) == m else nxt
                    vals = d.setdefault(h, [F(0), F(0)])
                    vals[0] += r*plus[b]
                    vals[1] += s*minus[b]
            live = nxt
        for i in range(2):
            need(sum(x[i] for x in live.values()) + sum(x[i] for x in stopped.values()) == 1,
                 "IP6 retains both signs and timeout")
        need(stopped[m][0] == odds**m*stopped[m][1], "certificate at deadline")
        for lo, hi in ((-m, m), (-m, m+1)):
            desc = list(range(hi-1, lo, -1))
            need([hi-k for k in desc] == list(range(1, hi-lo)), "IP5 thresholds")
            outputs = [[int(hi-k == step) for step in range(1, hi-lo)] for k in desc]
            need(np.array_equal(outputs, np.eye(hi-lo-1)), "orthogonal witnesses")
    print("IP1–6 exact confidence thresholds, continuation states and deadlines")


def frequencies(m, x, y):
    # Forward balance and z derivative without hyperbolic formulas.
    q = probabilities(x, y)
    dq = {b: (2*b[0]-1)*(y if b[1] else 1-y)
          -(2*b[1]-1)*(x if b[0] else 1-x) for b in PAIR}
    levels = list(range(1-m, m))
    width = len(levels)
    f, df = {}, {}
    for sign in (-1, 1):
        mat = np.eye(width)
        dmat = np.zeros((width, width))
        for k, b in product(levels, PAIR):
            h = k + sign*j(b)
            if abs(h) < m:
                mat[h+m-1, k+m-1] -= q[b]
                dmat[h+m-1, k+m-1] -= dq[b]
        g = np.linalg.solve(mat, np.eye(width)[m-1])
        dg = np.linalg.solve(mat, -mul(dmat, g))
        for k, b in product(levels, PAIR):
            ix = (k, b if sign == 1 else b[::-1])
            f[ix] = f.get(ix, 0)+.5*g[k+m-1]*q[b]
            df[ix] = df.get(ix, 0)+.5*(dg[k+m-1]*q[b]+g[k+m-1]*dq[b])
    return f, df


def occupations():
    for m, c0, z in product((1, 2, 7, 13), (.39, .5, .68), (.0125, .16)):
        x, y = c0+z, c0-z
        t, u = atanh(2*x-1)-atanh(2*y-1), atanh(2*x-1)+atanh(2*y-1)
        tz = .5*(1/(x*(1-x))+1/(y*(1-y)))
        f, df = frequencies(m, x, y)
        n = m*tanh(m*t)/(2*z)
        nz = n*(2*m*tz/sinh(2*m*t)-1/z)
        close(sum(f.values())/n, 1., "IP7 sum")
        close(sum(df.values())/nz, 1., "IP21 derivative")
        for (k, b), val in f.items():
            h, i = m-abs(k), k+j(b)
            value = exp(u*(sum(b)-1))*cosh(i*t)*sinh(h*t)/(2*sinh(t)*cosh(m*t))
            close(val/value, 1., "IP7 balance")
            dt = i*tanh(i*t)-m*tanh(m*t)+h/tanh(h*t)-1/tanh(t)
            if abs(i) == m:
                close([dt, val, df[k, b]], [0., .5, 0.], "exits")
            else:
                need(dt < 0 and df[k, b] < 0, "all internal signs")
        w = {i: 4+(3*i[0]+2*i[1][0]+i[1][1]) % 13 for i in f}
        ratio = sum(w[k]*df[k] for k in f)/nz
        need(4 <= ratio <= 16, "IP18 arbitrary tariffs")
    print("IP7–11, IP18–21 transition counts and signs from two absorbing chains")


def insertion():
    # For m=1 all failed attempts are single zero pairs. W depends on the
    # whole archive. Its finite support permits exact sums over the infinite law.
    x, y = F(5, 11), F(3, 8)
    q0, q1 = (1-x)*(1-y), x*y
    q = (q0, q1)
    exit_prob = 1-sum(q)
    length = sum(q)/exit_prob
    b = (x-y, x-y)
    B = sum(b)/exit_prob

    def w(path):
        return F((sum((i+1)*k for i, k in enumerate(path))+3)**2 if len(path) <= 7 else 0)

    cov = resp = ins_cov = ins_resp = F(0)
    for size in range(8):
        for word in product((0, 1), repeat=size):
            pword = exit_prob*prod(q[i] for i in word)
            cov += pword*(size-length)*w(word)
            resp += pword*(sum(b[i]/q[i] for i in word)-B)*w(word)
            for i in range(2):
                change = sum(w(word[:k]+(i,)+word[k:])-w(word) for k in range(size+1))
                ins_cov += pword*q[i]*(1+length)*change
                ins_resp += pword*(b[i]+B*q[i])*change
    need(cov == ins_cov and resp == ins_resp and resp != 0, "IP15,20 geometric lists")
    need(-2*(x-y)/exit_prob**2 + 100*2*(x-y) > 0, "first disagreement surcharge")
    prob = probabilities(x, y)
    need(prob[1, 0]*prob[0, 1] == q0*q1, "IP19 opposite steps")
    print("IP12–20 exact geometric insertion identities and surcharge control")


def predicate(jj, four, sign):
    # Both final words for sign + are now rejected.
    bit = (int(four == 15) ^ ((jj >> 1) & 1)) if jj < 8 else 0
    return bit if sign == 1 else (1-bit if sign == -1 else int(jj < 5))


def native_comparison():
    need(set(selected) == {i for i in range(32) if bin(i).count("1") == 2}, "IP25 selectors")
    for w in product((0, 1), repeat=7):
        bits = [15 if w[i]*w[k] else 0 for i, k in pairs]+[0, 0]
        chi = (w[0]-w[1])*(w[2]-w[3])+(w[4]-w[5])*(w[6]-w[3])
        for sign in (-1, 0, 1):
            count = sum(predicate(k, four, sign) for k, four in enumerate(bits))
            need(count == 5-sign*(1-chi), "IP25 seven actual reports")
    ids = np.arange(2048, dtype=np.int64)
    gray = ids ^ (ids >> 1)
    counts = np.zeros(3, dtype=np.int64)
    for k, word in enumerate(selected):
        table = np.array([int(i >> 6 == word)*predicate(k, i >> 2 & 15, key_sign(i, 1))
                          for i in range(2048)], dtype=np.int64)
        walsh = transform(table)
        need(not np.any(walsh % 2), "integer turns")
        coeffs = walsh[gray]//2
        turns, parity = np.zeros_like(ids), np.zeros_like(ids)
        for index, coef in enumerate(coeffs):
            if coef < 0:  # Z G^|coef| Z
                turns = -turns
            turns += abs(coef)
            if coef < 0:
                turns = -turns
            mask = gray[index] ^ gray[(index+1) % len(gray)]
            need(bin(int(mask)).count("1") == 1, "single CX")
            active = (ids & mask) != 0
            turns[active] *= -1
            parity ^= active
        need(not np.any(parity) and np.array_equal(turns, 1024*table), "IP25 every column")
        counts += [np.abs(coeffs).sum(), len(gray), 4*(coeffs < 0).sum()]
    print("IP25 G/CX/SourceI for forward comparison only", counts.tolist())


def key_checks():
    # Include all columns in a noncommuting forward/backward example.
    sign = np.diag([1., -1., 1., -1.])
    f = np.kron(G, power(G, 3))
    back = np.kron(power(G, 2), G)
    ops = [mul(back.T, mul((a+p)/2*sign + s*(a-p)/2*np.eye(4), f)) for s in (1, -1)]
    close(sum(mul(k.T, k) for k in ops), np.eye(4), "all registered outcomes")
    for k, h in (ops, ops[::-1]):
        close(mul(h.T, k), p*a*np.eye(4), "IP35 reciprocal return")
    n = next(i for i in range(1, 5000) if 0 < (i*asin(p)) % np.pi < .05)
    w = mul(power(G, n), v)
    y, x = np.kron(v, w), np.kron(w, v)
    b = float(v.dot(w))**2
    contrast = w[1]**2-p*p
    zmat = np.diag([0., 1., -1., 0.])
    close([x.dot(mul(zmat, x)), y.dot(mul(zmat, y)), x.dot(y)],
          [-contrast, contrast, b], "IP28 swapped inputs")
    close(contrast, (p-p*p)*(1-b)+2*p*a*sqrt(b*(1-b)), "IP39 extremal input")
    need(contrast > 0 and b > .99, "nonorthogonal")
    rotated = mul(np.kron(G, G), y)
    need(abs(rotated.dot(mul(zmat, rotated))-contrast) > 1e-4, "IP37 calibration")
    close(mul(np.kron(G, G), x).dot(rotated), b, "IP37 fixed overlap")
    for k, h in (ops, ops[::-1]):
        for inp in (x, y):
            err = mul(np.eye(4)-proj(y), mul(h.T, mul(k, inp)))
            close(err.dot(err), p**3*(1-inp.dot(y)**2), "IP35 both branches")
    print("IP28, IP35–39 calibration", n, contrast, b)


def all_nodes():
    # Compare every probability derivative with a backward calculation on
    # the same finite stopped tree, including the explicit timeout payment.
    c0, z, m, horizon = .405, .043, 2, 5
    x, y = c0+z, c0-z
    stop_mass = [0., 0.]
    deriv, other = {}, {}
    total = 0.
    for sign in (-1, 1):
        def visit(prefix, k, mass, work, score):
            if abs(k) == m or len(prefix) == horizon:
                if abs(k) < m:
                    stop_mass[1] += mass
                    work += 7
                else:
                    stop_mass[0] += mass
                final = work-len(prefix)*(entropy(x)+entropy(y))
                for i, vscore in score.items():
                    deriv[i] = deriv.get(i, 0.) + mass*final*vscore
                return final
            val, pieces = 0., {}
            for b, prob in probabilities(x, y).items():
                actual = b if sign == 1 else b[::-1]
                price = 8+2*k+sum(actual)+int(actual == (1, 0))
                updated = dict(score)
                for role, q in enumerate((x, y)):
                    updated[sign, prefix, role] = (b[role]-q)/(q*(1-q))
                result = visit(prefix+(actual,), k+j(actual), mass*prob, work+price, updated)
                pieces[b] = result
                val += prob*result
            for role, q in enumerate((x, y)):
                ix = (sign, prefix, role)
                hprime = log((1-q)/q)/ell
                deriv[ix] -= mass*hprime
                other[ix] = mass*(sum((2*b[role]-1)*pieces[b] *
                                      ((y if b[1] else 1-y) if role == 0 else
                                       (x if b[0] else 1-x)) for b in PAIR)-hprime)
            return val
        total += .5*visit((), 0, .5, 0., {})
    close(sum(stop_mass), 1., "IP40 failure mass")
    need(all(x > 0 for x in stop_mass), "no omitted outcomes")
    close([deriv[i] for i in other], list(other.values()), "IP29 independent entries")
    gain = sum((2*i[2]-1)*v for i, v in deriv.items())
    need(gain > 0 and total > 0, "positive finite example")
    weights = np.array([(2*i[2]-1)*v/gain for i, v in deriv.items()])
    # Distinct internal columns at every prefix, one simultaneous physical lift.
    rows = np.arange(42, dtype=float)
    internal = np.sin(np.outer(np.arange(len(weights)), rows+1))
    avg = np.column_stack((np.eye(42)*weights.sum(), np.diag(mul(weights[None, :], internal)[0])))
    right = np.vstack((np.eye(42), np.zeros((42, 42))))
    close(mul(avg, right), np.eye(42), "IP33 actual signed sum lift")
    close(mul(avg[:, 42:], np.eye(42)), np.diag(np.einsum("i,ij->j", weights, internal)),
          "IP33 internal columns")
    print("IP29–33 finite tree", len(deriv), "derivatives, retained timeout", stop_mass[1])


def no_leak():
    # Isometry with a nonorthogonal input pair and correct outcome laws.
    # Leak which preparation by dephasing just the control in the Z basis.
    w = mul(G, v)
    x, y = np.kron(w, v), np.kron(v, w)
    bank = np.kron(x, np.array([1., 0.]))
    other = np.kron(y, np.array([1., 0.]))
    turns = (4, 3, 7, 4)
    diag = np.diag([1., -1.])
    reflection = np.zeros((8, 8))
    for k, turn in enumerate(turns):
        u = power(G, 1024*turn)
        ix = slice(2*k, 2*k+2)
        reflection[ix, ix] = mul(u.T, mul(diag, u))
    ops = [(a+p)/2*reflection + s*(a-p)/2*np.eye(8) for s in (1, -1)]
    gs = []
    for k, h in (ops, ops[::-1]):
        xx, yy = mul(k, bank), mul(k, other)
        gs.append(xx.dot(yy))
        need(gs[-1] >= p**2*bank.dot(other)-1e-10, "IP40 positive overlap")
        close(mul(h, xx), a*p*bank, "honest zero failure", 2e-10)
        leakage = np.zeros((8, 2))
        leakage[:4, 0], leakage[4:, 1] = xx[:4], xx[4:]
        close(np.sum(leakage**2), xx.dot(xx), "record law unchanged")
        fail = np.sum(mul(np.eye(8)-proj(bank), mul(h, leakage))**2)
        need(fail > .01, "leaking dephasing fails the return")
        unit = xx/np.linalg.norm(xx)
        dist = np.sum(mul(np.eye(8)-proj(unit), leakage)**2)
        need(dist <= fail/p**2+1e-10, "IL6 with hidden memory")
    overlap = bank.dot(other)
    close(sum(gs), overlap, "IP41 honest Gram", 3e-10)
    need(overlap-sum(g*.999 for g in gs) > 1e-5, "IP41 side record impossible")
    print("IP40–42 true return vs leaking dephasing")


def transfer():
    pp = (I(5).sqrt()-1)/2
    vis = pp**10*angle(1024, pp)**2
    bounds("IP26 gain", vis, "0.00189331", "0.00189332")
    amp = 4*pp**3-pp**2
    bounds("IP28 n=1", amp, "0.56230", "0.56231")
    # X=0. A finite, strict threshold zone in the real detector range.
    c0 = float((pp**2+5*vis).lo)
    z = float((amp*vis).lo)
    x, y = c0+z, c0-z
    t = atanh(2*x-1)-atanh(2*y-1)
    tz = .5*(1/(x*(1-x))+1/(y*(1-y)))
    m = int(log(9)/(2*t))+1
    need(2*(m-1)*t < log(9) < 2*m*t, "strict confidence margin")
    n = m*tanh(m*t)/(2*z)
    nz = n*(2*m*tz/sinh(2*m*t)-1/z)
    h = entropy(x)+entropy(y)
    floor = (4-h)*(-nz)-2*t*n/ell
    need(floor > 0, "IP23 net derivative")
    # Linear change for two actual positive schedules in the model.
    tariffs = (4., 7.)
    gs = [(w-h)*(-nz)-2*t*n/ell for w in tariffs]
    need(gs[1] > gs[0] > 0 and gs[1]*float(vis.lo) > 0, "IP34 free key obstruction")
    # Avoid substituting rounded display values into an exact determinant.
    eta = pp**3*F(5, 256)
    b = 2*pp**3*F(11, 16)
    c = (1099527356400+824647876594*pp)*2/68720525311/eta
    e = 2*(4*pp*angle(448, pp))**2
    s = [r+c*((b+eta*e*(j+1))-b) for j, r in enumerate((F(16, 25), F(-12, 25)))]
    bounds("AA0", s[0], "0.968661107837", "0.968661107839")
    bounds("AA1", s[1], "0.177322215674", "0.177322215676")
    # Reduced coefficient after removing the common factor K-K0 and G_X.
    add = [vis*amp*si for si in s]
    det = s[0]*add[1]-s[1]*add[0]
    need(det.lo <= 0 <= det.hi and det.hi-det.lo < F("1e-65"), "IP45 determinant")
    need((det-s[0]*vis).hi < 0, "IP34 extra independent probe")
    print("IP23 m,N,minimum K for c=4", m, n, floor)
    print("IP45 AA", *(float(si.lo) for si in s), "reduced determinant", float(det.lo),
          float(det.hi))


def full_sum():
    # Sum the entire unbounded stopped law by a resolvent. Derive dZ from
    # the differentiated recursion and compare to the post-tilt edge scores.
    for m, theta in product((1, 3, 6), (1., .92, .61)):
        z, c0 = .037, .42
        x, y = c0+z, c0-z
        dim = 2*m-1
        probs = probabilities(x, y)
        first_equal = probs[0, 0]+probs[1, 1]
        Z = der = score = 0.
        finals = np.zeros(2)
        for orientation in (-1, 1):
            q, out = np.zeros((dim, dim)), np.zeros((dim, 2))
            dq, dout = np.zeros_like(q), np.zeros_like(out)
            for k, b in product(range(1-m, m), PAIR):
                i, h = k+m-1, k+orientation*j(b)
                dp = (2*b[0]-1)*(y if b[1] else 1-y)-(2*b[1]-1)*(x if b[0] else 1-x)
                if abs(h) < m:
                    q[i, h+m-1] += theta*probs[b]
                    dq[i, h+m-1] += theta*dp
                else:
                    out[i, int(h > 0)] += theta*probs[b]
                    dout[i, int(h > 0)] += theta*dp
            mat = np.eye(dim)-q
            sums = np.linalg.solve(mat, out)
            f = sums.sum(axis=1)
            Z += .5*f[m-1]
            finals += .5*sums[m-1]
            der += .5*np.linalg.solve(mat, mul(dq, f)+dout.sum(axis=1))[m-1]
            visits = np.linalg.solve(mat.T, np.eye(dim)[m-1])
            for k, b in product(range(1-m, m), PAIR):
                h = k+orientation*j(b)
                post = f[h+m-1] if abs(h) < m else 1.
                partial = (b[0]-x)/(x*(1-x))-(b[1]-y)/(y*(1-y))
                score += .5*visits[k+m-1]*theta*probs[b]*post*partial
        close(finals/Z, [.5, .5], "IP50 sign alone")
        close(score/Z, der/Z, "IP49")
        if theta == 1:
            close([Z, der], [1., 0.], "IP46 exact journal")
        else:
            need(0 < Z < 1 and der/Z >= 4*z*(1-theta), "IP48")
            need(theta*first_equal < first_equal, "IP50")
        close(-log(probs[1, 0])-log(probs[0, 1]),
              -log(probs[0, 0])-log(probs[1, 1]), "IP51")
    print("IP46–51 sum of all finite paths with and without duration weights")


if __name__ == "__main__":
    threshold()
    occupations()
    insertion()
    native_comparison()
    key_checks()
    all_nodes()
    no_leak()
    transfer()
    full_sum()
    print("Physical premises and GR remain open.")
