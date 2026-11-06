# Original source-effect rank candidate: portable Lean capsule

This capsule prepares a concrete candidate for the existing
`OriginalBookEffectSpanCertificate.source_span_of_packed_certificate`. It
reifies all 128 recorded paths and 128 row-major parity coordinates from the
pinned original histories; it compares the resulting entire packed computed
table with the historical saved numerical matrix in one `native_decide`
computation. It then rebuilds the original saved matrix/right inverse, its
determinant consequence, and the proposed final consuming theorem. The
coordinates enumerate even-index/even-index entries in row-major order, then
odd-index/odd-index entries in row-major order.

**Status: candidate, not proved here.** The local macOS attempt passed its
memory preflight but its equality stage exceeded the 3 GiB sampled process-tree
limit and was stopped. No equality `.olean` was produced; see
`local_attempt.json`. The Linux computation has not yet been executed. Neither
this capsule nor a successful finite rank result establishes physical admission
or GR closure (`GR_closed=false`).

## Reproduce on one Linux runner

Use a clean checkout containing this capsule and the exact inputs listed in
`manifest.json`, with the compatible Lean 4.30.0 toolchain and already-built
`.lake` dependencies for `OriginalBookResidueWords`,
`OriginalBookResidueJuliaPairs`, and `OriginalBookEffectSpanCertificate`.
A cache alone is an input, not a proof of its correspondence to the source;
the runner records the three `.olean` hashes and verifies they do not change,
but does not authenticate the transitive cache. Build those dependencies using
the repository's build process before running this capsule. Nothing is fetched
or rebuilt automatically.

From the checkout root, with an existing output parent outside the checkout:

```sh
report=02_REGISTRY/research/sources/d0_proof_architecture_formalization_2026-10-24/reports/original_effect_rank_2026-11-06
python3 -B "$report/reify_inputs.py" --verify
python3 -B "$report/run_capsule.py" --checkout "$PWD" \
  --output "$RUNNER_TEMP/d0-original-effect-rank" --max-rss-gib 6
```

Set `RUNNER_TEMP` to an existing writable directory outside the checkout. The
output directory must not exist. `--prepare-only` verifies pinned sources and
writes generated Lean sources without running Lean; its successful result is
not a proof. Full execution needs Linux `/proc/meminfo`, `ps`, `nice`, Python 3,
Git and Lake. It checks cgroup v2 limits where available, refuses unsupported
cgroup v1 memory accounting, requires at least the larger of 4 GiB and the RSS
limit plus 1 GiB available, checks disk and other Lean jobs, and takes the
repository's coordinated Lake lock. The process-group RSS and remaining memory
are **sampled**; Lean `-M` is also set, but these are not a kernel job hard
limit. Select the RSS value according to the actual runner. Each stage has a
900-second default timeout, adjustable with `--timeout-seconds` up to 7200.
The runner refuses existing output, never restarts a stage, and writes logs and
a receipt in the external output directory.

The original matrix and right-inverse sources are read from their tracked
historical files and checked by SHA-256. A scratch copy of the determinant source
changes only its import; `manifest.json` pins that generated result. For the
first equality stage only, a scratch definition of the numerical `A` is
extracted from the pinned original source; the final theorem attempts to prove
its definitional equality to the original `A`. The saved inverse and packed
table equality use `native_decide`: their generated native-computation axioms
are part of the trust boundary, not a kernel-only numeric certificate. The
final log prints the theorem and its axioms explicitly. A successful receipt
must be assessed with these logs and all remaining source, physical and cache
assumptions; preparation alone is not success.
