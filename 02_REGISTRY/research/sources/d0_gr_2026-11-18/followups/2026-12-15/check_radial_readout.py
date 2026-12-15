"""Read the IF144 derivative of the first trace in JC4 for a fixed U.

The three-use modulus controls the real radial and internal phase rows
together with no controlled calls or external phase reference.
This is an alternative experiment with access to the unsealed U, not a claim
about which future experiments or full costs the physical task admits.
"""
from math import sqrt
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import CX, G, close, mul, need, p, proj, tensor, v
from check_measured_stationarity import completion


def mass(x):
    return np.vdot(x, x).real


def chart(n):
    # WORK, head, tail. The rows of H undo the canonical births.
    H = tensor(*([G.T]*n))
    b = H[0]
    P = mul(H[1::2].T, H[1::2])
    indices = np.arange(2**n)
    return H, b, P, indices % 4 < 2, indices % 4 == 2


def radial(U, data):
    H, b, P, zero, ten = data
    Y = mul(U, b)
    q = mass(Y[ten])
    close(Y[~(zero | ten)], 0., "no 11 on the prepared column")
    need(p*p-1.e-12 <= q <= .5+1.e-12, "LC3 band")
    dY = (ten/q-zero/(1-q))*Y/2
    X = np.outer(dY, Y.conj())-np.outer(Y, dY.conj())
    dU = mul(X, U)
    close(mul(dU, b), dY, "IF144 actual lift")
    close(2*np.vdot(Y[ten], dY[ten]).real, 1., "unit q tangent")
    trace = np.trace(mul(P, dU))
    # Keep failed outcomes in the denominator. The success path is
    # b -> U -> P -> U -> 0 -> U* -> b. It measures a modulus only.
    tail = mul(H, Y)
    tail[::2] = 0.
    after = mul(U, mul(H.T, tail))
    hit = mul(H, mul(U.conj().T, zero*after))[0]
    close(hit, 2*q*(1-q)*trace, "unnormalized radial amplitude")
    # A genuine fixed-q family, including the compensating motion on
    # the unused columns. Left phases on the occupied rays alone would
    # have a different derivative on the rest of the operator.
    u0, u1 = zero*Y/sqrt(1-q), ten*Y/sqrt(q)
    D = -proj(u0)/(2*(1-q))+proj(u1)/(2*q)
    Xphase = 1j*(np.outer(dY, Y.conj())+np.outer(Y, dY.conj()))
    orth = proj(dY/np.linalg.norm(dY))
    K = -1j*np.trace(D)*orth
    close(Xphase.conj().T, -Xphase, "internal generator")
    close(np.trace(Xphase), 0., "traceless paired lift")
    close(1j*D+K, Xphase, "phase and rank-one correction")
    close(mul(K, Y), 0., "completion correction fixes Y")

    # exp(i theta D) exp(theta K) U has the same LC1 sectors for all theta.
    def path(theta):
        right = np.eye(len(b))+np.expm1(-1j*theta*np.trace(D))*orth
        left = np.eye(len(b), dtype=complex)
        for u, angle in ((u0, -theta/(2*(1-q))), (u1, theta/(2*q))):
            left += np.expm1(1j*angle)*proj(u)
        moved = mul(left, mul(right, U))
        y = mul(moved, b)
        for mask in (zero, ten):
            close(proj(mask*y), proj(mask*Y), "fixed recorded law, images and RC3")
        return moved

    dt = 1.e-5
    df = mul(Xphase, U)
    close((path(dt)-path(-dt))/(2*dt), df, "finite phase family", 4.e-10)
    internal = np.trace(mul(P, df))
    close(internal, -1j*trace, "conjugate internal row")
    measured = abs(hit)/(2*q*(1-q))
    close(measured**2, trace.real**2+internal.real**2, "unreferenced joint norm")
    return q, trace, hit


def zero_response():
    # An admissible completion with U P Y in the unoccupied 11 sector.
    data = chart(2)
    H, b, P, _, _ = data
    e0, e1 = np.eye(2)
    q = .417
    Y = sqrt(1-q)*tensor(e0, v)+1j*sqrt(q)*tensor(e1, e0)
    z = mul(P, Y)

    def extend(x, y):
        frame = np.column_stack((x, y/np.linalg.norm(y)))
        return np.column_stack((frame, np.linalg.svd(frame.conj().T)[2][2:].conj().T))

    source = extend(b, z).conj().T
    U = mul(extend(Y, tensor(e1, e1)), source)
    close(mul(U.conj().T, U), np.eye(len(H)), "zero response completion")
    close(mul(U, b), Y, "unchanged prepared output")
    _, trace, hit = radial(U, data)
    close([trace, hit], 0., "both rows vanish at zero success")
    other = sqrt(q)*tensor(e0, v)-1j*sqrt(1-q)*tensor(e1, e0)
    V = mul(extend(Y, other), source)
    close(mul(V, b), Y, "same prepared output")
    _, _, hit = radial(V, data)
    need(abs(hit) > .1, "different completion gives positive success")


def complex_examples():
    rng = np.random.default_rng(334)
    for n in (2, 3, 4):
        data = chart(n)
        _, b, _, zero, ten = data
        d = len(b)
        for q in (p*p+p**3*.064, .417, .5):
            # Specify only the legal true column. Random complex unitary
            # completions need not obey IF147 or be literal native words.
            sample = rng.normal(size=d)+1j*rng.normal(size=d)
            a, h = sample*zero, sample*ten
            Y = sqrt((1-q)/mass(a))*a + sqrt(q/mass(h))*h
            rest = rng.normal(size=(d, d-1))+1j*rng.normal(size=(d, d-1))
            dst = np.linalg.qr(np.column_stack((Y, rest)))[0]
            dst[:, 0] = Y
            U = mul(dst, data[0])
            close(mul(U.conj().T, U), np.eye(d), "complex completion")
            _, trace, hit = radial(U, data)
            need(abs(hit) > 1.e-6, "nonzero example")
            # Rephasing does not change ordinary-call probabilities.
            # The two rows exchange the entire signal under a quarter turn.
            aligned = U*trace.conjugate()/abs(trace)
            _, horizontal, r1 = radial(aligned, data)
            _, vertical, r2 = radial(1j*aligned, data)
            close(abs(r1), abs(r2), "same three-use probability")
            close(horizontal.imag, 0., "stationary internal phase")
            close(vertical.real, 0., "zero radial heat")
            close(vertical.imag, abs(trace), "nonstationary phase retains signal")


def real_registered():
    data = chart(3)
    H, b, _, zero, ten = data
    e0, e1 = np.eye(2)
    for work in (v, G[:, 1]):
        for sigma in (-1, 1):
            q = .417
            Y = tensor(work, sqrt(1-q)*tensor(e0, v)+sqrt(q)*tensor(e1, e0))
            U = completion(Y, sigma)
            _, trace, _ = radial(U, data)
            # Actual 10 record first. Its head controls CX to the tail,
            # G|1> supplies the defect direction up to the factor -p.
            first = ten*mul(U, b)
            lift = tensor(np.eye(2), mul(tensor(np.eye(2), G), CX))
            second = zero*mul(U, mul(lift, first))
            hit = mul(H, mul(U.T, second))[0]
            close(-p*hit, 2*q*(1-q)*trace, "a=0 measured route")
            close(abs(trace), p*sqrt(abs(hit)**2)/(2*q*(1-q)), "real modulus")
            close(mass(second), p*p*q*q*(1-q)/(1-p*p*q), "IF147 10 then 0")
            close(trace, -sigma*p*p/(2*sqrt(1-p*p*q)), "IF149 both signs")
            _, imaginary, rotated = radial(1j*U, data)
            close(imaginary.real, 0., "modulus alone would report false heat")
            need(abs(rotated)**2 > .001, "positive success despite zero real row")


if __name__ == "__main__":
    complex_examples()
    zero_response()
    real_registered()
    print("Complex radial and phase rows, zero signal and registered a=0 OK. "
          "First harmonic only. GR_closed=false")
