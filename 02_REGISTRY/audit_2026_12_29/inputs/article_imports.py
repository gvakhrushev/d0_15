"""Check 40 module imports together. Use byte-identical dependencies of the separate baseline.
Run from the Track 21 checkout. Usage: python3 -B article_imports.py BASELINE_ROOT.
If all 40 modules of Track 21 have been built locally, run ArticleAudit.lean directly instead.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import subprocess,sys,os,json,pathlib,tempfile,hashlib,re
from pathlib import Path
other=Path(sys.argv[1]).resolve()
here=Path.cwd()
e=Path(__file__).resolve().parent
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root)
for root,sha in ((here,'49a73abd46ce67b14772e98612fc297099c8c1dc'),(other,'1cc7a6992de75eafaacb1e1072604421b3f9aca2')):
    assert git(root,'rev-parse','HEAD').decode().strip()==sha
    assert not git(root,'status','--porcelain','-uno','--','03_FORMALIZATION')
a=here/'03_FORMALIZATION'
b=other/'03_FORMALIZATION'
for f in ['lean-toolchain','lake-manifest.json']:
    assert (a/f).read_bytes()==(b/f).read_bytes()
xlib=a/'.lake/build/lib/lean'
ylib=b/'.lake/build/lib/lean'
seen=set()
def add(n):
    if n in seen:return
    seen.add(n)
    s=Path(*n.split('.')).with_suffix('.lean')
    content=(a/s).read_bytes()
    assert content==(b/s).read_bytes()
    assert (ylib/s.with_suffix('.olean')).is_file()
    print('SAME',n,hashlib.sha256(content).hexdigest(),flush=True)
    for dep in re.findall(r'^\s*(?:(?:public|meta|private)\s+)*import\s+(D0\.[A-Za-z0-9_.]+)',content.decode(),flags=re.M):
        add(dep)
for k in ['ProjectiveSystem','OperatorNaturality','ProfiniteSupport','SolidPhi','CondensedPhiVacuum']:
    add('D0.Condensed.'+k)
print('FOUNDATION_CLOSURE',len(seen),flush=True)
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    for f in (xlib/'D0').rglob('*'):
        if not f.is_file():continue
        out=d/f.relative_to(xlib)
        out.parent.mkdir(exist_ok=True,parents=True)
        out.symlink_to(f)
    for n in sorted(seen):
        s=Path(*n.split('.'))
        if (d/s.with_suffix('.olean')).is_file():continue
        for f in (ylib/s.parent).glob(s.name+'.*'):
            if not f.is_file():continue
            out=d/f.relative_to(ylib)
            out.parent.mkdir(exist_ok=True,parents=True)
            if not out.exists():out.symlink_to(f)
    lp=subprocess.check_output(['lake','env','printenv','LEAN_PATH'],text=True,cwd=a).strip()
    env=dict(os.environ,LEAN_PATH=str(d)+os.pathsep+lp,LEAN_NUM_THREADS='1')
    subprocess.run(['lean',str(e/'ArticleAudit.lean')],cwd=a,env=env,check=True)
