"""IV1–25. Native CX preparations, reduced H.1 and explicit price controls.

All columns on small examples. No physical tariff, full seven-call bank
or refining sequence is assumed.
"""
from collections import Counter
from itertools import product
from math import log
from pathlib import Path

import numpy as np
import sympy as sy

from check_common_cone import a, close, k, native, need, p, prior

need(prior.blob(Path(__file__).with_name("check_common_cone.py")) ==
     "4103478d9841c1ed9cb3017127cc93cde1f32a7e", "IU input")
rng = np.random.default_rng(33438)
b = np.array([(1-k**j)/2 for j in range(5)])
low, high = b[3]-b[2], b[4]-b[3]
zeta = low-high
A, B, L, R = (0, 2), (1, 2), (0, 3), (1, 4)
choices = tuple(product((0, 1), repeat=2))


def mixed(v):
    return v[1, 1]-v[1, 0]-v[0, 1]+v[0, 0]


def schedule(t):
    s = [tuple((2, 3+i) for i, x in enumerate(t) if x == j)
         for j in (-1, 0, 1)]
    return s[0]+(A,)+s[1]+(B,)+s[2]


def rectangle(letters, i, j):
    f, inside, g, other = [tuple((2, 5+n) for n, t in enumerate(letters) if t == c)
                           for c in "FIGO"]
    return ((A if i else L),)+f+((B if j else R),)+inside+(
        (R if j else B),)+g+((L if i else A),)+other


def exact_identities():
    c = sy.symbols("c")
    means = [(1-c**j)/2 for j in range(5)]
    need(sy.expand(means[4]-means[3]-c*(means[3]-means[2])) == 0, "IV1")
    need(sy.expand(means[4]-2*means[3]+means[2]+c**2*(1-c)**2/2) == 0, "IV14")
    close([k, high, zeta], [1-2*p*p, k*low, k*k*(1-k)**2/2], "IV1,14")
    t = sy.symbols("t", positive=True)
    ratio = 2*(1+t*t)/(1+t)**2
    need(sy.cancel(ratio-1-(t-1)**2/(t+1)**2) == 0, "IV21")
    need(sy.limit(sy.log(ratio)/(t-1)**2, t, 1) == sy.Rational(1, 4), "IV21 scale")


def run(word, inputs, n, controls):
    gates = tuple(native.Gate("CX", wires) for wires in word)
    ex = native.Execution(n+5, (), (n+4,), gates, native.G_CX_SOURCE_I,
                          n+1, (n+2, n+3))
    native.validate_execution(ex, max_qubits=n+5, max_expanded_stages=n-1)
    out = inputs.copy()
    mask = np.all(inputs[:, :controls] == 0, axis=1)
    for i, j in word:
        need(not out[mask, i].any(), "IV10,18 inactive control")
        if controls == 5 and j < 5:
            need(not out[mask, j].any(), "IV18 moved targets")
        out[:, j] ^= out[:, i]
    need(np.array_equal(out[mask], inputs[mask]), "inactive path")
    need(np.array_equal(mask, np.all(out[:, :controls] == 0, axis=1)), "no leakage")
    return out


def probe(n, controls, words, offsets):
    # Last column is radial. All SAM columns included.
    inputs = np.array(list(product((0, 1), repeat=n+1)), dtype=int)
    weights = np.prod(np.where(inputs, p*p, p), axis=1)
    mask = np.all(inputs[:, :controls] == 0, axis=1)
    close(weights[mask].sum(), p**controls, "IV10,18")
    mu = np.r_[p*p, p*p, b[3], [b[2]]*(controls-3), [b[3]]*(n-controls), p*p]
    grad = np.linspace(-.41, .65, n+1)
    grad[controls] = .84
    hess = np.diag(np.linspace(-.42, .8, n+1))
    hess[0, controls] = hess[controls, 0] = -.19
    hess[2, -1] = hess[-1, 2] = .16
    need(np.linalg.norm(hess, 2) <= 1, "Hessian")
    s, gain, eb, value = .0002, .03, 5.e-11, .04
    scale = k*gain*s
    err = s*(n+1)*p**2+eb/(s*gain)
    addr = 1 << np.arange(n, -1, -1)
    linear = np.sum((inputs-mu)*grad, axis=1)
    quadratic = np.einsum("bi,ij,bj->b", inputs-mu, hess, inputs-mu)
    Q = .12+gain*(value+s*linear+s*s*quadratic/2)+rng.uniform(-eb/2, eb/2, len(inputs))
    need(np.all((Q >= .064) & (Q <= .194)), "IU22 interval")
    rates, inventory, anchors = {}, None, []
    for key, word in words.items():
        if inventory is None:
            inventory = Counter(word)
        need(len(word) == n-1 and Counter(word) == inventory, "same CX inventory")
        cols = run(word, inputs, n, controls)
        inv = run(word[::-1], inputs, n, controls)
        idx = np.sum(cols*addr, axis=1)
        need(np.array_equal(inv[idx], inputs), "all-column inverse")
        for result in (cols, inv):
            cov = np.cov(result[:, :n].T, aweights=weights, ddof=0)
            need(np.all(cov[2] > 0.), "IV3 connected")
            binary = result[addr[:-1], :-1].T
            Y = binary[2]
            for j, row in enumerate(binary):
                delta = (row ^ Y).sum()
                overlap = (row & Y).sum()
                close(cov[2, j], k**delta*(1-k**(2*overlap))/4, "IV3")
        D = np.r_[[0.]*controls, offsets[key], 0.]
        close(np.sum(cols*weights[:, None], axis=0), mu+D, "IV4")
        rates[key] = p*p+k*np.sum(weights*Q[idx])
        anchors.append(np.sum(weights[mask]*Q[idx[mask]]))
        need(abs((rates[key]-rates["base"])/scale-np.sum(D*grad)) <= err, "IV5")
        need(abs(s*np.sum(weights*(quadratic[idx]-quadratic))/2) <= s*(n+1)*p*p, "IV6")
    close(anchors, anchors[0], "same sector contribution")
    need(abs((rates["base"]-p*p-k*.12)/(k*gain)-value) <= err*s/2, "IU17")
    if controls == 3:
        need(min(rates.values()) < rates["base"]-high*scale, "strict IV8 descent")
    else:
        close(mixed(offsets), [-zeta if i == 0 else 0 for i in range(n-controls)],
              "IV14 support")
        need(abs(mixed(rates)/scale+zeta*grad[controls]) <= 2*err, "IV14 gain")
        feedback(rates, scale, err, grad[controls])


def feedback(rates, scale, err, coeff):
    z = 2.**-20
    old = np.array([0., .09, .59, .99])
    u, d = (a+p)/2, (a-p)/2
    def h(q):
        x = 1-2*(q-p*p)/k
        return sum(2*mu*(u*x+t*d)**2/(1+t*k*x) for t, mu in ((1, p*p), (-1, k)))
    def price(q):
        return -np.log1p(z*(old*h(q)-1)).sum()
    q0 = rates["base"]
    slope = (price(q0+1e-7)-price(q0-1e-7))/2e-7
    lower = 2*z*sum(old)*2*d*(2*u-k*d)*(p*p-k)/k
    need(slope >= lower > 0, "IV16")
    contrast = mixed({key: price(q) for key, q in rates.items()})
    need(abs(contrast/(slope*scale)+zeta*coeff) <= 2*err, "IV17 sample")
    need(abs(contrast) > 1.e-14, "nonzero return")
    masses = {key: p**5*np.exp(-price(q)) for key, q in rates.items()}
    close(mixed({key: log(x) for key, x in masses.items()}), -contrast, "IV19", 2.e-15)


def tests():
    exact_identities()
    keys = list(product((-1, 0, 1), repeat=4))
    words = {"base": schedule([0]*4)}
    words.update({key: schedule(key) for key in keys})
    D = {key: np.array([b[3+t]-b[3] for t in key]) for key in keys}
    D["base"] = np.zeros(4)
    probe(7, 3, words, D)
    letters = "IFGO"
    words = {"base": (A,)+tuple((2, 5+i) for i in range(4))+(B, L, R)}
    words.update({key: rectangle(letters, *key) for key in choices})
    D = {"base": np.zeros(4)}
    for i, j in choices:
        D[i, j] = b[np.array([2+i+j, 2+i, 3+i, 4])]-b[3]
    probe(9, 5, words, D)
    print("IV1–6,8,10,13–19 exact identities, native columns, sector and reduced gain OK")


def subsets():
    for d in (4, 7, 11, 41, 129):
        u = rng.uniform(-1, 1, d)
        grad = rng.normal(size=d)
        y = u*high
        denom = np.where(y > 0, high, -low)
        stops = np.r_[0., np.sort(y/denom), 1.]
        shifts = np.where((y/denom)[None, :] >= stops[1:, None], denom, 0.)
        close(np.sum(shifts*np.diff(stops)[:, None], axis=0), y, "IV7 nested")
        need(np.min(np.sum(shifts*grad, axis=1)) <= np.sum(grad*y)+1.e-12, "IV7")
        group = max((np.flatnonzero(grad > 0), np.flatnonzero(grad < 0)),
                    key=lambda w: sum(abs(grad[w])))
        ids = max((group[::2], group[1::2]), key=lambda w: abs(sum(grad[w])))
        need(abs(sum(grad[ids])) >= sum(abs(grad))/4, "IV15")
        K = d//4
        letters = np.array(["O"]*d)
        letters[ids] = "I"
        free = np.flatnonzero(letters == "O")
        letters[free[:K]], letters[free[K:2*K]] = "F", "G"
        words = {}
        for key in choices:
            w = rectangle(letters, *key)
            words[key] = w+((d+6, d+7),)+w[::-1]
        for l in range(len(words[0, 0])):
            windows = {ij: w[l:l+K+1] for ij, w in words.items()}
            need(Counter([windows[1, 1], windows[0, 0]]) ==
                 Counter([windows[1, 0], windows[0, 1]]), "IV15 full window")
    print("IV7,15 nested signs and all window contrasts OK")


def prices():
    for orthogonal in (True, False):
        rows = np.eye(6) if orthogonal else (
            rng.normal(size=(6, 4))+1j*rng.normal(size=(6, 4)))
        gram = np.einsum("ik,jk->ij", rows, rows.conj()).real
        fun = gram/gram.sum()
        kappa = abs(fun).sum()
        if not orthogonal:
            need(np.min(fun) < 0., "signed paths")
        def test(u, v):
            masses = {}
            for i, j in choices:
                col = np.sum((u**i*v**j)[:, None]*rows, axis=0)
                masses[i, j] = np.sum(abs(col)**2)
            U, V = np.outer(u, u), np.outer(v, v)
            cov = np.sum(fun*U*V)/(np.sum(fun*U)*np.sum(fun*V))-1
            contrast = mixed({key: log(w) for key, w in masses.items()})
            close(cov, np.expm1(contrast), "IV22–24")
            aa, bb = np.max(abs(U-1)), np.max(abs(V-1))
            if kappa*max(aa, bb) < 1:
                bound = (kappa+kappa**2)*aa*bb/((1-kappa*aa)*(1-kappa*bb))
                need(abs(cov) <= bound+1.e-14, "IV25")
            return contrast
        x = np.exp(.01*rng.normal(size=6)/kappa)
        close(test(x, np.ones(6)), 0., "one constant factor")
        need(test(x, x) != 0, "nontrivial contrast")
    # IV21 is nonzero in the unresolved sum, zero after sector separation.
    hidden = {ij: np.array([1., 2.**sum(ij)]) for ij in choices}
    close(mixed({key: log(sum(y)) for key, y in hidden.items()}), log(10/9), "IV21")
    close(mixed({key: np.log(y) for key, y in hidden.items()}), 0., "IV27 sector test")
    pi = p**5
    for size in (4, 3001):
        ref = np.geomspace(1., 1.e-240, size)
        ref *= pi/ref.sum()
        e = pi/100
        masses, logs = {}, {}
        for ij in choices:
            perturbed = ref.copy()
            perturbed[rng.integers(size)] += e*.4
            perturbed[-1] = 0.
            need(np.sum(abs(perturbed-ref)) <= e, "IV26")
            logs[ij] = rng.uniform(-7., 7.)
            masses[ij] = np.exp(logs[ij])*perturbed
        x = np.sqrt(masses[1, 1])*np.sqrt(masses[0, 0])
        y = np.sqrt(masses[1, 0])*np.sqrt(masses[0, 1])
        ratio = log(x.sum()/y.sum())
        need(abs(mixed(logs)-2*ratio) <= 2*log((pi+e)/(pi-2*e)), "IV28")
        need(abs(x-y).sum()/(x+y).sum()+1.e-13 >= abs(np.tanh(ratio/2)), "IV29")
    print("IV19–29 signed amplitudes, hidden work, rare labels and zeros OK")


if __name__ == "__main__":
    tests()
    subsets()
    prices()
