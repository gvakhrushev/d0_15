"""JO conditional replay on the same off-shell F1/T3 chart as check_masked_full42.

Only r has a nearly uniform logical input. The n-1 other inputs have
positive support in both G columns. Sealed witnesses select the first
column, then JB8 contributes a single common factor s_c. Here n includes r,
excludes the copy, its tail and physical keys. No additional witness copies.

The 42 rows use the comparison with equal binary masses, keeping the actual
passive coefficient. Finite masses are bounded on secants, not differentiated
as if constant. Widths, readiness and scale are numerical test parameters.
No full compiler, internal stationarity, tariff for the body, or physical
choice of the clock is inferred from this check.
"""
from itertools import product

from mpmath import mp

from check_masked_full42 import bank, base, chart, gain, h, need, p, row, z


theta = mp.asin(p)
step = mp.mpf(2)**-20
tol = mp.mpf(2)**-20
limit = 5  # oscillation of one fixed terminal tariff in action units
floor = 16*z*(mp.mpf(1)/8)**2*p*(p-mp.mpf(".44"))*p**3*gain


def budget(k):
    """Bound the two-endpoint error after division by 2 t Gamma."""
    b = p**(3*k)
    # N >= 2k from the parity controls into r and its witness, provided
    # all births precede the fixed square segment of JM19.
    N, x = 2*k, mp.mpf(2)/55
    heat = 176*x**N/(359*mp.factorial(N-1)*(1-x*x)*(1-x/N))
    # |1/m_i - 2| <= 2b/(1-b) and sum_i mu_i q_i^2 <= 1.
    feedback = 4*z/(1-z)*2*b/(1-b)
    tariff = limit*b
    return (2*feedback+2*heat+tariff)/(2*step*floor), b/2, heat


def copy_and_transfer():
    """Basis test of the two physical CX and the JB6 key removal."""
    for x, key_z, c, bit in product(range(2), repeat=4):
        data = bit ^ x
        phase = (-1)**(bit*key_z)
        copy = 0
        copy ^= x
        copy ^= data
        need(copy == bit, "the two CX copy the logical head with its mask intact")
        # The copy remains outside the block during logical B*. On each
        # output wire of B* the following test applies to an arbitrary bit.
        s, t = x ^ c, key_z ^ c
        data ^= s
        phase *= (-1)**(t*data+c*t)
        need((data, phase) == (bit ^ c, (-1)**(bit*c)), "JB6 including CZ(c,t)")
        need((s ^ c, t ^ c) == (x, key_z), "key labels restored")
    a = mp.sqrt(p)
    G = mp.matrix([[a, -p], [p, a]])
    v = G[:, 0]
    X = mp.matrix([[0, 1], [1, 0]])
    for i in (0, 1):
        tail = X**i*G*X**i*v
        overlap = v[i]*(v.T*tail)[0]
        need(abs(overlap**2-p**(2+i)) < mp.mpf("1e-100"), "E0 passive weight")
        need(i == 0 or abs(tail[1]) < mp.mpf("1e-100"), "no 11")
    need(abs((v.T*G[:, 1])[0]) < mp.mpf("1e-100"), "JB8 kills c=1 once")


def check_pointer(k, m):
    """Direct n=2 NPS2, both pointer columns and nonuniform event wire."""
    a, b = mp.sqrt(p), p**(3*k)
    G = mp.matrix([[a, -p], [p, a]])
    V = G**8
    delta = (G**m)[1, 0]**2
    shift = 0
    for u in (0, 1):
        # For either event column the two r columns have complementary
        # answers. The sign Z_e and V* preserve their projected norms.
        event = (V*G[:, u])[1]**2
        probs = [(1-event)*G[1, j]**2+event*G[0, j]**2 for j in (0, 1)]
        need(abs(sum(probs)-1) < mp.mpf("1e-100"), "uniform pointer only")
        shift += (delta if u else 1-delta)*(probs[0]-probs[1])*b/2
    need(0 < abs(shift) <= b/2, "finite binary mass error")
    # A real G^m input, copied into a witness, followed by reversal on
    # the source, gives amplitude 1-delta on the passive clean column.
    R = G**m
    clean = (R.T[0, 0]*R[0, 0])*(G[:, 0].T*G[:, 0])[0]
    need(abs(clean-(1-delta)) < mp.mpf("1e-100"), "passive clean factor")


def check_width(n, m, k, q, shifted, dt, endpoints, expected):
    delta = mp.sin(m*theta)**2
    need(0 < 2*n*delta <= 1, "full support and small dirty weight")
    sr = sc = (1+p**(3*k))/2
    alpha = sr*(1-delta)**(n-1)
    need(alpha >= mp.mpf(1)/4 and sc >= mp.mpf(1)/2, "width-independent bound")
    weight = (alpha*sc)**2

    def cold(f, g, mass):
        # JN10: the products give the first jet at matching only.
        return weight*(p**2*(1-f)*(1-g)/(1-mass)+p**3*f*g/mass)

    half = mp.mpf(1)/2
    matched = cold(q, q, half)
    gamma = 16*z*weight*p*(p-q)*p**3*gain/(1-z+z*matched)
    need(gamma >= floor, "uniform gain on the stated collar")
    error = 0
    for value, target in zip(shifted, expected):
        for f, g, scale in ((value, value, 1), (value, q, 2), (q, value, 2)):
            price = -4*mp.log(1-z)-4*mp.log(1-z+z*cold(f, g, half))
            error = max(error, abs(scale*mp.im(price)/dt/gamma-target))
    need(error < mp.mpf("1e-43"), "42 rows including both independent half gains")
    # Real t-secants. Keep the ideal truncation error separate from the
    # mass perturbation, the fixed terminal tariff and the heat bound.
    b = p**(3*k)
    bound, _, heat = budget(k)

    def price(value, mass):
        return -4*mp.log(1-z+z*cold(value, value, mass))

    truncation = 0
    for (left, right), target in zip(endpoints, expected):
        ideal = price(right, half)-price(left, half)
        truncation = max(truncation, abs(ideal/(2*step*gamma)-target))
        for sign in (-1, 1):
            diff = price(right, half+sign*b/2)-price(left, half-sign*b/2)
            worst = (abs(diff-ideal)+limit*b+2*heat)/(2*step*gamma)
            need(worst <= bound, "finite endpoint errors")
    need(truncation+bound < tol, "tested 42 secants including truncation")
    print(f"n={n} m={m} delta={mp.nstr(delta, 7)} Gamma={mp.nstr(gamma, 12)} "
          f"max normalized error={mp.nstr(error, 5)} truncation={mp.nstr(truncation, 5)}")


if __name__ == "__main__":
    k = next(j for j in range(1, 512) if budget(j)[0] <= tol)
    bound, mass_error, heat = budget(k)
    print(f"k={k} t=2^-20 L={limit} Gamma floor={mp.nstr(floor, 12)} "
          f"mass error<={mp.nstr(mass_error, 8)} B_2k={mp.nstr(heat, 8)} "
          f"normalized bound={mp.nstr(bound, 8)}")
    copy_and_transfer()
    check_pointer(k, 4)
    x = [mp.mpf(i%7-3)/10000 for i in range(42)]
    nodes = chart.fields(x, h, base)
    expected = [row(x, i, nodes) for i in range(42)]
    q = bank(x)
    need(mp.mpf(".39") <= q <= mp.mpf(".44"), "q collar")
    shifted, endpoints, dt = [], [], mp.mpf("1e-28")
    for i in range(42):
        y = x.copy()
        y[i] += 1j*dt
        shifted.append(bank(y))
        y[i] = x[i]-step
        left = bank(y)
        y[i] = x[i]+step
        endpoints.append((left, bank(y)))
    for n, m in ((2, 4), (255, 33), (2**16, 613), (2**20, 4192)):
        check_width(n, m, k, q, shifted, dt, endpoints, expected)
    print("Pointer mixture, JB8 and JN12 on the F1/T3 chart. GR_closed=false")
