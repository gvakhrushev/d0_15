"""Join per-constant kernel checks with named claim references.
Run from pinned repository: python3 -B kernel.py LOGS OUTPUT kernel-all [kernel-more ...]
The label ALTERNATIVE_PROOF is reserved for a separate checked Lean proof.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import collections, csv, json,sys,subprocess
from pathlib import Path
logs, out=map(Path,sys.argv[1:3]); passes=sys.argv[3:]
sha='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()==sha
url='https://github.com/gvakhrushev/d0_15/blob/'+sha+'/03_FORMALIZATION/'
def read(n):
 with open(out/n,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(n,rs):
 with open(out/n,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def cats(vals):return dict(collections.Counter(vals))
def join(ns):return ';'.join(sorted(ns))
def path(mod):return mod.replace('.','/')+'.lean'
assert passes and passes[0]=='kernel-all'
claims={r['claim_id']:r for r in read('claims.csv')}
refs=read('declarations.csv')
ct={};mods={};limits={}
for step,file in enumerate(passes):
 seen=set();summary=None
 for line in (logs/file).read_text().splitlines():
  if 'error:' in line:raise RuntimeError(line[:300])
  r=line.split('\t')
  if r[0]=='SUMMARY':
   summary=list(map(int,r[1:]));continue
  if r[0]=='MODULE':
   if step:continue
   _,m,n,pr,t,dep=r
   assert m not in mods
   mods[m]=dict(module=m,constants=int(n),private=int(pr),theorem=int(t),
                depends_native=int(dep),native_axioms=0,unresolved=0,source=url+path(m))
  if r[0]!='AX':continue
  _,key,own,status,budget,dur,deps,typ=r
  assert key not in seen and ('._native.native_decide.ax_' in key) and not deps
  seen.add(key)
  if not step:
   assert key not in ct
   ct[key]={'module':own,'decl':key,'type':typ,'runs':[],'ids':set(),'names':set()}
   mods[own]['native_axioms']+=1
  row=ct[key];assert (row['module'],row['type'])==(own,typ)
  row['runs'].append((file,status,int(budget),int(dur)))
 assert seen and summary==[1056,39427,1975,1972]
 limits[file]=cats(ct[k]['runs'][-1][1] for k in seen)
assert len(ct)==1972 and len(mods)==1056 and sum(r['constants'] for r in mods.values())==39427
files=set(subprocess.check_output(['git','ls-files','03_FORMALIZATION/D0'],text=True).splitlines())
assert {p for p in files if p.endswith('.lean')}=={'03_FORMALIZATION/'+path(m) for m in mods}
standard={'','propext','Classical.choice','Quot.sound'}
permutation='D0.LeptonClosure.BranchRowMinimalExtension.exhaustive_row_test._native.native_decide.ax_1_1'
assert permutation in ct and 'D0Audit.row_boolean_rechecked' in (logs/'permutation-repair').read_text()
assert 'error:' not in (logs/'permutation-repair').read_text()
for k,r in ct.items():
 status=r['runs'][-1][1];r['final']='ALTERNATIVE_PROOF' if k==permutation else status
 if r['final'] not in ('KERNEL_OK','ALTERNATIVE_PROOF'):mods[r['module']]['unresolved']+=1
rows=[]
for r in refs:
 ns=set(r['axioms'].split(';'))-standard
 if not ns:continue
 for k in ns:
  ct[k]['ids'].add(r['claim_id']);ct[k]['names'].add(r['name'])
 unresolved={k for k in ns if ct[k]['final'] not in ('KERNEL_OK','ALTERNATIVE_PROOF')}
 rows.append(dict(claim_id=r['claim_id'],status=claims[r['claim_id']]['release_status'],name=r['name'],
   count=len(ns),unresolved=len(unresolved),open_names=join(unresolved),all_native=join(ns),source=r['source']))
ax=[]
for k,r in sorted(ct.items()):
 runs=r['runs']
 ax.append(dict(axiom=k,module=r['module'],status=r['final'],initial=runs[0][1],
     checks=';'.join(f'{file}={status}/{bound}/{ms}ms' for file,status,bound,ms in runs),
     claims=join(r['ids']),mapped_names=join(r['names']),type=r['type'],source=url+path(r['module'])))
save('modules.csv',sorted(mods.values(),key=lambda r:r['module']))
save('kernel.csv',ax)
save('native-consumers.csv',rows)
def link_stats(rows):
 return dict(links=len(rows),declarations=len({r['name'] for r in rows}),claims=len({r['claim_id'] for r in rows}),
          core=len({r['claim_id'] for r in rows if r['status']=='CORE-FORMALIZED'}))
stats={'modules':len(mods),'module_counts':{k:sum(r[k] for r in mods.values()) for k in ('constants','private','theorem','depends_native','native_axioms','unresolved')},
       'modules_with_native':sum(r['native_axioms']>0 for r in mods.values()),'modules_depending_on_native':sum(r['depends_native']>0 for r in mods.values()),
       'passes':limits,'all':cats(r['status'] for r in ax),'mapped':cats(r['status'] for r in ax if r['claims']),
       'consumers':link_stats(rows),'consumers_unresolved':link_stats([r for r in rows if r['unresolved']])}
(out/'kernel-stats.json').write_text(json.dumps(stats,indent=2)+'\n')
print(stats)
