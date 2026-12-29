"""Independent kinematic checks of (985), (986) in a flat Lorentzian metric.

Take ds^2=-dt^2+(1+t)^2 dx^2+dy^2+dz^2 on a unit spatial torus.
The slices in this test are not maximal. No B19 evolution is simulated.
"""

from math import exp, floor, log, sqrt
from scipy.integrate import quad


def integral(f, lo, hi):
    ans, error = quad(f, lo, hi, epsabs=1e-13, epsrel=1e-13)
    assert error < 1e-12
    return ans


def span(u0):
    # First integrals on a light ray, E(0)=1. Stop as u_t drops below 1/2.
    a = 2 if u0 >= 2/sqrt(7) else sqrt(3)*u0/sqrt(1-u0*u0)
    return log(a*(1+u0)/(u0+sqrt(u0*u0+a*a*(1-u0*u0))))


def flux(a, power):
    # Integrate the projected speed against the current volume a dx dy dz,
    # using the present physical direction u as the angular variable.
    return integral(lambda u: u/(1+(a*a-1)*u*u)**(power/2), .5, 1)


def phase_count():
    # Average transverse acceptance is 1/4 under translation of the labels.
    # Averaging the count in x over a uniform start gives n times the span.
    split = 2/sqrt(7)
    start = (integral(span, .5, split)+integral(span, split, 1))/8
    for p in (0, 2, 3):
        value = integral(lambda a: flux(a, p), 1, 2)/8
        if p == 3:
            assert abs(value-start) < 1e-13
        else:
            assert abs(value-start) > .002
        print(f"985: normalized initial={start:.10f} flux(power={p})={value:.10f}")


def single_ray(n, sign):
    # A ray in the signed x direction, y=z=0. Gate centers in grid units.
    # Compare summing lengths in offset s and direct current-speed integrals.
    d = n*log(2)
    total = 0.
    via_speed = 0.
    times = []
    shift = .09
    for k in range(n):
        center = k+.5
        total += 4*max(0., min(.125, d-center)+.125)
        t0 = exp((center-.125)/n)-1
        t1 = min(1., exp((center+.125)/n)-1)
        if t0 < t1:
            via_speed += 4*n*integral(lambda t: 1/(1+t), t0, t1)
        time = exp((center+sign*shift)/n)-1
        if time < 1:
            times.append(time)
    assert abs(total-via_speed) < 2e-11
    assert len(times) == floor(d+.5-sign*shift)
    for t0, t1 in zip(times, times[1:]):
        assert 1/n <= t1-t0 <= 2/n
        assert abs(log((1+t1)/(1+t0))-1/n) < 1e-14
    return total, len(times)


if __name__ == "__main__":
    print("kinematic check only: flat metric, expanding first axis, T=1")
    phase_count()
    for n in (16, 18, 32, 64, 128):
        mean, plus = single_ray(n, +1)
        other, minus = single_ray(n, -1)
        assert mean == other
        print(f"986: 1/h={n:3d} mean={mean:.7f} count+={plus:2d} count-={minus:2d}")
    print("axial ray: each full leg dt in [h,2h], |d log E| integrated = h")
