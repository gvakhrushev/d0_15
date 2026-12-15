"""JE. Uniform rational bounds, followed by finite completion checks.

The physical availability of the tested rotations is an input.
"""
from fractions import Fraction as F

import numpy as np

from check_first_response import I, P, close, mul, need, p, sectors, tensor, v
from check_common_reader import G, proj


def uniform():
    """All a in [0,1], q in [.39,.44], L >= 4, root delay at least two."""
    lo, hi = F(".39"), F(".44")
    left, right = F(".618"), F(".6181")
    need(left+left**2 < 1 < right+right**2, "golden root bracket")
    gap, s2, rho = F(".148"), F(".24"), F(".186")
    need(lo*left**2 > gap and lo*left > s2, "A >= .148 and 1-A >= .24")
    # rho²/(1-q) = a(1-a)+q(a-p²)² is concave in a. Its smaller
    # endpoint is a=0 since 1-p²=p. q(1-q) increases through this band.
    need(hi < F(1, 2) and lo*(1-lo)*left**4 > rho**2, "projected length")
    t = F(".08")
    tail = t**4/(1-t)
    gram, db, sine = F(".00650"), F(".00645"), F(".046")
    need(t**2+tail < db and t+tail < F(".08005"), "root and passive error")
    need(t**2+2*tail+tail**2 < gram, "perturbation of H*H")
    need(gram/(min(gap, s2)-gram) < sine, "isolated middle eigenvector")
    # Imaginary scalar from traceless rotations costs at most gram in
    # squared modulus. Bound |Re lambda|/s and sqrt(A)*||H|| rationally.
    need(2*gram < F(".0131"), "middle eigenvalue and common phase")
    need(1-F(".0131")/s2 > F(".972")**2, "real component")
    need((1-s2)*(1+tail)**2 < F(".873")**2, "transverse component")
    bound = rho*F(".972")-F(".08005")-2*F(".873")*sine-db
    need(bound > F(".013"), "signed projected row")
    return bound


w = G[:, 1]
b = tensor(v, v, v)
Q = tensor(np.eye(2), proj(w), proj(v))
R = proj(tensor(w, v, v))
close(P+Q+R+proj(b), I, "all birth details")


def completion(D, Y, phased):
    """Stationarity on the b-fixed fibre, including a possible common phase."""
    B = np.linalg.qr(b[:, None], mode="complete")[0][:, 1:]
    C = np.linalg.qr(Y[:, None], mode="complete")[0][:, 1:]
    left, values, right = np.linalg.svd(mul(C.T, mul(D, B)))
    phase = 0.
    signs = np.where(np.arange(len(values)) % 2, -1., 1.)
    if phased:
        phase = min(values)/2
        need(phase > 1.e-5, "nontrivial common phase")
        ratios = phase/values
        signs = signs*np.sqrt(1-ratios**2)+1j*ratios
    U = np.outer(Y, b)+mul(mul(C, left)*signs, mul(right, B.T))
    close(mul(U.conj().T, U), I, "all columns")
    close(mul(U, b), Y, "prepared column")
    return U, phase


def check(a, t, phased=False):
    q = .41
    zero, one = np.eye(2)
    u0 = tensor(v, zero, np.sqrt(1-a)*v+np.sqrt(a)*w)
    u1 = tensor(v, one, zero)
    Y = np.sqrt(1-q)*u0+np.sqrt(q)*u1
    Yq = -u0/(2*np.sqrt(1-q))+u1/(2*np.sqrt(q))
    defect = np.sqrt(1-q)*(mul(P, u0)-a*u0)
    rho = np.sqrt((1-q)*(a*(1-a)+q*(a-p*p)**2))
    dq = 2*q*(1-q)*(p*p-a)/rho
    probe = defect/rho+dq*Yq
    close(np.linalg.norm(probe), 1., "unit projection")
    A = (1-q)*a+q*p*p
    s = np.sqrt(1-A)
    C = I-proj(Y)
    e = mul(C, mul(P, Y))/(np.sqrt(A)*s)
    close(np.vdot(probe, e)*np.sqrt(A)*s, rho, "radial plus sector")

    D = P+t*Q+t**2*R+t**3*proj(b)
    U, phase = completion(D, Y, phased)
    M = mul(U, D.T)
    H = mul(C, mul(M, C))
    z = mul(C, mul(M, Y))
    close(H-H.conj().T, 2j*phase*C, "stationarity on the full complement")
    gram = mul(H.conj().T, H)
    close(gram, mul(C, mul(P+t**2*Q+t**4*R, C)), "compression of squared costs")
    values, axes = np.linalg.eigh(gram)
    ix = np.flatnonzero(np.abs(values-s*s) < .0065)
    need(len(ix) == 1, "exactly one middle eigenvalue")
    xi = axes[:, ix[0]]
    need(np.linalg.norm(xi-e*np.vdot(e, xi)) < .046, "middle axis")
    close(s*z-np.sqrt(A)*mul(H, e), mul(C, mul(M, mul(I-P, Y)))/s,
          "passive error identity")
    gradient = mul(D, b)-z

    def row(direction):
        X = np.outer(direction, Y)-np.outer(Y, direction)
        result = np.trace(mul(M, X)).real
        close(result, np.vdot(direction, gradient).real, "direct trace derivative")
        return result

    need(s*abs(row(probe)) > .013, "projected derivative")
    close(row(probe), dq*row(Yq)+row(defect)/rho, "two accessible rows")
    if t == 0:
        close(row(Yq), 0., "hostile radial zero at a=p²")
        need(abs(row(defect)) > .01, "missing sector stationarity exposes the zero")
    elif a == 0 and not phased:
        for E, u in zip(sectors[:2], (u0, u1)):
            close(mul(E-proj(u), gradient), 0., "sector stationarity")
        need(abs(row(Yq)) > .013, "stationary signed example")


if __name__ == "__main__":
    lower = uniform()
    check(0., .08)
    check(.53, .08, phased=True)
    check(p*p, 0.)
    print(f"JE projected bound {lower} > .013, signed and phase tests OK. GR_closed=false")
