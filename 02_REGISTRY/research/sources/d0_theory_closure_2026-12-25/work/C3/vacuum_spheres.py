"""Direct angular quadrature on exact finite BL initial data, without time stepping."""

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.spatial import cKDTree


def sites(n):
    # Sigma as in the decreasing-density example in EXAMPLES_RU. Include |p|=1.
    coords = np.arange(-n, n+1, dtype=int)
    lattice = np.stack(np.meshgrid(coords, coords, coords), axis=-1).reshape(-1, 3)
    key = (lattice**2).sum(axis=1)
    select = key <= n*n
    ids = key[select]
    alpha = 3/(4*np.pi*n**3*(1+ids/n**2)**2.5)
    return lattice[select]/n, alpha, ids


def unit(xy):
    v = np.column_stack((np.ones(len(xy)), xy))
    return v/np.linalg.norm(v, axis=1)[:, None]


def patches(points, r, factor=0.83):
    # Use the cubed sphere. Reflection symmetry leaves just (1,u,v) with u,v in [0,1].
    # The projection to the unit sphere has Lipschitz constant <=1 on this face.
    tree = cKDTree(points)
    todo = np.array([[0.5, 0.5]])
    width = 1.
    for _ in range(40):
        distance = tree.query(r*unit(todo), k=1)[0]
        done = width*r < factor*distance
        if np.any(done):
            yield todo[done], width
        todo = todo[~done]
        if not len(todo):
            return
        offsets = np.array([[-1., -1.], [-1., 1.], [1., -1.], [1., 1.]])
        todo = (todo[:, None, :]+width/4*offsets).reshape(-1, 2)
        width /= 2
    raise AssertionError("unresolved puncture")


def surface_points(points, r, order):
    roots, w = leggauss(order)
    du = np.stack(np.meshgrid(roots, roots), axis=-1).reshape(-1, 2)
    dw = np.outer(w, w).ravel()
    for mid, width in patches(points, r):
        uv = (mid[:, None, :]+du*(width/2)).reshape(-1, 2)
        normal = unit(uv)
        weight = 24*(r*width/2)**2*np.tile(dw, len(mid))*normal[:, 0]**3
        yield normal, weight


def field(points, alpha, obs):
    # No continuum formula and no truncation of the source list.
    dx = [obs[:, i, None]-points[None, :, i] for i in range(3)]
    inverse2 = 1/(dx[0]**2+dx[1]**2+dx[2]**2)
    coeff = (alpha/2)*np.sqrt(inverse2)
    psi = 1+coeff.sum(axis=1)
    coeff *= inverse2
    trace_term = coeff.sum(axis=1)
    gradient = np.array([-(coeff*z).sum(axis=1) for z in dx]).T
    coeff *= 3*inverse2
    hessian = np.empty((len(obs), 3, 3))
    for i in range(3):
        for j in range(i+1):
            v = (coeff*dx[i]*dx[j]).sum(axis=1)
            if i == j:
                v -= trace_term
            hessian[:, i, j] = hessian[:, j, i] = v
    return psi, gradient, hessian


def integrate(points, alpha, r, order):
    src = np.zeros(5)
    step = max(1, 64000//len(points))
    for normal, weight in surface_points(points, r, order):
        for a in range(0, len(normal), step):
            n, w = normal[a:a+step], weight[a:a+step]
            psi, grad, hess = field(points, alpha, r*n)
            dn = (n*grad).sum(axis=1)/psi
            vol = w*psi**4
            # Ricci in an orthonormal frame on the initial slice.
            outer = grad[:, None, :]*grad[:, :, None]
            g2 = (grad**2).sum(axis=1)
            s = (-2*psi[:, None, None]*hess + 6*outer -
                 2*g2[:, None, None]*np.eye(3))/psi[:, None, None]**6
            sn = (s*n[:, None, :]).sum(axis=2)
            radial = (sn*n).sum(axis=1)
            q4 = 5*(sn**2).sum(axis=1)-(s*s).sum(axis=(1, 2))-3*radial**2
            src += [w.sum(), vol.sum(), np.dot(w, 4*dn/r+4*dn*dn),
                    np.dot(vol, radial), np.dot(vol, q4)]
    if abs(src[0]-4*np.pi*r*r) > 1e-7:
        raise AssertionError(src[0])
    radius = np.sqrt(src[1]/(4*np.pi))
    accel = src[2]/(8*np.pi*radius)
    fourth = (src[4]-24*np.pi*accel**2)/(8*np.pi*radius)
    return np.array([radius, accel, src[3]/(8*np.pi*radius), fourth, src[4]])


def reference(r):
    psi = 1-1/(4*np.sqrt(2))+0.5/np.sqrt(1+r*r)
    radius = r*psi**2
    gamma = 1-r*r/(psi*(1+r*r)**1.5)
    m = radius*(1-gamma**2)/2
    return radius, -m/radius**2, -2*m**2/radius**5, psi


def sample(n, bad, order):
    points, alpha, ids = sites(n)
    if bad:
        freq = np.bincount(ids)
        lo, hi = int(0.18*n*n)+1, int(0.39*n*n)+1
        level = lo+np.argmax(freq[lo:hi])
        r = np.sqrt(level)/n + 0.2*n**(-2.75)
    else:
        r = np.sqrt(0.25+0.5/n**2)
    a = integrate(points, alpha, r, order)
    target = reference(r)
    distances = np.abs(np.sqrt(ids)/n-r)
    near = distances < 0.25/n
    main = 9*np.pi/4/target[-1]**6*np.sum(alpha[near]**2/distances[near]**4)
    return np.array([r, a[0]-target[0], a[1], target[1], a[3], target[2],
                     a[-1]/main, abs(a[1]-a[2])])


def run():
    print("kind    n      r       R-Rdust      R''       dust''      R4        dust4       A4/lead")
    # The asymptotic positive acceleration need not hold at the first mesh.
    # Retain the initial two negative results in the near-level trial.
    for bad in (False, True):
        for n in (4, 6, 8, 12):
            a = sample(n, bad, 9)
            if not (a[-1] < 1e-8 and a[4] > 0 > a[5] and (a[2] > 0) == (bad and n >= 8)):
                raise AssertionError(a)
            print("%-6s %2d  %.5f  %+.3e  %+.5f  %+.5f  %+.3e  %+.3e   %.5f" %
                  (("near" if bad else "middle"), n, *a[:-1]), flush=True)
            if n == 8:
                check = sample(n, bad, 13)
                if not (abs(a[2]-check[2]) < 1e-8 and abs(a[4]/check[4]-1) < 1e-7):
                    raise AssertionError((a, check))
                print("       n=8  orders 9/13: abs delta R'' < 1e-8, relative delta R4 < 1e-7")
    print("Both acceleration integrals agree within 1e-8 on all eight surfaces.")


if __name__ == "__main__":
    run()
