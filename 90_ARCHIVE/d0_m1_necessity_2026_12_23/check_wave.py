"""Independent geometry calculation and the original two-sided integer responses.

Run with --repo PATH at the pinned #334 tree. Without --repo use this file's
self-contained package or the verified Git working tree. The geometric calculation does not import the D0 probe.
"""
import argparse
import contextlib
import hashlib
import io
import json
import sys
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

FOLLOWUPS = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups")
KERNEL = FOLLOWUPS / "2026-12-18" / "check_gr_execution.py"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def geometry():
    """Calculate the Levi-Civita curvature, scalar wave equations and stress."""
    import sympy as sp

    u, v, x, y, a, b, c = sp.symbols("u v x y a b c", real=True)
    coords = u, v, x, y
    d = sp.symbols("d", real=True)
    f = 2*x*y + a*x*x + d*(x*x-y*y)
    e = sp.Matrix([[f+sp.Rational(1, 2), 1, 0, 0],
                   [f-sp.Rational(1, 2), 1, 0, 0],
                   [0, 0, 1, 0], [0, 0, 0, 1]])
    eta = sp.diag(1, -1, -1, -1)
    g = sp.simplify(e.T * eta * e)
    gi = sp.simplify(g.inv())
    require(g.det() == -1 and e.det() == 1, "coframe and volume")
    axes = range(4)
    G = {(l, i, j): sp.simplify(sum(
        gi[l, k] * (sp.diff(g[k, j], coords[i]) + sp.diff(g[i, k], coords[j])
                    - sp.diff(g[i, j], coords[k])) for k in axes) / 2)
        for l, i, j in product(axes, repeat=3)}

    def riemann(l, i, j, k):
        return sp.simplify(sp.diff(G[l, i, k], coords[j]) - sp.diff(G[l, i, j], coords[k]) +
                           sum(G[l, m, j] * G[m, i, k] - G[l, m, k] * G[m, i, j]
                               for m in axes))

    ric = sp.Matrix(4, 4, lambda i, j: sum(riemann(l, i, l, j) for l in axes))
    scalar = sp.simplify(sp.trace(gi * ric))
    einstein = sp.simplify(ric - g * scalar / 2)
    require(einstein == sp.diag(2*a, 0, 0, 0), "all sixteen Einstein components")
    require(riemann(2, 0, 3, 0) == 2, "nonzero mixed tidal component")
    # Check the frame connection without using the Einstein equations.
    plus = sp.Matrix([1, 1, 0, 0])
    grad = sp.Matrix([0, 0, sp.diff(f, x), sp.diff(f, y)])
    spin = grad * plus.T * eta + plus * grad.T
    require(spin.T * eta + eta * spin == sp.zeros(4), "Lorentz connection")
    for i in axes:
        om = spin if i == 0 else sp.zeros(4)
        gamma = sp.Matrix(4, 4, lambda l, j: G[l, i, j])
        require(sp.simplify(e.diff(coords[i]) + om * e - e * gamma) == sp.zeros(4),
                "every component of the tetrad postulate")
    stress = sp.zeros(4)
    for phi in (b*u, c*u):
        p = sp.Matrix([sp.diff(phi, coord) for coord in coords])
        flux = gi * p
        require(sp.simplify(sum(sp.diff(flux[i], coords[i]) for i in axes)) == 0,
                "Box phi with constant volume")
        stress += sp.Rational(3, 2)*(2*p*p.T - g*(p.T*flux)[0])
    tensor = sp.simplify(einstein - stress)
    residual = 2*a - 3*(b*b+c*c)
    require(tensor == sp.diag(residual, 0, 0, 0), "Einstein-matter residual")
    # Do not vary only along the null wave ansatz.
    raised = gi * tensor * gi
    frame_row = []
    for mu, nu in product(axes, repeat=2):
        de = sp.zeros(4)
        de[mu, nu] = 1
        dg = de.T*eta*e + e.T*eta*de
        frame_row.append(sp.simplify(-sp.trace(raised * dg)/2))
    reference = [0]*16
    reference[1], reference[5] = -residual, residual
    require(frame_row == reference, "independent frame tests, signs and magnitude")
    # The actual four centres in D0M1Price.lean.
    chart = {}
    for first, second in product((0, 1), repeat=2):
        sub = {a: sp.Rational(3*first,32), b: sp.Rational(second,4), c: 0}
        exact = sp.simplify(residual.subs(sub))
        require(exact == sp.Rational(3,16)*(first-second), "four wave centres")
        chart[f"{first}{second}"] = str(exact)
    return {"G_uu": str(einstein[0, 0]), "R_xuyu_up": "2", "scalar_curvature": str(scalar),
            "residual_uu": str(residual), "lean_centres": chart, "coframe_entries": [1, 5]}


def readout(d0, n, i, j, defect):
    """Recover a dyadic transverse profile, with no inexact datatypes."""
    raw = d0.mixed_wave(n, i, j, defect)

    def exact(x):
        row = raw(x)
        integers = tuple(int(z) for z in row)
        require(integers == row, "off-lattice data would require rounding")
        return integers
    return exact


def probe(d0, markers, n, i, j, multiplier, defect):
    T = multiplier * n**12
    window = (n//8)**4
    require(n % 16 == 0 and n > 0, "complete window")
    rows = d0.issued_differences(n, readout(d0, n, i, j, defect), markers,
                                 widths=(n**6, T))
    unit = 32*(2*T)**4//n**8
    require(unit*n**8 == 32*(2*T)**4, "integral gain after both passes")
    bound = Q(73728*window*n**8, T)
    require(bound == Q(18, multiplier), "volume and resolution")
    # There are 192 active losses per start, with 3 folded factors and
    # L=16T. The common positive multiplicity q D_2 cancels on this copy.
    G = 192*3*(16*T)**3*window
    require(Q(16*G, unit) == bound, "the integer capacity is on the same gain")
    require(len(rows) == 74 and all(len(row) == 2 for row in rows), "every signed probe")
    failures, live, peak, sparse = [], [], Q(0), []
    for k, pair in enumerate(rows):
        for sign, raw in zip((-1, 1), pair):
            require(type(raw) is int and raw % 16 == 0, "integer mismatch on a joint old name")
            scaled = Q(raw, unit)
            peak = max(peak, abs(scaled))
            if raw:
                live.append(k)
                sparse.append([k, sign, str(scaled)])
            ok = abs(raw)//16 <= G
            require(ok == (abs(scaled) <= bound), "signed access without cancellations")
            if not ok:
                failures.append([k, sign])
    # Symmetric contrasts retain evidence that an allowed cap passed a nonzero price.
    contrast = [Q(y-x, 2*unit) for x,y in rows]
    require(all(abs(v - (-2*defect if k == 1 else 2*defect if k == 5 else 0))
                <= Q(1, n) for k,v in enumerate(contrast)), "all-signed wave check")
    return {"n": n, "xy": [i,j], "s": multiplier, "a": str(defect),
            "peak": str(peak), "budget": str(bound), "refused": failures,
            "reported": sparse, "contrast": [str(contrast[1]), str(contrast[5])]}


def connection_density():
    """Evaluate the constant-coefficient connection rows of (Ск36) exactly.

    Compute the commutators independently of the supplied integer kernel.
    Divided differences of the constant coefficients vanish in the interior.
    The translation column gives the auxiliary y rows.
    """
    import sympy as sp
    from itertools import combinations
    eta = sp.diag(1, -1, -1, -1)
    basis = []
    for a, b in combinations(range(4), 2):
        z = sp.zeros(4)
        z[b, a], z[a, b] = 1, -eta[a,a]*eta[b,b]
        require(z.T*eta + eta*z == sp.zeros(4), "Lorentz basis")
        basis.append(z)
    omega = [basis[0],sp.zeros(4),sp.zeros(4),sp.zeros(4)]
    rows = {}
    for field in range(2):
        for j, b in product(range(4),range(6)):
            d = [sp.zeros(4) for _ in range(4)]
            d[j] = basis[b]
            value = 0
            for r, t in product(range(4), repeat=2):
                F = (d[r]*omega[t] - omega[t]*d[r]
                     + omega[r]*d[t] - d[t]*omega[r])
                value += F[r,t]*eta[t,t]/4
            if value:
                rows[16+24*field+6*j+b] = value
        for t in range(4):
            value = sum((omega[r][r,t] - omega[t][r,r])/4 for r in range(4))
            if value:
                rows[66+4*field+t] = value
    expected = {31:Q(1,2),38:Q(1,2),55:Q(1,2),62:Q(1,2),67:Q(1,4),71:Q(1,4)}
    require(rows == expected, "torsion and auxiliary response coefficients")
    return {str(k):str(v) for k,v in sorted(rows.items())}


def spin(d0, markers, n, s, amplitude):
    """One uniform old record. The four active rotations belong to both sectors."""
    T = n**12*s
    m = n**6
    data = [0]*74
    for i in (0,5,10,15,64,65):
        data[i] = m
    data[16] = data[40] = int(n**4*amplitude)
    require(Q(data[16],m) == Q(amplitude,n*n), "raw link K = h^2 times boost")
    raw = d0.issued_differences(n,lambda _:tuple(data),markers,widths=(m,T))
    unit = 32*(2*T)**4//n**8
    G = 192*3*(16*T)**3*(n//8)**4
    budget = Q(18,s)
    require(unit*n**8 == 32*(2*T)**4 and Q(16*G,unit) == budget, "spin gain")
    require(len(raw)==74 and all(len(r)==2 for r in raw), "full independent input list")
    visible,refused,peak = {},[],Q(0)
    k_rows = (31,38,55,62)
    for i,row in enumerate(raw):
        target = Q(amplitude,2) if i in k_rows else Q(amplitude,4*n) if i in (67,71) else Q(0)
        pair = []
        for sign,delta in zip((-1,1),row):
            require(type(delta) is int and delta%16 == 0, "integer spin response")
            value = Q(delta,unit)
            require(abs(sign*value-target) <= Q(1,n), "raw signed link asymptotic")
            peak = max(peak,abs(value))
            pair.append(str(value))
            if abs(delta)>16*G:
                refused.append([i,sign])
        if any(row):
            visible[str(i)] = pair
    if amplitude:
        require(set(visible).issuperset(map(str,k_rows)), "four connection variations are live")
    else:
        require(not visible, "flat control has no paid response on these grids")
    return {"n":n,"s":s,"omega":str(Q(amplitude,n)),"K":str(Q(amplitude,n*n)),
            "peak":str(peak),"budget":str(budget),"visible":visible,"refused":refused}


def moving_centres(d0, markers):
    alt = []
    for k in range(3,9):
        n = 4**k
        s = (1 if k%2 else k+1)
        z = spin(d0,markers,n,s,int(s == 1))
        require(not z["refused"], "each level in the alternating schedule must pass")
        require(Q(z["peak"]) == (Q(1,2) if s==1 else 0), "two different raw limits")
        alt.append(z)
    same = [spin(d0,markers,4096,s,1) for s in (1,64)]
    require(not same[0]["refused"] and len(same[1]["refused"]) == 8, "fixed perturbation control")
    return {"affine_rows":connection_density(),"alternating":alt,"same_centre":same}


def integer_checks(root):
    path = (root/KERNEL).resolve()
    sys.path.insert(0, str(path.parent))
    import check_gr_execution as d0
    require(Path(d0.__file__).resolve() == path, "loaded the wrong counting program")
    with contextlib.redirect_stdout(io.StringIO()):
        markers = d0.literal_retention()
    # N_D=(n/8)^4. The free sites are one plaquette inside. Translation in
    # u and v is exact, so every such site is covered by this transverse loop.
    n = 64
    sites = range(-n//16+1, n//16-1)
    full = [probe(d0,markers,n,i,j,1,Q(1)) for i,j in product(sites, repeat=2)]
    require(len(full) == len(sites)**2 and all(not z["refused"] for z in full),
            "nonzero curvature residual must really pass at every interior site")
    require(all(z["contrast"] == ["-2","2"] for z in full), "independent nonzero contrasts")
    # Recompute the kernel, not a scalar change to the budget, when T changes.
    experiments = [(256,7,-9,1,1), (1024,8,12,1,1), (1024,8,12,8,1),
                   (1024,8,12,9,1), (1024,8,12,10,1), (1024,8,12,32,1),
                   (1024,8,12,32,0), (4096,103,52,1,1), (4096,103,52,64,1),
                   (1024,8,12,32,Q(1,8)), (4096,103,52,64,Q(1,8)),
                   (16384,-37,13,128,Q(1,8))]
    cases = [probe(d0,markers,*data) for data in experiments]
    for z in cases:
        peak, budget = Q(z["peak"]), Q(z["budget"])
        d = 2*Q(z["a"])
        if d < budget:
            require(peak < budget and not z["refused"], "strict positive margin")
        elif d > budget:
            require(peak > budget and z["refused"], "strict negative control")
        else:
            require(peak > budget and z["refused"], "one-sided excess at the exact boundary")
    return {"kernel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "transverse_sites": len(full), "all_interior_centres": len(sites)**4,
            "interior": full, "controls": cases, "motion": moving_centres(d0,markers)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    local = Path(__file__).resolve().parent
    auto = local / "repo" if (local / "repo").is_dir() else local.parents[1]
    parser.add_argument("--repo",type=Path,default=auto)
    parser.add_argument("--out",type=Path)
    opts=parser.parse_args()
    result = {"geometry":geometry(), "integers":integer_checks(opts.repo)}
    raw = json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2)+"\n"
    if opts.out is None:
        print(raw, end="")
    else:
        opts.out.write_text(raw, encoding="utf-8")
        print("checked geometry and all 148 signs at every sampled site")
        for z in result["integers"]["controls"]:
            print(z["n"], z["s"], z["a"], z["budget"], z["peak"], len(z["refused"]))
        for z in result["integers"]["motion"]["alternating"]:
            print("connection", z["n"], z["s"], z["omega"], z["peak"], len(z["refused"]))


if __name__ == "__main__":
    main()
