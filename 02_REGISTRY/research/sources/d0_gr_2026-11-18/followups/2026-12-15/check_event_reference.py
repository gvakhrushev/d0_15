"""JG. HY26 event witnesses and the coherent, pre-recovery NPS2 bank.

The latter retains Spin and an external reference, discarding only the
deterministic conditional tail. The two readings have different entropies.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import CX, G, close, mul, need, p, proj, tensor, unit, v


a = -np.log(p)
pi = np.array([p, p**2])
k = p**3
rng = np.random.default_rng(334)


def binary(x):
    return -(x*np.log(x)+(1-x)*np.log1p(-x))/a


def slope(x):
    return np.log((1-x)/x)/a


def density(n, complex_data=False):
    M = rng.normal(size=(n, n))
    if complex_data:
        M = M+1j*rng.normal(size=M.shape)
    R = mul(M, M.conj().T)
    return R/np.trace(R)


def log_matrix(A):
    values, axes = np.linalg.eigh(A)
    need(min(values) >= -1.e-12, "positive state")
    keep = values > 1.e-12
    basis = axes[:, keep]
    return mul(basis*np.log(values[keep])/a, basis.conj().T)


def tr(A, B):
    return np.einsum("ij,ji->", A, B).real


def entropy(A):
    return -tr(A, log_matrix(A))


def relative(A, B):
    # All denominators used below contain the support of the numerator.
    return -entropy(A)-tr(A, log_matrix(B))


def reading(blocks, q):
    Z = sum(blocks)
    close([np.trace(B) for B in blocks], [1-q, q], "reported probabilities")
    F = 1+q-sum(entropy(B) for B in blocks)+entropy(Z)
    close(F, sum(relative(B, w*Z) for B, w in zip(blocks, pi)),
          "conditional entropy and relative entropy")
    return F


def event(Q, states):
    zero, one = states
    start = [w*zero for w in pi]
    diff = [w*one-C for w, C in zip(pi[::-1], start)]
    blocks = [C+Q*D for C, D in zip(start, diff)]
    q = p*p+k*Q
    Z = sum(blocks)
    F = reading(blocks, q)
    derivative = sum(tr(D, log_matrix(B)-log_matrix(w*Z))
                     for D, B, w in zip(diff, blocks, pi))
    remainder = sum(relative(C, B) for C, B in zip(start, blocks))-relative(zero, Z)
    close(Q*derivative-F, remainder, "KL orientation from the zero-event reference")
    need(remainder > -1.e-11, "discarding R cannot increase distinguishability")
    need(derivative+1.e-11 >= (1+q-binary(q))/Q, "coarse lower bound")
    distance = np.sum(np.abs(np.linalg.eigvalsh(one-zero)))
    factor = Q*k*k*(1-Q)*(2*(1-Q)-Q/k)/a
    need(factor > 0 and derivative+1.e-11 >= k*(1-slope(q))+factor*distance**2,
         "event witness trace norm gain")
    return F, derivative


def witnesses():
    A, B = density(3, True), density(3, True)
    need(np.linalg.norm(mul(A, B)-mul(B, A)) > .01, "noncommuting witnesses")
    for pair in ((A, A), (A, B), tuple(proj(x) for x in np.eye(2)),
                 (proj(np.array([1., 0.])), proj(unit(np.array([1., 2j]))))):
        for Q in (.064, .129, .194):
            F, dF = event(Q, pair)
            step = 1.e-5
            close((event(Q+step, pair)[0]-event(Q-step, pair)[0])/(2*step),
                  dF, "fixed witness derivative", 1.e-8)
            if pair[0] is pair[1]:
                q = p*p+k*Q
                close(F, 1+q-binary(q), "no event information")
                close(dF, k*(1-slope(q)), "coarse derivative")
            if np.linalg.norm(mul(*pair)) == 0:
                close([F, dF], [k*Q, k], "perfect orthogonal event record")
    # Keeping the instantaneous HY26 form while changing the witness
    # with Q need not keep the sign of the physical derivative.
    def moving(x):
        w = .5-500*(x-.13)
        return event(x, (np.diag([.8, .2]), np.diag([1-w, w])))[0]

    need(moving(.13+step) < moving(.13-step), "field-dependent price can reverse")


spin = np.eye(4)
Li = tensor(np.eye(2), np.array([[0., -1.], [1., 0.]]))
encoder = mul(CX, mul(tensor(np.eye(2), G), CX))


def lift(U):
    return tensor(U.real, spin)+tensor(U.imag, Li)


def frame(n, complex_data):
    A = rng.normal(size=(n, n))
    if complex_data:
        A = A+1j*rng.normal(size=A.shape)
    return np.linalg.qr(A)[0]


def coherent(Q, frames, rho):
    # e, auxiliary, Spin and a newly born pointer. The backward unitary
    # is independent of the forward one, as in the IZ2 handoff.
    L, R, backward = frames
    rot = np.array([[np.sqrt(1-Q), -np.sqrt(Q)], [np.sqrt(Q), np.sqrt(1-Q)]])
    bank = mul(tensor(mul(rot, G.T), np.eye(2)), tensor(v, v))
    prepared = np.vstack([mul(lift(M), tensor(x[:, None], spin))
                          for M, x in zip((L, R), np.split(bank, 2))])
    before = prepared.reshape(2, 8, 1, 4)*v[None, None, :, None]
    before[1] = -before[1, :, ::-1, :]  # CX(e,r), Z_e
    Y = mul(lift(backward), before.reshape(16, 2, 4))
    C = np.array([np.sqrt(1-Q)*v, -np.sqrt(Q)*v[::-1]])
    basis = np.zeros((16, 2, 4))
    basis[:8, 0] = lift(mul(L, v)[:, None])
    basis[8:, 1] = lift(mul(R, v)[:, None])
    close(Y, np.einsum("iek,er->irk", mul(lift(backward), basis), C), "IZ2")
    for i in range(2):
        for j in range(2):
            close(mul(Y[:, i].T, Y[:, j]), np.dot(C[:, i], C[:, j])*spin,
                  "whole Spin overlap")
    # Execute all three tail calls and retain both addresses before tracing t.
    coded = np.einsum("tr,wrj->wtj", mul(encoder, tensor(np.eye(2), v[:, None])), Y)
    close(coded[:, 3], 0., "11 forbidden")
    blocks = []
    for i in (0, 1):
        maps = [tensor(coded[:, 2*i+t], np.eye(2)) for t in (0, 1)]
        block = sum(mul(mul(M, rho), M.T) for M in maps)
        blocks.append(block)
    q = p*p+k*Q
    x = (1-np.sqrt(1-4*k*k*Q*(1-Q)))/2
    F = reading(blocks, q)
    close(entropy(sum(blocks)), entropy(rho)+binary(x), "coherent work spectrum")
    close(F, 1+q-binary(q)+binary(x), "coherent reading")
    # Coarse WORK alone may lose information after tracing Spin.
    reduced = [M.reshape(4, 4, 2, 4, 4, 2).trace(axis1=1, axis2=4).reshape(8, 8)
               for M in blocks]
    return F, reading(reduced, q)


def holevo(V, q, theta):
    """Fixed isometry V with output, environment and input axes. Units are nats."""
    f = 1-q
    weights = [f, q]
    states, rates = [], []
    for sign in (-1., 1.):
        u = np.array([np.cos(theta/2), sign*np.sin(theta/2)])
        du = .5*np.array([-np.sin(theta/2), sign*np.cos(theta/2)])
        X, dX = [np.einsum("abi,i->ab", V, x) for x in (u, du)]
        states.append(mul(X, X.conj().T))
        term = mul(dX, X.conj().T)
        rates.append(term+term.conj().T)
    A, B = states
    close([np.trace(A), np.trace(B)], 1., "trace preserving")
    Z = f*A+q*B
    chi = a*(entropy(Z)-f*entropy(A)-q*entropy(B))
    close(chi, a*(f*relative(A, Z)+q*relative(B, Z)), "Holevo convention")
    angle = a*sum(w*tr(dX, log_matrix(X)-log_matrix(Z))
                  for w, X, dX in zip(weights, states, rates))
    bias = a*(relative(B, Z)-relative(A, Z))
    return chi, angle, bias


def symmetric_channels():
    # Identity, erasure and independent real and complex dilations,
    # including outputs of deficient rank. Freeze V across every secant.
    channels = [np.eye(2).reshape(2, 1, 2), np.eye(2).reshape(1, 2, 2)]
    for complex_data in (False, True):
        for n, m in ((2, 2), (3, 2), (2, 5), (4, 3)):
            channels.append(frame(n*m, complex_data)[:, :2].reshape(n, m, 2))

    def coordinates(Q):
        q = p*p+k*Q
        return q, np.arccos(np.sqrt(k/(q*(1-q))))

    def total(V, Q):
        q, theta = coordinates(Q)
        return a*(1+q-binary(q))+holevo(V, q, theta)[0]

    step = 1.e-5
    for index, V in enumerate(channels):
        close(np.einsum("abi,abj->ij", V.conj(), V), np.eye(2), "Stinespring")
        for Q in (.064, .08, .13, .194):
            fixed_axes(V, Q)
            q, theta = coordinates(Q)
            f, s, c = 1-q, np.sin(theta), np.cos(theta)
            chi, angle, bias = holevo(V, q, theta)
            if index == 0:
                x = (1-np.sqrt(1-4*k*k*Q*(1-Q)))/2
                close(chi, a*binary(x), "coherent identity")
            if index == 1:
                close([chi, angle, bias], 0., "complete erasure")
            need(abs(s*angle-c*chi) <= chi/(2*np.sqrt(f*q))+1.e-11,
                 "symmetric angular inequality")
            angular = (holevo(V, q, theta+step)[0]-holevo(V, q, theta-step)[0])/(2*step)
            close(angular, angle, "fixed-bias angular derivative", 1.e-8)
            theta_rate = k*c*(1-2*q)/(2*s*f*q)
            chi_rate = k*bias+theta_rate*angle
            need(chi_rate >= -theta_rate/s*(1/(2*np.sqrt(f*q))-c)*chi-1.e-11,
                 "full Holevo derivative including the moving prior")
            dF = k*a*(1-slope(q))+chi_rate
            actual = (total(V, Q+step)-total(V, Q-step))/(2*step)
            close(actual, dF, "total derivative in nats", 2.e-8)
            need(dF > .0092, "positive slope in the fixed symmetric frame")


def orientation(Q):
    q = p*p+k*Q
    theta = np.arccos(np.sqrt(k/(q*(1-q))))
    return q, theta, -.5*np.arctan((2*q-1)*np.tan(theta))


def work_terms(V, Q, alpha):
    q, theta, _ = orientation(Q)
    c, s = np.cos(alpha), np.sin(alpha)
    turn = np.array([[c, -s], [s, c]])
    channel = np.einsum("abi,ij->abj", V, turn)
    chi, angle, bias = holevo(channel, q, theta)
    weights = np.array([1-q, q])
    angles = alpha+np.array([-.5, .5])*theta
    rays = np.stack([np.cos(angles), np.sin(angles)], axis=1)
    N = np.einsum("i,ij,ik->jk", weights, rays, rays)
    blocks, rates = [], []
    for u in rays:
        X = np.einsum("abi,i->ab", V, u)
        dX = np.einsum("abi,i->ab", V, [-u[1], u[0]])
        blocks.append(mul(X, X.conj().T))
        term = mul(dX, X.conj().T)
        rates.append(term+term.conj().T)
    Z = sum(w*B for w, B in zip(weights, blocks))
    alpha_rate = a*sum(w*tr(dB, log_matrix(B)-log_matrix(Z))
                       for w, B, dB in zip(weights, blocks, rates))
    return a*(1+q-binary(q))+chi, N, alpha_rate, angle, bias


def fixed_axes(V, Q):
    q, theta, alpha = orientation(Q)
    value, N, rate, angle, bias = work_terms(V, Q, alpha)
    other, rotated, *_ = work_terms(V, Q, alpha+np.pi/2)
    gap = np.sqrt(1-4*k*k*Q*(1-Q))
    close(N, np.diag([1+gap, 1-gap])/2, "fixed principal axes")
    close(rotated, np.eye(2)-N, "complementary orientation")
    # Solve equal price and zero angular derivative at this centre.
    diag, off = (other-value)/(2*a*gap), -rate/(2*a*gap)
    K = np.array([[diag, off+.17j], [off-.17j, -diag]])
    close(value+a*tr(K, N), other+a*tr(K, rotated), "equal total cost")

    def total(x, beta):
        price, state, *_ = work_terms(V, x, beta)
        return price+a*tr(K, state)

    t = 1.e-5
    close((total(Q, alpha+t)-total(Q, alpha-t))/(2*t), 0., "angular stationarity", 2.e-8)
    theta_rate = k*(1-2*q)/(2*q*(1-q)*np.tan(theta))
    arg = (2*q-1)*np.tan(theta)
    alpha_rate = -(2*k*np.tan(theta)+(2*q-1)*theta_rate/np.cos(theta)**2)/(2*(1+arg**2))
    gap_rate = -2*k*k*(1-2*Q)/gap
    expected = (a*k*(1-slope(q))+k*bias+angle*theta_rate
                +rate*alpha_rate+a*diag*gap_rate)
    secant = (total(Q+t, orientation(Q+t)[2])-total(Q-t, orientation(Q-t)[2]))/(2*t)
    close(secant, expected, "work derivative along fixed axes", 4.e-8)
    need(expected > .00014, "positive total slope at equality")


def local_minimum():
    # Measure in the initial bisector basis, then keep the same K and V.
    V = np.zeros((2, 2, 2))
    V[0, 0, 0] = V[1, 1, 1] = 1.
    Q, t = .08, 1.e-4
    q, _, _ = orientation(Q)
    _, N, *_ = work_terms(V, Q, 0.)
    values, axes = np.linalg.eigh(N)
    gap = values[1]-values[0]
    K = 3*proj(axes[:, 1])

    def total(x, alpha):
        price, state, *_ = work_terms(V, x, alpha)
        return price+a*tr(K, state)

    here, plus, minus = total(Q, 0.), total(Q, t), total(Q, -t)
    plus2, minus2 = total(Q, 2*t), total(Q, -2*t)
    close((8*(plus-minus)-plus2+minus2)/(12*t), 0., "stationary hostile centre", 1.e-9)
    curvature = (16*(plus+minus)-plus2-minus2-30*here)/(12*t**2)
    close(curvature, 16*q*(1-q)-6*a*gap, "strict angular minimum", 2.e-6)
    derivative = (total(Q+t, 0.)-total(Q-t, 0.))/(2*t)
    close(derivative, a*(k*(1-slope(q))-3*k*k*(1-2*Q)/gap),
          "reversed radial derivative", 1.e-8)
    need(curvature > 0 and derivative < 0 and here > total(Q, np.pi/2),
         "local stability alone misses the cheaper rotation")


def fixed_iz2():
    # Hold the physical IZ2 basis fixed instead of tracking the bisector.
    # Measure the projector perpendicular to column one at Q*, once chosen.
    centre = .08

    def matrix(Q):
        return np.array([np.sqrt(1-Q)*v, -np.sqrt(Q)*v[::-1]])

    ray = unit(matrix(centre)[:, 1])
    test = np.vstack([ray, [-ray[1], ray[0]]])
    M = mul(test, matrix(centre))
    dM = mul(test, matrix(centre)*np.array([-.5/(1-centre), .5/centre])[:, None])
    joint, rate = M*M, 2*M*dM
    close([joint[1, 1], rate[1, 1]], 0., "quadratically dark outcome")
    # A zero mass born quadratically contributes zero to the derivative.
    marginal = joint.sum(axis=1)
    exact = sum(rate[i, j]*np.log(joint[i, j]/(marginal[i]*pi[j]))
                for i, j in ((0, 0), (0, 1), (1, 0)))

    def value(Q):
        blocks = [np.diag(y*y) for y in mul(test, matrix(Q)).T]
        return a*reading(blocks, p*p+k*Q)

    step = 1.e-5
    close((value(centre+step)-value(centre-step))/(2*step), exact,
          "fixed nonsymmetric frame", 4.e-8)
    need(exact < -.099, "a fixed IZ2 readout reverses the sign")
    return exact


def main():
    witnesses()
    rho = density(8)  # arbitrary mixed Spin with a passive two-dimensional reference
    for complex_data in (False, True):
        frames = [frame(n, complex_data) for n in (2, 2, 4)]
        Q, step = .13, 1.e-5
        F, reduced = coherent(Q, frames, rho)
        if complex_data:
            need(F-reduced > 1.e-5, "discarding Spin can change the entropy")
        else:
            close(F, reduced, "real frame factors Spin out")
        q = p*p+k*Q
        x = (1-np.sqrt(1-4*k*k*Q*(1-Q)))/2
        predicted = k*(1-slope(q))+slope(x)*k*k*(1-2*Q)/(1-2*x)
        actual = (coherent(Q+step, frames, rho)[0]-coherent(Q-step, frames, rho)[0])/(2*step)
        close(actual, predicted, "coherent derivative", 2.e-8)
        need(F > k*Q+.001, "a registered event and the coherent bank differ")
    symmetric_channels()
    local_minimum()
    hostile = fixed_iz2()
    print(f"JG witnesses, Spin, coherent NPS2 and symmetric channels OK. "
          f"Fixed IZ2 slope = {hostile:.9f} nats. GR_closed=false")


if __name__ == "__main__":
    main()
