"""Find an exact certificate for large finite amplitudes. Reproducibility of
the chosen sparse representative may depend on the LP solver. Verification
is independent (warp_verify.py), without LP, algebra packages or floats.
Pass a destination path as argument. Does not modify the frozen witness.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
import json,sys,math
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix,hstack
from flint import fmpz_mat as M,fmpz_poly as P
E=Path(__file__).resolve().parent
v=json.loads((E/'warp-system.json').read_text())['nonzero']
D=P([4,0,3]);deg=5
A=np.zeros((99*(deg+3),136*(deg+1)),dtype=np.int64)
for i,j,c in v:
    q,r=divmod(P(c),D**3)
    assert not r and q.degree()<=2
    for k,a in enumerate(q):
        for d in range(deg+1):A[99*(k+d)+j,136*d+i]=int(a)
rhs=np.zeros(A.shape[0],dtype=np.int64);rhs[-1]=1
sp=csr_matrix(A)
res=linprog(np.ones(2*A.shape[1]),A_eq=hstack([sp,-sp]),b_eq=rhs,method='highs-ds')
assert res.success,res.message
p,m=np.split(res.x,2);support=np.where(abs(p-m)>1e-10)[0].tolist()
print('numerical support',len(support),'objective',res.fun,flush=True)
# The LP supplies only the suggested support. Obtain a fresh integer null vector.
F=M(np.column_stack((A[:,support],-rhs)).tolist())
B,n=F.nullspace()
k=next(i for i in range(n) if B[len(support),i]!=0)
x=[0]*A.shape[1]
for i,j in enumerate(support):x[j]=int(B[i,k])
z=int(B[len(support),k])
g=math.gcd(z,*x)*(1 if z>0 else -1)
x=[a//g for a in x];z//=g
assert z>0
assert (M(A.tolist())*M([[a] for a in x]))==M([[(z*int(b))] for b in rhs])
print('integer scale',z,'one-norm',sum(map(abs,x)),'ratio',sum(map(abs,x))/z)
print('degrees',[sum(map(abs,x[i:i+136])) for i in range(0,len(x),136)])
out=dict(power=7,scale=z,rows=[[i,x[i::136]] for i in range(136) if any(x[i::136])])
if len(sys.argv)==2:
    with Path(sys.argv[1]).open('x') as f:f.write(json.dumps(out,separators=(',',':'))+'\n')
