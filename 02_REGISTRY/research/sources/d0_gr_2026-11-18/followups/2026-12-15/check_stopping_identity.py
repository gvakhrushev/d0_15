"""Positive stopping-price response for every deterministic cap M >= 1.

Rational enclosures certify the scalar inequalities. The independent numerical
checks compare against one-test conditional entropies and the entropy of
complete stopping records, with the initial label retained in both readings.
"""
from fractions import Fraction as Q

from mpmath import mp
import numpy as np

from check_monitored_history import chain as filtered, ell, operands, p as golden


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def log_interval(x):
    """Rational enclosure, using ln x = 2 atanh((x-1)/(x+1)) after scaling."""
    need(x >= 1, "positive log argument")
    count = 0
    while x > 2:
        x /= 2
        count += 1

    def series(r):
        u = (r-1)/(r+1)
        n = 10
        low = 2*sum(u**j/j for j in range(1, 2*n, 2))
        tail = 2*u**(2*n+1)/((2*n+1)*(1-u*u))
        return low, low+tail

    return tuple(a+count*b for a, b in zip(series(x), series(Q(2))))


def certify():
    pl, pu = Q(".61803"), Q(".61804")
    lo, hi = Q(".39"), Q(".44")
    need(pl+pl**2 < 1 < pu+pu**2, "golden root bracket")
    need(((1+pu**6)/2)**4 < Q(".078"), "alpha upper bound")
    # Both b/a = p*q/(1-q) and the odds beta/(1-beta) increase in q,p.
    left, right = lo/(1-lo), hi/(1-hi)
    need(pl*left**2 > Q(1, 4) and pu*right**2 < Q(7, 18), ".2 < beta < .28")
    r = Q(".486")
    need(pu*right < r < 1, "b/a < .486, hence D > 0")
    need(Q(".28")+r/(1-r) < Q("1.23"), "beta' h / D")
    # h decreases in q because D>0. H(beta) increases below 1/2.
    h = Q(".029")
    need(2*Q(".078")*(pu**2*(1-lo)**2+pu**3*lo**2) < h, "h upper bound")
    f = 1-h
    # H(.2)=ln(5)-4/5 ln(4), ell=-ln(p).
    boundary = log_interval(5*pl*f/h)[0]-Q(4, 5)*log_interval(Q(4))[1]
    loss = 2*Q("1.23")*log_interval(Q(4))[1]
    interior = log_interval(f/pu)[0]
    need(boundary > Q("3.52") and loss < Q("3.42"), "boundary and mixing bounds")
    need(interior > Q(".45") and min(boundary, interior/h)-loss > Q(".1"),
         "uniform gap in units D*g_M/2")


def parameters(q, alpha):
    p = 1/mp.phi
    w0, w1 = alpha*p**2*(1-q)**2, alpha*p**3*q*q
    h = 2*(w0+w1)
    return w0, w1, h, 1-h, 2*w1/h


def identity(q, alpha, M, length, d):
    w0, w1, h, f, beta = parameters(q, alpha)
    a, b = 2*w0/(1-q), 2*w1/q
    D = 2*(a-b)
    db = (2*b+beta*D)/h
    Qm = 1-f**M
    last = M*f**(M-1)
    # sum_{1<=j<M} j f^(j-1), without iterating over late returns.
    earlier = (1-M*f**(M-1)+(M-1)*f**M)/h**2
    g = Qm/h
    near(last+h*earlier, g, "telescoping cap factor")
    t0, t1 = (1-(1-beta)*Qm)/2, (1-beta*Qm)/2
    # Evaluate ln Y directly, including at very large M.
    L = mp.log(mp.phi)
    log_y = mp.log(h/2)+(M-1)*mp.log(f)
    boundary = (1-beta)*mp.log(t0/(1-beta))+beta*mp.log(t1/beta)-log_y-L*d
    mix = mp.log((1-beta)*t1/(beta*t0))
    answer = D/2*((L*length+mp.log(f))*earlier+last*boundary)-db*Qm*mix/2
    need(answer > D*g/20, "positive hard-cap derivative")
    return answer


def chain(q, alpha, M):
    """Original conditional chain, unthinned. No derivative of t or Y is used."""
    w0, w1, _, f, _ = parameters(q, alpha)
    attempts = failures = information = mp.mpf(0)
    for initial in (w0, w1):
        mass, fail = mp.mpf(".5"), initial
        for _ in range(M):
            attempts += mass
            failures += fail
            x = fail/mass
            information -= fail*mp.log(x)+(mass-fail)*mp.log1p(-x)
            mass, fail = mass-fail, fail*f
    return [mp.log(mp.phi)*(L*attempts+d*failures)-information for L, d in codes]


def stopped(q, alpha, M, length, d):
    """Evaluate price from the distribution of terminal words, even for huge M."""
    w0, w1, h, f, _ = parameters(q, alpha)
    # Fail after j successes, prob w_i*f^j. Otherwise survive to M.
    total = mp.mpf(0)
    for w in (w0, w1):
        failed = w*(1-f**M)/h
        tail = mp.mpf(".5")-failed
        first_moment = w*(f-M*f**M+(M-1)*f**(M+1))/h**2
        calls = failed+first_moment+M*tail
        total += (mp.log(mp.phi)*(length*calls+d*failed)+failed*mp.log(2*w)
                  +first_moment*mp.log(f)+tail*mp.log(2*tail))
    return total


def near(actual, expected, label):
    need(abs(actual-expected) < mp.mpf("1.e-38")*(1+abs(expected)), label)


codes = ((1, 1), (2, -1))


def check():
    for q, alpha in ((mp.mpf(".39"), mp.mpf(1)/64),
                     (mp.mpf(".41"), mp.mpf(1)/16),
                     (mp.mpf(".44"), ((1+mp.phi**-6)/2)**4)):
        _, _, h, f, _ = parameters(q, alpha)
        for M in (1, 2, 9, 64, 4096, 10**12):
            if M <= 4096:
                step = mp.mpf("1.e-24")
                minus, plus = chain(q-step, alpha, M), chain(q+step, alpha, M)
            for i, (length, d) in enumerate(codes):
                expected = identity(q, alpha, M, length, d)
                direct = mp.diff(lambda x: stopped(x, alpha, M, length, d), q)
                near(direct, expected, "full stopping distribution")
                if M <= 4096:
                    near((plus[i]-minus[i])/(2*step), expected, "independent entropy chain")
        # The pre-sampled cap N has Pr(N>=j)=z^j through the last test.
        # Include no test at N=0 and the full survival atom at N=M.
        for z, rate in ((mp.phi**-2, golden**2), (mp.phi**-3, golden**3),
                        (mp.mpf(2)**-20, 2**-20)):
            M = 17
            law = [z**j*(1-z) for j in range(M)]+[z**M]
            near(sum(law), 1, "cap mixture")
            g = sum(r*(1-f**j)/h for j, r in enumerate(law))
            near(g, z*(1-(z*f)**M)/(1-z*f), "positive mixture gain")
            # The earlier checker uses two independent legs and divides
            # by ell*z. Move both q's together and restore those two factors.
            w, dw = operands(float(q), float(q))
            scale = 16*float(alpha)
            slopes = filtered(np.full(2, .5), scale*w, scale*dw, rate, M)[3]
            for i, (length, d) in enumerate(codes):
                mean = sum(law[j]*identity(q, alpha, j, length, d)
                           for j in range(1, M+1))
                need(abs(float(mean)/(ell*rate)-sum(slopes[i])) < 2.e-12,
                     "pre-sampled cap versus actual filter history")


if __name__ == "__main__":
    certify()
    with mp.workdps(80):
        check()
    print("Rational all-cap gap > 0.1. Both stopped codes, entropy chain "
          "and independent filters checked. GR_closed=false")
