"""Read the two pinned observations and keep each covariance block attached to its labels."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import io
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MANIFEST = HERE.parent / "phi_step_h_desi_dr2_manifest.json"
VERDICT = HERE.parent / "phi_step_h_desi_dr2_verdict.json"
SUMMARY = HERE.parent / "desi_bao_sde_real_data_summary.json"
ARCHIVED = ROOT / "02_REGISTRY/audit_2026_12_29/inputs/bao.json"
HASHES = {
    MANIFEST: "ee9a2bf97906f2e83970fc13e7a32323477073c5554d2f0d8c7d3cd806698382",
    VERDICT: "4581540930144e76f2e222f7a86d17afe0b83b5bf3e5de990964bc6c913d3e26",
    SUMMARY: "ddabce32729a2f610c0963847661e2e6289498eb0e93c4b2e88ca8e4900a1377",
    ARCHIVED: "65d7e82e48840c07df76a35ff8650daf39cc3b3189f1b17a5adaec5acf479f3a",
    HERE / "reference.csv": "b7e9eb13c886c17072ad2d6175eedf62616542c1f815484c2dc74bccb2e947ee",
}
Z = (0.295, 0.510, 0.706, 0.934, 1.321, 1.484, 2.33)
ORDER = ((Z[0], "DV_over_rs"),) + tuple(
    (z, kind) for z in Z[1:-1] for kind in ("DM_over_rs", "DH_over_rs")
) + ((Z[-1], "DH_over_rs"), (Z[-1], "DM_over_rs"))
REDSHIFT = np.array([z for z, _ in ORDER])


def require(test, message):
    if not test:
        raise ValueError(message)


def pinned(path, expected=None):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == (HASHES[path] if expected is None else expected),
            f"SHA-256 mismatch for {path.name}")
    return raw.decode("utf-8")


@dataclass(frozen=True)
class Data:
    y: np.ndarray
    cov: np.ndarray

    def select(self, redshifts):
        """Only whole redshift blocks are valid selections."""
        chosen = tuple(redshifts)
        require(chosen and len(set(chosen)) == len(chosen) and set(chosen) <= set(Z),
                "invalid selection of redshift blocks")
        take = np.flatnonzero(np.isin(REDSHIFT, chosen))
        return take, self.y[take], self.cov[np.ix_(take, take)]


def indexed(labels, answers, covariance, *, reference=None):
    """Canonicalize an already labelled table. A trusted matrix detects row-only shuffles."""
    n = len(ORDER)
    require(len(labels) == n and set(labels) == set(ORDER), "unexpected measurement labels")
    y, c = np.asarray(answers, dtype=float), np.asarray(covariance, dtype=float)
    require(y.shape == (n,) and np.isfinite(y).all() and (y > 0).all(), "invalid answer")
    require(c.shape == (n, n) and np.isfinite(c).all() and np.array_equal(c.T, c),
            "invalid covariance")
    perm = [labels.index(key) for key in ORDER]
    y, c = y[perm], c[np.ix_(perm, perm)]
    require(not np.any(c[REDSHIFT[:, None] != REDSHIFT[None, :]]),
            "cross-block covariance forbids independent block scoring")
    try:
        np.linalg.cholesky(c)
    except np.linalg.LinAlgError as exc:
        raise ValueError("covariance is not positive definite") from exc
    if reference is not None:
        require(np.array_equal(c, reference.cov), "covariance belongs to different rows")
    y.setflags(write=False)
    c.setflags(write=False)
    return Data(y, c)


def load(folder=None):
    manifest = json.loads(pinned(MANIFEST))
    require(manifest["sample_data"] is False and manifest["no_refit"] is True and
            manifest["dataset_id"] == "DESI_DR2_GAUSSIAN_BAO_ALL_GCcomb", "unexpected release")

    def source(name):
        path = ROOT / manifest[name + "_local_path"]
        return pinned(path if folder is None else Path(folder) / path.name, manifest[name + "_sha256"])

    rows = [line.split() for line in source("mean").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    labels = tuple((float(z), kind) for z, _, kind in rows)
    require(labels == ORDER, "release order changed")
    covariance = np.loadtxt(io.StringIO(source("covariance")))
    return indexed(labels, [float(y) for _, y, _ in rows], covariance)
