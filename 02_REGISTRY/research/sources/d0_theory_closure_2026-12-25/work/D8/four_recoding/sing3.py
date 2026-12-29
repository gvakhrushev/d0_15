from sing import A, B, C, D, axis_0, J, L, N, S, W, Z, a, b, delta, diag, fac, mix, t, u, v, x, y
from sing2 import Kr, q2

E, F = S.symbols("E F")


def qW():
    s = N + t * delta
    T = C + t * diag(0, 0, E, F)
    w = W - t * D * L
    return (
        A * mix(0, N, W)
        - B * (mix(0, axis_0, W) / u + mix(1, J, W) / v)
        + Kr(Z, W)
        + S.diff(mix(0, s, w, s, T) - mix(1, s, w, s, T), t).subs(t, 0)
    )


def parts(sub={b: a, y: x}):
    Q2 = q2(sub)
    qB = fac(Q2.diff(B).subs(B, 0))
    AA = fac(-qB.subs(A, 0) / qB.diff(A))
    qC = fac(Q2.subs({A: 0, B: 0}))
    qW0 = fac(qW().subs(sub).subs({A: AA, B: 0}))
    return AA, qC, qW0


if __name__ == "__main__":
    AA, qC, Q = parts()
    print("A", AA, "C", qC, "W", Q)
    print("at v=-u,D=0", fac(Q.subs({v: -u, D: 0})))
    DD = fac(-qC.subs(D, 0) / qC.diff(D))
    print("D", DD)
    print("W|D", fac(Q.subs(D, DD)))
