"""LB335-336. Compare full leakage spectra with the moving parallel tape.
The work answer controls the gates. The current active support is its union
with a tape task, including on hot inputs. Heat is held fixed, not simulated.
"""
import numpy as np


d, m, r, b = 8, 32, 2, 4
z = 2.**-20
I, M, full = np.eye(d), np.eye(m), np.eye(d*m)
H, C = np.diag(np.arange(d) < r)*1., np.diag(np.arange(d) < b)*1.
ports = (H, H, H, C, C, H, H, H, H)
q0 = .287


def check(condition, name):
    if not condition:
        raise ValueError(name)


def j(x):
    return -np.log1p(-z*x)


def flip(bit):
    return M[np.arange(m) ^ (16 + (1 << bit))]


def program(q):
    # C is physical. V.T C V is its transported question, H(I-V.T C V)H=qH.
    V = I.copy()
    p = (np.sqrt(5)-1)/2
    for i in range(r):
        V[np.ix_([i, b+i], [i, b+i])] = [
            [np.sqrt(1-q), -np.sqrt(q)], [np.sqrt(q), np.sqrt(1-q)]]
    G = np.kron(np.eye(2), np.kron([[np.sqrt(p), -p], [p, np.sqrt(p)]], np.eye(8)))
    # U on work, then controlled V1,V0 on the tape at the next question.
    return [(I, flip(0), M), (I, G, G.T), (V, M, M), (I, flip(1), M),
            (V.T, M, M), (I, G, G.T), (I, flip(2), M), (I, G.T@G.T, G@G)]


def leakage(X, Y):
    return np.linalg.eigvalsh(X@(full-Y)@X)


# Real input/output coordinate readings of the Echo clock, each between zeros.
tape = [np.kron(I, np.diag((np.arange(m) >> i) & 1)) for i in range(5)]
root = np.kron(H, M[:, :1]@M[:1])
outside = j(leakage(root, 0*full)).sum() + 2*sum(
    j(leakage(x, y)).sum() for x, y in zip(tape, tape[1:]+[0*full]))
check(abs(outside-(r+96*d)*j(1)) < 1.e-16, "input and terminal readers")


def clock(B, q=q0, physical=False):
    # B in the frame transported by the inactive branch of each work gate.
    total, gain, currents = outside, 0., []
    frame = M
    for i, (u, v1, v0) in enumerate(program(q)):
        P, Q = ports[i:i+2]
        D, E = B[i:i+2]
        W = np.linalg.eigh(E)[1][:, :m-round(np.trace(E))]
        lam, axes = np.linalg.eigh(W.T@D@W)
        A = W@axes
        a = round(d-np.trace(P))
        if P is Q:
            spec = np.repeat(lam, a)
            slope = a/(1-z*lam)
        else:
            # On C -> H each destination vacancy also has b-r unit losses.
            # lam always uses the source tape compressed to destination holes.
            h = q+(1-q)*lam
            spec = np.r_[np.repeat(h, r), np.repeat(lam, d-b-r),
                         np.ones((b-r if P is C else 0)*len(lam))]
            slope = r*(1-q)/(1-z*h)+(d-b-r)/(1-z*lam)
            gain += r*np.sum((1-lam)/(1-z*h))
        L = (A*slope)@A.T
        currents.append(D@L-L@D)
        new_frame = v0@frame
        if physical:
            X = np.kron(P, M)+np.kron(I-P, frame@D@frame.T)
            Y = np.kron(Q, M)+np.kron(I-Q, new_frame@E@new_frame.T)
            U = np.kron(Q@u, v1)+np.kron((I-Q)@u, v0)
            exact = leakage(U@X@U.T, Y)
            expected = np.sort(np.pad(spec, (0, d*m-len(spec))))
            check(np.max(abs(expected-exact)) < 3.e-13, f"spectrum {i}")
            spec = exact
        total += j(spec).sum()
        frame = new_frame
    # H -> 0. Both endpoint tapes are empty.
    check(np.count_nonzero([B[0], B[-1]]) == 0, "fixed outer ports")
    return (total+m*r*j(1))/z, gain, np.array(currents)


def test():
    rng = np.random.default_rng(44592)
    blank = 0*M
    pure = [blank]*len(ports)
    cost, gain, _ = clock(pure, physical=True)
    check(abs(cost*z-(r+96*d+32*b)*j(1)-64*r*j(q0)) < 1.e-16, "LB336")
    start = [range(16), range(10), range(6, 28), range(4, 18),
             range(8, 24), range(1, 5), range(2, 14)]
    occupied = [blank]+[np.diag(np.isin(np.arange(m), x))*1. for x in start]+[blank]
    dark = occupied.copy()
    even = np.diag(np.arange(m) % 2 == 0)*1.
    dark[2:6] = [even, M-even, M-even, even]
    random = [blank]
    for k in [2, 10, 22, 14, 16, 4, 12]:
        A = np.linalg.qr(rng.normal(size=(m, k)))[0]
        random.append(A@A.T)
    random.append(blank)
    t = 2.e-5
    for B, vacancies in [(pure, 64), (occupied, 16), (dark, 0), (random, None)]:
        _, g, J = clock(B, physical=True)
        fd = (clock(B, q0+t, True)[0]-clock(B, q0-t, True)[0])/(2*t)
        check(abs(g-fd) < 1.e-7, "field variation")
        if vacancies is not None:
            check(np.linalg.norm(J) < 1.e-11, "stationary tape")
            check(abs(g-vacancies*r/(1-z*q0)) < 1.e-10, "actual multiplicity")
        else:
            # Admissible prefix rotations isolate one joint, even at contacts.
            for i in (1, 2, 4, 5):
                R = -J[i]
                def move(t):
                    U = np.linalg.solve(M-t*R/2, M+t*R/2)
                    return clock([U@x@U.T for x in B[:i+1]]+B[i+1:])[0]
                slope = (move(t)-move(-t))/(2*t)
                expected = np.sum(R*R)
                check(expected > .1 and abs(slope-expected) < 1.e-6, "prefix current")
    print("PASS both contacts and all tape spectra, stationary counts 64, 16, 0")


if __name__ == "__main__":
    test()
