# Active resonance and curved-stationarity research intake

The files named in [`INPUTS.json`](INPUTS.json) are the previously absent
sources from draft [#317](https://github.com/gvakhrushev/d0_15/pull/317) at
`a672878cb5b347017c7a8b6b559135a35c3ac3b8` and draft
[#202](https://github.com/gvakhrushev/d0_15/pull/202) at
`0362882dcf99b166dc45248a94407e63e8b1d975`. Their original Git blob and
SHA-256 values are recorded. These drafts retain ownership and remain open;
this intake does not change main's task states, registry statuses or claims.

The geometric and partial-stratum checks from #317 replayed in an isolated
copy with output ledgers matching byte for byte. Their original candidate
status and explicit residual/Fitting obstructions remain. All 49 Python
entrypoints imported from #202 completed successfully in an isolated copy;
the longest F4 control took 592 seconds and retains its stated finite-carrier
scope. The #202 memo contains the controlling full-Euler correction and other
scoped results; it does not claim a global stationary no-go or physical GR
closure.

Shared-file edits from both drafts are preserved as **unapplied** patches,
against original base `0be0e3be90b038198ca012874499b51638d44c06`. They are not
patches against the current main tree. Current task/README/ledger files are
not overwritten by them. `GR_closed=false` remains in force.

## Pinned F4 replay optimization

The unchanged F4 owner
`a4d_resolved_curved_stationary_f4_check.py` is identified by SHA-256
`071f252223065327fd827b1f8c279e349a49bef066ac62055edb83e624d7f253`.
For exactly those bytes, [`replay_f4_cached.py`](../../../../tools/replay_f4_cached.py)
executes the same source with bounded memoization of four pure matrix
calculations. Each key snapshots every matrix read by that calculation;
mutable matrix results are copied when stored and returned. A changed owner
is rejected by the helper and falls back to ordinary replay in the runner.
The helper identity is recorded in the replay result and changing the helper
reselects the owner for checking.

On the same local Python 3.11 environment, the original full output and the
cached full output matched byte for byte (SHA-256
`803d8e72f07f51380987210c84900f7d7a40ecfc2616c2d284f30d8d255eb070`).
The observed runtime decreased from 592 to approximately 145 seconds. Exact
matrix-key changes, returned-value mutation isolation and owner-hash rejection
have separate controls. The timings are not a guarantee for another platform;
no scientific input, asserted result, numerical threshold or scope is changed.
