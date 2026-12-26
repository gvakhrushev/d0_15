"""Post hoc sensitivity of Book 08.48. Does not alter the registered comparison."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "04_CERTIFICATES"))
import vp_desi_bao_sde_real_data as b
from cert_runtime import pinned_input

data = json.loads(b.MANIFEST.read_text())
mean, cov = (
    pinned_input(
        data[k + "_local_path"], data[k + "_sha256"], data[k + "_url"], fetch=True
    )
    for k in ("mean", "covariance")
)
raw = b.calculate(mean.read_text(), cov.read_text(), data)
assert raw["delta_chi2_sde_minus_flat"] == -10.159085338
y = np.loadtxt(mean, usecols=1)
C = np.loadtxt(cov)
z = np.array([t for t, k in b.ORDER])
omega = b.OMEGA_M


def fit(kind, idx, fixed):
    y0 = y[idx]
    C0 = C[np.ix_(idx, idx)]

    def evaluate(om):
        b.OMEGA_M = om
        f = b.vector(kind)[idx]
        u = np.linalg.solve(C0, f)
        a = (u @ y0) / (u @ f)
        err = y0 - a * f
        return err @ np.linalg.solve(C0, err), a

    if fixed:
        om = omega
    else:
        g = np.linspace(0.05, 0.6, 56)
        j = np.argmin([evaluate(x)[0] for x in g])
        assert 0 < j < len(g) - 1
        r = minimize_scalar(
            lambda x: evaluate(x)[0],
            bounds=(g[j - 1], g[j + 1]),
            method="bounded",
            options={"xatol": 1e-11},
        )
        assert r.success
        om = r.x
    val, a = evaluate(om)
    b.OMEGA_M = omega
    return float(val), float(om), float(a)


for fixed in (True, False):
    print("fixed omega" if fixed else "profile omega in [0.05,0.60]")
    print("deleted_z flat_chi2 flat_Om flat_a pair_chi2 pair_Om pair_a delta_chi2")
    for omit in [-1, *np.unique(z)]:
        flat, pair = [fit(k, z != omit, fixed) for k in (lambda z: 0, b.theta)]
        print(
            "all" if omit == -1 else str(omit),
            *(f"{x:.6f}" for x in (*flat, *pair, pair[0] - flat[0])),
        )
print("Fixed-background, dimensionless DM/DH; illustrative forecasts only")
for zz in sorted(set(z))[1:]:
    i = next(i for i, (a, k) in enumerate(b.ORDER) if a == zz and k == "DM_over_rs")
    j = next(i for i, (a, k) in enumerate(b.ORDER) if a == zz and k == "DH_over_rs")
    preds = []
    for om, model in [
        (omega, lambda z: 0),
        (omega, b.theta),
        (0.297462, lambda z: 0),
        (0.309499, b.theta),
    ]:
        b.OMEGA_M = om
        v = b.vector(model)
        preds.append(v[i] / v[j])
    print(
        zz,
        *(f"{x:.8f}" for x in preds),
        f"fixed shift {100*(preds[1]/preds[0]-1):.4f}%",
    )
b.OMEGA_M = omega
u = np.zeros(len(y))
for i, (z0, k) in enumerate(b.ORDER):
    if z0 in (0.706, 0.934):
        u[i] = (1 if z0 == 0.706 else -1) * (1 if k == "DM_over_rs" else -1)


def contrast(v):
    return u @ np.log(v)


print("data contrast, linearized sd", contrast(y), np.sqrt((u / y) @ C @ (u / y)))
for om in (0.2, 0.25, 0.297462, 0.309499, omega, 0.35, 0.4):
    b.OMEGA_M = om
    null = contrast(b.vector(lambda z: 0))
    alt = contrast(b.vector(b.theta))
    print("Om, flat, two windows, difference", om, null, alt, alt - null)
b.OMEGA_M = omega
