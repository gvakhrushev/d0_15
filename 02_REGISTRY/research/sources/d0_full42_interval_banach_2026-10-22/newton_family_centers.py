#!/usr/bin/env python3
"""Family certificate driver: Newton centers for PF-weight one-parameter path.

For t in a probe list, weights become (1+t, 1-t) (PF direction of the open
family from EXP-A4D). This driver computes a new high-precision center z*(t)
by Newton on grad S = 0 of the SAME certified model (certified_model.CQ with
parameterized weights), writing center_family_t<T>.json consumed by
check_family_t.py (parameterized copy of the certified Banach checker).

Step budget: weights enter the price holomorphically; the certified root at
t=0 lies in a ball of radius 1e-24; the expected root drift is O(1e-3*|t|)
(measured dS/dkappa ~ 6.5e-5, preconditioner norm < 40). Newton is seeded
from the previous center, so each step's basin is the certified ball of the
previous step.
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
from decimal import Decimal, getcontext
from mpmath import mp

HERE = Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(HERE))
from certified_model import CQ, CENTER

TS = ["0.000001", "0.000003", "0.00001"]

def grad_at(ctx, weights, z, df):
    g = []
    for k in range(len(z)):
        zk = z.copy()
        zk[k] = ctx.mpc(zk[k], df)
        g.append(CQ(ctx, weights=weights).price(zk).imag / df)
    return g

def newton_center(ctx, weights, z0, log=print):
    z = [ctx.mpf(v) for v in z0]
    n = len(z)
    df = ctx.mpf("1e-45")
    dj = ctx.mpf("1e-30")
    for it in range(40):
        t0 = time.monotonic()
        g = grad_at(ctx, weights, z, df)
        gmax = max(abs(v) for v in g)
        log(f"  iter {it}: |g|inf={mp.nstr(gmax,5)} ({time.monotonic()-t0:.1f}s)", flush=True)
        if gmax < ctx.mpf("1e-90"):
            break
        H = [[ctx.mpf(0)] * n for _ in range(n)]
        for i in range(n):
            zi_p = z.copy(); zi_p[i] = zi_p[i] + dj
            zi_m = z.copy(); zi_m[i] = zi_m[i] - dj
            gp = grad_at(ctx, weights, zi_p, df)
            gm = grad_at(ctx, weights, zi_m, df)
            for k in range(n):
                H[i][k] = (gp[k] - gm[k]) / (2 * dj)
        dx = ctx.lu_solve(ctx.matrix(H), -ctx.matrix(g))
        z = [z[k] + dx[k] for k in range(n)]
    else:
        raise SystemExit("newton did not converge")
    return z

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ts", nargs="*", default=TS)
    args = ap.parse_args()
    getcontext().prec = 200
    mp.dps = 150
    ctx = mp
    z_prev = [ctx.mpf(v) for v in CENTER["z42"]]
    results = []
    for t in args.ts:
        weights = (str(1 + ctx.mpf(t)), str(1 - ctx.mpf(t)))
        print("t =", t, flush=True)
        z_new = newton_center(ctx, weights, z_prev)
        drift = max(abs(z_new[k] - z_prev[k]) for k in range(42))
        dec = [mp.nstr(v, 110, strip_zeros=False) for v in z_new]
        out = {"t": t, "weights": list(weights), "center": dec,
               "drift_from_prev": mp.nstr(drift, 6)}
        fn = HERE / f"center_family_t{t}.json"
        fn.write_text(json.dumps(out, indent=1) + "\n")
        results.append({"t": t, "drift": mp.nstr(drift, 6), "file": fn.name})
        print("t =", t, "drift =", mp.nstr(drift, 6), flush=True)
        z_prev = z_new
    print(json.dumps(results, indent=1))

if __name__ == "__main__":
    main()
