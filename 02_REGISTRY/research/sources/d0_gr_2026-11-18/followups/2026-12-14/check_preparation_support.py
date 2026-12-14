"""JB33–38. Nonlinear readout at a rank-deficient preparation.

Two decoded coordinates and one additional mark. The signed paths and
the smooth work are examples, not assumptions about physical availability.
"""
from itertools import combinations, product
from math import log, sqrt

import numpy as np


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def close(x, y, message, tol=1.e-12):
    need(np.max(np.abs(np.asarray(x)-y)) <= tol, message)


p = (sqrt(5)-1)/2
vertices = np.array(list(product((0., 1.), repeat=2)))
mass = np.array([p, 0., 0., p*p])
psi = np.sqrt(mass)
centre = np.full(2, p*p)
offset = vertices-centre
beta = np.array([.125, .0625])


def marks(x):
    return np.array([x[0], x[1], (x[0]-x[1])**2])


table = np.array([marks(x) for x in vertices])
extra = table[:, 2]


def decode(row):
    x = row[:2]
    return x+beta*(row[2]-(x[0]-x[1])**2)**2


def corrected(sigma, t):
    """Restore the exact decoded centre, using directions on all four rows."""
    raw = (1-t)*mass+t*sigma
    mean = raw@table
    # The third mark stays fixed. Solve x=centre-beta*z with
    # z=(mean[2]-(beta[0]-beta[1])^2*z^2)^2 by contraction near zero.
    z = 0.
    for _ in range(6):
        z = (mean[2]-((beta[0]-beta[1])*z)**2)**2
    delta = -z*((vertices-.5)@beta)
    answer = raw+delta
    close(answer.sum(), 1., "JB34 normalized correction")
    close(answer@extra, mean[2], "JB34 fixed third mark")
    close(decode(answer@table), centre, "JB34 exact nonlinear layer")
    need(np.all(delta != 0) and np.all(answer > 0), "JB34 use all rows")
    need(np.linalg.norm(delta) <= np.linalg.norm(beta)*t**2, "JB34 quadratic cost")
    return answer


def main():
    for x in [*vertices, centre, np.array([.2, .7])]:
        close(decode(marks(x)), x, "JB33 genuine decoder on point marks")
    close(decode(mass@table), centre, "JB33 decoded initial preparation")
    # D' at this centre extracts the first two marks. The ordinary
    # amplitude Jacobian only sees the two diagonal vertices.
    need(np.linalg.matrix_rank(psi[:, None]*offset) == 1, "JB33 deficient support")
    need(np.linalg.matrix_rank(offset) == 2, "JB33 full tangent mark span")
    radius = min(p, p*p)
    gs, omega = .12, np.array([.23, -.08])
    error = .0022*extra
    event = .12+gs*(offset@omega)+error
    need(event.min() > .064 and event.max() < .194, "JB33 event in band")
    # JB5 with scalar old compression and a fixed nonzero determinant weight.
    def response(Q):
        q = p*p+p**3*Q
        u = q*(1-q)
        gap = sqrt((p**2-p**3)**2+4*p**8/u)
        h = (p**2+p**3+gap)/2
        z = .2
        W = z/(1-z+z*h)
        return -log(1-z+z*h), W*p**11*(1-2*q)/(gap*u**2)

    base, gamma = response(mass@event)
    need(gamma > 0, "JB35 nonzero original response")
    linear = np.array([.0011, -.0007])
    # The work is measured in units of gamma here. The cross term has
    # opposite second-order contributions on different sign choices.
    work = offset@linear+.002*extra
    cross = .0025

    def cost(x):
        current = x*x
        U = work@current+cross*x[1]*x[2]+.01*(x[0]-psi[0])**2
        return response(event@current)[0]-base+gamma*U

    close(cost(psi), 0., "JB35 same base")
    # On the layer, x-centre=-beta*z and z <= (mass[01]+mass[10])^2.
    # Hence U >= (.002-|cross|/2-linear.beta)*mass_off. The event
    # likewise has positive first order in mass_off near the centre.
    need(.002-abs(cross)/2 > linear@beta > 0, "JB35 positive work on layer")
    need(.0022 > gs*(omega@beta)/4, "JB35 event minimum near support")
    # On support use dU/(2 psi); off support use half the diagonal Hessian.
    gradient = 2*work*psi
    hessian = 2*np.diag(work)
    hessian[0, 0] += .02
    hessian[1, 2] = hessian[2, 1] = cross
    tariff = np.diag(hessian).copy()/2
    live = mass > 0
    tariff[live] = gradient[live]/(2*psi[live])
    close(tariff, work, "JB35 effective tariff")
    prices = event+tariff

    # Mix each extreme tangent competitor with a full-support one.
    edge = np.array([1-2*p*p, p*p, p*p, 0.])
    interior = np.array([p*p, p**3, p**3, p**4])
    for competitor in (mass, edge):
        for eta in (.2, .8):
            sigma = (1-eta)*competitor+eta*interior
            close(sigma@offset, 0., "JB34 linearized constraint")
            expected = prices@(sigma-mass)
            for t in (.01, .002, .0004):
                raw = (1-t)*mass+t*sigma
                need(np.linalg.norm(decode(raw@table)-centre) > 1.e-13,
                     "JB34 tangent motion alone misses the actual layer")
                result = corrected(sigma, t)
                slopes = []
                for i, j in product((-1, 1), repeat=2):
                    x = np.sqrt(result)*[1, i, j, 1]
                    slopes.append(cost(x)/(gamma*t))
                    close(slopes[-1], expected+cross*i*j*sqrt(sigma[1]*sigma[2]),
                          "JB35 individual signed second variation", .01*t)
                need(min(slopes) > 0 and np.ptp(slopes) > 1.e-5,
                     "JB35 local minimum with sign-dependent increments")
                close(np.mean(slopes), expected, "JB35 sign-averaged second variation",
                      .01*t)

    # Enumerate the extreme supporting planes without a numerical LP solver.
    design = np.column_stack([np.ones(4), offset])
    planes = []
    for rows in combinations(range(4), 3):
        plane = np.linalg.solve(design[list(rows)], prices[list(rows)])
        slack = prices-design@plane
        if slack.min() >= -1.e-13:
            close(slack[live], 0., "JB36 equality on old support")
            close(plane[0], prices@mass, "JB36 supporting value")
            planes.append(plane[1:])
    need(len(planes) == 2, "JB36 two extreme multipliers")
    half = .0022+.002
    close(np.abs(planes[0]-planes[1]), 2*half, "JB36 genuine kink")
    for t in (0., .3, 1.):
        slope = (1-t)*planes[0]+t*planes[1]
        need(np.linalg.norm(slope-gs*omega) <= (np.ptp(error)+np.ptp(tariff))/radius,
             "JB37 dual norm error on the interior ball")
        close(2*psi*(prices-prices@mass-offset@slope), 0.,
              "JB37 every amplitude component at the constrained solution")

    # No regular lift at this support. The ambient first variation on
    # amplitudes vanishes, although the field derivative does not.
    blind = np.array([1., -1.])
    close(2*psi*(offset@blind), 0., "JB38 invisible on all amplitude tangents")
    need(np.linalg.norm(blind) > 1, "JB38 field derivative remains nonzero")
    close(2*psi*(-extra), 0., "JB38 stationary for a descending off-support cost")
    descending = corrected(interior, .01)
    need(-extra@descending < -extra@mass,
         "JB38 first order alone cannot give a lower support")
    # An actual normalized rotation into the unoccupied 10 coordinate
    # exposes the missing field direction at second order only.
    for t in (.01, -.01):
        moved = np.cos(t)*psi+np.sin(t)*np.eye(4)[2]
        delta = decode((moved*moved)@table)-centre
        close(blind@delta, np.sin(t)**2, "JB38 quadratic field displacement", t**4)
    print("JB33–38 nonlinear layer, signed paths and dual slopes OK. GR_closed=false")


if __name__ == "__main__":
    main()
