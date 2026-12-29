"""Independent check of the printed 8 x 12 Jacobian in the E2 diagnostic.
It uses only the output of controlled_wall.py. The Jacobian itself is that
of the source script. Column selection is recomputed by exact row reduction.
"""
from pathlib import Path
from ast import literal_eval
from itertools import combinations
from flint import fmpq_mat
import sys
here=Path(__file__).parent
lines=(Path(sys.argv[1]) if len(sys.argv)>1 else here/'logs/controlled-wall').read_text().splitlines()
assert __debug__
names=[];columns=[];active=[];results=[]
for line in lines:
 if line.startswith('EULER_JAC_COLUMN '):
    _,name,col=line.split(' ',2)
    names.append(name);columns.append(list(map(int,literal_eval(col))))
 if line.startswith('BASE_MISSING_EL_N2_N3 '):
    rhs=[-int(n) for n in literal_eval(line.split(' ',1)[1])]
 if line.startswith('RESIDUAL_DIRECTION '):
    _,key,values=line.split(' ',2)
    if any(rank for _,_,_,rank,*extra in literal_eval(values)):active.append(key)
assert len(names)==12 and len(set(names))==12 and active==['N22','N33']
def system(cols,aug=False):
    return fmpq_mat([columns[j] for j in cols]+([rhs] if aug else [])).transpose()
def ranks(cols):return system(cols).rank(),system(cols,True).rank()
assert ranks(range(4))==(4,5)
assert ranks(range(12))==(8,8)
sets=[]
for count in range(1,13):
 for subset in combinations(range(12),count):
    if not set(active).intersection(names[j] for j in subset):continue
    rel,rank=system(subset,True).rref()
    if any(rel[i,count] and not any(rel[i,j] for j in range(count)) for i in range(rank)):continue
    assert rank==count
    answer=fmpq_mat([[rel[i,count]] for i in range(rank)])
    assert system(subset)*answer==fmpq_mat([[v] for v in rhs])
    assert all(answer[i,0] for i in range(count))
    label=[names[j] for j in subset]
    sets.append(label)
    print(' '.join(label),'->',' '.join(str(answer[i,0]) for i in range(count)))
 if sets:break
assert count==7 and len(sets)==8
assert len([s for s in sets if set(active).issubset(s)])==1
print('rank K 4/5, total 8/8, minimum',count,'sets',len(sets),'both active 1; nonzero coefficients verified')
