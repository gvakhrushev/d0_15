"""Same-run forbidden outcome on a full reference with an empty bit.
Use all hidden success coordinates, both outside answers and all failures.
"""
import numpy as np

p = (np.sqrt(5)-1)/2
a = np.sqrt(p)
G = np.array([[a, -p], [p, a]])
q0 = p*p+p**4
rng = np.random.default_rng(6182026)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def base():
    u, _, vt = np.linalg.svd(rng.normal(size=(4, 4)))
    T = u@np.diag([.15, .22, .28, .48])@vt
    return np.kron(T, T)


def trial():
    A = base()
    n, m, d = 16, 6, 5
    N = 2**m
    I = np.eye(n)
    F = I-A.T@A
    gain = (a*p)**m*.998**(2*N-2)
    Z = gain*A@sum(np.linalg.matrix_power(F, i) for i in range(N))
    rest = np.linalg.matrix_power(F, N)
    need(np.linalg.norm(Z, 2) < 1, "contraction")
    w = rng.normal(size=d)
    w /= np.linalg.norm(w)
    U = G
    for _ in range(4):
        U = np.kron(U, G)
    v = U[:, 0]
    ideal = w[:, None, None]*Z
    noise = rng.normal(size=ideal.shape)
    noise *= .03/np.linalg.norm(noise)
    worst, detected = 0., 0
    for key, response in (("correct", ideal), ("reversed", -ideal),
                          ("silent", 0*ideal), ("disturbed", ideal+noise),
                          ("near", ideal+.02*noise)):
        need(np.linalg.norm(response.reshape(-1, n), 2) < 1, "marked response")
        Ch = np.zeros((d, 2*n, 2*n))
        Ch[:, :n, :n] = A.T@response+gain*w[:, None, None]*rest
        Ch[:, n:, n:] = gain*w[:, None, None]*I
        state = Ch*v
        ix = np.arange(2*n)
        erase = state[:, ix[:, None], ix[:, None] ^ ix[None, :]]
        unprepared = U.T@erase
        unprepared[:, 0, 0] = 0
        false = p**6*np.sum(unprepared**2)
        err = np.linalg.norm(A.T@(response-ideal))
        bound = np.sqrt(false)/p**3/min(v)*np.sqrt(2)
        need(err < bound+1.e-14, "empty-slot bound")
        if key == "correct":
            need(false < 1.e-27, "same retained answer")
        else:
            need(false > 1.e-17, "undetected false return")
            detected += 1
        # b_test formed independently, r1 and r2 are the fresh last bits.
        for bwork in (.24, .77):
            Q = p*bwork+p*p*q0
            for i in (0, 1):
                qi, ai = (Q, q0) if i else (1-Q, 1-q0)
                wi = bwork if i else 1-bwork
                U1 = 0.
                for test, bit, fail in ((False, wi, 0.), (True, ai, false)):
                    for r1 in (0, 1):
                        for r2 in (0, 1):
                            U1 += (p**(1+test)*bit*p**(2+r1+r2)*
                                   (1 if r1 else fail*r2))
                need(p**2-1.e-14 <= U1/qi <= p+1.e-14, "both last outcomes")
                diff = abs((U1-p**2*qi)/(p**5*ai)-false)
                worst = max(worst, diff)
                need(diff < 8.e-15, "recover same-run marginals")
        print(key, "false event", false, "amplitude bound", bound)
    need(detected == 4, "missing controls")
    print("PASS anchor and final letter, worst absolute recovery error", worst)


if __name__ == "__main__":
    trial()
