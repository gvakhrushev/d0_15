"""Syntactic D0 dependency paths between mapped names. Use the original Lean log.
Run from the pinned repository: python3 -B flow.py LOG REPORT
No inference of necessity or of physical circularity from names or graph structure.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from collections import defaultdict, deque, Counter
import csv,sys,json
from pathlib import Path
log=Path(sys.argv[1]); report=Path(sys.argv[2])
def read(name):
 with (report/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,rs):
 with (report/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def parts(s):return set(s.split(';')) if s else set()
def joined(ns):return ';'.join(sorted(ns))
C={r['claim_id']:r for r in read('claims.csv')}
refs=read('declarations.csv')
members=defaultdict(set)
for r in refs:members[r['name']].add(r['claim_id'])
meta={};type_edges={};value_edges={}
for s in log.read_text().splitlines():
 if not s.startswith('FLOW\t'):
  if 'error:' in s:raise ValueError(s)
  continue
 _,n,owner,k,h,head,t,v=s.split('\t')
 assert n not in meta
 meta[n]=(owner,k,h,head)
 type_edges[n]=parts(t);value_edges[n]=parts(v)
assert len(meta)==39427 and set(members)<=meta.keys()
edges={k:sorted(type_edges[k]|value_edges[k]) for k in meta}
assert all(x in meta for row in edges.values() for x in row)
dec={r['name']:r for r in refs}
rows=[]; graph={}
for n,ids in sorted(members.items()):
 owner,k,h,head=meta[n]
 assert dec[n]['kind']==k
 row=dict(name=n,kind=k,is_prop=dec[n]['is_prop'],claim_ids=joined(ids),head_kind=h,head=head,
          in_type=joined(type_edges[n]),in_body=joined(value_edges[n]),source=dec[n]['source'])
 rows.append(row)
 q=deque([(n,)]); seen={n}
 while q:
  p=q.popleft()
  for nxt in edges[p[-1]]:
   if nxt in seen:continue
   seen.add(nxt);path=p+(nxt,);q.append(path)
   if nxt not in members:continue
   for owner_id in ids:
    for target in members[nxt]:
     if owner_id==target or owner_id in members[nxt]:continue
     key=(owner_id,target,dec[nxt]['is_prop'])
     old=graph.get(key)
     if not old or (len(path),path)<(len(old),old):graph[key]=path
save('term-heads.csv',rows)
save('shared.csv',[row for row in rows if ';' in row['claim_ids']])
concept={(r['claim'],r['presupposes']) for r in read('dependencies.csv')}
paths=[]
for (x,y,is_prop),path in sorted(graph.items()):
 steps=['both' if b in type_edges[a]&value_edges[a] else 'type' if b in type_edges[a] else 'body' for a,b in zip(path,path[1:])]
 paths.append(dict(consumer=x,related=y,ends_on_prop=is_prop,distance=len(path)-1,steps='>'.join(steps),
   path=' > '.join(path),conceptual_edge='yes' if (x,y) in concept else 'no',related_status=C[y]['release_status'],
   related_lean=C[y]['lean_status'],from_source=dec[path[0]]['source'],to_source=dec[path[-1]]['source']))
save('term-paths.csv',paths)
pkeys={(r['consumer'],r['related']) for r in paths}
common=[r for r in rows if ';' in r['claim_ids']]
props=[r for r in paths if r['ends_on_prop']=='true']
info={'constants':len(meta),'direct_links':sum(len(e) for e in edges.values()),'named':len(dec),
 'shared_names':len(common),'rows_sharing':len(set().union(*(parts(r['claim_ids']) for r in common))),
 'head_theorems':dict(Counter(r['head_kind'] for r in rows if r['kind']=='theorem')),
 'pairs':len(pkeys),'overlap_conceptual':len(pkeys&concept),'total_conceptual':len(concept),
 'pairs_onto_prop':len(props),'pairs_prop_target':sum(r['related_status']=='PROOF-TARGET' for r in props),
 'pairs_prop_open':sum(r['related_lean'] in ('OPEN','UNPROVED') for r in props)}
(report/'flows.json').write_text(json.dumps(info,indent=2)+'\n');print(info)
