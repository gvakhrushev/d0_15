"""One public row, a previous observation and the price of keeping both.
All large checks use one coordinate per actual signed name without allocating
the square matrix. The small positive operator checks are deterministic.
"""
from fractions import Fraction as Q
import numpy as np
from late import close, need


def minimum(w, p):
    """w is the vector of probabilities in the coherent preparation."""
    tr = 0.
    for t in (p, 1-p):
        m = np.sum(w*t)
        if m > 0:
            tr += np.sum(w*t*t)/m
    return float(tr)


def on_words(w, different, p):
    q = p*p
    old = np.r_[p, q*w]
    flag = np.r_[0., different.astype(float)]
    close(old.sum(), 1., "one coherent preparation")
    m = np.sum(old*flag)
    close(minimum(old, flag), 2. if different.any() else 1., "deterministic trace price")
    # Keep a private two-state pointer with arbitrary nonzero contrast.
    # The unmodified last projection acts only on the public word.
    tests = []
    for contrast in (0., .01, .4, .8, 1.):
        rate = .5+contrast*(flag-.5)
        mean = np.sum(old*rate)
        variance = np.sum(old*(rate-mean)**2)
        score = sum(np.sum(old*np.sqrt(y))**2 for y in (rate, 1-rate))
        close(1-score, 2*m*(1-m)*(1-np.sqrt(1-contrast**2)), "pointer overlap")
        need(variance <= score*(1-score)+1e-12, "one row variance")
        # The two commands can be checked without matching predetermined
        # frequencies. A baseline probability of a false alarm is allowed.
        if different.any() and contrast > 0:
            need(minimum(old, rate) > 1+1e-12 and score < 1-1e-12, "nonconstant early data")
        else:
            close(score, 1., "unchanged record")
        # Choose the receipt probability so both origins can still be
        # distinguished in each branch with an enlarged old output.
        balanced = rate.copy()
        balanced[0] = np.sum(w*rate[1:])
        a = np.sqrt(old)
        b = np.r_[-p, np.sqrt(p*w)]
        trace = 0.
        for y in (balanced, 1-balanced):
            h = float(np.sum(y*old))
            if h < 1e-15:
                continue
            out = a*y/np.sqrt(h)
            close(np.sum(out*b), 0., "no hit on origin 1")
            close(np.sum(out*a)**2, h, "fully accepted part of origin 0")
            trace += np.sum(out*out)
        close(trace, minimum(old, balanced), "best possible row including the receipt")
        if different.any() and contrast > 0:
            need(trace > 1+1e-12, "extra modes required even for the two exact origins")
        tests.append([float(contrast), float(1-score) if m*contrast else 0., float(trace)])
    return tests


def choose_late(p):
    """Two protocols agree on all single names, e, Ω and both old
    inputs. They disagree on a polarized preparation. This cannot
    arise from one common earlier instrument.
    """
    q = p**2
    g = np.array([1., 2., 0., 0.])/np.sqrt(5.)
    h = np.array([0., 0., 3., 4.])/5
    x = np.array([-2., 1., 0., 0.])/np.sqrt(5.)
    y = np.array([0., 0., -4., 3.])/5
    raw = np.sqrt(.2)*g+np.sqrt(.8)*h
    den = np.sum((raw*y)**2)
    t = np.sum((raw*x)**2)/den
    e, b = np.eye(5)[0], np.r_[0., raw]
    noise = np.zeros((5, 5))
    noise[1:, 1:] = np.outer(x, x) - t*np.outer(y, y)
    U = .5*np.eye(5)+.4*noise
    V = np.diag(np.diag(U))
    orig = np.sqrt(p)*e+p*b
    old = -p*e+np.sqrt(p)*b
    rates = np.diag(U)
    need(np.all(rates[1:3] > .5) and np.all(rates[3:] < .5), "law identifies the comparison")
    close(U@orig, .5*orig, "origin contrast is retained")
    close(U@old, .5*old, "the other origin is retained")
    lam = np.linalg.eigvalsh(U)
    need(np.min(lam) > 0 and np.max(lam) < 1, "valid effect")
    P = np.outer(orig, orig)
    close(P@U, U@P, "one sharp old reading")
    checks = np.vstack((np.eye(5), b, orig, old))
    close(np.sum((checks@(U-V))*checks, axis=1), 0., "insufficient calibrations")
    tagged = orig.copy()
    tagged[1] *= -1
    gap = tagged@(U-V)@tagged
    close(gap, 4*orig[1]**2*(rates[1]-.5), "hidden difference on a phase reversal")
    need(abs(gap) > .01, "a real mismatch of earlier actions")
    for j in range(len(orig)):
        f = orig.copy()
        f[j] *= -1
        close(f@U@f-orig@U@orig, 4*orig[j]**2*(U[j, j]-.5), "local phase test on each name")
    # Dropping full name resolution: U commutes with the anonymous
    # two-class comparison but has off-diagonal entries within a class.
    query = np.diag([0., 1., 1., 0., 0.])
    close(query@U, U@query, "the coarse label still works")
    need(abs(U[1, 2]) > .1, "the first name cannot be read jointly")
    return float(gap)


def examples(p):
    """Trace, optimal recovery, wrong order, and a sharp noisy bound."""
    rational = 0
    for x in range(1, 8):
        z = Q(x, 8)
        for i in range(9):
            for j in range(9):
                a, b = Q(i, 8), Q(j, 8)
                h = z*a+(1-z)*b
                if not 0 < h < 1:
                    continue
                v = z*(1-z)*(a-b)**2
                cost = (z*a*a+(1-z)*b*b)/h+(z*(1-a)**2+(1-z)*(1-b)**2)/(1-h)
                need(cost == 1+v/(h*(1-h)), "exact binary price")
                need((cost == 1) == (i == j), "zero information criterion")
                need((cost == 2) == ({i, j} == {0, 8}), "deterministic maximum")
                rational += 1
    rng = np.random.default_rng(85)
    count = 0
    for n in range(2, 10):
        for m in range(2, 7):
            for _ in range(8):
                prob = rng.dirichlet(np.ones(n))
                w = np.sqrt(prob)
                a = rng.dirichlet(np.ones(m), size=n)
                Y = prob@a
                law = prob[:, None]*a
                prod = prob[:, None]*Y[None, :]
                pearson = np.sum((law-prod)**2/prod)
                final = np.zeros((n, n))
                surplus = 0.
                for c, weight in zip(a.T, Y):
                    target = w*c
                    A = np.outer(target, target)/weight
                    rest = np.diag(c)-A
                    close(A@w, target, "old detector acts in each part")
                    need(np.linalg.eigvalsh(rest).min() > -2e-12, "remaining outcomes are positive")
                    u = rng.normal(size=n)
                    u -= (u@w)*w
                    norm = u@rest@u
                    extra = np.outer(rest@u, rest@u)/norm
                    need(np.linalg.eigvalsh(rest-extra).min() > -2e-12, "suboptimal detector")
                    close(extra@w, 0., "no error despite extra trace")
                    surplus += np.trace(extra)
                    final += A
                close(final@w, w, "coherent response")
                close(np.trace(final), 1+pearson, "multi-outcome minimum")
                need(surplus > 0., "an exact reader may waste trace")
                count += 1
    # Orthogonal public names, arbitrary complex states on all omitted axes.
    # A calibrated row sees exactly the average pairwise squared distance.
    for n in range(2, 34):
        prob = rng.dirichlet(np.ones(n))
        Z = rng.normal(size=(2, n, 7))
        side = Z[0]+1j*Z[1]
        side /= np.linalg.norm(side, axis=1)[:, None]
        d = np.linalg.norm(side[:, None, :]-side[None, :, :], axis=2)**2
        close(1-np.linalg.norm(prob@side)**2, .5*np.sum(d*np.outer(prob, prob)), "complex private states")
        # A compensating phase is harmless. An extra input-dependent
        # phase without a corresponding detector change can be visible.
        phases = np.exp(1j*rng.normal(size=n))
        row = np.sqrt(prob)*phases
        coherent = np.sqrt(prob)[:, None]*np.outer(phases.conj(), side[0])
        close(row@coherent, side[0], "compensated arbitrary phases")
        need(np.linalg.norm(row.conj()@coherent)**2 < 1, "uncompensated complex phases")
    for v in np.linspace(0., 1., 51):
        x = np.array([(1+v)*.5, (1-v)*.5])
        score = sum(np.mean(np.sqrt(z))**2 for z in (x, 1-x))
        close(np.var(x), score*(1-score), "sharp imperfect-origin inequality")
    return {"binary_exact": rational, "positive_matrices": count,
            "complex": 32, "sharp_noise": 51, "phase_repeat": choose_late(p)}
