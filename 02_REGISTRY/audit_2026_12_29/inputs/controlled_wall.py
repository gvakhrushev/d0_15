"""Diagnostic only. Use the published CI allowance for the internal wall guard."""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE. Verification needs assertions.")

import hashlib, subprocess, sys, time, os, tempfile, pathlib
cert='02_REGISTRY/research/certificates/a4d_resolved_curved_stationary_e2_controlled_normal_gate_check.py'
sha='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
src=subprocess.check_output(['git','show',sha+':'+cert])
assert hashlib.sha256(src).hexdigest() == '9c321f74d860e7484d087f2a4248e77a2878e05f22fa1934f7d842ff58e6c5f6'
assert b'# D0_CI_TIMEOUT_SECONDS=900' in src and src.count(b'\nWALL_SEC = 240\n')==1
start=time.monotonic()
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)/pathlib.Path(cert).name
    p.write_bytes(src.replace(b'\nWALL_SEC = 240\n',b'\nWALL_SEC = 900\n'))
    print(sha,cert,'WALL_SEC = 240 -> 900 only',flush=True)
    r=subprocess.run([sys.executable,'-B','-u',str(p)],env={**os.environ,'PYTHONHASHSEED':'0'},cwd=d,timeout=900)
    print('exit',r.returncode,'elapsed',round(time.monotonic()-start,3))
    sys.exit(r.returncode)
