"""Finite disjoint packing in flat shells and checks of the horizon-penetrating map."""

from fractions import Fraction

import numpy as np
from scipy.spatial import cKDTree

from refinement import LAM, profile, require


def packing():
    # A positive octant, reflected in the three coordinate planes.
    # Boundaries q=i/4 stay clear of every ball for the entire time interval.
    n = 4
    older = []
    filled = np.zeros(n)
    moment = np.zeros(3)
    times = (0.8, 1.0, 2.0)
    density_scale = np.diff((np.arange(n+1)/n)**3)
    count = 0
    print("packing 4 layers  t =", times)
    print("grid    balls    residual   worst_layer   error of sum m*|X|^2 / lambda")
    for k in (4, 8, 16, 32, 64):
        radius = 0.49/k
        points = (np.indices((k,)*3).reshape(3, -1).T + 0.5)/k
        q = np.linalg.norm(points, axis=1)
        i = np.floor(q*n).astype(int)
        good = (i < n) & (q-radius > i/n) & (q+radius < (i+1)/n)
        points = points[good]
        for prev, tree in older:
            distance = tree.query(points, k=1)[0]
            points = points[distance > radius+prev+1e-12]
        if not len(points):
            continue
        # Check actual distances of the retained centres again.
        q = np.linalg.norm(points, axis=1)
        i = np.floor(q*n).astype(int)
        require(np.min(points) > radius, "reflection")
        require(np.all((q-radius > i/n) & (q+radius < (i+1)/n) & (i < n)), "shell")
        for prev, tree in older:
            require(tree.query(points, k=1)[0].min() > radius+prev, "old overlap")
        tree = cKDTree(points)
        require(tree.query(points, k=2)[0][:, 1].min() > 2*radius, "new overlap")
        older.append((radius, tree))
        count += 8*len(points)
        filled += np.bincount(i, minlength=n)*8*radius**3
        require(np.all(filled < density_scale), "mass excess")
        uncovered = 1-filled.sum()
        worst = np.max(1-filled/density_scale)
        errors = []
        for idx, t in enumerate(times):
            scales = profile("flat", t, np.arange(1, n+1)/n)[0]
            moment[idx] += np.sum((q*scales[i])**2)*8*radius**3
            exact = 0.6*np.sum(scales**2*np.diff((np.arange(n+1)/n)**5))
            errors.append(exact-moment[idx])
            require(-1e-12 < errors[-1] <= scales[-1]**2 *
                    (uncovered+0.6*older[0][0]**2)+1e-12, "moment")
        print("%4d %9d  %10.6f    %10.6f  " % (k, count, uncovered, worst),
              *("%.6f" % x for x in errors))
    require(count > 10000 and worst < 0.6, "packing")


def certified():
    """An implicit, finite grid recipe. Every operation in the upper bound is exact."""
    print("recursive cubes: P, depth, residual bound in millionths (rounded up)")
    c = Fraction(49, 100)
    for p, depth, ceiling in [(2**10, 12, 25000), (2**16, 20, 400), (2**24, 30, 2)]:
        outer = (1-Fraction(4, p))**3
        safe = (c/(c+Fraction(2, p)))**3
        covered = outer*safe*(1-(1-4*c**3)**depth)
        remaining = (1-covered)*10**6
        upper = -(-remaining.numerator//remaining.denominator)
        require(0 < upper <= ceiling, (p, depth, upper))
        print("%9d %3d   <= %d / 1000000" % (p, depth, upper))


def horizon():
    # Sample expansion, turnaround, and collapse, including s well inside 2m.
    print("    b      outside b*S    min(v_t)   min(g_ss)   max(2m/S)")
    previous = None
    for b in (1/8, 1/16, 1/32, 1/64, 1/128):
        low_t, low_s, max_ratio, worst = np.inf, np.inf, 0., 0.
        for kind, times in (("flat", (0.8, 1., 2.)), ("turn", (-1.6, 0, 1.6))):
            for t in times:
                a, v, _, k = profile(kind, t, np.array([0.1, 0.5, 1.0])[:, None])
                mass = LAM*b**3
                radius, w = a*b, v*b
                energy = np.sqrt(1-k*b*b)
                p = 1/(energy*(energy-w))
                pt = -mass/(radius**2*energy*(energy-w)**2)
                s = np.concatenate([np.broadcast_to(2*mass*np.array([0.1, 1, 2]), (3, 3)),
                                    radius*np.geomspace(b, 1, 80)], axis=1)
                vt = 1/energy + pt*(s-radius)
                f = 1-2*mass/s
                g = np.array([-f*vt**2, vt*(1-f*p), p*(2-f*p)])
                outer = block_for_ball(s, a, v, k)
                err = np.abs(g-outer)
                require(np.max(err[:, :, -1]) < 1e-13, "boundary")
                require(np.all(f[:, 0] < 0) and np.all(f[:, 1] == 0)
                        and np.all(f[:, 2] > 0), "null expansions")
                worst = max(worst, err[:, :, 3:].max())
                low_s, low_t = min(low_s, g[2].min()), min(low_t, vt.min())
                max_ratio = max(max_ratio, (2*mass/radius).max())
        require(low_s > 0 and low_t > 0 and max_ratio < b, "EF slicing")
        require(previous is None or worst < 0.65*previous, "metric estimate")
        previous = worst
        print("%9.6f   %11.5e    %.6f    %.6f    %.6e" %
              (b, worst, low_t, low_s, max_ratio))


def block_for_ball(s, a, v, k):
    d = 1-k*(s/a)**2
    u = v*s/a
    return np.array([-1+u*u/d, -u/d, 1/d])


if __name__ == "__main__":
    packing()
    certified()
    horizon()
