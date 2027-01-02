# External Data Cache Manifest (Tier 2 Phenomenology)

`05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/` is excluded from Git via `.gitignore` (0 tracked files) to keep repository clones lightweight. None of these datasets are required for Tier 1 mathematical proofs (`D0.Spine`), `tools/validate_repo.py`, or `04_CERTIFICATES/vp_run_all_core_tracks.py`.

All datasets below belong strictly to **Tier 2 exploratory phenomenology** (Books 08–09 empirical/astrophysical comparisons).

## Expected Local Cache Layout

Total local cache size: **840.71 MB** (8 files across 6 public catalogs).

| Relative Path (under `05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/`) | Size (bytes) | Human Size | SHA-256 | Public Source |
|---|---:|---:|---|---|
| `desi_bao/desi_gaussian_bao_ALL_GCcomb_cov.txt` | 2,547 | 2.5 KB | `252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509` | DESI DR1 BAO covariance |
| `desi_bao/desi_gaussian_bao_ALL_GCcomb_mean.txt` | 472 | 0.5 KB | `9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585` | DESI DR1 BAO mean vector |
| `desi_qso/QSO_cat_iron_cumulative_v0.fits` | 816,203,520 | 778.4 MB | *(omitted — large binary FITS)* | DESI Iron cumulative QSO catalog |
| `gwosc/GWTC-v25.json` | 928,693 | 906.9 KB | `781bb3c1811dddc342f093c9f8ee803a78e7f21e894410d6ac328907fa28371a` | GWOSC GWTC event catalog |
| `icecube/hese12/LICENSE` | 7,652 | 7.5 KB | `e3a994d82e644b03a792a930f574002658412f62407f5fee083f2555c5f23118` | IceCube HESE 12-year release license |
| `icecube/hese12/data.tab` | 32,757 | 32.0 KB | `7feb92cf7f380cdc990b94c488096813e4499bcce6e136e2fe59c5bd115e422f` | IceCube HESE 12-year event table |
| `sdss_qso/SDSS_DR16Q_VII_289_vizier.tsv` | 23,264,557 | 22.2 MB | `e1d4a629222ebbe483b05fac4c25ce1ae06bdae59012bfa4d7e10ef5f23968f3` | SDSS DR16Q VizieR catalog (`VII/289`) |
| `sparc/MassModels_Lelli2016c.mrt` | 269,518 | 263.2 KB | `9108994b12cc401b94a1768beca61c53ec354779385c9c9cc571049f3043244c` | SPARC galaxy rotation mass models (Lelli et al. 2016) |

## Verification

Run `python3 -B tools/repo_health_audit.py` from the repository root to check local cache presence and verify that `_EXTERNAL_DATA_CACHE/` remains gitignored.
