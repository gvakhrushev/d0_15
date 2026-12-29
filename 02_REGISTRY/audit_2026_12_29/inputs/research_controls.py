"""Additional mathematical checks following three exceptions in stock certificates.
Run from the pinned checkout. Original files and verdicts are unchanged. No eval of patches.
The two symbolic cases deliberately recover the actual inputs present at the failure site.
"""
import sys,io,runpy,itertools,contextlib,subprocess
from pathlib import Path
import sympy as sp
if not __debug__:raise RuntimeError('Run without -O')
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()=='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
I=sp.eye(4)
e=I[:,0]
Z=sp.zeros(4,1)
Q=sp.Rational
def observe(subject,expected):
 p=Path('02_REGISTRY/research/certificates')/('a4d_'+subject+'_check.py')
 try:
  with contextlib.redirect_stdout(io.StringIO()):g=runpy.run_path(str(p),run_name='__main__')
 except AssertionError as err:
  tb=err.__traceback__
  while tb.tb_next:tb=tb.tb_next
  assert str(err)==expected,(p,err)
  print(p.name,'exception reproduced',err)
  return dict(tb.tb_frame.f_globals)
 print(p.name,'passed on this version of SymPy')
 return g
def split(g,*names):return (g[k] for k in names)
def rank_test(edges):
 sites=list(itertools.product(range(2),repeat=4))
 D=sp.zeros(256,64)
 for j,x in enumerate(sites):
  for a in range(4):
   y=tuple(v^(b==a) for b,v in enumerate(x)); i=sites.index(y)
   k=16*j+4*a
   D[k:k+4,4*j:4*j+4]=I
   D[k:k+4,4*i:4*i+4]=-edges[x,a]
 u=sp.zeros(256,1)
 u[0]=1
 assert D.rank()==64 and D.row_join(u).rank()==65
 print('rank of D and [D,u]',64,65,'quotient',256-64)

g=observe('affine_relative_solder_action_completion','LAMBDA_SELECTOR_POLYNOMIAL')
d,x=split(g,'delta_selector','lam')
assert sp.Poly(d,x,domain=sp.QQ).all_coeffs()==[Q(2,3),-Q(2,3)]
assert sp.solve(d,x)==[1] and g['S_after'].subs(x,0)==-Q(4,3)
f,A,L,O,T,b,n=split(g,'relative_rows','star_action','links','origin','theta0','zero_b','rest_n')
w=f(T,b,n,1)
assert w==T and A(g['selector_links'],w)==g['S_before']
assert all(sp.Matrix.vstack(*[w[z,i] for i in range(4)]).det()!=0 for z in g['SITES'])
key=(O,0)
primary={**b,key:e}
matched={**T,key:T[key]+e.T}
assert A(g['selector_links'],f(T,primary,n,1))==-Q(5,3)
assert f(matched,primary,n,1)==w and A(L,f(matched,primary,n,1))==A(L,w)
flat_b={};flat_T={}
for (z,i),r in T.items():
 y=g['site_add'](z,i)
 shift=sp.Matrix([(-1)**a*(z[a]-y[a]) for a in range(4)])
 flat_b[z,i]=shift
 flat_T[z,i]=r+shift.T
assert f(flat_T,flat_b,n,1)==T and A({k:I for k in L},T)==0
print('selector',sp.expand(d),'unique root',1,'one edge visible before matching')
rank_test(L)

g=observe('checkerboard_nonlinear_lift_obstruction','SECOND_ORDER_SOURCE_PATTERN_MMPP')
sectors=g['PHYSICAL']
assert len(sectors)==3
for sign,pair in sectors.items():
 a,b,source=g['second_order_solder_source'](sign,*pair)
 pattern=sp.Matrix([-2,-2,0,0, 2,2,0,0]+[0]*8)
 assert pattern==g['EXPECTED_PATTERN']
 # First compare against the published fixed pattern, preserving all discrepancies.
 diff=[i for i,y in enumerate(source-pattern*(a**2+b**2)) if not sp.Poly(y,a,b).is_zero]
 j=sign.index(-1,1)
 assert sign[0]==-1 and sign.count(-1)==2
 assert len(diff)==(0 if j==1 else 6)
 print("Published fixed-pattern differences (zero-based)",sign,diff)
 # Independent tensor expression, using the actual second negative axis j.
 v=I[:,j]
 moving=2*(v-e)*(v+e).T
 assert all(sp.Poly(y,a,b).is_zero for y in source-moving.reshape(16,1)*(a**2+b**2))
 basis=list(sp.groebner([y for y in source if y!=0],a,b,order='lex'))
 assert basis==[a**2+b**2]
 print('16 coefficients of the axis-dependent tensor verified',sign,'basis',basis)

g=observe('affine_translation_curvature_action_completion','LORENTZ_NORM_CHANGES')
P,t,s,eta=split(g,'P_LOX','t','s','ETA')
sq=lambda v:(v.T*eta*v)[0]
M=I-P
assert M.det()==-Q(8,3)
assert (t.dot(t),s.dot(s),sq(t),sq(s))==(15,21,-13,-13)
assert M*g['c']==s-t
print('ORIGINAL distinct Euclidean squares, SAME Lorentz squares',t.dot(t),s.dot(s),sq(t),sq(s))
alt=sp.Matrix([-2,0,4,2])
c=sp.Matrix([Q(1,2),2,2,-3])
assert t+M*c==alt and (alt.dot(alt),sq(alt))==(24,-16)
print('SEPARATE witness',list(alt),'translation',list(c),'squares',alt.dot(alt),sq(alt))
# For this witness the two oriented loops have linear parts P and boost*RBC^{-1}.
P2=g['BOOST']*g['RBC'].inv()
def residual(b):
 return (M.det()*I-(I-P2)*M.adjugate())*b
r=residual(e)
assert residual(Z)==Z
assert r==sp.Matrix([-Q(32,9),-Q(40,9),Q(8,3),0]) and sq(r)==-Q(128,9)
print('joint residual',list(r),'Lorentz square',sq(r))
origin=(0,0,0,0)
edges={(z,i):I for z in itertools.product(range(2),repeat=4) for i in range(4)}
edges[origin,0]=g['BOOST'];edges[origin,1]=g['RBC'];edges[(1,0,0,0),2]=g['RCD']
rank_test(edges)
print('Independent controls completed. No original certificate status has been changed.')
