"""JU29 in both IF76 sectors via one additional RAW WORK line ell.

Expand first, including all JU29 inverse routes. Every CX(c,t) becomes
CX(c,t) CX(c,ell). Apply one G_ell^m after births, with no inverse pulse
and no selection on X_ell. The passive contraction retains both terms.
Only short words are executed. No transfer of marks, heat or prices.
"""
from fractions import Fraction as F
from math import gcd
import sys

import numpy as np

from check_single_sign_loader import D, Dyadic, load, require
from check_compact_julia import direct

sys.path[:0] = [str(direct/"round14"),
                str(direct.parents[1]/"d0_native_execution_domain_2026-10-24")]
import native_boolean as nb
import native_execution as nt


def exponents():
    # Enclose theta/pi as in JU29. The RAW input already contributes G.
    iv = Dyadic(15360)
    R, S = iv.rational, iv.scale
    a = iv.sqrt(iv.div(iv.sub(iv.sqrt(R(5)), R(1)), R(2)))
    z = iv.div(iv.sub(R(1), a), iv.add(R(1), a))
    require(0 < z[0] <= z[1] < S//8, "arctan reduction")
    zz, power, total = iv.mul(z, z), z, R(0)
    for j in range(2600):
        t = 2*j+1
        term = (power[0]//t, -(-power[1]//t))
        total = iv.add(total, term if j % 2 == 0 else iv.neg(term))
        power = iv.mul(power, zz)
        if power[1] <= 1:
            break
    require(power[1] <= 1, "alternating remainder")
    lo, hi = iv.sub(R(1, 4), iv.div((total[0]-1, total[1]+1), iv.pi()))
    n, m = lo+hi, 2*S
    a, b, c, d = 0, 1, 1, 0
    count = 0
    while count < 2:
        h, r = divmod(n, m)
        n, m = m, r
        a, b, c, d = c, d, h*c+a, h*d+b
        count += int(d >= 2**7500)
    require(gcd(c, d) == 1 and d < 2**7502, "second convergent above threshold")
    result = []
    for extra, numerator in ((0, 641), (1, 351)):
        u = ((d-4*extra*c+4)//8*pow(c, -1, d)) % d
        m = 2*u+extra-1
        # Direct enclosure of (m+1) theta - pi/4 mod 2 pi, in radians.
        period = ((m+1)*lo-S//4+S)//(2*S)
        error = max(abs((m+1)*x-S//4-2*S*period) for x in (lo, hi))
        require(0 < m < 2**7502 and 22*error*1000*2**7500 < numerator*7*S,
                "RAW input within 2^-7500 of the positive X eigenvector")
        result.append(m)
    require({k % 2 for k in result} == {0, 1}, "both path parities")
    return result


# Short replay on all columns. Use the shared native grammar. Ell (3) is
# disjoint from SAM (0), port (1), other WORK (2), Spin (4,5) and old data.
SAM, PORT, OTHER, ELL = range(4)
SPIN = (4, 5)
N, CAP = 6, 3000
I, Z = np.eye(2), np.diag([1., -1.])
X = I[::-1]
G = np.array(nt.G_LOCAL, dtype=float)
GS = -G.T


def check_word(word):
    execution = nt.Execution(N, (), (), tuple(word), nt.G_CX_SOURCE_I, PORT, SPIN)
    nt.validate_execution(execution, max_qubits=N, max_expanded_stages=CAP)
    return execution


def doubled(word):
    out = []
    for gate in word:
        require(ELL not in gate.wires, "fresh parity line")
        out.append(gate)
        if gate.op == "CX":
            out.append(nt.Gate("CX", (gate.wires[0], ELL)))
    require(len(out) == len(word)+sum(g.op == "CX" for g in word), "literal CX count")
    check_word(out)
    return out


def tensor(*matrices):
    out = np.ones((1, 1))
    for M in matrices:
        out = np.kron(out, M)
    return out


def local(wire, matrix):
    return tensor(np.eye(2**wire), matrix, np.eye(2**(N-1-wire)))


def mul(*matrices):
    out, *rest = matrices
    for M in rest:
        out = np.einsum("ij,jk->ik", out, M)
    return out


def replay(word, rotation):
    check_word(word)
    out = np.eye(2**N)
    for gate in word:
        if gate.op == "G":
            M = local(gate.wires[0], rotation)
        else:
            # Native L_I = diag(J,J) in Spin order 1,i,j,k.
            if gate.op == "CX":
                control, target = gate.wires
                action = X
            else:
                control, target = PORT, SPIN[1]
                action = X@Z
            M = np.eye(2**N)+mul(local(control, (I-Z)/2), local(target, action-I))
        out = mul(M, out)
    return out


def close(M, R):
    require(np.max(np.abs(M-R)) < 2e-12, "full-column identity")


def stage_gauge(full):
    # No branch, birth or measured cut inside a doubled CX. At its sole
    # interior node the parity operator acquires Z_control. A terminal
    # doubled CX, CX pair therefore has the same gauge on all three
    # branches. No claim about arbitrary later defect slots.
    for gate in [nt.Gate("G", (ELL,)), nt.Gate("SourceI", (PORT, *SPIN)),
                 nt.Gate("CX", (OTHER, PORT)), nt.Gate("CX", (PORT, OTHER))]:
        if gate.op == "CX":
            mid = mul(full, local(gate.wires[0], Z))
            first, second = doubled([gate])
            pieces = ((first, full, mid), (second, mid, full))
        else:
            pieces = ((gate, full, -full if gate.op == "G" else full),)
        for letter, left, right in pieces:
            close(replay([letter], GS), mul(right, replay([letter], G), left))
    close(GS[:, :1], -Z@G[:, :1])


def ports():
    # Exact structural check of every literal A13 example, including its
    # SWAPs, then a short word with an A14 negative power and native reverse.
    for case in load("round13/NATIVE_CZ_CHECK.json")["examples"]:
        labels = [SAM, PORT] if case["port"] == 1 else [SAM, OTHER, PORT]
        labels.extend(SPIN)
        word = [nt.Gate(g["op"], tuple(labels[i] for i in g["wires"]))
                for g in case["word"]["gates"]]
        rows = doubled(word)
        c, t = labels[case["control"]], labels[case["target"]]
        require(len(rows) == 2*case["inventory"]["CX"]+5, "doubled A13")
        close(replay(rows, G), np.eye(2**N)-mul(local(c, (I-Z)/2), local(t, I-Z)))

    core = nb.seq(nb.rotation_power(OTHER, -3, PORT, SPIN),
                  nb.gate("CX", SAM, PORT), nb.gate("CX", PORT, OTHER),
                  nb.gate("G", OTHER), nb.gate("CX", OTHER, PORT))
    word = [nt.Gate(g["op"], tuple(g["wires"])) for g in nb.expand(core, CAP)]
    inv = list(nt.inverse_word(check_word(word), max_qubits=N, max_expanded_stages=CAP))
    require(len(doubled(inv)) == len(inv)+sum(g.op == "CX" for g in inv),
            "external inverse routes expanded before doubling")
    # Every original inverse CX is replaced, including CX in the inverse
    # of an individual G. Products of doubled SWAPs still yield the
    # inverse: each SWAP preserves total parity at its boundary.
    for R in (G, GS):
        close(replay(doubled(word+inv), R), np.eye(2**N))
    return word


def both_parities(word):
    # Z on ordinary wires, not on Spin. On X_ell=+ the action is A.
    # On X_ell=- each CX(c,t) acquires Z_c, giving (-1)^#G Z sigma(A) Z.
    # Keep a large off-axis error here to make both summands visible.
    plus, minus = (I+X)/2, (I-X)/2
    par = tensor(Z, Z, Z, I, np.eye(4))
    full = mul(par, local(ELL, Z))
    stage_gauge(full)
    for odd in range(2):
        w = word+[nt.Gate("G", (PORT,))]*odd
        g = sum(t.op == "G" for t in w)
        m = 2+g % 2
        body = doubled(w)
        prefix = [nt.Gate("G", (ELL,))]*m
        seq = prefix+body
        T, U = replay(seq, G), replay(seq, GS)
        require((g+m) % 2 == 0, "matched G parity")
        close(U, mul(full, T, full))
        broken = body.copy()
        broken.pop(next(i for i, t in enumerate(body)
                        if t.op == "CX" and t.wires[1] == ELL))
        require(np.max(np.abs(replay(prefix+broken, GS)
                              -mul(full, replay(prefix+broken, G), full))) > .01,
                "missing CX in an internal SWAP must be detectable")

        A = replay(w, G)
        B = (-1)**g*mul(par, replay(w, GS), par)
        close(replay(body, G), mul(A, local(ELL, plus))+mul(B, local(ELL, minus)))
        # SAM is free. The two independent WORK inputs are actual RAW.
        # Compress ell on its original v, without undoing the m pulses.
        v, vs = G[:, :1], GS[:, :1]
        jplus = tensor(I, v, v, v, np.eye(4))
        jminus = tensor(I, vs, vs, vs, np.eye(4))
        psi = mul(np.linalg.matrix_power(G, m), v)
        r, s = (mul(v.T, P, psi).item() for P in (plus, minus))
        weight = mul(psi.T, plus, psi).item()
        require(abs(s) > .01, "toy leakage term retained")
        for bit, tail in ((0, None), (1, 0), (1, 1)):
            event = tensor(I, np.diag(I[bit]), I if tail is None else np.diag(I[tail]),
                           I, np.eye(4))
            C = mul(jplus.T, event, T, jplus)
            close(C, mul(jminus.T, event, U, jminus))
            # A and B both act as I on ell, so jplus can also compress them.
            close(C, mul(jplus.T, event, r*A+s*B, jplus))
            E = mul(jplus.T, T.T, event, T, jplus)
            close(E, mul(jminus.T, U.T, event, U, jminus))
            close(E, mul(jplus.T, weight*mul(A.T, event, A)
                         +(1-weight)*mul(B.T, event, B), jplus))
            close(E, tensor(np.diag([E[0, 0], E[4, 4]]), np.eye(4)))


def budget(ms):
    # The JU29 length bounds include internal G^-1 and CX for routing
    # through the fixed port. A doubled word adds precisely N_CX letters.
    # One new RAW birth is separate from these counts. No G_ell^-m.
    for m in ms:
        require(m+2*2**4178 < 2**7502 and m+2*2**4182 < 2**7502,
                "forward and complete JU29 plus pulse")
    delta = F(1, 2**7500)
    require(F(1404, 1000)**2 > 2*F(99, 100)**2 and
            F(169, 1000)**2 < 2*F(12, 100)**2 and
            F(786, 1000)**2 < F(618, 1000) < F(619, 1000) < F(787, 1000)**2,
            "passive amplitudes (sqrt(p)+p)/sqrt(2)>.99, (sqrt(p)-p)/sqrt(2)<.12")
    # r = <v,+> cos(error), |s| <= <v,-> delta. Thus any one passive
    # contraction differs from <v,+> C_original by < .121 delta.
    require(delta**2/2+F(12, 100)*delta < F(121, 1000)*delta, "passive error")
    # On the canonical inputs the full output norm error against the
    # unmodified circuit tensored with |+> is <= delta, independent of
    # length. The event probability error is <= delta^2 by orthogonality.
    L = 2**60+26148864*256+2**20
    eta = (F(3, 2**4091)+F(2, 2**3259)+F(18, 2**3264)+F(2*(3*496+2*120), 2**3280)
           +F(L, 2**4096)+delta)
    mark = 4*eta*8*D*52*2**17
    require(eta < F(1, 2**3257) and mark < F(1, 2**3213)
            and (2*eta+mark)*2**109 < F(1, 2**3103), "JU29 input bounds")


if __name__ == "__main__":
    both_parities(ports())
    budget(exponents())
    print("Both parities, literal CX routing, 0/10/11 and passive compression verified.")
    print("One extra RAW, JU29 with pulse < 2^7502 calls, pulse error < 2^-7500.")
    print("Conditional B25 input. GR_closed=false")
