#!/usr/bin/env python3
"""Independent bounded D0 33/718 closed-history/Perron/source/Hessian audit.
This is a mathematical finite-graph check, not a native Book admission or GR proof.
Dependencies: Python 3 + NumPy. Run: python check_d0_closed_history_pressure.py
"""
import math
import numpy as np

phi = (1 + math.sqrt(5.0)) / 2
ell = math.log(phi)
parts = np.repeat([0, 1, 2], [9, 11, 13])
E = parts[:, None] != parts[None, :]
assert int(E.sum()) == 718
u, v = np.indices((33, 33))
# Deterministic smooth positive Book price fixture, not claimed to be D0's physical C/I.
C = 0.2 + .003*(u % 5) + .004*(v % 7)
I = .05 + .004*(np.arange(33) % 11)
dC = .03*np.sin((u+1)*(v+2)*.11)
dI = .02*np.cos(np.arange(33)*.37)

def K(theta, x=0.0, alpha=None):
    s = C + x*dC - theta*(I + x*dI)[:, None] - (1-theta)*(I+x*dI)[None, :]
    if alpha is not None:
        s = s + x*alpha
    return E * np.exp(-ell*s)

def perron(A):
    eigvals, rr = np.linalg.eig(A)
    j = int(np.argmax(eigvals.real))
    lam = float(eigvals[j].real)
    r = rr[:, j].real
    if np.mean(r) < 0: r = -r
    ev2, ll = np.linalg.eig(A.T)
    l = ll[:, np.argmin(abs(ev2-lam))].real
    if np.mean(l) < 0: l = -l
    l = l / (l @ r)
    pi = l*r
    P = A*r[None, :] / (lam*r[:, None])
    return lam, pi, P

theta = .37
A=K(theta)
lam, pi, P=perron(A)
assert np.max(abs(P.sum(axis=1)-1)) < 1e-12
assert np.max(abs(pi@P-pi)) < 1e-12
source_limit = float(pi@dI - np.sum((pi[:,None]*P)*dC))
print('Exact graph: 33 vertices; 718 oriented edges; 359 undirected bonds; 1287 ABC triangles')
print('Primitive PF eigenvalue fixture:', format(lam,'.12f'))
print('PF C1 Book source:', format(source_limit,'.12e'))
print(' N     cycle source     |cycle-PF|        theta trace relative spread')
for N in (2, 3, 4, 8, 16, 32):
    Z = float(np.trace(np.linalg.matrix_power(A, N)))
    M = E*A*np.linalg.matrix_power(A, N-1).T / Z
    assert abs(M.sum()-1) < 1e-12
    rho = M.sum(axis=1)
    assert np.max(abs(rho-M.sum(axis=0))) < 1e-12
    src = float(np.sum(M*(theta*dI[:, None] + (1-theta)*dI[None, :] - dC)))
    Zthetas = [float(np.trace(np.linalg.matrix_power(K(th),N))) for th in (0.0,theta,1.0)]
    spread=max(Zthetas)/min(Zthetas)-1
    assert abs(spread) < 5e-13
    print(f'{N:2d}  {src:+.12e}   {abs(src-source_limit):.3e}             {spread:.3e}')
assert abs(src-source_limit) < 2e-10

# Exactly computable neutral graph invariant polynomial.
B = np.array([[0, 11, 13],[9, 0, 13],[9,11,0]],dtype=np.int64)
assert tuple(np.poly(B).round().astype('int64')) == (1, 0, -359, -2574)
assert np.trace(B@B)==718
assert np.trace(B@B@B)==7722
assert np.trace(np.linalg.matrix_power(B,4))==257762
print('Unweighted characteristic polynomial: x^3 - 359*x - 2574')
print('Tr A^2, Tr A^3, Tr A^4 = 718, 7722, 257762')

# Pressure Hessian: (log(phi)) * stationary Green-Kubo asymptotic variance.
rng = np.random.default_rng(42)
a = rng.standard_normal((33,33))*E
b0 = rng.standard_normal(33)
a_cob = (b0[:,None]-b0[None,:])*E
const = E.astype(float)

def pressure_at(t, alpha):
    KT= A*np.exp(-ell*t*alpha)
    lamT=float(max(np.linalg.eigvals(KT).real))
    return math.log(lamT)/ell

def finite_hessian(alpha, h=.002):
    return (pressure_at(h,alpha)-2*pressure_at(0,alpha)+pressure_at(-h,alpha))/(h*h)

def analytic_hessian(alpha):
    m = np.sum(P*alpha, axis=1)
    mean = float(pi@m)
    # b - P b = m - mean, with pi @ b=0
    b = np.linalg.solve(np.eye(33)-P+np.outer(np.ones(33),pi),m-mean)
    xi = alpha-mean + b[None,:]-b[:,None]
    return ell*float(np.sum(pi[:,None]*P*xi*xi))

for name, alpha in [('generic',a),('vertex_coboundary',a_cob),('constant_price',const)]:
    exact=analytic_hessian(alpha)
    numeric=finite_hessian(alpha)
    print(f'Hessian {name:18s} analytic={exact:.12e} finite-diff={numeric:.12e}')
    assert abs(exact-numeric) < 2e-6
assert analytic_hessian(a)>0.1
assert abs(analytic_hessian(a_cob))<1e-23
assert abs(analytic_hessian(const))<1e-23
print('PASS: cyclic first source, allocation gauge, PF limit, 359 invariant, and 685-quotient Hessian fixture')
