"""Finite regression tests for IL1–28. The proof and the access hypotheses are in the note."""
from itertools import product
from math import acos, cos, pi, sin, sqrt

import numpy as np

from check_common_reader import CX, G, R, X, Z, a, close, mul, need, p, power, proj, tensor, unit, v, z


rng = np.random.default_rng(1412334)
u, d = (a+p)/2, (a-p)/2
I = np.eye(2)
zero = I[:, 0]
S = np.diag([1, 1j])


def norm2(x):
    return np.vdot(x, x).real


def word(*gates):
    out = np.eye(gates[0].shape[1])
    for gate in gates:
        out = mul(gate, out)
    return out


def dagger(x):
    return x.conj().T


def random_vector(n):
    return unit(rng.normal(size=n) + 1j*rng.normal(size=n))


def sample_unitary(n):
    return np.linalg.qr(rng.normal(size=(n, n)) + 1j*rng.normal(size=(n, n)))[0]


def instrument(f, b):
    # Physical one-port bank; output order is bank, pointer, tail, input column.
    raw = word(tensor(f, I, I), tensor(CX, I), tensor(Z, I, I),
               tensor(dagger(b), I, I), tensor(I, CX), tensor(I, I, G), tensor(I, CX))
    born = mul(raw, tensor(I, v[:, None], v[:, None])).reshape(2, 2, 2, 2)
    blocks = []
    for h, tail in enumerate([mul(G, v), zero]):
        k = word(f, u*Z+(-1)**h*d*I, dagger(b))
        close(born[:, h], np.einsum("ij,t->itj", k, tail), "NPS2 and IL3")
        blocks.append(k)
    return blocks


def reciprocal():
    dec = word(tensor(I, G.T), CX, tensor(I, G.T), CX)
    close(dec[:2, :2], power(G.T, 2), "zero-tail decoder")
    close(dec[2:, 2:], I, "one-tail decoder")
    close(word(Z, G, Z), G.T, "paid inverse")
    tails = [mul(G, v), zero]
    for _ in range(8):
        f, b = sample_unitary(2), sample_unitary(2)
        k, back = instrument(f, b), instrument(b, f)
        j = random_vector(2)
        phase = rng.uniform(-pi, pi, 2)
        ys = []
        for h in range(2):
            t, reverse = tails[h], back[1-h]
            close(back[h], dagger(k[h]), "swapped legs")
            close(mul(reverse, k[h]), a*p*I, "IL4 all columns")
            close(np.linalg.svd(k[h], compute_uv=False), [a, p], "condition")
            x = tensor(mul(k[h], j), t)
            ys.append(x*np.exp(1j*phase[h]))
            # Failure effects for tail and opposite branch, conditioned only as events.
            tail_map = tensor(I, t[None, :])
            tail_fail = np.eye(4)-tensor(I, proj(t))
            bank_fail = word(tail_map, reverse, I-proj(j))
            fail = tail_fail + mul(dagger(bank_fail), bank_fail)
            close(mul(fail, x), 0, "dark ideal")
            close(mul(fail, ys[-1]), 0, "dark relative phase")
            eig = np.linalg.eigvalsh(fail)
            need(eig[1] >= p**2-1e-12, "IL6 gap")
            close(norm2(mul(reverse, mul(tail_map, x))), p**3, "opposite mass")
            bad = random_vector(4)*np.linalg.norm(x)
            error = norm2(mul(tail_fail, bad))+norm2(mul(bank_fail, bad))
            need(norm2(bad-mul(proj(unit(x)), bad)) <= error/p**2+1e-12, "IL6")
            close(mul(tensor(reverse, I), mul(tensor(k[h], I), [a, 0, 0, p])),
                  a*p*np.array([a, 0, 0, p]), "IL8 entangled challenge")
        whole = np.array(ys).reshape(2, 2, 2)
        out = mul(tensor(G, I, I), mul(tensor(I, dec),
                  whole.transpose(1, 0, 2).reshape(-1)).reshape(2, 2, 2)
                  .transpose(1, 0, 2).reshape(-1))
        close(norm2(out[4:]), p**2*norm2(ys[0])+a**2*norm2(ys[1])
              + 2*a*a*p*p*cos(phase[0]-phase[1]), "IL10")
    altered = mul(power(G, 25), v)
    close(1-abs(np.vdot(tails[0], altered))**2, sin(24*acos(a))**2, "IL7")
    need(abs(np.vdot(v, altered)) < .584, "old sign control")


def rotation(angle):
    return np.array([[cos(angle), -sin(angle)], [sin(angle), cos(angle)]])


def response(q, phase):
    c = 1-2*q
    A = u*c+d
    y = p*(u*c-d)/A
    r = a*np.exp(1j*phase)
    D = abs(r+y)**2
    k = 4*u/A*((r+p)/(r+y)).real
    return c, A, y, D, k


def phase_rows():
    for q, phase in product(np.linspace(0, .5, 31), np.linspace(-pi, pi, 43)):
        c, A, y, D, k = response(q, phase)
        need(p*A*A*D >= p*d*d*(a-p)**2-1e-14, "IL12 lower bound")
        need((a-p)/(a-y)-1e-12 <= k*A/(4*u) <= (a+p)/(a+y)+1e-12, "IL13")
        if abs(phase) < 1e-12:
            close(k, 4*R/(1-2*R*q), "IK30")
    angles = [.26, .51, acos(d/u)/2]
    phases = [.3, -1.4, 1.25]
    omega = rng.normal(size=(3, 2, 2))
    speed = rng.normal(size=(3, 2))
    dp = rng.normal(size=3)
    old = np.array([.25, .38, .59, .84])
    change = np.array([-.02, .04, .03, -.06])

    def gram(h):
        value = 1
        for i, (angle, phase) in enumerate(zip(angles, phases)):
            f, b = [word(rotation(angle+h*speed[i, j]), np.diag(np.exp(1j*h*omega[i, j])))
                    for j in range(2)]
            cW = word(f, Z, dagger(b))[0, 0]
            cV = word(f, dagger(b))[0, 0]
            r = a*np.exp(1j*(phase+h*dp[i]))
            value *= abs(a*(u*(r+p)*cW+d*(r-p)*cV))**2
        return value

    def price(h):
        return -np.sum(np.log1p(z*(gram(h)*(old+h*change)-1)))/z

    L = gram(0)
    Dz = 1+z*(L*old-1)
    weight = L*np.sum(old/Dz)
    prediction = -L*np.sum(change/Dz)
    for i, (angle, phase) in enumerate(zip(angles, phases)):
        q = sin(angle)**2
        c, A, y, D, k = response(q, phase)
        diff = omega[i, 0]-omega[i, 1]
        wI, vI = (1-q)*diff[0]-q*diff[1], (1-q)*diff[0]+q*diff[1]
        imag = 2*p*u*d/A**2*(wI-c*vI)
        rho = 2*a*sin(phase)/D*(y*dp[i]-imag)
        if i == 2:
            need(abs(y) < 1e-13 and abs(rho) > .01, "phase stationarity alone fails")
        else:
            beta = dp[i]-imag/y
            cost = .43+i
            actual = weight*2*a*sin(phase)/D*y+cost
            close(weight*rho, beta*actual-beta*cost, "IL17-18")
        prediction += weight*(k*sin(2*angle)*np.mean(speed[i])+rho)
    h = 1e-5
    close((price(h)-price(-h))/(2*h), prediction, "joint IL16-18", 5e-9)



def timed():
    # Allow even the phase on any of three wires, a superset of the port-only reader.
    def site(A, j):
        return tensor(*[A if k == j else I for k in range(3)])

    def control(i, j):
        return site(proj(zero), i) + mul(site(proj(I[:, 1]), i), site(X, j))

    def comm(A, B):
        return np.linalg.norm(mul(A, B)-mul(B, A), ord=2)

    c, s = p**3, 2*a*p
    eta = c/4
    tau = (1+c)*eta/s
    need(eta+tau < c and 3*eta < s and (2+3*c)*eta < 2*c, "IL23-25 margins")
    zed = [site(Z, j) for j in range(3)]
    x0 = site(X, 0)
    H = c*zed[1]-s*site(X, 1)
    K = c*mul(zed[0], zed[1])-s*site(X, 1)
    close(word(site(G, 1), zed[1], site(G.T, 1)), H, "paid first question")
    close(word(control(0, 1), H, control(0, 1)), K, "paid second question")
    gates = [np.eye(8)] + [site(A, j) for A in [G, S] for j in range(3)]
    gates += [control(i, j) for i, j in product(range(3), repeat=2) if i != j]
    count, ruled_out = 0, 0
    for first, second, read in product(gates, gates, zed):
        B = word(first, second, read, dagger(second), dagger(first))
        if comm(B, zed[1]) > 1e-10 and comm(B, x0) > 1e-10:
            if comm(B, zed[0]) > 4*eta:
                close(B, c*zed[0]-s*mul(x0, site(X, 1)), "two X terms violate Z control")
                ruled_out += 1
                continue
            need(min(np.linalg.norm(B-K), np.linalg.norm(B-mul(zed[0], H))) < 1e-10,
                 "IL25 short word classification")
            count += 1
    need(count > 0 and ruled_out > 0, "empty enumeration")
    for left, right, sign in product([-1, 1], repeat=3):
        error = np.linalg.norm(K-sign*(c*left*right*mul(zed[0], zed[1])-s*right*site(X, 1)), 2)
        need((error < 2*c-1e-12) == (left == 1 and right == sign), "absolute bit names")
    # Exact extra wire, invisible on the old handoff.
    e = mul(G, v)
    U = tensor(np.eye(8), e[:, None])
    for B in [*zed, H, K]:
        close(mul(tensor(B, I), U), mul(U, B), "extra wire hidden")
    close(abs(np.vdot(v, e))**2, p, "IL26 change")
    U = sample_unitary(16)[:, :8]
    for j in range(3):
        P = [site(A, j) for A in (I, X, Z, mul(X, Z))]
        U = sum(word(dagger(A), U, tensor(A, I)) for A in P)/4
    close(U, tensor(np.eye(8), U[:2, :1]), "IL22 averaging")
    for _ in range(8):
        e = random_vector(4)
        born = tensor(v, v)
        err = sum(1-norm2(mul(A, e)) for A in (tensor(proj(v), I), tensor(I, proj(v))))
        t = abs(np.vdot(born, e))**2
        need(1-t <= err+1e-12, "IL27 union")
        direction = unit(mul(proj(born), e)-t*e)
        dt = 2*np.vdot(mul(proj(born), e), direction).real
        close(1/(1+(dt/t)**2/4), t, "IL28")


if __name__ == "__main__":
    reciprocal()
    phase_rows()
    timed()
    print("IL: reciprocal NPS2, hidden phase, full differential, short readers and extra memory OK")
