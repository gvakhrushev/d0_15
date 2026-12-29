"""Independent exact checks of §§07.56 and 09.11. No source imports."""
from itertools import combinations, combinations_with_replacement, product
from fractions import Fraction as F
import sympy as s
import json
if not __debug__:raise RuntimeError("Run without -O")
vec=[s.Matrix([1,0,0,0])]+[s.Matrix([2,x,y,x*y]) for x,y in product([1,-1],repeat=2)]
vec+=[s.Matrix([3,2,2,0]),s.Matrix([3,0,2,2])]
w=[5]+[-s.Rational(1,4)]*4
J=s.diag(1,-1,-1,-1)
assert all((v.T*J*v)[0]==1 and v[0]>0 for v in vec)
assert sum((val*v*v.T for val,v in zip(w,vec)),s.zeros(4))==J
H=s.diag(1,*([-s.Rational(5,3)]*3))
assert (H*J).trace()==sum(map(abs,w))==6 and all(abs((v.T*H*v)[0])==1 for v in vec[:5])
biv=list(combinations(range(4),2))
keys=list(combinations_with_replacement(range(6),2))
def lin(i,j):
 v,u=vec[i],vec[j]
 z=[v[a]*u[b]-v[b]*u[a] for a,b in biv]
 return [z[a]*z[b]*(1 if a==b else 2) for a,b in keys]
relation=[{(0,5):1,(1,4):-1,(2,3):1}.get(ii,0) for ii in keys]
pairs=list(combinations(range(7),2))
op=s.Matrix([lin(*p) for p in pairs[:-1]]+[relation])
det=op.det()
assert abs(det)==2**54*3**5*11**3
omit=s.Matrix([lin(5,6)])*op.inv()
assert omit*op==s.Matrix([lin(5,6)])
S=s.Matrix([lin(*p) for p in pairs])
assert S.rank()==20
# Full tensor is invisible to one falsification check if errors are coherent.
K=s.Matrix([int(a==b==0) for a,b in keys])
readings=S*K
assert any(readings) and (s.Matrix([relation])*K)[0]==0
assert (omit*s.Matrix([*readings[:-1,0],0]))[0]==readings[-1]
result={'rays':{'det':str(det),'rank':S.rank(),'trace_noise_norm':str(sum(map(abs,w))),
 'omitted_pair':'56','prediction':{str(i)+str(j):str(a) for (i,j),a in zip(pairs[:-1],omit) if a},
 'consistent_nonzero_errors':list(map(int,readings))}}
# Sensitivity to entrywise absolute error in extracted sections, with the
# original 7 rays and the 21 upper triangular curvature entries left unchanged.
c=s.Matrix([[*list(omit)[:-1],-1]])
assert c*S==s.zeros(1,21) and all(c)
R=op.inv()[:,0:20].row_join(s.zeros(21,1))
norm1=lambda r:sum(abs(t) for t in r)
height={}; weights={}
for k,(i,j) in enumerate(pairs):
 B=R-R[:,k]*(c/c[k])
 assert B[:,k]==s.zeros(21,1) and B*S==R*S
 label=str(i)+str(j)
 height[label]=max(map(norm1,B.tolist()))
 weights[label]=norm1(c)/abs(c[k])-1
assert weights['56']==s.Rational(1184,3) and weights['01']==s.Rational(824,363)
assert all(x>=weights['01'] for x in weights.values())
opt=[]
for row in R.tolist():
 choices=[-row[i]/c[i] for i in range(21)]
 opt.append(min(norm1(s.Matrix([row])+a*c) for a in choices))
resultsens={'check_prediction':{k:str(v) for k,v in weights.items()},'full_row_sum':{k:str(v) for k,v in height.items()},
 'best_single_omission':[k for k,v in height.items() if v==min(height.values())],
 'best_single_bound':str(min(height.values())), 'rowwise_bound':str(max(opt))}
result['noise']=resultsens
# Exact observation of the six starts and three squares at each. No rounding before nudging.
def point(n,X,Y,d):
 x=F(X,2*n);y=F(Y,2*n)
 f=4*x*y+d*x*x
 wx=(4*y+2*d*x)/n;wy=4*x/n
 c=2*f+(wx**2+wy**2)/4
 obs=(c+2,c-1+wx,c-1+wy)
 assert all((n**6*q).denominator==1 for q in obs)
 assert all((n*n*w).denominator==1 for w in (wx,wy))
 assert (n*n*f).denominator==(1 if d==0 else 4)
 assert 4*n*n*f==4*X*Y+d*X*X
 a,b,e=obs
 recovered_w=(b-a+3,e-a+3)
 assert recovered_w==(wx,wy)
 recovered=(a-2-sum(q*q for q in recovered_w)/4)/2
 assert recovered==f
 return recovered, (a-2)/2
def stencil(n,X,Y,d):
 loc={(i,j):point(n,X+2*i,Y+2*j,d) for i,j in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(1,1))}
 for idx in (0,1):
  a,b,c,l,m,r=[loc[t][idx] for t in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(1,1))]
  xx,yy,xy=(n*n*(b+c-2*a),n*n*(l+m-2*a),n*n*(r-c-m+a))
  if not idx: assert (xx,yy,xy)==(2*d,0,4)
  else: assert (xx+yy,xy)==(2*d+F(8+d*d,n*n),4+F(2*d,n*n))
ntrials=0
for n in (1024,4096,16384,65536):
 for X,Y,d in product(range(-17,18,2),range(-17,18,2),(0,1)):
  stencil(n,X,Y,d);ntrials+=1
result['shifted']={'stencils':ntrials,'squares':ntrials*18,
 'n2f_for_X1_Y1_delta1':str(1024**2*point(1024,1,1,1)[0]),'all_squares_exact':True}
print(json.dumps(result,indent=2))
