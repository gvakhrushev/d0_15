"""Off-shell 16+24+2 checks of F1 -> T3/T4 -> JM or JN, in nats.

Borrow ONLY the rational collar, 42 field coordinates and Lorentz conventions
from d0_exact_full42_h4. Its star density, CQ price and root are not used.
The two cells have fixed PF masses and affine matter halo. This is one
conditional geometric input (not a SAM chart or its independent preparation
equations). Readiness, norm scale and flag accuracy are test parameters.
Assume the ideal maximally mixed WORK marginal b=0. JM counts n WORK wires
including r,t, plus isolated c. JN counts n including r before the copy,
with no c and with clean-column passive selection as in check_balanced_echo.
The two prices are separate. No width, compiler, physical valuation,
stationarity or continuum identification is certified here.
"""
from itertools import product
from pathlib import Path
import sys

from mpmath import mp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "d0_exact_full42_h4_2026-10-22"))
import mp_euler as chart

mp.dps = 115
p = (mp.sqrt(5)-1)/2
z = mp.mpf(2)**-20
ready = mp.mpf(13)/32
epsilon = mp.mpf(2)**-46  # test Lambda_h = 2^40
kappa = mp.sin(512*mp.asin(p))**2
h, base = chart.build()
rho = 1/(2*h**4)
I, eta = chart.I, chart.ETA


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def tr(A):
    return sum(A[i, i] for i in range(4))


def report(x, y):
    """Original ten-sign polynomial and its two partials."""
    E, u = p*p*(1+x), p+p*p*y
    l, B = 4*E*(1-E), 4*u*u*(1-u*u)
    A = l+(1-l)*B
    rx = z*(1-z*B)*(1-B)*4*p*p*(1-2*E)
    ry = z*((1-z*A)+(1-l)*(1-z*B))*8*p*p*u*(1-2*u*u)
    return ready*(z*(A+B)-z*z*A*B), ready*rx, ready*ry


_, rf, rq = report(0, 0)
k0 = rq/rf
# F2-F6, chi_h=1 and s_ref=16, including the sign of the matter argument.
t, v = h/2, h/20
Fh = (2*t/(1-t*t))*(2*v/(1+v*v))*(2+4*t*t*v*v/((1-t*t)*(1+v*v)))/(2*h*h)
delta = epsilon*Fh/(16**2*k0)
gain = 2*kappa*p**7*delta*epsilon*rf*rq


def moments(nodes, j):
    """Six based faces. Degrees 1,2,3 of the full CAR trace.

    Degrees 0,4 vanish for traceless N. The common nu^2 cancels in F1.
    """
    e, U, V = nodes[j]["e"], nodes[j]["U"], nodes[j+1]["U"]
    u = eta*(e.T**-1)
    f, odd = 0, 0
    for r, s in chart.PAIRS:
        P = U[r]*(V[s] if r == 0 else U[s])*chart.v_inv(U[r])*chart.v_inv(U[s])
        N = (u[:, r]*u[:, s].T-u[:, s]*u[:, r].T)*eta
        one = tr(N*P)
        two = tr(P)*one-tr(N*P*P)
        three = -tr(N*chart.v_inv(P))
        f -= (one+two+three)/(8*h*h)
        odd -= (one+three)/(4*h*h)
    D = nodes[j]["v"]
    M = D*((e.T*eta*e)**-1)*D.T
    return f, M[0, 0]+M[1, 1], odd


def bank(x):
    nodes = chart.fields(x, h, base)
    mean = 0
    for j in range(2):
        f, m, _ = moments(nodes, j)
        args = ((0, delta), (0, -delta), (epsilon*f/rho, 0), (0, 0),
                (k0*delta, 0), (-k0*delta, 0), (0, -epsilon*m/rho))
        a, b, c, d, e, g, k = [report(*pair)[0] for pair in args]
        mean += h**4*rho*((a-b)*(c-d)+(e-g)*(k-d))
    return p*p+p**3*kappa*p**7*(4+mean)


def row(x, i, nodes):
    """Independent directional pullback of I_tau via det(I+P) on this chart."""
    de, dU, dD = mp.matrix(4), [mp.matrix(4) for _ in range(4)], mp.matrix(2, 4)
    if i < 16:
        de[i//4, i%4] = 1
    elif i < 40:
        link, k = divmod(i-16, 6)
        Y = sum((x[16+6*link+b]*chart.L[b] for b in range(6)), mp.matrix(4))
        dC = (I-Y/2)**-1*(chart.L[k]/2)*(chart.cayley(Y)+I)
        dU[link] = dC*base[1]["U"][link]
    else:
        dD[i-40, 0] = 1/h
    zero = [mp.matrix(4) for _ in range(4)]
    answer = 0
    for j in range(2):
        e, U, V = nodes[j]["e"], nodes[j]["U"], nodes[j+1]["U"]
        E, d, dv = (de, dU, zero) if j else (zero[0], zero, dU)
        u = eta*(e.T**-1)
        du = -u*E.T*(e.T**-1)
        f, df = 0, 0
        for r, s in chart.PAIRS:
            a, b = U[r], V[s] if r == 0 else U[s]
            da, db = d[r], dv[s] if r == 0 else d[s]
            c, g = a**-1, U[s]**-1
            P = a*b*c*g
            dP = (da*b+a*db)*c*g-a*b*c*da*c*g-P*d[s]*g
            A = u[:, r]*u[:, s].T
            dA = du[:, r]*u[:, s].T+u[:, r]*du[:, s].T
            N, dN = (A-A.T)*eta, (dA-dA.T)*eta
            # Tr_16(dGamma(N) Lambda(P)) = d_t det(I+exp(tN)P)|_0.
            R = (I+P)**-1
            coeff = -mp.det(I+P)/(8*h*h)
            term = coeff*tr(N*P*R)
            f += term
            df += term*tr(R*dP)+coeff*tr(dN*P*R+N*R*dP*R)
        D = nodes[j]["v"]
        J = (e.T*eta*e)**-1*D.T
        m, dm = 0, 0
        for field in range(2):
            w = J[:, field]
            m += (D[field, :]*w)[0]
            dm += 2*((1-2*j)*dD[field, :]*w-w.T*e.T*eta*E*w)[0]
        ax = report(0, delta)[0]-report(0, -delta)[0]
        ay = report(k0*delta, 0)[0]-report(-k0*delta, 0)[0]
        df *= ax*report(epsilon*f/rho, 0)[1]
        dm *= ay*report(0, -epsilon*m/rho)[2]
        answer += kappa*p**7*h**4*epsilon*(df-dm)/gain
    return answer


def law(q, alpha, tau, eps):
    """check_masked_record.law at b=0 with arbitrary clean weight alpha.

    Order 00,01,10,11 first for B=0, then B=1. Omit the forbidden (0,01).
    The unconditional pre-split law is exactly (1/2,1/4,1/4).
    """
    g = alpha*(tau-eps)
    a, b, c = eps/4+g*(1-q), eps/8+g*q, eps/8
    return (mp.mpf(1)/4-a, mp.mpf(1)/8-b, mp.mpf(1)/8-c,
            a, mp.mpf(1)/4, mp.mpf(1)/8+b, mp.mpf(1)/8+c)


def contrast(tariff):
    return tariff[0]-tariff[1]-tariff[3]+tariff[5]


def check_jm(n, q, steps, step, expected):
    alpha = mp.mpf(2)**(-n-1)
    tau, eps = mp.mpf(15)/16, alpha/32
    g = alpha*(tau-eps)
    P = law(q, alpha, tau, eps)
    need(min(P) > 0 and abs(sum(P)-1) < mp.mpf("1e-90"), "seven masses")
    ratio = mp.log(P[0]*P[5]/(P[1]*P[3]))
    limit = mp.mpf(1) if n == 3 else mp.mpf(5)
    need(ratio > 2*limit, "positive gain for every fixed tariff of oscillation L")
    # A common offset does not matter. Check all vertices of [0,L]^7 and
    # keep one table fixed across all directions, with 11 included on dirty.
    length = [1, 2, 2, 1, 1, 2, 2]
    worst = min(product((0, limit), repeat=7), key=contrast)
    need(contrast(worst) == -2*limit and contrast(length) == 0, "sharp bound and 0/10")
    mixed = [mp.log(1/p)*(l-1)+(1-mp.log(1/p)/limit)*w for l, w in zip(length, worst)]
    uncharged = p**3*gain*g*ratio
    error = 0
    for tariff in ([0]*7, length, mixed, worst):
        factor = 1+contrast(tariff)/ratio
        actual_gain = uncharged*factor
        for value, target in zip(steps, expected):
            masses = law(value, alpha, tau, eps)
            cost = sum(a*(mp.log(a)+c) for a, c in zip(masses, tariff))
            error = max(error, abs(mp.im(cost)/step/actual_gain-target))
            need(abs(mp.im(cost)/step/uncharged/target-factor) < mp.mpf("1e-40"),
                 "same normalized ratio on each coframe, link and matter row")
    need(error < mp.mpf("1e-43"), "normalized full 42 rows")
    print(f"JM n={n} plus c L={limit} min gain ratio={mp.nstr(1-2*limit/ratio, 12)} "
          f"max normalized error={mp.nstr(error, 5)}")


def check_jn(n, q, steps, step, expected):
    """RC3 at matched F=B, with separate first variations of the two legs."""
    alpha = mp.mpf(2)**-n
    cold = 2*alpha**2*(p**2*(1-q)**2+p**3*q**2)
    gamma = 4*z/(1-z+z*cold)*4*alpha**2*p*(p-q)*p**3*gain
    need(gamma > 0, "positive JN response")

    def price(forward, backward):
        # F, CX(r,blank), B*, E0 on copy and fresh tail. At matching,
        # |<P_i Bj,P_i Fj>|^2 and f_i b_i agree through first order.
        # Away from matching the omitted Gram defect need not vanish.
        # The 1/sqrt(m_i) leaf normalization is sqrt(2) on both branches.
        x = 2*alpha**2*p**2*(1-forward)*(1-backward)
        y = 2*alpha**2*p**3*forward*backward
        # Two-leaf determinant of (1-z)I+z C*C, repeated for the four
        # Spin columns. Holomorphic continuation of the real products.
        return -4*mp.log((1-z+z*x)*(1-z+z*y)-z*z*x*y)

    # Resolve the small real correction separately from the constant term.
    with mp.extradps(2*n):
        exact = -4*mp.log(1-z)-4*mp.log(1-z+z*cold)
        need(abs(price(q, q)-exact) < gamma*mp.mpf("1e-40"), "matched RC3 price")
    error = 0
    for value, target in zip(steps, expected):
        for first, second, factor in ((value, value, 1), (value, q, 2), (q, value, 2)):
            normalized = factor*mp.im(price(first, second))/step/gamma
            error = max(error, abs(normalized-target))
    need(error < mp.mpf("1e-43"), "RC3 all 42 rows and independent half gains")
    print(f"JN n={n} Gamma={mp.nstr(gamma, 12)} "
          f"max normalized error={mp.nstr(error, 5)}")


if __name__ == "__main__":
    x = [mp.mpf(i%7-3)/10000 for i in range(42)]
    nodes = chart.fields(x, h, base)
    for j in range(2):
        f, _, odd = moments(nodes, j)
        need(abs(f-odd) > mp.mpf("1e-10"), "odd-only curvature changes F1")
    expected = [row(x, i, nodes) for i in range(42)]
    need(min(map(abs, expected)) > mp.mpf("1e-16"), "each direction is active")
    q = bank(x)
    need(mp.mpf(".39") < q < mp.mpf(".44"), "NPS2 collar")
    step = mp.mpf("1e-28")
    steps = []
    for i in range(42):
        y = x.copy()
        y[i] += 1j*step
        steps.append(bank(y))
    for n in (3, 52, 255):
        check_jm(n, q, steps, step, expected)
        check_jn(n, q, steps, step, expected)
    print("F1, seven T3 calls, separate JM and JN 42-row prices. GR_closed=false")
