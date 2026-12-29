"""Checks for the geometric continuation test. No assumed common lifespan."""

from itertools import product
import numpy as np
import sympy as sp


def algebra():
    a, b, x = sp.symbols("a b x", positive=True)
    vals = (a, b, -a-b)
    combo = sum((vals[i]-vals[j])**2*vals[i]*vals[j]
                for i in range(3) for j in range(i))
    assert sp.expand(combo+sum(v*v for v in vals)**2) == 0
    f = 1+1/(2*x)
    df, ddf = sp.diff(f, x), sp.diff(f, x, 2)
    radial = -2*ddf/f+4*(df/f)**2
    tangent = -2*df/(x*f)-2*(df/f)**2
    square = sp.cancel(8*(radial**2+2*tangent**2)/f**8)
    assert sp.cancel(square-48/(x*f**2)**6) == 0
    assert square.subs(x, sp.Rational(1, 2)) == sp.Rational(3, 4)
    print("1021,1029: trace-free quartic = -|K|^4; 1034: 48/R^6 and 3/4 exact")


def resolvent():
    # Galerkin below uses real cosines on the flat coordinate torus of side 2*pi.
    # g=diag(exp(2tb),exp(-2tb),1), N=1, vol fixed, K=(dg/dt)/2.
    z = 2*np.pi*np.arange(14)/14
    grid = np.stack(np.meshgrid(z, z, z, indexing="ij"), axis=-1).reshape(-1, 3)
    freq = np.array(list(product(range(3), repeat=3)), dtype=float)
    angle = np.einsum("ka,ia->ki", grid, freq)
    val = np.cos(angle)
    d = -np.sin(angle)[:, :, None]*freq[None, :, :]
    mass = np.einsum("ki,kj->ij", val, val)/len(grid)
    b = 1+.2*np.sin(grid[:, 1])+np.cos(grid[:, 2])/7
    r = .4
    f = np.einsum("ki,k->i", val, np.exp(np.cos(grid[:, 0])+.5*np.cos(grid[:, 1])))/len(grid)

    def solve(t):
        inv = np.array([np.exp(-2*t*b), np.exp(2*t*b), np.ones_like(b)]).T
        a = mass+r*r*np.einsum("kia,ka,kja->ij", d, inv, d)/len(grid)
        v = np.linalg.solve(a, f)
        grad = np.einsum("kia,i->ka", d, v)
        return f@v, 2*r*r*np.mean(b*(inv[:, 0]*grad[:, 0]**2-inv[:, 1]*grad[:, 1]**2))

    t, h = .17, 1.e-4
    slope = (solve(t-2*h)[0]-8*solve(t-h)[0]+8*solve(t+h)[0]-solve(t+2*h)[0])/(12*h)
    form = solve(t)[1]
    assert abs(slope-form) < 2.e-9 and abs(slope+form) > .1
    print(f"1017: finite difference={slope:.8f} form={form:.8f} error<2e-9")


def sample(points, alpha, i):
    others = np.arange(len(points)) != i
    offsets = points[i]-points[others]
    weights = alpha[others]/2
    reg = 1+np.sum(weights/np.linalg.norm(offsets, axis=1))
    scale = alpha[i]/reg
    answers = []
    for y in np.vstack((np.eye(3), -np.eye(3)))/2:
        vec = offsets+scale*y
        rad = np.linalg.norm(vec, axis=1)
        inv3 = weights/rad**3
        value = 1/(2*np.linalg.norm(y))+(1+np.sum(weights/rad))/reg
        grad = -y/(2*np.linalg.norm(y)**3)-scale/reg*np.sum(inv3[:, None]*vec, axis=0)
        hess = (3*np.outer(y, y)-np.eye(3)*(y@y))/(2*np.linalg.norm(y)**5)
        hess += (scale**2/reg)*(3*np.einsum("ia,i,ib->ab", vec, weights/rad**5, vec)-np.eye(3)*np.sum(inv3))
        ric = -2*hess/value+(6*np.outer(grad, grad)-2*grad@grad*np.eye(3))/value**2
        assert abs(np.trace(ric)) < 1.e-12
        answers.append(8*np.sum(ric**2)/value**8)
    return reg*alpha[i], max(abs(k-.75) for k in answers)


if __name__ == "__main__":
    algebra()
    resolvent()
    print("1033: B19; six axial probes at |y|=1/2, max error in m_i^4 W^2 from 3/4")
    for n in (4, 8, 12, 16, 24, 32):
        axis = np.arange(-n+1, n)
        grid = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), axis=-1).reshape(-1, 3)
        r2 = np.sum(grid**2, axis=1)
        pts = grid[r2 < n**2]/n
        weights = .1*(1-r2[r2 < n**2]/n**2)**8/n**3
        large, err1 = sample(pts, weights, weights.argmax())
        j = np.where((pts == np.array([.25, 0., 0.])).all(axis=1))[0].item()
        _, err3 = sample(pts, weights, j)
        small, err2 = sample(pts, weights, weights.argmin())
        assert err1 < 1.e-9 and err2 < 1.e-9 and 0 < small < large
        assert 1.e-14 < err3 < 1.e-7
        print(f"n={n:2d} nodes={len(pts):6d} m(center)={large:.5g} err<1e-9 quarter={err3:.3g}"
              f" m(min-alpha node)={small:.5g} err<1e-9")
    print("No bound for later slices is inferred from these probes.")
