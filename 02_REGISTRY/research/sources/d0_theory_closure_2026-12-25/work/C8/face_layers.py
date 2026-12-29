"""C8: six diagonals in the three active coordinates, all four links free."""
from itertools import product

import numpy as np
import sympy as sp

from boost_wave import (Data, I, ETA, a, b, c, d, g, T, primitive, rough, wedge,
                        rows, J12, J13, J23)
from check import EYE, PAIRS, SKEW, symbol, wedge as sk
from corner_drift import wave

# Replace x0 by x0+x2 in the spatial coordinates. Preserve the base metric.
change = np.eye(3)
change[0, 2] = 1.
inv = np.linalg.inv(change)
spatial = inv.T@(np.outer(T, T)-g)[:3, :3]@inv
tri = np.linalg.cholesky(spatial[::-1, ::-1])[::-1, ::-1].T
U, V, Z = np.hstack([tri@change, np.zeros((3, 1))])
spin = wedge(a, d)
S = I+2*np.outer(ETA@a, a)


class Diagonal(Data):
    def __init__(self, i, amp=1):
        super().__init__(i)
        self.amp = amp

    def inputs(self, x):
        s = x[..., 0]+x[..., 2]
        q = np.sqrt(2)*U[0]*primitive(s, self.i)
        return rough(s, self.i), np.cos(q), np.sqrt(2)*np.sin(q), s

    def e(self, x):
        w, f, z, _ = self.inputs(x)
        return (w[..., None, None]*np.outer(b, U)+f[..., None, None]*np.outer(d, V)
                +np.outer(a, Z)+z[..., None, None]*np.outer(a, V)+np.outer(c, T))

    def value(self, s):
        return self.amp*wave(np.rint(s/self.h).astype(np.int64), self.i)

    def y(self, x, sector):
        return (-2*self.value(x[..., 0]+x[..., 2]))[..., None]*a

    def K(self, x, r, sector):
        p = x-self.h*I[r]/2
        w, f, _, s = self.inputs(p)
        bg = (-Z[r][..., None, None]*J12-(f*V[r])[..., None, None]*J13
              +(w*U[r])[..., None, None]*J23)
        extra = (self.value(s)*f*V[1]*(r == 1))[..., None, None]*spin
        return self.h*(bg+extra)


def physical():
    assert np.allclose(Diagonal(1).e(np.zeros(4)).T@ETA@Diagonal(1).e(np.zeros(4)), g)
    assert np.trace(S) == 2.
    print(" i    store/h^(4/3)       angle          y")
    for i in (10, 12, 14):
        model, fine = Diagonal(i), Diagonal(i+1)
        h = model.h
        x = np.zeros((49, 4))
        x[:, 0], x[:, 2] = np.arange(-24, 25)*h, 1./32
        assert np.max(abs(model.e(x)-fine.e(x))) < 1.e-12
        assert np.max(abs(model.y(x, 0)-fine.y(x, 0))) < 1.e-12
        invE = np.linalg.inv(model.e(x))
        W = invE@spin@ETA@invE.swapaxes(-1, -2)
        _, f, _, s = model.inputs(x)
        W *= (f*V[1])[:, None, None]
        metrics = model.e(x).swapaxes(-1, -2)@ETA@model.e(x)
        assert np.max(abs((W@metrics)[:, :, 3])) < 1.e-12
        assert np.max(abs(W@(I[0]+I[2]))) < 1.e-12
        assert np.max(abs(model.e(x)@W[:, :, 1:2]-a[:, None])) < 1.e-12
        diff = 0.
        for r in range(4):
            def turn(M, x0):
                K = M.K(x0+M.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            L = turn(fine, x)@turn(fine, x+h*I[r]/2)
            diff = max(diff, np.max(abs(L-turn(model, x)))/h**(4/3))
        full = rows(model, x)
        ang, y = np.max(abs(full[4])), np.max(abs(full[6]))
        print(f"{i:2}    {diff:12.8f}    {ang:12.7f}  {y:11.7f}")
        assert min(ang, y) > .01 and diff < 4.


class Frozen(Diagonal):
    def e(self, x):
        return np.broadcast_to(Diagonal.e(self, np.zeros(4)), x.shape[:-1]+(4, 4))

    def K(self, x, r, sector):
        p = x-self.h*I[r]/2
        return (self.h*V[1]*(r == 1)*self.value(p[..., 0]+p[..., 2]))[..., None, None]*spin


def cyclic():
    print(" i   nodes    mean sq     lag one      trace      error")
    for i in [9, 10, 12]:
        n = np.arange(1 << (i-4))
        x = np.outer(n, I[0])*2.**-i
        M = Frozen(i)
        q = M.value(x[:, 0])
        assert np.max(abs(q-M.value(x[:, 0]+1./16))) < 1.e-12
        q2, q1 = np.mean(q*q), np.mean(q*np.roll(q, 1))
        E = M.e(x[0])
        m = np.linalg.inv(E)@a
        n1 = E@(q1*m+(q2-q1)*m[3]*I[3])
        coeff = np.outer(ETA@a, n1)+np.outer(ETA@n1, a)-(a@ETA@n1)*I
        calc = (rows(M, x)[3]+rows(Frozen(i, -1), x)[3]).mean(axis=0)/2
        diff = np.max(abs(calc-coeff))
        print(f"{i:2}  {len(n):5}    {q2:.6f}   {q1:.6f}   {np.trace(calc):.6f}   {diff:.9f}")
        assert diff < 30*M.h**2

def symbolic():
    # Columns of C2 after imposing the first block at k=(q,0,q).
    t, x = sp.symbols("t x")
    e = EYE
    metric = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % tuple(sorted([i, j]))))
    u, v, w, lam = metric[:, 3]
    diff, B = u-w, metric[1, 1]
    L, R = metric[0, 1]-metric[1, 2], metric[0, 0]+metric[2, 2]-2*metric[0, 2]
    base = [e[:, 2]-e[:, 0], e[:, 1], e[:, 3]]
    forms = [sk(base[i], base[j]) for i, j in [(0, 1), (0, 2), (1, 2)]]
    vv = sp.symbols("A B1 C P Q R2 D E F")
    A, B1, C, P, Q, R2, D, E, F = vv
    W = [sp.zeros(4)]+[sum((vv[3*i+j]*s for j, s in enumerate(forms)), sp.zeros(4))
                       for i in range(3)]
    m = W[1][:, 1]+W[2][:, 2]+W[3][:, 3]
    z = -2*sp.diag(1+t*t, 1, 1+t*t, 1)*m
    H = symbol(metric, [t, 0, t, 0])
    Y = sp.Matrix([0]+[s[j, k] for s in W for j, k in PAIRS]).col_join(z)
    y = H*Y

    def zero(mat):
        assert not any(sp.Matrix(mat).applyfunc(sp.cancel))

    zero(y[:17, :])
    ids = [17+6*i+PAIRS.index((j, 3)) for i, j in product(range(3), repeat=2)]
    M = (-y[ids, :]/2).col_join(y[44:, :]).applyfunc(sp.cancel)
    row = M.applyfunc(lambda y: sp.cancel(y.subs(t**2, (1-x)/(1+x))))
    zero(row.subs(x, (1-t*t)/(1+t*t))-M)
    h0, h1, h2 = row[2], row[3], -row[0]
    J, T0, s = v*P+lam*Q, diff*E+L*D, A+E
    k = (x-1)/(x+1)
    checks = sp.Matrix([
        row[1], row[3]-row[5], row[4]+h0+h2, row[9]+h0+h2, h0, h1, h2])
    expect = sp.Matrix([
        v*(A-E)+lam*B1-B*D,
        x*diff*P+lam*R2+R*D-diff*(x-2)*F,
        J-2*diff*A-diff*(x-3)/(1+x)*s-lam*C+2*L*D+v*F,
        2*J+2*diff*A/(1+x)+lam*C+x*L*D+diff*(x*x+x+2)*E/(x+1)-v*F,
        J+(u+2*w)*k*s-w*E-metric[1, 2]*D,
        (metric[0, 0]-metric[0, 2])*D-u*(x-2)*F+u*(x-1)*P,
        -(2*u+w)*k*s+metric[0, 1]*D+u*E])
    zero(checks-expect)
    zero([row[6]+row[0], row[7]+row[1], row[8]+row[2]])
    zero([expect[3]-2*expect[2]-3*(lam*C+2*x*diff*s/(1+x)-(4-x)*T0/3-v*F),
          expect[3]+expect[2]-3*(J-diff*k*s+(x+2)*T0/3)])
    print("Three independent rotations, arbitrary metric: C2 and the passive reading.")

    # Remaining transverse mode at an arbitrary interior frequency, Eq. (1937).
    transverse = {B1: -2*v*A/lam, C: -2*diff*A/lam, P: 0, Q: 0, R2: 0,
                  D: 0, E: -A, F: 0}
    zero(checks[:3, :].subs(transverse))
    zero([checks[3].subs(transverse)+(x+2)*diff*A])
    zz = sp.Symbol("z")
    p0, p1, p2 = sp.symbols("s0 s1 s2")
    # p0=p1+p2 and p1/(1+z)+p2/(1-z)=p0/(2*z**2).
    sol = sp.solve([p0-p1-p2, p1/(1+zz)+p2/(1-zz)-p0/(2*zz**2)], [p1, p2])
    for t0, lhs in [(u+2*w, 3*u+7*w), (2*u+w, 7*u+3*w)]:
        l0 = w if t0 == u+2*w else u
        coeff = t0*k-l0
        loss = zz*(coeff.subs(x, zz)*sol[p1]-coeff.subs(x, -zz)*sol[p2])
        zero([loss-coeff.subs(x, 2*zz**2-1)*p0-lhs*(1-zz**2)*p0/(2*zz**2)])
    print("At interior angles the y3 residual on the transverse mode is -(x+2)*U*A.")

    # Simultaneous addition on the two longitudinal edges is a free change.
    for Z0 in SKEW:
        Q0 = sp.zeros(4)
        vec = sp.Matrix([0]+[s[j, l] for s in [Z0, Q0, Z0, Q0] for j, l in PAIRS]+[0]*4)
        action = H*vec
        zero(action[:17, :])
        alpha = (Z0*metric)[:3, 3]
        col = e[:3, 0]+e[:3, 2]
        free = sp.Matrix(list(col.dot(alpha)*sp.eye(3)-alpha*col.T))
        zero(-action[ids, :]/2-free)
        zero([action[44]-col.dot(alpha)])

    # The spin survives without the reading in direction 3.
    child = {A: 1, B1: -v/lam, C: -diff/lam, P: 0, Q: 2*diff*k/lam,
             R2: 0, D: 0, E: 0, F: 0}
    zero(checks[:3, :].subs(child))
    zero([checks[3].subs(child)-3*diff*k, h0.subs(child)-3*u*k,
          h1.subs(child), h2.subs(child)+(2*u+w)*k])
    y = sp.Symbol("y")
    share = (y+1)**2*(y**3+y**2-2*y+1)/(2*y**3*(1+y*y))
    zero([k.subs(x, 2*y**2-1)-y*(share*k.subs(x, y)-(1-share)*k.subs(x, -y))])
    assert 1-share.subs(y, sp.Rational(1, 2)) == -sp.Rational(17, 10)
    print("Negative control without y3. Residual at cos=0:", sp.factor(checks[3].subs(child).subs(x, 0)))

    # Project with the actual child coefficients, no division at a parent pi.
    test = sp.Matrix([[-7, 3, 2, 1], [3, -6, 1, 2], [2, 1, -8, 3], [1, 2, 3, 5]])
    coeff = checks[:4, :].col_join(sp.Matrix([h0, h1, h2]))
    mat = coeff.jacobian(vv).subs(dict(zip(metric, test)))
    r0 = sp.sqrt(2)/2
    root = mat.subs(x, 0)
    even = sp.diag(1, 1, 1, r0, r0, r0, 1, 1, 1)
    odd = sp.diag(1, 1, 1, -r0, -r0, -r0, 1, 1, 1)
    relation = root*even-sp.diag(0, 0, 0, 0, r0, r0, r0)*mat.subs(x, r0)
    other = root*odd+sp.diag(0, 0, 0, 0, r0, r0, r0)*mat.subs(x, -r0)
    child0 = mat[:4, :].subs(x, r0)
    child1 = mat[:4, :].subs(x, -r0)
    Y = relation.row_join(other).col_join(child0.row_join(child1))
    Y = Y.col_join((r0*child0).row_join(-r0*child1))
    req = sp.Matrix([s, T0, lam*B1-2*v*E-B*D, lam*C-v*F])
    proj = req.jacobian(vv).subs(dict(zip(metric, test)))
    # Write the conjugate pair as their mean and their difference divided by sqrt(2).
    def rational(mat):
        left, right = mat[:, :9], mat[:, 9:]
        return (left+right).row_join((left-right)*r0).applyfunc(lambda y: sp.radsimp(y).expand())
    T1 = rational(Y)
    assert all(q.is_Rational for q in T1)
    assert T1.rank() == T1.col_join(rational(proj*even.row_join(odd))).rank()
    K = sp.Matrix.hstack(*T1.nullspace())
    result = rational(even.row_join(odd))*K
    assert result[[0, 1, 2, 6, 7, 8], :].rank() == 2
    print("Exact two-child projection on X1 and X3: rank two.")
    return test


def aggregate(metric):
    e, columns = EYE, []
    shift = metric[:3, 3]
    for t in range(3):
        j, k = [i for i in range(3) if i != t]
        ht, lam, v = e[:, t], metric[3, 3], metric[t, 3]
        h3, B = e[:, 3], metric[t, t]
        ids = [j, k]
        D = sp.zeros(4, 1)
        D[j], D[k] = metric[ids, ids].adjugate()*shift[ids, :]
        assert metric[ids, ids].det() != 0
        E = sp.zeros(4, 1)
        for sign in (1, -1):
            h = sign*e[:, k]-e[:, j]
            U = metric[j, 3]-sign*metric[k, 3]
            L = metric[j, t]-sign*metric[k, t]
            R = metric[j, j]-2*sign*metric[j, k]+metric[k, k]
            assert U and R and U*(sign*metric[j, k]-metric[k, k])-sign*metric[k, 3]*R
            E -= D.dot(h)*L/(2*U)*h
        for d0, p, z in [(D, E, 0), (sp.zeros(4, 1), sp.zeros(4, 1), 1)]:
            X = -sk(p, ht)+sk(2*v*p+B*d0+v*z*ht, h3)/lam
            W = sk(d0, ht)+sk(p+z*ht, h3)
            N = (X*metric)[:3, 3]*ht[:3, :].T-(W*metric)[:3, :3]
            assert N[:, t] == sp.zeros(3, 1)
            assert N[t, j]*shift[k]-N[t, k]*shift[j] == 0
            columns.append(sp.Matrix(list(N-sp.trace(N)*sp.eye(3)/3)))
    C = sp.Matrix.hstack(*columns)
    det = C[[1, 2, 3, 5, 6, 7], :].det()
    assert det == 319440
    print("Six projected columns at three corners. Off-diagonal determinant:", det)


if __name__ == "__main__":
    physical()
    cyclic()
    aggregate(symbolic())
