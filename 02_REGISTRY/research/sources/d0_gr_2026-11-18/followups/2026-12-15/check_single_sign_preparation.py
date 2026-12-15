"""JU. Bind five source preparations and a single SITE to the compact signs.

Use A25 slot identifiers as names, not as a requirement to allocate all
the omitted banks. The error is on the canonical RAW input, uniformly on
SAM and the protected data. This does not replay the giant native streams,
identify A25's marked history or establish a physical price or admission.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
import gzip
import json
import sys

import numpy as np

from check_compact_julia import (D, ETA, S, binding, close, direct, load,
                                 mm, p, require, sites)

sys.path[:0] = [str(direct/"round25"), str(direct.parent/"open/round25")]
from h1_namespace import car_layout, choi_layout, site_layout
import targets as b25


def layout():
    plan = load("round25/H1_NAMESPACE_PLAN.json")
    g = plan["layout"]
    reserved = [*g["spin"], g["aux_arbitrary"], g["oldRIGHT_witness"], g["port"]]
    wires = reserved+g["SAM"]+g["SITE"]
    require(len(g["SAM"]) == 2688 and len(g["SITE"]) == 8 and
            site_layout(plan)["SITE"] == g["SITE"], "single external SITE and SAM")
    selected = (392, 393, 394, 1342, 1343)
    stages = load("round25/GLOBAL_H1_PLAN.json")["forward_stage_schedule"]
    require([s for s in stages if s["kind"] == "SITE" or s.get("slot") in selected] ==
            [{"kind": "SITE"}]+[{"kind": "SOURCE", "slot": i} for i in selected],
            "retained loader order")
    for i, ident in enumerate(selected):
        slot = plan["source_slots"][ident]
        name = tuple(slot[k] for k in ("kind", "bank", "walk", "copy"))
        if i < 3:
            require(name == ("Choi", "f", "S1", i), "A22 f, independent preparations")
            local = choi_layout(plan, slot)
            require(slot["source"] == local["choi_output"]+local["choi_input"]+local["address"]
                    and [len(local[k]) for k in ("choi_output", "choi_input", "address")] ==
                    [5, 5, 12] and len(slot["private"]) == 24, "A22 Choi and private")
        else:
            require(name == ("CAR", "q", "T1", i-3), "A24 q, independent preparations")
            local = car_layout(plan, slot)
            require(slot["source"] == local["grade"]+local["internal_SITE"]
                    and [len(local[k]) for k in ("grade", "internal_SITE", "RIGHT")] ==
                    [4, 8, 7] and len(slot["private"]) == 3, "A24 CAR and private")
        require(all(local[k] == g[k] for k in ("SAM", "port", "spin", "oldRIGHT_witness")),
                "shared controls and route")
        wires.extend(slot["source"]+slot["private"]+slot.get("RIGHT", []))
    require(len(wires) == len(set(wires)) == len(reserved)+2688+8+3*46+2*22,
            "separate private wires, internal sites, RIGHT and all actual births")


def catalogues():
    # Exhaust every local pattern, not a sample of the 2^2688 names.
    groups = defaultdict(list)
    for i, c in enumerate(b25.COORD):
        require(c["sam_index"] == i, "SAM bit order")
        groups[c["kind"], tuple(c["site"]), c.get("role")].append(i)
    coframe = load("round20/COFRAME_ANGLE_LIBRARY.json")["catalogue"]
    require(coframe["f"] == coframe["q"], "identical coframe names and angles")
    proper = json.loads(gzip.decompress(
        (direct.parent/"open/round42/PROPER_LINK_ANGLE_LIBRARY.json.gz").read_bytes()))
    rows = {"coframe": iter(coframe["f"]), "proper_link": iter(proper["catalogue"]["f"])}
    active = set()
    for a in b25.ADDR[1:]:
        kind = "proper_link" if a["kind"] == "proper_link" else "coframe"
        x, r = tuple(a["site"]), a["direction"]
        ids = groups[kind, x, r]
        names = [b25.COORD[i] for i in ids]
        if ids:
            labels = ([z["component"] for z in names] if kind == "coframe" else
                      [tuple(z["generator"]) for z in names])
            require(labels == (list(range(4)) if kind == "coframe" else
                               list(combinations(range(4), 2))), "full physical directions")
        active.update(ids)
        for pat in product((0, 1), repeat=len(ids)):
            suffix = "".join(map(str, pat)) or "fixed"
            xy = f"{x[2]}{x[3]}"
            if kind == "coframe":
                family = f"c_{r}_{xy if r == 1 else '00'}_{suffix}"
            else:
                family = (f"f_base_{xy}_{suffix}" if r == 0 else
                          f"f_base_identity_{suffix}" if ids else "identity")
            item = next(rows[kind])
            require(item == dict(address=a["a"], SAM_indices=ids, SAM_pattern=list(pat),
                                 family_id=family), "A20/B42 f selector")
    require(all(next(it, None) is None for it in rows.values()) and len(active) == 64*40,
            "all geometric selectors")
    car = iter(load("round18/MATERIAL_PREPARATION_LIBRARY.json")["catalogue"]["q"])
    for i, x in enumerate(b25.SITES):
        ids = groups["matter", x, None]
        require(not ids or [b25.COORD[j]["grade"] for j in ids] == [0, 15], "CAR grades")
        require(active.isdisjoint(ids), "CAR and geometry names do not conflict")
        active.update(ids)
        for pat in product((0, 1), repeat=len(ids)):
            suffix = "".join(map(str, pat)) or "fixed"
            require(next(car) == dict(site=i, site_coordinates=list(x), SAM_indices=ids,
                                      SAM_pattern=list(pat), vector_id=f"q{x[0]}_{suffix}"),
                    "A18 q selector in A24")
        site = sites[i]
        require(tuple(site["site"]) == x and site["SITE_index"] == i
                and F(site["PF_probability"]) == F(int(b25.COUNT[i]), 10946)
                and F(site["inverse_PF_once"])*F(site["PF_probability"]) == F(1, S),
                "one B45 PF weight")
    require(next(car, None) is None and active == set(range(2688)), "common chart coverage")


def chart():
    # B25 uses u as columns, not additive variations of e. Its generators
    # are in so(eta), so exp(theta) preserves the metric for every label.
    # On this family R2(U)=U identically. A generic dirty link need not.
    for H in (*b25.GENERATORS.values(), b25.N2, b25.N3):
        require(not np.any(mm(H.T, ETA)+mm(ETA, H)), "Lie algebra")
    require(all(not np.any(mm(mm(A, B), C))
                for A, B, C in product((b25.N2, b25.N3), repeat=3)), "base exponential")
    require(D == 32*b25.A and binding["A_active"] == b25.A
            and b25.SAMP == 2**-30, "aggregate and B25 chart dimensions")
    # Additional numerical convention check at a noncentral shared vertex.
    name = [int((i*i+3*i+1) % 7 < 3) for i in range(2688)]
    f, q = b25.fields("f", name), b25.fields("q", name)
    u, link, psi = b25.fields("current_mark", name)
    require(np.array_equal(f[0], q[0]) and np.array_equal(q[0], u)
            and np.array_equal(f[1], link) and np.array_equal(q[2], psi)
            and not np.any(f[2]) and not np.any(q[1]-np.eye(4)), "same u, U and Psi")
    close(np.einsum("...ki,kl,...lj->...ij", link, ETA, link), ETA, "proper links")
    close(np.linalg.det(link), 1, "link orientation")
    for a in b25.ADDR[1:]:
        z, r = b25.INDEX[tuple(a["site"])], a["direction"]
        block = b25.bank_julia(f, a["a"])
        if a["kind"] == "proper_link":
            close(2*block[:16, :16], b25.exterior(link[z, r]), "all exterior grades")
        else:
            close(block[[1, 2, 4, 8], 0], u[z, :, r], "vacuum to coframe column")
    for z, x in enumerate(b25.SITES):
        m = np.einsum("ij,j->i", b25.car_map(q[2][z]), b25.MSTAR)
        close(m[[0, 15]], psi[z], "current material amplitudes")
        norm = sum(b25.chi_ref(x, r)**2 for r in range(128))
        close(2*m[1]*m[[0, 15]]*norm, 2*np.sqrt(p)*psi[z]/S, "RIGHT spectator")
    print("SAM 2688, one PF SITE, 3 f Choi and 2 q CAR, 182+8 RAW before processor")


def literal(row):
    return {k: int(row[k]) for k in ("G_port", "G_other", "CX", "SourceI")}


def inverse(c):
    return dict(G_port=c["G_port"]+c["G_other"], G_other=0,
                CX=c["CX"]+6*c["G_other"],
                SourceI=3*c["SourceI"]+4*(c["G_port"]+c["G_other"]))


def certificate():
    choi = load("round22/FULL_CHOI_BANK_PLAN.json")
    car = load("round24/FULL_CAR_SOURCE_PLAN.json")["all7_banks"]["q"]
    site = load("../open/round45/SITE_NATIVE_PLAN.json")
    gates = load("round14/NATIVE_BOOLEAN_ANGLE.json")
    calls = reverse = 0
    for n, inv, prefix in ((3, choi["native_inventories"]["f"], "RAW_prepared"),
                           (2, car["native"], "source"), (1, site["native_inventories"], "SITE")):
        count = literal(inv[prefix+"_forward"])
        require(inverse(count) == literal(inv[prefix+"_literal_inverse"]), "paid inverse")
        calls += n*sum(count.values())
        reverse += n*sum(inverse(count).values())
    require(calls.bit_length() == 4177, "fixed native loader total")
    # Enumerate signed transpositions on the active support only. Global
    # +/- sign outside it uses the same address controls. No phase on
    # untouched RIGHT. One transposition uses <=131 Gray path toggles and
    # two endpoint phases with <90 literals each, hence <512 logical gates
    # per pattern including the clean conjunction and its literal inverse.
    geo = 256*12*(1+24*16**6*133)*512
    mat = 256*12*66*(1+8*4**2*133)*512
    # A13 seven trials each, two first successes, one eight-row post,
    # H tests, signs and global READY. Each of <2^19 decoder boundaries
    # needs <=4 passes of <=121 borrows plus row and flag work.
    decoders = 7*256*2*(12+66)
    require(decoders < 2**19 and decoders*1800+2**20 < 2**30, "A13 budget")
    # B31 zeroing + 28 attempts + 228 router gates, disjoint RAW sources.
    # 2^14 extra zeros suffice for decoder scratch, records and flags.
    # Include 4 RAW switch wires and up to 1024 final exact port calls.
    helper = 1788*(1713+228)+11*2**14+1024
    logical = geo+mat+2**30+helper
    require(logical < 2**60, "JU circuit budget excluding the six native loaders")
    k = int(gates["k"])
    # A14 bounds cover both forward macros and literal inverses used
    # within the new circuit. Reversing the entire stream costs <=11x.
    core = logical*(96*k+140)
    require(k.bit_length() == 4111 and calls+core < 2**4178, "forward budget")
    echo = calls+core+2+reverse+11*core
    print("loader forward/reverse bit lengths", calls.bit_length(), reverse.bit_length(),
          "new forward < 2^4178, literal echo <", f"2^{echo.bit_length()}")
    # The hybrid telescopes on the IDEAL intermediate preparation, so
    # the next fresh private input is still the required product RAW.
    def error(row):
        return F(int(row["error_numerator_hex"], 16), int(row["error_denominator_hex"], 16))
    u, delta, ec, all_c = [F(int(a, 16), int(b, 16)) for a, b in
                           zip(choi["exact_error_numerators_hex"], choi["exact_error_denominators_hex"])]
    require(ec == 4*u+2*delta and all_c == 1260*ec and delta == F(1, 2**3264),
            "A22 clean-private bound")
    macro = F(gates["certificate"]["every_macro_error_upper"])
    require(macro == F(1, 2**4096) and error(site) == 18*delta and
            error(car) < F(1, 2**3259), "A14/B45/A24 bounds")
    eta = 3*ec+2*error(car)+error(site)+2**60*macro
    require(eta < F(1, 2**3241), "canonical input bound")
    print("eta * 2^3240", float(eta*2**3240), "compressed reflection error < 2^-3240")


if __name__ == "__main__":
    layout()
    catalogues()
    chart()
    certificate()
    print("JU conditional loader and circuit bounds. GR_closed=false")
