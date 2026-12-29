"""C3. Exact rational jets for the energy of conformal Ricci and momentum curl."""

from itertools import product
from sympy.polys.domains import QQ
from sympy.polys.rings import ring


R, x, y, z, t = ring("x,y,z,t", QQ)
axes = (x, y, z)
indices = range(3)
pairs = list(product(indices, repeat=2))
triples = list(product(indices, repeat=3))
origin = (0, 0, 0, 0)


def cut(f, n=3):
    return R.from_dict({a: b for a, b in f.items() if sum(a) <= n and a[-1] <= 1})


def val(f):
    return f.get(origin, QQ.zero)


def power(f, j):
    c = val(f)
    q = (f-c)/c
    return cut(c**j*(1+j*q+j*(j-1)*q**2/2+j*(j-1)*(j-2)*q**3/6))


def mul(*terms):
    v = R.one
    for a in terms:
        v = cut(v*a)
    return v


def eye(i, j):
    return int(i == j)


def diff(f, i):
    return f.diff(axes[i])


def gradient(f):
    return [diff(f, i) for i in indices]


def connection(g, gi):
    return {(a, i, j): sum(mul(gi[a, b], diff(g[b, j], i)+diff(g[b, i], j)-diff(g[i, j], b))
                           for b in indices)/2 for a, i, j in triples}


def ricci(G):
    return {(i, j): sum(diff(G[a, i, j], a)-diff(G[a, a, i], j)
                         +sum(mul(G[a, a, b], G[b, i, j])-mul(G[a, j, b], G[b, i, a])
                              for b in indices) for a in indices)
            for i, j in pairs}


def hess(G, f):
    return {(i, j): diff(diff(f, i), j)-sum(mul(G[a, i, j], diff(f, a)) for a in indices)
            for i, j in pairs}


def curl(G, A):
    return {(a, i, j): diff(A[i, j], a)-diff(A[a, j], i)
            -sum(mul(G[k, a, j], A[i, k])-mul(G[k, i, j], A[a, k]) for k in indices)
            for a, i, j in triples}


def case(sign, stationary, flat):
    # q_0=psi^4 I. An exactly transverse trace-free polynomial for the flat metric.
    psi = R.one if flat else 1+x-2*y+z+3*x*z-y*y+z**3
    X = 1+3*x+2*x**2
    Y = -2+2*y+y**2
    Z = 2-z+5*z**2
    T = [[Y-Z, Z, Y], [Z, Z-X, X], [Y, X, X-Y]]
    assert all(sum(diff(T[i][j], i) for i in indices) == 0 for j in indices)
    f = 2+x+y+z-x*z+z*z+3*x*y*z
    N = 3+2*x-3*y+z+x*z+x*y+2*y*y-3*z**3
    u = R.zero if stationary else 2-y+3*x-2*x*x+4*y*z
    # Assemble the instantaneous variation in the original physical metric.
    g = {(i, j): eye(i, j)*power(psi*f, 4) for i, j in pairs}
    gi = {(i, j): eye(i, j)*power(psi*f, -4) for i, j in pairs}
    K = {(i, j): sign*mul(power(psi*f, -2), T[i][j]) for i, j in pairs}
    G = connection(g, gi)
    H, Ric = hess(G, N), ricci(G)
    Kdot = {(i, j): cut(H[i, j]-N*Ric[i, j]+2*N*sum(mul(gi[a, a], K[i, a], K[a, j])
                                                      for a in indices), 2)
            for i, j in pairs}
    # Directly reassemble q, A using the varied f, g, K. No curl evolution is used.
    F = cut(f*(1+t*u))
    q = {(i, j): mul(power(F, -4), g[i, j]+2*t*N*K[i, j]) for i, j in pairs}
    h = {ij: q[ij].diff(t) for ij in pairs}
    qi = {ij: cut(eye(*ij)*power(psi, -4)-t*power(psi, -8)*h[ij]) for ij in pairs}
    A = {ij: mul(power(F, 2), K[ij]+t*Kdot[ij]) for ij in pairs}
    Gq = connection(q, qi)
    P = ricci(Gq)
    C = curl(Gq, A)
    assert all(val(sum(C[a, i, i] for i in indices)) == 0 for a in indices)
    def inner(W, keys):
        # One derivative in t, with all inverse metrics varied independently.
        out = R.zero
        for key in keys:
            out += cut(W[key], 1)**2
            for l, i in enumerate(key):
                for j in indices:
                    other = key[:l]+(j,)+key[l+1:]
                    out += t*val(qi[i, j].diff(t))*val(W[key])*val(W[other])
        return cut(out, 1)
    dvol = R.one+t*sum(h[i, i] for i in indices)/2
    energy = power(F, -2)*inner(P, pairs)+power(F, -10)*inner(C, triples)/2
    dt = val((energy*dvol).diff(t))
    w = mul(N, power(f, -8))
    current = [2*w*sum(P[i, j]*C[a, i, j] for i, j in pairs) for a in indices]
    div = sum(val(diff(mul(power(psi, -6), current[a]), a)) for a in indices)
    # Separately form the right side of the balance.
    v, L = mul(N, power(f, -6)), mul(N, f)
    Hv, Hu = hess(Gq, v), hess(Gq, u)
    trv = sum(Hv[i, i] for i in indices)
    tru = sum(Hu[i, i] for i in indices)
    S = {(i, j): sum(Hv[i, k]*A[k, j]+Hv[j, k]*A[k, i] for k in indices)
          -trv*A[i, j]+2*(Hu[i, j]+eye(i, j)*tru) for i, j in pairs}
    df, dL, du = gradient(f), gradient(L), gradient(u)
    W = {(i, j): cut(-4*(df[i]*dL[j]+df[j]*dL[i])
         +2*mul(v, power(psi, -4), sum(A[i, k]*A[k, j] for k in indices)), 1)
         for i, j in pairs}
    V0 = curl(Gq, W)
    # Compute the connection correction by covariant spatial derivatives of h/2.
    def d(a, i, j):
        return (val(diff(h[i, j], a))-sum(val(Gq[k, a, i])*val(h[k, j])
                 +val(Gq[k, a, j])*val(h[i, k]) for k in indices))/2
    DG = {(k, a, i): d(a, i, k)+d(i, a, k)-d(k, a, i) for k, a, i in triples}
    V = {(a, i, j): val(V0[a, i, j]+2*du[a]*A[i, j]-2*du[i]*A[a, j])
         +sum(DG[k, i, j]*val(A[a, k])-DG[k, a, j]*val(A[i, k]) for k in indices)
         for a, i, j in triples}
    dn = -3*sum(val(current[i])*val(diff(N, i)) for i in indices)/val(N)
    PA = sum(val(P[key])*val(A[key]) for key in pairs)
    P2A = sum(val(P[i, j])*val(P[j, k])*val(A[k, i]) for i, j, k in triples)
    growth = val(v)/val(f)**2*(2*P2A-3*sum(val(P[i, i]) for i in indices)*PA)
    source = 2*sum(val(P[key])*val(S[key]) for key in pairs)/val(f)**2
    source += sum(val(C[key])*V[key] for key in triples)/val(f)**10
    print(f"sign={sign:+d} fixed={int(stationary)} flat={int(flat)}",
          " direct", dt+div, " balance", dn+growth+source, " lapse", dn, " algebraic", growth)
    assert dt+div == dn+growth+source
    assert source != 0 and (flat or dn != 0 and growth != 0)



def check_split():
    import sympy as sp
    def tf(p):
        a, b, c, d, e = sp.symbols(p+"0:5")
        return sp.Matrix([[a, b, c], [b, d, e], [c, e, -a-d]])
    A, H = tf("a"), tf("h")
    def C(a, i, j):
        return sum(sp.LeviCivita(a, i, k)*H[k, j] for k in indices)
    def D(a, i, j):
        return (C(a, i, j)+C(a, j, i))/3
    def L(k, i, j):
        return D(i, j, k)+D(j, i, k)-D(k, i, j)
    def d(a, i, j):
        return sum(D(a, i, k)*A[k, j]+A[i, k]*D(a, k, j) for k in indices)
    def G(a, i, j):
        return sum(L(k, i, j)*A[a, k]-L(k, a, j)*A[i, k] for k in indices)
    v = sum(C(a, i, j)*(2*d(a, i, j)-2*d(i, a, j)+G(a, i, j)) for a, i, j in triples)
    assert sp.expand(v-8*(A*H*H).trace()) == 0
    assert sp.expand((H**4).trace()-(H**2).trace()**2/2) == 0
    print("full STF matrices   curl coefficient 8   trace fourth power factor 1/2")


if __name__ == "__main__":
    check_split()
    for args in ((1, False, False), (-1, False, False), (1, True, False), (-1, False, True)):
        case(*args)
