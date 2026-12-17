"""Independent complex-matrix controls for the two pulse tests and their variations."""
import numpy as np

from check_archive_law import mm, eye, near, need, adj, tr, pure, unitary, p, z, norm

rng = np.random.default_rng(810229)
a = p**.5
alpha, lam = p**3, 2*a*p


def prod(x, *xs):
    for y in xs:
        x = mm(x, y)
    return x


def bracket(x, y):
    return prod(x, y)-prod(y, x)


def conjugate(v, x):
    return prod(v, x, adj(v))


def turn(k, t):
    ident = eye(k.shape[0])
    return np.linalg.solve(ident-t*k/2, ident+t*k/2)


def frame(n, r):
    u = unitary(n)
    e = pure(u[:, :r])
    ops = []
    for offset in (0, 1):
        v = eye(n)
        for i in range(r+offset, n-1, 2):
            v[i:i+2, i:i+2] = [[a, -p], [p, a]]
        ops.append(conjugate(u, v))
    return u, e, ops


def spot(y, bad):
    ident = eye(len(y))
    k = ident-2*lam**2*prod(y, bad, y)
    b = -2*lam*prod(ident+(alpha-1)*y, bad, y)
    near(prod(adj(k), k)+prod(adj(b), b), ident, "spot effects")
    return k, b


def sweep(q, v, c):
    ident = eye(len(q))
    need(min(np.linalg.eigvalsh((v+adj(v))/2)) >= c-1.e-10, "angle bound")
    t = conjugate(adj(v), q)
    u = norm(prod(ident-q, t, q))**2
    f = norm(prod(ident-q, v, q))**2
    need(c*c*f-2.e-12 <= u <= f+2.e-12, "three outcomes")
    near(2*f, norm(bracket(q, v))**2, "commutator")
    s = prod(2*q-ident, 2*t-ident)
    w = prod(s, s)
    k, b = p*ident + p*p*w, a*p*(w-ident)
    near(32*alpha*u, norm(b)**2, "four signs")
    near(prod(adj(k), k)+prod(adj(b), b), ident, "complete flag")
    return k, b, u


def price(q, v, w):
    jump = prod(eye(len(q))-w, v, q)
    return -sum(np.log1p(-z*np.linalg.eigvalsh(prod(adj(jump), jump))))


def estimated(n, r, q):
    basis, e, (v, w) = frame(n, r)
    m = n-r
    y = pure(basis[:, r:r+1])
    ident = eye(n)
    sequence = [spot(e, ident-q), spot(y, q)]
    ka, ba, ua = sweep(q, v, a)
    kb, bb, ub = sweep(q, w, a)
    sweep(q, prod(w, v), alpha)
    sequence += [(ka, ba), (kb, bb)]
    # The full input is not orthogonal. Its smallest Gram eigenvalue is known.
    raw = prod(unitary(n), np.diag(np.linspace(.44, 1., n)), unitary(n))
    sigma = .44**2
    state, mass, separate = raw, 0., 0.
    for k, b in sequence:
        mass += norm(mm(b, state))**2
        separate += norm(mm(b, raw))**2
        state = mm(k, state)
    near(mass+norm(state)**2, norm(raw)**2, "coherent sweep")
    steps = len(sequence)
    cn = 1+max(a, lam/alpha)*(steps*(steps-1)/2)**.5
    need(separate <= cn*cn*mass+2.e-12, "telescoping")
    eta = norm(prod(ident-q, e))**2
    first = norm(prod(q, y))**2
    low = sigma*(16*p**9*(eta+first)+32*p**3*(ua+ub))
    need(low <= separate+1.e-11, "weighted error")
    err = norm(q-e)**2
    need(err <= eta+2*m*first+2*m*(m-1)*(ua+ub)/alpha+2.e-11, "path inequality")
    bound = max(1/(16*p**9), 2*m/(16*p**9), m*(m-1)/(16*p**6))
    need(err <= cn*cn*mass*bound/sigma+1.e-10, "complete aperture bound")

    # One ordinary cyclic edge and the four crossings per matching.
    op = unitary(n)
    base = price(e, op, e)
    measured = price(q, op, q)
    for pulse in (v, w):
        for direction in (pulse, adj(pulse)):
            measured += 2*price(q, direction, q)
    budget = z/(1-z)*(3*(n*err)**.5+4*8*err)
    need(abs(measured-base) <= budget+2.e-14, "whole trace estimate")


def off_diagonal(x, e):
    y = prod(eye(len(e))-e, x, e)
    return y+adj(y)


def reaction(n, r):
    basis, e, ops = frame(n, r)
    # Simultaneous motion of preparations, tests, the port and its settings.
    t = off_diagonal(unitary(n), e)
    normal = off_diagonal(unitary(n), e)
    k = unitary(n)
    motion = k-adj(k)
    generator = motion+bracket(normal, e)
    near(bracket(generator, e)-bracket(motion, e), normal, "independent motion")
    sigma = .24**2
    raw = prod(unitary(n), np.diag(np.linspace(.24, .93, n)), unitary(n))
    target = basis[:, :r]
    c = prod(adj(target), pure(raw), target)
    inverse = prod(target, np.linalg.inv(c), adj(target))
    co = prod(e, raw)
    answer = 2*lam*prod(normal, co)
    multiplier = -prod(t, inverse, co)/lam
    near(np.trace(prod(adj(multiplier), answer)).real+tr(prod(t, normal)), 0., "normal reaction")
    need(norm(multiplier)**2 <= norm(t)**2/(2*lam**2*sigma)+1.e-11, "reaction norm")
    y = pure(basis[:, r:r+1])

    def outputs(tau, free):
        common = turn(motion, tau)
        q = conjugate(turn(generator, tau) if free else common, e)
        required = conjugate(common, e)
        denial = conjugate(common, y)
        checks = [spot(required, eye(n)-q), spot(denial, q)]
        checks += [sweep(q, conjugate(common, v), a)[:2] for v in ops]
        state = prod(common, raw)
        result = []
        for k0, b in checks:
            result.append(mm(b, state))
            state = mm(k0, state)
        return np.stack(result)

    h = 1.e-6
    diff = (outputs(h, True)-outputs(-h, True))/(2*h)
    near(diff[0], answer, "moving frame derivative", 5.e-8)
    need(norm(diff)**2 >= 2*lam**2*sigma*norm(normal)**2-1.e-10, "Hessian control")
    near(norm(outputs(.17, False)), 0., "all constraints vanish on moving graph")
    # Real scalar variation of the sum of squared complex outputs.
    second = (norm(outputs(h, True))**2+norm(outputs(-h, True))**2)/(h*h)
    near(second, 2*norm(diff)**2, "Hessian", 1.e-6)


def main():
    settings = motions = 0
    for n in (2, 3, 5, 8, 12):
        for r in range(n):
            for k in range(n+1):
                q = pure(unitary(n)[:, :k])
                estimated(n, r, q)
                settings += 1
            if r:
                reaction(n, r)
                motions += 1
    print("PASS", settings, "complex rank pairs,", motions,
          "independent rotations, score and covector estimates.")


if __name__ == "__main__":
    main()
