"""Independent continuum and price controls for section 7. No imports from D0."""
import json
from fractions import Fraction as Q
import sympy as s
from itertools import combinations_with_replacement,product
if not __debug__:raise RuntimeError('Run without -O')
I=range(4)
def clean(x):return s.simplify(s.expand(x))
def matter_and_geometry(g,q,fields):
    gi=g.inv()
    d=lambda w,i:s.diff(w,q[i])
    gamma={(m,i,j):clean(sum(gi[m,k]*(d(g[j,k],i)+d(g[i,k],j)-d(g[i,j],k)) for k in I)/2)
           for m,i,j in product(I,repeat=3)}
    def riemann(r,z,i,j):
        return clean(d(gamma[r,j,z],i)-d(gamma[r,i,z],j)+sum(
            gamma[r,i,l]*gamma[l,j,z]-gamma[r,j,l]*gamma[l,i,z] for l in I))
    ric=s.Matrix(4,4,lambda i,j:clean(sum(riemann(l,i,l,j) for l in I)))
    G=(ric-g*sum(gi[i,j]*ric[i,j] for i,j in product(I,repeat=2))/2).applyfunc(clean)
    boxes=[]; T=s.zeros(4)
    for f in fields:
        v=s.Matrix([d(f,k) for k in I])
        T+=3*(v*v.T-g*(v.T*gi*v)[0]/2)
        box=sum(gi[i,j]*(d(d(f,i),j)-sum(gamma[l,i,j]*d(f,l) for l in I)) for i,j in product(I,repeat=2))
        boxes.append(clean(box))
    return ric,G,T.applyfunc(clean),boxes,riemann
t=s.Symbol('t',positive=True)
u,v,x,y,z=s.symbols('u v x y z',real=True)
flrw=s.diag(1,*([-t**s.Rational(2,3)]*3))
r,G,T,box,_=matter_and_geometry(flrw,(t,x,y,z),(s.log(t)/15,7*s.log(t)/15))
assert r==s.diag(2/(3*t*t),0,0,0) and G==T and G!=s.zeros(4) and box==[0,0]
results={'FLRW':{'R_tt':str(r[0,0]),'G_tt':str(G[0,0]),'T_tt':str(T[0,0]),'box':box,'G_equals_T':True}}
_,_,Tbad,boxbad,_=matter_and_geometry(flrw,(t,x,y,z),(s.log(t)/15,6*s.log(t)/15))
assert boxbad==[0,0] and G!=Tbad
results['FLRW_wrong_matter']={'G_minus_T_tt':str(clean(G[0,0]-Tbad[0,0])),'box':boxbad}
def pp(f):return s.Matrix([[2*f,1,0,0],[1,0,0,0],[0,0,-1,0],[0,0,0,-1]])
r,G,T,box,R= matter_and_geometry(pp(4*x*y),(u,v,x,y),(s.Integer(0),s.Integer(0)))
assert r==G==T==s.zeros(4) and box==[0,0] and R(2,0,3,0)!=0
results['pp']={'R^x_uyu':str(R(2,0,3,0)),'Ric_zero':True,'T_zero':True}
rb,*_=matter_and_geometry(pp(4*x*y+x*x),(u,v,x,y),(s.Integer(0),s.Integer(0)))
assert rb[0,0]!=0
results['pp_nonharmonic_control']={'R_uu':str(rb[0,0])}
# Linear equations in the *original* metric perturbation. Four coordinate directions.
eta=s.diag(1,-1,-1,-1)
entries=list(combinations_with_replacement(I,2))
flatten=lambda m:s.Matrix([m[i,j] for i,j in entries])
h=s.symbols('h:10')
H=s.zeros(4)
for (i,j),val in zip(entries,h):H[i,j]=H[j,i]=val
b=s.Matrix(s.symbols('b:4'))
d={}
for kind,point in {'temporal':(1,0,0,0),'spatial':(0,2,0,0),'null':(1,1,0,0),'oblique_null':(5,3,4,0)}.items():
    xi=s.Matrix(point); sq=(xi.T*eta*xi)[0]
    w=H*eta*xi-(eta*H).trace()*xi/2
    op=flatten(-sq*H+xi*w.T+w*xi.T).jacobian(h)
    pure=flatten(xi*b.T+b*xi.T).jacobian(b)
    full=s.diag(op,sq,sq)
    assert op*pure==s.zeros(10,4) and pure.rank()==4
    assert w.jacobian(h).rank()==4
    assert op.rank()==(4 if not sq else 6)
    assert 12-full.rank()-pure.rank()==(4 if not sq else 0)
    d[kind]={'square':int(sq),'metric_rank':op.rank(),'gauge_rank':pure.rank(),
             'metric_after_gauge':10-op.rank()-pure.rank(),'full_after_gauge':12-full.rank()-pure.rank()}
results['principal_symbol']=d
# Independent linear rank for all 16 frame components and Sym(4) tests.
e=s.Matrix([[1,0,0,0],[s.Rational(1,8),1,0,0],[0,0,1,0],[0,0,0,1]])
g=e.T*eta*e
de=e*g.inv()*H/2
assert de.T*eta*e+e.T*eta*de==H
E=s.Matrix(4,4,s.symbols('a:16'))
assert flatten(E.T*eta*e+e.T*eta*E).jacobian(list(E)).rank()==10
results['vierbein_kernel']=6
# Active code vs later coherent measurement. Same two inputs and same signs.
p=(s.sqrt(5)-1)/2
gate=s.Matrix([[s.sqrt(p),-p],[p,s.sqrt(p)]])
assert (gate.T*gate-s.eye(2)).applyfunc(clean)==s.zeros(2)
duty=s.Rational(2,3)
early=clean(p/(p+p**2*duty**2))
assert clean(early-p)>0 and (gate.T*(duty*gate)-duty*s.eye(2)).applyfunc(clean)==s.zeros(2)
half=s.Rational(1,2); f=(half, s.sqrt(7)/2)
Z=clean(sum(t*t for t in f)/2);mean=clean(sum(f)/2)
assert Z==1 and mean<1 and f[0]*f[1]<1
results['price']={'two_columns_orthonormal':True,'late_invisible_gain':str(duty),'early_share':float(early),
                  'born_share':float(p),'unequal_coefficients':list(map(str,f)),'Z':str(Z),'q':str(mean),'q_squared_less_than_Z':bool(mean**2<Z)}
# Bounds on all refinements are monotone in 1/sqrt(n) after the displayed normalization.
# Test both the endpoint of the claimed range and a deliberately coarser scale.
bounds=[]
for j in (4,5,6,7,8):
    n=4**j; h=Q(1,n); M=n**6; step=Q(1,M); root=2**j
    b=h/8+h**2/128
    A=root*(4*h*h+2*step)/(1-step)
    B=root*((1+3*h)**5-1)/2
    C=Q(55,100)*(2*h*h/128+b*b+step*(1+b)**2/2+step**2/4)/(2*(1-step**2/4))
    assert A<Q(1,2) and B<Q(1,2) and C<h*h/20
    assert 1<Q(1,2*n*root)/(root*h*h/20)
    bounds.append(dict(n=n,frame=float(A),connection=float(B),longitudinal_error_over_h2=float(C/h**2)))
results['rounding']=bounds
print(json.dumps(results,indent=2,default=str))
