#!/usr/bin/env python3
"""Build the pinned numerical rank candidate in isolated scratch on Linux.

The computation uses native_decide and its generated axioms. It is neither a
kernel-only certificate nor a claim until every stage actually succeeds.
"""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
M = json.loads((HERE / 'manifest.json').read_text())
GIB = 1024**3

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def file_sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()

def source(checkout, suffix):
    matches = [p for p in M['source_pins'] if p.endswith(suffix)]
    need(len(matches) == 1, 'ambiguous/missing source: ' + suffix)
    path = checkout / matches[0]
    data = path.read_bytes()
    need(sha(data) == M['source_pins'][matches[0]]['sha256'], 'source digest: ' + matches[0])
    return data

def verify_inputs(checkout):
    for name, expected in M['capsule_files'].items():
        need(file_sha(HERE / name) == expected, 'capsule digest: ' + name)
    for path, pin in M['source_pins'].items():
        need(file_sha(checkout / path) == pin['sha256'], 'checkout source digest: ' + path)
    spec = importlib.util.spec_from_file_location('d0_rank_reification', HERE / 'reify_inputs.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    history = next(checkout / p for p in M['source_pins'] if p.endswith('/histories.canonical.json'))
    _, coords, lean = module.rendered(history)
    need(coords == (HERE / 'coordinates.canonical.json').read_bytes() and lean == (HERE / 'CanonicalInputs.lean').read_bytes(), 'reification mismatch')

def prepare(checkout, output):
    """Create only fresh output files; original source remains untouched."""
    saved = source(checkout, '/SavedFutureMatrixAllRows.lean')
    determinant = source(checkout, '/SavedFutureMatrixDeterminant.lean')
    text = saved.decode('utf-8')
    match = re.search(r'^def dataA : ByteArray := .*$', text, re.M)
    need(match is not None, 'saved A source shape')
    start = text.index('def digit ')
    stop = text.index('\ndef B :', start)
    saved_a = ('''import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Matrix.Mul
import Mathlib.Tactic

/-! Exact saved numerical A only, without importing the previous native proof.
Input source SHA-256: 353879d776b8275e2bdf9244b621373c882bc27af0b1c6548349c5c80ddef5d0.
This temporary comparison target is not itself a rank certificate. -/
namespace D0.Algebra.OriginalEffectRankSavedA

''' + match.group() + '\n\n' + text[start:stop] + '\n\nend D0.Algebra.OriginalEffectRankSavedA\n').encode()
    need(sha(saved_a) == M['generated_saved_a_sha256'], 'saved-A extraction')
    old = b'import D0.Algebra.SavedFutureMatrixPacked\n'
    need(determinant.startswith(old), 'determinant import shape')
    det = b'import Scratch.SavedFutureMatrixPacked\n' + determinant[len(old):]
    need(sha(det) == M['rewritten_determinant_sha256'], 'determinant import rewrite')
    root = output / 'overlay'
    scratch = root / 'Scratch'
    scratch.mkdir(parents=True)
    contents = {'Inputs.lean':(HERE/'CanonicalInputs.lean').read_bytes(), 'SavedA.lean':saved_a,
                'Equality.lean':(HERE/'Equality.lean').read_bytes(), 'SavedFutureMatrixPacked.lean':saved,
                'SavedFutureMatrixDeterminant.lean':det, 'FinalCertificate.lean':(HERE/'FinalCertificate.lean').read_bytes()}
    for name, data in contents.items():
        with (scratch/name).open('xb') as f: f.write(data)
    return root, {name:sha(data) for name,data in contents.items()}

def available_linux():
    """Conservative host MemAvailable capped by all visible cgroup v2 limits."""
    values = {}
    for line in Path('/proc/meminfo').read_text().splitlines():
        bits = line.split()
        if len(bits) >= 2 and bits[0].endswith(':'):
            values[bits[0][:-1]] = int(bits[1])*1024
    need('MemAvailable' in values, 'Linux MemAvailable unavailable')
    available = values['MemAvailable']
    details = {'host_mem_available_bytes':available, 'cgroup_limits':[]}
    memberships = Path('/proc/self/cgroup').read_text().splitlines()
    unified = [x.split(':',2)[2] for x in memberships if x.startswith('0::')]
    if unified:
        root = Path('/sys/fs/cgroup').resolve()
        node = (root / unified[0].lstrip('/')).resolve()
        need(node == root or root in node.parents, 'unsafe cgroup path')
        while True:
            maximum = node/'memory.max'; current = node/'memory.current'
            need(maximum.is_file() and current.is_file(), 'missing cgroup v2 memory files')
            cap = maximum.read_text().strip(); used = int(current.read_text().strip())
            if cap != 'max':
                headroom = max(0, int(cap)-used)
                available = min(available, headroom)
                details['cgroup_limits'].append({'limit_bytes':int(cap),'used_bytes':used,'headroom_bytes':headroom})
            if node == root: break
            node = node.parent
    else:
        # A legacy cgroup can mask a limit from MemAvailable; refuse rather
        # than silently treating the host's memory as the job's allowance.
        memory_groups = [x for x in memberships if ':memory' in x or ',memory' in x]
        need(not memory_groups, 'cgroup v1 memory accounting unsupported')
    details['available_bytes'] = available
    return available, details

def other_builds():
    raw = subprocess.check_output(['ps','-eo','pid=,comm=,args='], text=True)
    found = []
    for line in raw.splitlines():
        bits = line.strip().split(None,2)
        if len(bits)<3: continue
        pid, command, args = bits
        name = Path(command).name.lower()
        if int(pid) != os.getpid() and (name in ('lean','lake','leanc') or 'tools/lean_task_build.py' in args):
            found.append({'pid':int(pid),'name':name})
    return found

def group_rss(pgid):
    raw = subprocess.check_output(['ps','-eo','pgid=,rss='], text=True)
    return sum(int(v[1])*1024 for line in raw.splitlines() if len(v:=line.split()) == 2 and int(v[0]) == pgid)

def run_lean(formal, overlay, output, name, max_rss, timeout):
    source_path = overlay/'Scratch'/(name+'.lean')
    object_path = overlay/'Scratch'/(name+'.olean')
    log = output/(name+'.log')
    need(not object_path.exists() and not log.exists(), 'stage output already exists: '+name)
    temporary = output/'temporary'
    temporary.mkdir(exist_ok=True)
    env = dict(os.environ, LEAN_PATH=str(overlay), PYTHONDONTWRITEBYTECODE='1', TMPDIR=str(temporary))
    cmd = ['nice','-n','10','lake','env','lean','-R',str(overlay),'-M',str(max_rss//(1024*1024)), '-o',str(object_path),str(source_path)]
    started = time.monotonic(); peak = 0; min_available = None; reason='completed'
    with log.open('xb') as stream:
        proc = subprocess.Popen(cmd, cwd=formal, env=env, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while proc.poll() is None:
                time.sleep(1)
                try:
                    rss=group_rss(proc.pid); peak=max(peak,rss)
                    avail,_=available_linux(); min_available=avail if min_available is None else min(min_available,avail)
                    if rss > max_rss: reason='rss_guard'
                    elif avail < GIB: reason='memory_guard'
                    elif shutil.disk_usage(output).free < 100*1024**2: reason='disk_guard'
                    elif time.monotonic()-started > timeout: reason='timeout'
                    if reason != 'completed':
                        os.killpg(proc.pid, signal.SIGTERM)
                        try: proc.wait(timeout=10)
                        except subprocess.TimeoutExpired: os.killpg(proc.pid, signal.SIGKILL)
                        break
                except (ProcessLookupError, FileNotFoundError):
                    if proc.poll() is None: raise
        finally:
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                    try: proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
                except ProcessLookupError:
                    pass
        rc=proc.wait()
    entry={'name':name,'exit_code':rc,'reason':reason,'wall_seconds':round(time.monotonic()-started,3),
           'peak_sampled_group_rss_bytes':peak,'min_sampled_available_bytes':min_available,
           'log':log.name,'log_sha256':file_sha(log),'source_sha256':file_sha(source_path),
           'olean_sha256':file_sha(object_path) if object_path.exists() else None}
    return entry

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkout',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True,help='new directory outside checkout')
    parser.add_argument('--max-rss-gib',type=int,default=3,help='per-process-group sampled RSS and Lean -M limit; 3..12 GiB')
    parser.add_argument('--timeout-seconds',type=int,default=900)
    parser.add_argument('--prepare-only',action='store_true',help='verify inputs and create scratch sources; no Lean or Linux guard')
    args=parser.parse_args()
    checkout=args.checkout.resolve(strict=True);output=args.output.absolute();formal=checkout/'03_FORMALIZATION'
    need(3<=args.max_rss_gib<=12 and 1<=args.timeout_seconds<=7200,'resource limits')
    need(not output.exists() and output.parent.is_dir(),'output must be a new directory in an existing parent')
    resolved_parent=output.parent.resolve(strict=True)
    need(resolved_parent != checkout and checkout not in resolved_parent.parents,'output must be outside checkout')
    verify_inputs(checkout)
    if not args.prepare_only:
        need(sys.platform.startswith('linux'),'execution requires Linux')
        top=subprocess.check_output(['git','-C',str(checkout),'rev-parse','--show-toplevel'],text=True).strip()
        need(Path(top).resolve()==checkout,'unexpected Git worktree root')
        dirty=subprocess.check_output(['git','-C',str(checkout),'status','--porcelain=v1','--untracked-files=all'])
        need(not dirty,'checkout must be clean')
        need((formal/'.lake').is_dir(),'Lake environment missing')
    output.mkdir()
    overlay, generated=prepare(checkout,output)
    if args.prepare_only:
        print(json.dumps({'status':'prepared_only','source_sha256':generated,'boundary':'no Lean execution or proof'},sort_keys=True))
        return 0
    lockpath=formal/'.lake/d0-task-build.lock'
    with lockpath.open('a+b') as lock:
        try: fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise ValueError('another coordinated build holds the Lake lock')
        try:
            need(not other_builds(),'another Lean/Lake process is running')
            need(shutil.disk_usage(output).free >= 512*1024**2,'insufficient free disk')
            avail,details=available_linux(); start_min=max(4*GIB,(args.max_rss_gib+1)*GIB)
            need(avail>=start_min, f'insufficient available memory: {avail} < {start_min}')
            modules=('OriginalBookResidueWords','OriginalBookResidueJuliaPairs','OriginalBookEffectSpanCertificate')
            oleans=[formal/'.lake/build/lib/lean/D0/Algebra'/(x+'.olean') for x in modules]
            need(all(p.is_file() for p in oleans),'compatible compiled D0 prerequisites missing')
            before={str(p.relative_to(checkout)):file_sha(p) for p in oleans}
            version=subprocess.check_output(['lake','env','lean','--version'],cwd=formal,text=True).strip()
            need('version 4.30.0' in version,'unexpected Lean version')
            result={'status':'running','lean_version':version,'source_sha256':generated,'input_oleans':before,
                    'initial_memory':details,'start_min_available_bytes':start_min,'max_sampled_rss_bytes':args.max_rss_gib*GIB,
                    'guard_boundary':'sampled process-group RSS and Lean -M, not a kernel job hard limit; existing dependency caches not independently authenticated',
                    'native_trust':'native_decide introduces explicit native-computation axioms; not kernel-only', 'stages':[]}
            try:
                for name in ('Inputs','SavedA','Equality','SavedFutureMatrixPacked','SavedFutureMatrixDeterminant','FinalCertificate'):
                    if name in ('Equality','SavedFutureMatrixPacked'):
                        avail,_=available_linux();need(avail>=start_min,'insufficient memory before '+name)
                    entry=run_lean(formal,overlay,output,name,args.max_rss_gib*GIB,args.timeout_seconds)
                    result['stages'].append(entry)
                    need(entry['exit_code']==0 and entry['reason']=='completed' and entry['olean_sha256'],'stage failed: '+name)
                final=(output/'FinalCertificate.log').read_text()
                need('sorryAx' not in final and final.count('native_decide')>=2 and 'original_effect_span_rank_and_even' in final,'unexpected final axiom report')
                verify_inputs(checkout)
                after={str(p.relative_to(checkout)):file_sha(p) for p in oleans}
                need(before==after,'compiled prerequisites changed')
                result['status']='passed';result['scope']='finite original source-effect span under native_decide trust; no physical admission or GR closure'
            except Exception as exc:
                result['status']='failed';result['failure_type']=type(exc).__name__;result['failure']=str(exc)
            (output/'receipt.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
            print(json.dumps({'status':result['status'],'receipt':str(output/'receipt.json'),'stages':result['stages']},sort_keys=True))
            return 0 if result['status']=='passed' else 1
        finally:
            fcntl.flock(lock.fileno(),fcntl.LOCK_UN)

if __name__=='__main__':
    try: raise SystemExit(main())
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        print('capsule refused: '+str(exc),file=sys.stderr)
        raise SystemExit(2)
