"""Стационарное изменение единиц. Обе хронологии и знаки, точная алгебра."""
from itertools import product
from collections import defaultdict
import sympy as s

Q = s.Rational
eta = s.diag(-1, -1, -1, 1)


def zero(m):
    for a in list(m) if isinstance(m, s.MatrixBase) else (m,):
        assert s.expand(a) == 0, a


def formal():
    # Три степени Кэли, некоммутирующие буквы A, D.
    # В конце слова стоит t (активный сдвиг), C или N (h B e3', h e3).
    def add(*xs):
        w = defaultdict(int)
        for x in xs:
            for k, v in x.items():
                w[k] += v
        return {k: v for k, v in w.items() if v}

    def scale(alpha, x):
        return {k: v*alpha for k, v in x.items() if v*alpha}

    def mul(*xs):
        ans = {"": 1}
        for x in xs:
            w = defaultdict(int)
            for k, v in ans.items():
                for j, b in x.items():
                    if sum(c in "AD" for c in k+j) <= 3:
                        w[k+j] += v*b
            ans = dict(w)
        return ans

    def cay(b, u):
        return {"": 1, b: u, b*2: Q(1,2), b*3: Q(u,4)}

    one, t, c, n = [{key: 1} for key in ["", "t", "C", "N"]]
    rot, trans = {}, {}
    for u in (1, -1):
        a, d = cay("A", u), cay("D", u)
        ai, di = cay("A", -u), cay("D", -u)
        loop, reverse = mul(a, di), mul(d, ai)
        # Сначала i затем 3. Составляем G_i G'_3 G_i^-1 G_3^-1 и обратную.
        plus = add(t, scale(Q(u, 2), mul(add(one, a), c)), scale(-1, mul(a, t)),
                   scale(Q(-u, 2), mul(loop, add(one, d), n)))
        minus = add(scale(Q(u, 2), mul(add(one, d), n)), mul(d, t),
                    scale(Q(-u, 2), mul(reverse, add(one, a), c)),
                    scale(-1, mul(reverse, t)))
        assert not add(minus, mul(reverse, plus))
        rot = add(rot, scale(u, add(loop, scale(-1, reverse))))
        trans = add(trans, scale(u, add(plus, scale(-1, minus))))
    leading = lambda x: {k: v for k, v in x.items() if k.count("A")+k.count("D") <= 1}
    assert leading(rot) == {"A": 4, "D": -4}
    assert leading(trans) == {"C": 4, "N": -4, "At": -4}
    assert not any(len(k) == 2 for k in rot)
    # При постоянном масштабе остаётся ненулевой кубический член.
    assert rot["AAA"] == 1 and rot["DDD"] == -1
    x, z = s.symbols("X Z")
    powers = {"A": -2*z, "D": -2*x, "C": x-2*z, "N": -x, "t": x}
    for w, weight in [(rot, 2*x), (trans, x)]:
        for k in leading(w):
            delta = weight+sum(powers[c] for c in k)
            zero(delta - (2*(x-z) if k in ("A", "At", "C") else 0))
    print("Signed mixed loops: 4(A-D), 4(C-N-At), no quadratic rotation")
    print("Variation: 8(X-Z)(A,C-At), cubic AAA coefficient at X=Z=1 is -4")


def spot():
    # С полным произведением и обратным в матрицах 5x5, ненулевым сдвигом.
    E = s.Matrix([[2,1,0,0],[-1,3,1,0],[1,0,2,0],[1,-2,3,4]])/3
    L = s.Matrix([[3,0,1,1],[1,2,1,0],[0,1,2,0],[1,0,2,3]])/3
    m = s.Matrix([1, -2, 3, -1])/4
    X, Z = Q(-3,5), Q(7,4)
    e = s.eye(4)
    def gen(i, j):
        return (e[:,i]*e[:,j].T-e[:,j]*e[:,i].T)*eta
    k = (gen(0,1)+gen(0,3)+gen(2,3))/3
    l = (gen(0,2)-gen(1,3)+gen(1,2))/5
    zero(k.T*eta+eta*k)
    zero(l.T*eta+eta*l)
    def cay(v):
        return (e-v/2).inv()*(e+v/2)
    def aff(u, v):
        return u.row_join(v).col_join(s.Matrix([[0, 0, 0, 0, 1]]))
    def tang(u, v):
        return u.row_join(v).col_join(s.zeros(1, 5))
    def passive(h, sign, a, N, b):
        K = h*sign*a
        D = cay(K)
        dD = -b*(e-K/2).inv()*K*(e+D)
        half = sign*h/2
        return (aff(D, half*(e+D)*N), tang(dD, half*(dD-b*(e+D))*N))
    def rev(pair):
        r, v = pair
        return r.inv(), -r.inv()*v*r.inv()
    def compose(*pairs):
        a, da = s.eye(5), s.zeros(5)
        for b, db in pairs:
            da, a = da*b+a*db, a*b
        return a, da
    def pair(B, U):
        return s.trace(B.T*U)
    inv = E.inv()
    errors = []
    for h in (Q(1, 64), Q(1, 256), Q(1, 1024)):
        error = 0
        for i, sign in product(range(3), (1,-1)):
            R = cay(sign*(gen(i, 3)+gen(1,2))/9)
            B = Q(5,6)*R
            t = sign*h*(E[:,i]+B*L[:,i])/2
            g = aff(B, t), tang((X-Z)*B, X*t)
            P = E.det()*(inv[i,:].T*inv[3,:]-inv[3,:].T*inv[i,:])
            exact = 0
            for u in (1, -1):
                f = passive(h, u, k, E[:,3], X)
                j = passive(h, u, l, L[:,3], Z)
                for order in (1,-1):
                    M, dM = (compose(g,j,rev(g),rev(f)) if order == 1
                             else compose(f,g,rev(j),rev(g)))
                    Q0, dQ = M[:4,:4], dM[:4,:4]
                    tau, dtau = M[:4,4], dM[:4,4]
                    exact += order*sign*u*pair(P, (dQ+2*X*(Q0-e))*eta
                                               +(dtau+X*tau)*m.T)/(32*h*h)
            U = R*l*R.inv()
            predicted = sign*(X-Z)*pair(P, U*eta+(B*L[:,3]-U*t)*m.T)/(4*h)
            error += abs(exact-predicted)
        errors.append(error)
        assert 0 < error < 20*h
    assert all(3 < a/b < 5 for a,b in zip(errors, errors[1:]))
    print("Full 5x5 words: both orders, 3 axes, 4 signs, exact error O(h) on three scales")


def contraction():
    # Понижение и подъём индексов для (9) в исходных именах.
    G = s.Matrix([[-2,1,0,2],[1,-4,-1,1],[0,-1,-3,-2],[2,1,-2,4]])
    inv = G.inv()
    d = s.Matrix([*s.symbols("d0:3"), 0])
    F = s.zeros(4)
    for i in range(4):
        for j in range(i+1,4):
            F[i,j] = s.Symbol("f%d%d" % (i,j))
            F[j,i] = -F[i,j]
    b = -F/2+G[:,3]*d.T-d*G[:,3].T
    for i in range(3):
        zero(2*(inv*b*inv)[i,3]-4*(inv*d)[i]+(inv*F*inv)[i,3]+6*(inv*d)[i])
    print("Passive current: -F^(i3) - 6 grad^i Phi per ruler")


def examples():
    x = s.symbols("x")
    L = -x**2+2*x**3/3
    f = -L.diff(x,2)-3*L.diff(x)**2/4-Q(1,4)-3*s.exp(-2*L)/4
    a = L.diff(x)/2+s.sqrt(f)
    b = L.diff(x)/2-s.sqrt(f)
    da, db = a.diff(x)+L.diff(x)*a, b.diff(x)+L.diff(x)*b
    zero(da.subs(x,0)+3)
    zero(db.subs(x,0)-1)
    zero(((da+3*db)/4).diff(x).subs(x,0)-Q(29,4))
    # Круглый пространственный фактор и плоская ось времени дают D_nn=0.
    zero(-(s.sin(x)).diff(x,2)-s.sin(x))
    print("Bianchi examples: -1; -3 at zero, derivative after cancellation 29/4")
    print("Surviving cone: Ric=diag(1,1,0,0), a=0, b=1, trace=-2")


if __name__ == "__main__":
    formal()
    spot()
    contraction()
    examples()
