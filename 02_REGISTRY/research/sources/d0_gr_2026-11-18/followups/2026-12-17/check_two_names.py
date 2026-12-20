"""A single hidden call on eight ports, with valid alternative triples.

Prove rank by modular images of exact golden preparations, then exercise
the work response, both masked confirmations and controls for arm leakage.
"""
from itertools import product, permutations, combinations
from math import isqrt

import numpy as np

from check_forward_archive import A, P, G as golden, power, need
from check_four_name import p, G, eta, axes as eye


def one_bank():
    # Real field vectors and their exact reductions. Each set of four
    # alternatives stays close to an orthogonal frame but spans each slot.
    side = np.linalg.matrix_power(G, 14)[:, 0]
    pair = power(golden, 14)[:, 0]
    cc = (1., (side[1]/side[0])**2)
    rr = (1, pow(int(pair[1])*pow(int(pair[0]), -1, P) % P, 2, P))
    need(0 < cc[1] < .01 and rr[1] != 0, "uniformly independent completions")
    unit = np.eye(4, dtype=np.int64)

    def options(i):
        def mix(c, u):
            v = c[0]*u[i]+c[1]*u
            v[i] = u[i]
            return v
        return mix(cc, eye), mix(rr, unit) % P

    def row(r):
        x = r[0]
        for u in r[1:]:
            x = np.outer(x, u).ravel() % P
        return x

    plain = []
    for masks in product(range(4), repeat=4):
        full = np.array([options(i)[0][k] for i, k in enumerate(masks)])
        need(abs(np.linalg.det(full)) > .6, "four honest names")
        plain.append(row([options(i)[1][k] for i, k in enumerate(masks)]))

    wrong = []
    terms = [(eye[i], unit[i], [i]) for i in range(4)]
    terms += [(eye[i]+p*eye[j], (unit[i]+(A*A % P)*unit[j]) % P, [i, j])
              for i, j in combinations(range(4), 2)]
    for j, (x, residue, support) in product(range(3), terms):
        a, b = [k for k in range(4) if k not in support][:2]
        for left, right in product(range(4), repeat=2):
            rep = [options(a)[0][left], options(b)[0][right]]
            rep.insert(j, x)
            need(np.linalg.svd(rep, compute_uv=False)[-1] > .7, "valid triple")
            labels = [options(a)[1][left], options(b)[1][right]]
            labels.insert(j, residue)
            wrong.append(row(labels+[residue]))
    anchor = row(list(unit))
    return np.array(plain), np.array(wrong), anchor


def independent(matrix):
    # Preserve original row indices. Eliminate a column at a time.
    m = matrix.copy()
    selected = np.arange(len(m))
    rank = 0
    for j in range(m.shape[1]):
        nz = np.flatnonzero(m[rank:, j])
        if nz.size:
            k = rank+nz[0]
            m[[rank, k]] = m[[k, rank]]
            selected[[rank, k]] = selected[[k, rank]]
            pivot = pow(int(m[rank, j]), -1, P)*m[rank, j:] % P
            m[rank+1:, j:] = (m[rank+1:, j:]-m[rank+1:, j, None]*pivot) % P
            rank += 1
    return selected[:rank]


def calibration_ports():
    # Run the same two pairs on every slot before the hidden permutation.
    c = power(golden, 14)
    table = {}
    for b in product(range(2), repeat=4):
        x, y, u, v = b
        table[b] = (int(golden[x, 0])*int(golden[y, 0])*int(c[u, 0])*int(c[v, 0])) % P
    norm = sum(k*k for k in table.values()) % P
    need(norm == 1, "all sixteen port outcomes")
    head = table[0, 0, 0, 0]
    slow = pow(int(c[1, 0])*pow(int(c[0, 0]), -1, P) % P, 2, P)
    need(table[1, 1, 0, 0] == (head*A*A) % P and
         table[0, 0, 1, 1] == (head*slow) % P, "equal parity amplitudes")
    # Add an output bit one so that each accepted one-hot letter is even.
    for i, j in permutations(range(4), 2):
        for alt in (0, 3, 12):
            accepted = [(0, (1 << i)+16)]
            if alt:
                accepted.append((alt, (1 << j)+16))
            ids = list(range(32))
            for x, y in accepted:
                ids[x], ids[y] = ids[y], ids[x]
            need(len(set(ids)) == 32 and all(bin(k).count("1") % 2 ==
                 bin(v).count("1") % 2 for k, v in enumerate(ids)), "full permutation")
            need({k for k in range(16) if ids[k] >= 16} == {k for k, v in accepted},
                 "no undesignated acceptance")


def calibrate():
    need(all(P % j for j in range(2, isqrt(P)+1)) and (A**4+A**2-1) % P == 0,
         "golden number field")
    calibration_ports()
    plain, wrong, anchor = one_bank()
    basis = independent(wrong)
    need(len(independent(plain)) == 256 and len(basis) == 255,
         "valid and forbidden families")
    need(len(independent(np.vstack((wrong[basis], anchor)))) == 256,
         "one legitimate control completes forbidden settings")
    # Full accepted tensor has 24^2 signs. The joint challenge matrix
    # is a product of two invertible block matrices, no 65536^2 expansion.
    alt = np.zeros((4, 4, 4, 4), dtype=np.int64)
    for u in permutations(range(4)):
        alt[u] = round(np.linalg.det(eye[list(u)]))
    need(not (wrong @ alt.ravel() % P).any() and anchor @ alt.ravel() == 1,
         "orientation on the whole family")
    need(alt.ravel() @ alt.ravel() == 24, "norm before restriction")
    npivots = len(basis)*(len(plain)+1)
    need(npivots == 4**8-1 and (npivots+1).bit_length() == 17, "full proof count")
    print("valid basis", len(plain), "false rows", len(wrong), "selected", len(basis),
          "joint tests", npivots, "last pivots", basis[-6:])


def close(x, y, what):
    need(np.max(abs(np.asarray(x)-np.asarray(y))) < 8.e-14, what)


def final_readout(actual, wrong, control, c):
    # Calculate the joint masses explicitly before conditioning on c.
    q0 = p**2+p**4
    mass = np.zeros((2, 2, 2))
    for pre, coin, z1, z2, r1, r2, success in product(range(2), repeat=7):
        u = c if pre else 1-c
        u *= p**(1+coin+1+z1+1+z2+1+r1+1+r2)
        if coin:
            out = int(z1 == z2)
            prob = control if out else wrong
        else:
            out, prob = success, actual
        u *= prob if success else 1-prob
        f = int(r1 or (r2 and coin and success))
        mass[pre, out, f] += u
    close(mass.sum(), 1, "no postselection")
    q = p*actual+p*p*q0
    for pre, cp in enumerate((1-c, c)):
        base = q0 if pre else 1-q0
        qb = q if pre else 1-q
        expected = control if pre else wrong
        observed = (mass[pre, pre, 1]/cp-p**2*qb)/(p**5*base)
        close(expected, observed, "both calibration rates in the final public bit")
        close(mass[pre].sum(axis=1), cp*np.array([1-q, q]), "independence of c")
    # At the first decision one column for each c loses the other b.
    # At the last decision each matched prefix certainly leaves.
    spectra = [q, 1-q, 1., 1.]
    return mass, spectra


def physical():
    rng = np.random.default_rng(42167)
    base = p**2+p**4
    marked = np.array([1., -1., 2., 1.])/90
    marked[2] *= -1
    need(24*np.linalg.norm(marked) < 1, "unrestricted joint dilation")
    # Not a tensor product of local outputs.
    need(abs(np.linalg.det(marked.reshape(2, 2))) > 1.e-6, "joint mark")
    q = marked @ marked
    tests = 0
    for _ in range(8):
        x, y = eye+.08*rng.normal(size=(2, 4, 4))
        motion = .08*rng.normal(size=(4, 5))
        start = np.vstack([eta, rng.normal(size=4)*.4])
        left = motion @ start
        need(max(np.max(.75*np.linalg.norm(u, axis=0)) for u in (x, y, left)) < 1,
             "strict input reserve")
        for i, j in permutations(range(4), 2):
            actual = 0.
            for k in range(4):
                u, v = x.copy(), y.copy()
                u[:, i], v[:, j] = left[:, k], eye[:, k]
                first = marked*np.linalg.det(u)*np.linalg.det(y)
                second = marked*np.linalg.det(x)*np.linalg.det(v)
                # In this small test all input data are scaled to the open ball.
                first *= .75**8
                second *= .75**8
                xf = np.r_[first, np.sqrt(1-first @ first), 0.]
                xs = np.r_[second, 0., np.sqrt(1-second @ second)]
                born = np.linalg.norm(p*xf+p**2*xs)**2
                close(born, base+2*p**3*(first @ second), "distinct failures")
                actual += first @ second
                if abs(first @ second) > 1.e-10:
                    # Copying a branch number at acceptance also kills valid return.
                    close(np.linalg.norm(np.r_[p*xf, p**2*xs])**2, base, "which arm")
                    shared = np.r_[second, xs[-1], 0.]
                    need(p*xf[-2]*shared[-2] > .1, "same failure breaks separation")
                tests += 1
            target = q*.75**16*(np.linalg.det(x)*np.linalg.det(y))**2
            target *= (np.linalg.inv(x) @ left @ np.linalg.inv(y).T)[i, j]
            close(actual, target, "four sharp coordinates with both determinant outputs")
    pilot = (p*np.linalg.matrix_power(G, 14)[0, 0]**2)**16*q
    m, j = final_readout(.58, .0, pilot, .37)
    n, k = final_readout(.58, .29, q*.4, .52)
    close(np.array(j), np.array(k), "same price spectrum, different calibration")
    need(np.linalg.norm(m-n) > .01, "detected changes")
    # Uncontrolled access to the slot gives a counterexample to blind testing.
    need(abs((np.array([1., 1., 0., 0.])*np.array([1., -1., 0., 0.])).sum()) == 0,
         "zero reference contraction")
    need((np.array([1., .5, 1., 1.])*np.array([1., -1., 0., 0.])).sum() == .5,
         "k-dependent response")
    print("arms", tests, "control rate", pilot, "mass", m.sum(), "spectrum", list(map(float, j)))


if __name__ == "__main__":
    calibrate()
    physical()
    print("PASS two forward names, prior and conditional bits, projection and failures.")
