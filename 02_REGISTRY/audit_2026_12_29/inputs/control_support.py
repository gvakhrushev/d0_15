"""Independent check of the printed 8 x 12 Jacobian in the E2 diagnostic.
It uses only the output of controlled_wall.py. The Jacobian itself is that
of the source script. Column selection is recomputed by exact row reduction.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE. Verification needs assertions.")

from pathlib import Path
from hashlib import sha256
import math
import re
from ast import literal_eval
from itertools import combinations
from flint import fmpq_mat
import sys
here=Path(__file__).resolve().parent
lines=(Path(sys.argv[1]) if len(sys.argv)>1 else here/'logs/controlled-wall.txt').read_text().splitlines()
assert len(lines) >= 2 and lines[-2] == 'STATUS_LINEARIZED_GATE_ONLY_NONLINEAR_STATIONARITY_OPEN'
end = re.fullmatch(r'exit 0 elapsed ([0-9]+(?:\.[0-9]+)?)', lines[-1])
assert end and math.isfinite(float(end[1])), 'expected a successful run with a finite elapsed time'

def integer_vector(text):
    values = literal_eval(text)
    assert isinstance(values, list) and len(values) == 8
    assert all(isinstance(x, str) and re.fullmatch(r'-?(?:0|[1-9][0-9]*)', x)
               for x in values), 'expected eight exact integer strings'
    return list(map(int, values))

names=[];columns=[];active=[];results=[]
for line in lines:
 if line.startswith('EULER_JAC_COLUMN '):
    _,name,col=line.split(' ',2)
    names.append(name);columns.append(integer_vector(col))
 if line.startswith('BASE_MISSING_EL_N2_N3 '):
    rhs=[-n for n in integer_vector(line.split(' ',1)[1])]
 if line.startswith('RESIDUAL_DIRECTION '):
    _,key,values=line.split(' ',2)
    if any(rank for _,_,_,rank,*extra in literal_eval(values)):active.append(key)
assert names == [base+str(j) for base in ('K1','N2','N3') for j in range(4)]
assert active == ['N22','N33']
# The first 51 records in the pinned diagnostic are deterministic. This also
# binds columns outside the chosen minor and the printed claims about supports.
# The timing at the end may vary. The algebra below is recomputed from the log.
assert sha256('\n'.join(lines[:-1]).encode()).hexdigest() == (
    '80edf741e233da61ac667e1905a258e09091d98ec084bd74ddd5439df8faeb7e'
), 'different E(2) transcript before the timing line'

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
