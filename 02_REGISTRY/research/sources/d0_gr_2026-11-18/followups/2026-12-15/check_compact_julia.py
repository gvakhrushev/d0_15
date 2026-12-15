"""JU. Finite A85 contraction on the A11 addresses with A12 selectors.

The new sign operators match A11 moments on identical real preparations
with actual Lorentz links. They do not match the old operator off that
family, arbitrary old independent copy motions, marks, READY or the clock.
On the new simultaneous two-sign input, cyclic assignment splits first
variations of identical preparations. The sign outputs need not factor.
All selector arithmetic below is exact. The value and differential check
is numerical on a nonflat regular stencil. No native word is asserted.
"""
from fractions import Fraction as F
from itertools import combinations, product
import json
from math import sqrt
from pathlib import Path
import sys

import numpy as np


direct = Path(__file__).resolve().parents[3]/"d0_two_agent_pilot_2026-11-13/direct"
sys.path[:0] = [str(direct/name) for name in ("round11", "round12", "round85/assembly")]
from source_operator_dag import evaluate
from compile_source_selectors import K, ONE, PHI, ZERO, compile_palette
from check_paired_source import (CREATORS, ETA, EYE, HE, close, dg, exterior,
                                 gen, julia, require, triple_expectation)


def load(path):
    return json.loads((direct/path).read_text(encoding="utf-8"))


binding = load("round11/PERIODIC_SOURCE_BINDING.json")
dag = load("round11/SOURCE_TENSOR_DAG.json")
sites = binding["site_bindings"]
D, S = 32*2049, 256
nu_h_inv2 = F(400, 9)  # 1/(nu^2 h^2)
p = (sqrt(5)-1)/2
axes = range(4)
planes = list(combinations(axes, 2))
matter = list(product((0, 15), axes, axes))
links = list(dag["link_nodes"])
rotations = [tuple((k+t) % 3 for k in range(3)) for t in range(3)]
shared = 1  # second Omega, i.e. the first link position in the f triple


def addresses(site):
    x = site["SITE_index"]
    fields = {}
    for leaf, addr in zip(binding["leaf_templates"], site["leaf_addresses_in_template_order"]):
        name = leaf["name"].rsplit("/", 1)[0]
        if name.startswith("M/"):
            name = name.rsplit("/", 1)[0]
        require(fields.setdefault(name, addr) == addr, "one address for all entries")
        loc = leaf["location"]
        stride = 4**(3-int(loc[-1])) if loc != "base" else None
        z = x if stride is None else (x+stride if x//stride % 4 != 3 else x-3*stride)
        if leaf["kind"] == "CAR":
            require(addr == z and leaf["RIGHT_action"] == "identity", "CAR with spectator")
        else:
            base = 1025 if name.startswith("M/") else 1
            require(addr == base+4*z+leaf["direction"], "periodic Choi address")
    return fields


def faces(a):
    for r, s in planes:
        edges = (a[f"M/base/{r}"], a[f"M/plus{r}/{s}"],
                 a[f"M/plus{s}/{r}"], a[f"M/base/{s}"])
        yield -1, (a[f"u/{r}"], a[f"u/{s}"], *edges)
        yield +1, (a[f"u/{s}"], a[f"u/{r}"], *edges)


def involution(signed_map):
    for i, (j, sign) in signed_map.items():
        require(abs(sign) == 1 and signed_map[j] == (i, sign), "signed involution")


def mm(a, b):
    return np.einsum("ij,jk->ik", a, b)


def geometry():
    # Each term sends the three odd blocks to the three even blocks.
    # Input and output each see every loop index exactly once. An edge
    # reversal swaps the indices and applies the signed CAR metric.
    require(sorted(i for j in (1, 3, 5) for i in (j, (j+1) % 6)) == list(range(6))
            and sorted(i for j in (0, 2, 4) for i in (j, j+1)) == list(range(6)),
            "six-index bijection")
    for m in (ETA, HE):
        require(np.all(np.sum(abs(m), axis=1) == 1) and
                np.array_equal(m@m, np.eye(len(m))), "metric signs and permutation")
    require(binding["A_active"]*32 == D and len(sites) == S and
            {s["SITE_index"] for s in sites} == set(range(S)), "A11 dimensions")
    require(sum(F(s["PF_probability"]) for s in sites) == 1, "normalized SITE")
    for site in sites:
        require(F(site["PF_probability"])*F(site["inverse_PF_once"]) == F(1, S),
                "one inverse PF")
        a = addresses(site)
        signed_map = {}
        for sign, letters in faces(a):
            ket, bra = letters[1::2], letters[::2]
            signed_map[ket], signed_map[bra] = (bra, sign), (ket, sign)
        require(len(signed_map) == 24, "all face endpoints disjoint at one SITE")
        involution(signed_map)
        # The same rotation is applied to both addresses. On the shared
        # copy both ends of every f edge are links, whereas q reads only
        # coframes. The partial operators have product zero. Completing
        # each by either scalar sign on its complement preserves commutation.
        links_only = {triple[shared] for triple in signed_map}
        require(all(k > 1024 for k in links_only), "shared f wire is a link")
        # T_rr/D is a signed partial involution. T_rs/D is half of
        # one for r != s. The two X differences have orthogonal sites.
        for grade, r, s in matter:
            u, v = a[f"u/{r}"], a[f"u/{s}"]
            swap = {}
            for i, j in zip(*np.nonzero(ETA)):
                left, right = (u, 0, 1 << i), (v, 0, 1 << j)
                swap[left], swap[right] = (right, ETA[i, j]), (left, ETA[i, j])
            require(len(swap) == (4 if r == s else 8), "metric block size")
            involution(swap)
            require(links_only.isdisjoint(key[0] for key in swap), "joint f and q signs")
            for t in (r, s):
                flips = {}
                for z, sign in ((a[f"X/plus{t}"], 1), (a["X/base"], -1)):
                    flips[z, 1], flips[z, grade] = ((z, grade), sign), ((z, 1), sign)
                require(len(flips) == 4, "signed CAR difference")
                involution(flips)


def selectors():
    # The average of the +/- identity completions is exactly the partial
    # involution. Unused mass goes to a balanced pair of entire +/- I.
    f = K(nu_h_inv2*D**3)
    q = K(nu_h_inv2*D*S**2/4)*PHI
    coeff = [q if r == s else q/2 for _, r, s in matter]
    require(sum(coeff, ZERO) == 20*q, "material mass, including off-diagonal halves")
    inverse = sorted({F(s["inverse_PF_once"]) for s in sites})
    peak = f.a*max(inverse)
    require(peak == F(535684117970227200, 29) and 2**54 < peak < 2**55, "exact F cap")
    require((K(2**42)-20*q*max(inverse)).sign() > 0, "Q cap")
    post = load("round12/TEN_SIGN_REPORT_PALETTE.json")
    require((post["fair_bits_r"], post["golden_coins_n"]) == (94, 6), "original post")
    for cap, r, tau in ((2**55, 121, F(1833540453013061829267, 2361183241434822606848)),
                        (peak, 102, F(28756665209516204989003800825, 39614081257132168796771975168))):
        tables, cyclic = [], []
        for inv in inverse:
            for weights in ([f], coeff):
                row = [w*(inv/cap)/2 for w in weights for _ in range(2)]
                row += [(ONE-sum(row, ZERO))/2]*2
                tables.append(row)
                # Keep the shift even on +/-I, retain the common abort.
                # Its label controls q after successful routing of f.
                cyclic.append([w/3 for _ in rotations for w in row] if len(row) == 4 else row)
        for signs, rows, lengths in ((10, tables, (4, 66)), (2, cyclic, (12, 66))):
            palette = compile_palette(rows)
            require(palette["fair_bits_r"] == r and palette["golden_coins_n"] == 1
                    and F(palette["ready_probability_rational"]) == tau, "A12 conditional READY")
            # Recheck counts even when the owner's asserts are disabled (-O).
            require(len(palette["partitions"]) == len(rows), "all local tables")
            for i, (row, saved) in enumerate(zip(rows, palette["partitions"])):
                require(len(row) == lengths[i % 2], "labels before common abort")
                if len(row) == 12:
                    require(all(sum(row[j:j+4], ZERO) == K(F(1, 3)) for j in (0, 4, 8)),
                            "uniform completed f map at every shift")
                counts = [tuple(map(int, v)) for v in saved["counts_ready_then_abort"]]
                require(len(counts) == len(row)+1 and min(map(min, counts)) >= 0 and
                        all(sum(v) == 2**r for v in zip(*counts)), "prefix capacities")
                for (a, b), w in zip(counts, [v*tau for v in row]+[K(1-tau)]):
                    require(K(b, a-b) == w*2**r, "exact weights including abort")
            # All seven attempts per sign and one full 94+6 A12 post.
            # Any extra JU masks, test ancillas and routing are separate.
            fair, golden = signs*7*r+94, signs*7+6
            if signs == 2:
                require(fair == (1788 if cap == 2**55 else 1522) and golden == 20,
                        "two selectors with one post")
            partial = (1-(1-float(tau))**7)**signs*(1-(1-2*p**3)**28)**fair
            print("Lambda", cap, "labels", lengths, "single selector tau", tau,
                  "fair/Golden", fair, golden, "component only", round(partial, 9))


def differential():
    # One actual periodic stencil with a wrap. Compare A11's 20,402-node
    # DAG differential to the derivative of the compact six-slot expression.
    site = sites[255]
    addr = addresses(site)
    inv = float(F(site["inverse_PF_once"]))
    rng = np.random.default_rng(2049)
    u = .52*ETA+rng.normal(0, .024, (4, 4))
    psi = rng.normal(0, .06, (5, 2))
    # The other addresses do not enter this local observable. Fill them
    # with orthogonal spectator blocks to check the full normalization.
    wave = np.tile(np.eye(32)/sqrt(D), (binding["A_active"], 1, 1))
    values, link = {}, {}
    for r in axes:
        block = np.tensordot(u[r], CREATORS, axes=1)
        wave[addr[f"u/{r}"]] = julia(block).T/sqrt(D)
        values.update({f"u/{r}/{i}": u[r, i] for i in axes})
    for name in links:
        H = sum(rng.normal(0, .015)*gen(*ij) for ij in planes)
        U = np.linalg.solve(EYE-H, EYE+H)
        close(U.T@ETA@U, ETA, "Lorentz")
        link[name] = U
        wave[addr["M/"+name]] = julia(exterior(U)/2).T/sqrt(D)
        values.update({f"M/{name}/{i}/{j}": U[i, j] for i, j in product(axes, repeat=2)})
    locations = ("base", "plus0", "plus1", "plus2", "plus3")
    # Only same-site CAR contractions enter, so the Fourier128 spectator
    # contributes its row norm 1/S regardless of inter-site overlaps.
    car = np.zeros((S, 16))
    car[:, 1] = sqrt(p)
    for i, name in enumerate(locations):
        car[addr["X/"+name], [0, 15]] = psi[i]
        for j, grade in enumerate((0, 15)):
            values[f"X/{name}/{grade}"] = 2*sqrt(p)*psi[i, j]/S
    car[:, 14] = np.sqrt(1-np.sum(car**2, axis=1))
    car /= sqrt(S)
    close(np.sum(car**2), 1, "normalized CAR rows with RIGHT")
    old = evaluate(dag, values, p, gradient=True)
    f, q = (old[name+"_before_inverse_PF"] for name in ("H_f", "H_q"))
    close(np.sum(wave**2), 1, "complete normalized aggregate")
    raw = sum(sign*2*triple_expectation(wave, letters) for sign, letters in faces(addr))
    close(raw*D**3*float(nu_h_inv2)*inv, f["value"]*inv, "full three-copy expectation")
    blocks = sqrt(D)*wave[:, :16, :16].transpose(0, 2, 1)
    g = np.array([[blocks[addr[f"u/{r}"]][1 << i, 0] for i in axes] for r in axes])
    diff = psi[1:]-psi[0]
    paired = 0
    for grade, r, s in matter:
        metric = sum(ETA[i, j]*wave[addr[f"u/{r}"], 0, 1 << i]*
                     wave[addr[f"u/{s}"], 0, 1 << j] for i, j in zip(*np.nonzero(ETA)))
        def dx(t):
            y, z = addr[f"X/plus{t}"], addr["X/base"]
            return 2*(car[y, 1]*car[y, grade]-car[z, 1]*car[z, grade])
        paired += metric*dx(r)*dx(s)
    close(paired*D*S**2/(4*p)*float(nu_h_inv2)*inv, q["value"]*inv, "paired matter")
    close(float(nu_h_inv2)*inv*np.sum((g@ETA@g.T)*(diff@diff.T)), q["value"]*inv,
          "two independent CAR differences")

    def check(dvalues, db=None, du=None, dpsi=None):
        du = np.zeros_like(u) if du is None else du
        dpsi = np.zeros_like(psi) if dpsi is None else dpsi
        dslot = np.zeros(3)
        for sign, letters in faces(addr):
            if db is None or db[0] not in letters:
                continue
            product16 = np.eye(16)
            for k, a in enumerate(letters):
                v = db[1] if db[0] == a else blocks[a]
                product16 = mm(product16, mm(mm(HE, v.T), HE) if k in (1, 4, 5) else v)
            # Position k of a six-slot term belongs to copy k//2.
            dslot[letters.index(db[0])//2] += 2*sign*np.trace(product16)
        df = sum(dslot)
        dd = dpsi[1:]-dpsi[0]
        dmetric = np.sum((du@ETA@g.T+g@ETA@du.T)*(diff@diff.T))
        dcar = [np.sum((g@ETA@g.T)*d) for d in (dd@diff.T, diff@dd.T)]
        dq = dmetric+sum(dcar)
        # Independent changes of one physical supply, with all other
        # copies fixed. Average the two first moments, not their product.
        for copy in range(3):
            one_f = sum(dslot[rot.index(copy)] for rot in rotations)/3
            one_q = sum(dmetric for rot in rotations if rot[shared] == copy)/3
            close([one_f, one_q], [df/3, dmetric/3], "rotated Omega derivatives")
        close(dcar, [sum(dcar)/2]*2, "CAR copies agree by r,s exchange")
        for out, v in ((f, df), (q, dq)):
            want = sum(out["gradient"][key]*d for key, d in dvalues.items())
            close(inv*float(nu_h_inv2)*v, inv*want, "physical first variation", 2e-9)

    for r, i in product(axes, repeat=2):
        du = np.zeros_like(u)
        du[r, i] = 1
        check({f"u/{r}/{i}": 1}, (addr[f"u/{r}"], CREATORS[i]), du)
    for name in links:
        for ij in planes:
            H = gen(*ij)
            dM = H@link[name]
            a = addr["M/"+name]
            check({f"M/{name}/{i}/{j}": dM[i, j] for i, j in product(axes, repeat=2)},
                  (a, mm(dg(H), blocks[a])))
    for i, name in enumerate(locations):
        for j, grade in enumerate((0, 15)):
            dpsi = np.zeros_like(psi)
            dpsi[i, j] = 1
            check({f"X/{name}/{grade}": 2*sqrt(p)/S}, dpsi=dpsi)
    print("A11 values and local tangents: 16 coframe, 16 x 6 Lorentz, 10 matter")


if __name__ == "__main__":
    geometry()
    selectors()
    differential()
    print("256 address blocks. Conditional compact Julia signs. GR_closed=false")
