"""Bind the manual scope assessment to all PYTHON_CERTIFIED records at the pinned SHA.
Execute from a clean checkout after inventory.py, formal_passports.py, passports.py.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
from collections import Counter
import hashlib,csv,json
root=Path(__file__).resolve().parent
def read(name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
digest=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert digest('02_REGISTRY/claims.csv')=='ed88b7b827b466ae0d0bcea091d5e747774e2020a6a12d068c0a1fa6607b0156'
with open('02_REGISTRY/claims.csv',encoding='utf-8-sig',newline='') as f:
    A=[r for r in csv.DictReader(f) if r['lean_status']=='PYTHON_CERTIFIED']
cla={r['claim_id']:r for r in read('claims')}
formal={r['claim_id']:r for r in read('formal-passports')}
emp={r['claims']:r for r in read('passports')}
checks={r['cert']:r for r in read('registered')}
manual={}
for line in (root/'python-tests.txt').read_text().splitlines():
    idx,mode,observation,gap=line.split('|')
    assert int(idx) not in manual and all([mode,observation,gap])
    manual[int(idx)]=[mode,observation,gap]
assert len(manual)==100 and len(A)==130
out=[];programs=set()
for i,r in enumerate(A):
    k=r['claim_id'];item=cla[k]
    assert r['release_status']==item['release_status'] and item['lean_status']==r['lean_status']
    if k in formal:
        a=formal[k];mode,observation,gap=a['mode'],a['observed'],a['next_test']
        assert r['release_status']=='PASSPORT-CLOSED'
    elif k in emp:
        a=emp[k];mode,observation,gap=a['outcome'],a['diagnosis'],a['decision_test']
        assert r['release_status']=='EMPIRICAL-PASSPORT'
    else:mode,observation,gap=manual.pop(i)
    names=[s.strip() for s in r['python_cert'].split(';')]
    for f in names:
        assert checks[f]['direct']=='yes' and checks[f]['sha256']==digest('04_CERTIFICATES/'+f)
        assert k in checks[f]['claims']
        programs.add(f)
    out.append(dict(claim_id=k,book=item['primary_book'],section=r['section'],release_status=r['release_status'],
        mode=mode,checked=observation,scope_or_next_test=gap,programs=';'.join(names),
        basic=';'.join(checks[f]['status'] for f in names),separate=item['additional_runs'],
        registry=item['registry_ref'],source=';'.join(checks[f]['source'] for f in names)))
assert not manual and len(programs)==121 and len({r['claim_id'] for r in out})==130
with (root/'python-reviews.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(out[0]))
    writer.writeheader();writer.writerows(out)
print('records',len(out),'separate files',len(programs),'references',sum(len(r['programs'].split(';')) for r in out))
print('unique scripts',dict(Counter(checks[s]['status'] for s in programs)))
print('rows',dict(Counter(q['release_status'] for q in out)))
print('distinct purposes',dict(Counter(q['mode'] for q in out)))
