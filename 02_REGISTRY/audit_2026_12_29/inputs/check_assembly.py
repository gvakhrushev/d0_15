"""Read-only audit. Run at the pinned repository root, optionally passing an output folder."""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
import csv, hashlib, json, subprocess, sys, collections, functools
R=Path('02_REGISTRY/gr_assembly')
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
out.mkdir(parents=True,exist_ok=True)
def save(name,rs):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rs[0].keys()); w.writeheader(); w.writerows(rs)
def obj(name): return json.loads((R/(name+'.json')).read_text())
def git(*a):return subprocess.check_output(['git',*a])
sha=lambda b:hashlib.sha256(b).hexdigest()
@functools.lru_cache(None)
def old(ref,path):return git('show',ref+':'+path)
@functools.lru_cache(None)
def now(path):return Path(path).read_bytes() if Path(path).exists() else None
def yes(b):return 'yes' if b else 'no'
records=[]
def verify(pin,slot,role):
 r,p,h=map(pin.get,('ref','path','sha256'))
 b=old(r,p); n=now(p); e=pin.get('excerpt','')
 assert sha(b)==h and e.encode() in b, (r,p,h,slot)
 records.append(dict(slot=slot,role=role,ref=r,path=p,sha256=h,hash_match=yes(sha(b)==h),
  pin_quote_present=yes(e.encode() in b) if e else '',same_as_main=yes(b==n) if n is not None else 'absent',
  quote_on_main=yes(e.encode() in n) if e and n else '',quote=e))
 return b
d=obj('applications'); spec=obj('contract')
apps={x['id']:x for x in d['applications']}; results={x['id']:x for x in d['results']}
obl={x['id']:x for x in spec['obligations']}
rows=[]; hrows=[]
for line in (R/'VIEW.md').read_text().split('## Obligations\n')[1].splitlines():
 if not line.startswith('|'):continue
 t=[x.strip() for x in line.split('|')[1:-1]]
 if len(t)!=4 or t[0] not in obl:continue
 k,group,missing,app=t
 if group in ('original','support') or app=='none':continue
 a=apps[app]; r=results[a['result']]; v=a['review']; rev=v['decision']
 assert a['obligation']==k and v['state']=='accepted' and set(r['hypotheses'])==set(a['hypothesis_map'])
 dec=verify(rev,k,'review')
 for e in r['evidence']:verify(e,k,'result')
 assert v['digest'].encode() in dec and app.encode() in dec
 refs=[]
 for key,q in a['hypothesis_map'].items():
  source=str(q.get('obligation',q.get('target_hypothesis','')))
  if 'evidence' in q:
   e=q['evidence'];verify(e,k,'input/'+key)
   source=e['ref'][:10]+' '+e['path']
  refs.append(key+' → '+source)
  hrows.append(dict(slot=k,input=key,hypothesis=r['hypotheses'][key],source=source,mode=','.join(q.keys()),evidence=q.get('evidence',{}).get('excerpt','')))
 rows.append(dict(slot=k,group=group,application=app,result=a['result'],method=a['method'],interface=r['interface'],
  obligation=obl[k]['statement'],binding=' | '.join(refs),reviewer=v['by'],decision_commit=rev['ref'],decision=rev['path'],review_digest=v['digest'],
  decision_hash=rev['sha256'],n_evidence=len(r['evidence']),consumer=a['consumer_location']))
assert len(rows)==16
save('assembly.csv',rows)
save('assembly-inputs.csv',hrows)
save('assembly-pins.csv',records)
unique={(x['ref'],x['path']):x for x in records}
quotes={(x['ref'],x['path'],x['quote']):x for x in records if x['quote']}
print(git('rev-parse','HEAD').decode().strip())
print('16 accepted obligations',collections.Counter(x['result'] for x in rows))
print('inputs:',collections.Counter(x['mode'] for x in hrows))
print('distinct review blobs',len({x['decision_hash'] for x in rows}))
print(len(records),'pin entries;',len(unique),'distinct commit-files;',collections.Counter(x['same_as_main'] for x in unique.values()))
print(len(quotes),'distinct excerpts;',collections.Counter(x['quote_on_main'] for x in quotes.values()))
for (r,p),x in unique.items():
 if x['same_as_main']!='yes':print(r[:9],p, x['same_as_main'])
