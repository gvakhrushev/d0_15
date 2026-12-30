"""Inventory the tracked experimental tree and test explicit paths on the pinned revision.
Use a fresh copy of the evidence folder. Run from the root of the checkout.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
from collections import Counter
import csv, hashlib, subprocess, json, re, tarfile
out = Path(__file__).resolve().parent
base = '1cc7a6992de75eafaacb1e1072604421b3f9aca2'
url = 'https://github.com/gvakhrushev/d0_15/blob/'+base+'/'
def git(*cmd):
    return subprocess.check_output(['git',*cmd])
assert git('rev-parse','HEAD').decode().strip()==base
assert not git('status','--porcelain','--','05_EXPERIMENTS','02_REGISTRY/aliases.csv','02_REGISTRY/claims.csv')
paths = set(git('ls-tree','-r','--name-only','-z',base).decode().strip('\0').split('\0'))
def registry(name,key):
    with open('02_REGISTRY/'+name+'.csv',encoding='utf-8-sig') as f:
        return {r[key]:r for r in csv.DictReader(f)}
claims,aliases=registry('claims','claim_id'),registry('aliases','legacy_id')
def export(name,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def unique(items):
    o=dict(items);assert len(o)==len(items),(name,'duplicate keys')
    return o
def nonfinite(item):
    raise ValueError((name,item))
files=[];refs=[]
def record(kind,ref,status,path='',note=''):
    refs.append(dict(file=name,kind=kind,ref=ref,status=status,path=path,
                     note=note,source=url+name,target=(url+path if path in paths else '')))
for name in sorted(p for p in paths if p.startswith('05_EXPERIMENTS/')):
    p=Path(name);data=p.read_bytes()
    assert data==git('show',base+':'+name), name
    ext=p.suffix.lower().lstrip('.')
    result='SHA256';status='';details='';manifest='no'
    if ext=='json':
        raw=data.decode('utf-8-sig')
        obj=json.loads(raw,object_pairs_hook=unique,parse_constant=nonfinite)
        result='JSON';manifest='yes' if 'manifest' in p.name.lower() else 'no'
        if isinstance(obj,dict):
            status=str(obj.get('status',''))
            for key in ('cert','cert_script'):
                if key in obj:
                    ref=obj[key]
                    record('certificate',ref,'OK' if ref in paths else 'NO_FILE',ref,key)
            for mod in obj.get('lean_owners',[]):
                path='03_FORMALIZATION/'+mod.replace('.','/')+'.lean'
                record('module',mod,'OK' if path in paths else 'NO_FILE',path,'lean_owners')
        for ref in sorted(set(re.findall(r'(?<![A-Z0-9_-])D0-[A-Z0-9-]+-[0-9]{3}(?![A-Z0-9_-])',raw))):
            if ref in claims:
                record('id',ref,'CLAIM','02_REGISTRY/claims.csv',claims[ref]['release_status'])
            elif ref in aliases:
                record('id',ref,'ALIAS','02_REGISTRY/aliases.csv',aliases[ref]['kind'])
            else:record('id',ref,'NOT_REGISTERED')
    elif ext=='csv':
        with p.open(encoding='utf-8-sig',newline='') as f:
            widths=Counter(len(row) for row in csv.reader(f,strict=True) if row)
        result='CSV' if len(widths)==1 else 'MULTIPLE_WIDTHS'
        details='width:records incl header '+str(dict(widths))
    elif ext=='tar' or name.endswith('.tar.gz'):
        with tarfile.open(p,'r:*') as t:
            details='members '+str(len(t.getmembers()));result='TAR_NAMES'
    files.append(dict(file=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),extension=ext,
                     manifest_json=manifest,check=result,details=details,declared_status=status,source=url+name))
export('experiment-files.csv',files);export('experiment-pointers.csv',refs)
for rows,keys in ((files,['extension','manifest_json','check']),(refs,['kind','status'])):
    for key in keys:print(key,dict(Counter(row[key] for row in rows)))
print('distinct id',dict(Counter(status for status,ref in sorted(set((r['status'],r['ref']) for r in refs if r['kind']=='id')))))
for r in refs:
    if r['status'] in ('NO_FILE','NOT_REGISTERED'):print(r['file'],r['ref'],r['status'])
for r in files:
    if r['check']=='MULTIPLE_WIDTHS':print(r['file'],r['details'])

# The file in the active manifest is missing. Check the historical namesake
# without importing it, executing it, or using its generated results.
import ast
from collections import defaultdict
for r in refs:
    if r['status']=='NO_FILE':
        choices=[p for p in paths if p.startswith('90_ARCHIVE/') and Path(p).name==Path(r['path']).name]
        print('archived namesake',choices)
        assert len(choices)==1
        if r['kind']!='certificate': continue
        tree=ast.parse(git('show',base+':'+choices[0]))
        fun,=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='run_certificate']
        assert not fun.args.args and not fun.args.kwonlyargs and not fun.args.vararg and not fun.args.kwarg
        assert all(isinstance(q,(ast.Expr,ast.Assign)) for q in fun.body)
        calls=Counter(ast.unparse(n.func) for n in ast.walk(fun) if isinstance(n,ast.Call))
        assert calls==dict(print=10,**{'datetime.now':1,'datetime.now(timezone.utc).isoformat':1,
           'Path(__file__).with_suffix':1,'Path':1,'out.write_text':1,'json.dumps':1}),calls
        static=[n.args[0].value for n in ast.walk(fun) if isinstance(n,ast.Call) and ast.unparse(n.func)=='print' and isinstance(n.args[0],ast.Constant)]
        assert len(static)==9 and sum(t.startswith('[') and 'PASS' in t for t in static)==5
        print('EH history, all calls',dict(calls))
        print('EH history, static print values',len(static))
by_cert=defaultdict(set)
for cid,r in claims.items():
    for c in r['python_cert'].split(';'):
        if c:by_cert[Path(c.strip()).name].add(cid)
for r in refs:
    if r['kind']=='certificate':
        print(r['ref'],'live claims',sorted(by_cert[Path(r['ref']).name]))
