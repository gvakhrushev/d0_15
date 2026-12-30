"""Additional checks on published flux ratios and protocols, run from the pinned root."""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from fractions import Fraction as Q
import csv,json,math,sys
from pathlib import Path
# AMS, Phys. Rev. Lett. 136, 241002 (2026), Table I, secondary/F column.
# https://juser.fz-juelich.de/record/1068547/files/d2vf-fw3v.pdf?version=1#page=6
ams={}
for k,c,s in [('P',33,1),('S',33,4),('Cl',30,2),('Ar',48,2),('K',47,2),('Ca',45,3)]:
    target=Q(1,3) if k in ('P','S','Cl') else Q(1,2)
    gap=(target-Q(c,100))/Q(s,100)
    ams[k]={'b':c/100,'error':s/100,'external_target':str(target),'gap_in_reported_errors':str(gap)}
    assert 0<gap<=Q(5,3)
assert sum(Q(r['gap_in_reported_errors'])>1 for r in ams.values())==3
p=Path('05_EXPERIMENTS/GWOSC_LIGO/protocols')
both={}
for tag,value in [('ECHO',2/3+4*math.log(3/2)),('HORIZON_HUM',math.log((1+math.sqrt(5))/2))]:
    obj=json.loads((p/(tag+'_PRE_REGISTRATION.json')).read_text())
    data=list(csv.DictReader((p/(tag+'_NEGATIVE_CONTROL_MATRIX.csv')).open()))
    tests={r['control_id'] for r in data}
    assert len(tests)==len(data)==6 and set(obj['controls'])==tests
    assert round(value,6)==obj['decimal']
    both[tag]={'value':value,'controls':sorted(tests),'fields_in_protocol':sorted(obj)}
x=Q(8,3)
assert -2-4/(x-2)==-8
out={'ams':ams,'protocols':both}
if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
