"""JK2-10 on two A67 displays with actual birth and closure addresses.

An 8-column NPS2 bank replaces only the square interior of the JF replay.
Keep the true carrier sizes for this fixture. Do not use its heat or work
as estimates for the expanded H.1 bank. Four real spectator columns give
four copies. No column of the unused 11 sector is removed from the tick.
"""
import numpy as np

from check_measured_ledger import N, clock, cut_and_visits, slots, z
from check_common_reader import CX, G, Z, close, mul, need, p, power, tensor, v


def address(depth, label):
    block = slots[depth]
    if depth < 5:
        return block
    width = (block.stop-block.start)//3
    start = block.start+label*width
    return slice(start, start+width)


def roots(seed):
    rng = np.random.default_rng(seed)
    S = np.zeros((N, N))
    for j in range(len(slots)):
        for i in range(1 if j < 5 else 3):
            block = address(j, i)
            n = block.stop-block.start
            col = rng.normal(size=(n, 2))
            S[block, block] = np.eye(n)*(1+j/7)+mul(col, col.T)/n
    return S


def joint(A, i):
    # Neither a physical degree nor a normalized command is passed here.
    dual = np.linalg.inv(A.T)
    left = right = np.eye(N)[0]
    reached = []
    for j in range(1, len(slots)+1):
        here = address(j % len(slots), i)
        pos, neg = np.zeros(N), np.zeros(N)
        pos[here] = mul(A[here], right)
        neg[here] = mul(dual[here], left)
        left, right = pos, neg
        reached.append(left@right)
    return np.array(reached)


def test(k):
    # NPS2 on one live bank wire. A_f=A_b=G^k.
    prep = power(G, k)
    encode = mul(CX, mul(tensor(np.eye(2), G), CX))
    U = mul(tensor(mul(prep.T, Z), encode),
            mul(tensor(CX, np.eye(2)), tensor(prep, np.eye(4))))
    Q = mul(prep, v)[1]**2
    need(.064 < Q < .194, "A67 collar")
    q = p**2+p**3*Q
    T = clock(U)
    P, visits, _ = cut_and_visits(T, q)
    leakage = mul(np.eye(N)-P, mul(T, P))
    F = mul(leakage.T, leakage)
    J = -4*np.sum(np.log1p(-z*np.linalg.eigvalsh(F)))
    S = roots(k)
    A = mul(S, mul(T, S))
    need(np.linalg.norm(mul(A.T, A)-np.eye(N)) > 1, "nonunitary raw adjacency")
    results = np.array([joint(A, i) for i in range(3)])
    close(results[:, :4], 1., "no loss through births and square stage")
    f = np.array([1-q, q])
    close(results[:, 4:7], np.tile([*f, 0.], (3, 1)).T, "three registered slots")
    close(results[2, -1], 0., "impossible record kept in the domain")
    # Independent all-column result and the A67 formula on the aligned legs.
    u, d = (np.sqrt(p)+p)/2, (np.sqrt(p)-p)/2
    returns = np.array([p**2, p**3])*(u*(1-2*Q)+d*np.array([1., -1.]))**2
    close(results[:2, -1], returns, "joint masses")
    close(mul(F, visits).trace(), 1-returns.sum(), "first-pass ledger")
    h = np.sum(results[:2, -1]/results[:2, 4])
    price = -4*(np.log1p(-z)+np.log1p(-z*(1-h)))
    close(J, price, "all four copies, actual z", 1.e-18)
    need(abs(h-returns.sum()) > .1, "joint sum is not the conditional sum")
    print(f"G^{k}: Q={Q:.12g}, h={h:.12g}, J={J:.12g}")
    return q, price


if __name__ == "__main__":
    q0, J0 = test(8)
    q1, J1 = test(9)
    need(q1 > q0 and J1 > J0, "signed contrast across two assembled clocks")
    print(f"Delta J={J1-J0:.12g}. Compressed interior only. GR_closed=false.")
