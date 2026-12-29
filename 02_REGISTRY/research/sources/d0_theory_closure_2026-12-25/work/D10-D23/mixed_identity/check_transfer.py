"""Точные тождества двух уровней, нулевых моментов и смешанного примера."""

from functools import lru_cache
from itertools import product

from sympy import Matrix, Rational as Q, expand, eye, symbols, zeros

from check import CYC, D, field, shift, trapezoid


def axial(p):
    return Matrix([[0, p[2], -p[1]], [-p[2], 0, p[0]], [p[1], -p[0], 0]])


def zero(x):
    if isinstance(x, Matrix):
        for value in x:
            zero(value)
    else:
        assert expand(x) == 0, x


def first_variation():
    # Один нормированный базис. Оставляем произвольный фоновый сдвиг.
    a = Matrix(3, 3, symbols("a0:9"))
    alpha, phi = symbols("alpha phi")
    tau, dt = (Matrix(symbols(name+"0:3")) for name in ("t", "v"))
    beta, gamma = phi-alpha, phi+alpha
    x = Matrix(symbols("x0:3"))  # chi
    s = Matrix(symbols("s0:3"))  # неразделённый центральный символ
    mh, mt = symbols("mh mt")
    j0 = a.trace() + phi - 3*alpha

    def level(d, c, m):
        w, b = a+beta*eye(3), (a.trace()-2*alpha)*eye(3)-a.T
        yy = -gamma*d
        aa, rr, pp = (zeros(3, 1) for _ in range(3))
        for i, j, k in CYC:
            curl = d[i]*a[:, j] - d[j]*a[:, i]
            f = d[i]*c[j]*w[:, j]-d[j]*c[i]*w[:, i]
            yy += eye(3)[:, k].cross(f)
            aa[i] += m*curl[j]
            aa[j] -= m*curl[i]
            pp += m*d[i]*(dt[j]*eye(3)[:, k] - dt[k]*eye(3)[:, j]
                          + tau[j]*a[:, k] - tau[k]*a[:, j])
            pp += m*tau[k]*curl
        bb = b*d
        rr = (aa-m*bb)/2
        ll = yy+c.multiply_elementwise(bb)+rr
        q = -sum(c[j]*(a[j, j]+beta) for j in range(3))-gamma+m*alpha
        zero(pp-m*d.cross(dt))
        zero(rr-m*d*alpha)
        zero(ll-Matrix([d[i]*(c[i]*j0+q) for i in range(3)]))
        zero(d.dot(pp))
        zero(d.cross(rr))
        return ll

    # На дочернем шаге t=1 физическая центральная разность равна s.
    # На родительском шаге h=2 она равна chi*s.
    ds = x.multiply_elementwise(s)
    lt = level(s, (Matrix.ones(3, 1)+x)/2, mt)
    lh = level(ds, x.multiply_elementwise(x), mh)
    for i, j, k in CYC:
        fine = s[i]*lt[j]-s[j]*lt[i]
        coarse = 2*(ds[i]*lh[j]-ds[j]*lh[i])
        zero(coarse-4*x[i]*x[j]*(x[i]+x[j])*fine)
    print("First variation: 9+3+2 arbitrary components, all three defects zero")
    print("Doubling: all three pairs, exact polynomial identity including pi")


def moments():
    # Ненулевой сдвиг. Независимые формальные вращения и пассивные поля.
    s = Matrix([[2, 1, -1], [1, 3, 1], [0, -1, 2]])/3
    rho = Q(5, 4)
    sigma = Matrix([1, -2, 3])/7
    tau = sigma/rho
    e = s.row_join(zeros(3, 1)).col_join(sigma.T.row_join(Matrix([rho])))
    eta = (-eye(3)).row_join(zeros(3, 1)).col_join(zeros(1, 3).row_join(Matrix([1])))
    p, q, zeta = [Matrix(symbols(name+"0:3")) for name in ("p", "q", "z")]
    y = zeta.col_join(Matrix([0]))
    v = e.T*eta*y/4
    t = rho*axial(p).row_join(q).col_join((-q.T).row_join(Matrix([0])))*eta
    omega = []
    for i in range(3):
        boost = (t*e[:, i])[:3, :]/rho
        rot = axial(Matrix(symbols("w"+str(i)+"_0:3")))
        omega.append(rot.row_join(boost).col_join(boost.T.row_join(Matrix([0]))))
    omega.append(t)
    torsion = lambda i, j: (-omega[i]*e[:, j] + omega[j]*e[:, i]
                            -v[i]*e[:, j]+v[j]*e[:, i])
    # Стационарная струя с фиксированным направлением времени.
    de = [Matrix.hstack(*(torsion(i, j)/2 for j in range(3)), torsion(i, 3))
          for i in range(3)]
    ds = [a[:3, :3] for a in de]
    dr = [a[3, 3] for a in de]
    dt = [(de[i][3, :3].T-tau*dr[i])/rho for i in range(3)]
    u = rho*s
    du = [ds[i]*rho+dr[i]*s for i in range(3)]
    dw = [v[i]-dr[i]/rho for i in range(3)]  # d log w
    dp = [v[i]+dr[i]/rho for i in range(3)]  # d log p
    cf = u.adjugate().T
    yy = -Matrix(dp)
    aa, bb, pp = (zeros(3, 1) for _ in range(3))
    for i, j, k in CYC:
        zero(de[i][:3, 3])
        curl = du[i][:, j]-du[j][:, i]
        f = curl+dw[i]*u[:, j]-dw[j]*u[:, i]
        yy += cf.inv()*u[:, k].cross(f)
        aa[i] += (u.inv()*curl)[j]
        aa[j] -= (u.inv()*curl)[i]
        bb += rho**2*cf.inv()*(ds[i][:, j].cross(s[:, k])
                               +s[:, j].cross(ds[i][:, k]))
        pp += u.inv()*(dt[i][j]*u[:, k]-dt[i][k]*u[:, j]
                       +tau[j]*du[i][:, k]-tau[k]*du[i][:, j]+tau[k]*curl)
    rr = (aa-bb)/2
    zero(rr-s.T*(q+zeta/4))
    zero(pp+2*s.det()/rho*s.inv()*p)
    zero(yy+bb+rr+3*v[:3, :])
    print("Stationary jet: arbitrary p, q, zeta and 9 spins, nonzero shift")
    print("Outputs: -2 det(S) S^-1 p / rho, S^t(q+zeta/4), -3v")


def aliases():
    for signs in product((-1, 1), repeat=3):
        for i, j, k in CYC:
            value = 4*signs[i]*signs[j]*(signs[i]+signs[j])
            assert abs(value) <= 8
            if signs == (1, 1, 1):
                assert value/2 == 4
    print("Eight branches: low curl coefficient 4, storage coefficient 1")


def witness():
    # §3 RESULT при h=1. Угловые группы равны нулю.
    al, be = Q(1, 4), Q(1, 8)
    u = [field(j, al, be) for j in range(2)]

    @lru_cache(None)
    def ll(q, level):
        f = trapezoid(u[level], q, 0, 1)*2**level
        return (u[level](q).inv()*f)[0]

    def chi(f, q, i):
        return (f(shift(q, i, 1))+f(shift(q, i, -1)))/2

    def component(q, level):
        return D(lambda p: ll(p, level), q, 2)

    x = (2, 1, 0)
    fine = lambda q: component(q, 1)
    first = lambda q: chi(fine, q, 2)+chi(fine, q, 1)
    coarse = component(x, 0)
    transferred = 4*chi(lambda q: chi(first, q, 1), tuple(2*v for v in x), 2)
    assert coarse == al*be/32 and transferred == 0
    print("Finite witness E_21 at (2,1,0):", coarse, "minus", transferred)


if __name__ == "__main__":
    first_variation()
    moments()
    aliases()
    witness()
