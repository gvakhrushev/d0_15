"""Selection before the internal readings are eliminated.
Weight-2 densities in e, Phi_A, w_A, y_A are: alpha R(g) + total derivative + Q(C_0,C_15,y_0,y_15,dPhi_0,dPhi_15),
C_A = w_A - Levi-Civita. Q = every Lorentz invariant quadratic form, parity-odd and mixed terms included.
Random integer coefficients, exact elimination of the 56 internal numbers, look at what is left in dPhi."""
import itertools, random
from fractions import Fraction as F
from sympy.polys.matrices import DomainMatrix
from sympy import QQ, Matrix, LeviCivita
eta=[1,-1,-1,-1]; R=range(4); P=list(itertools.combinations(R,2))
eps={p:int(LeviCivita(*p)) for p in itertools.permutations(R)}
# coordinates: C_A[ab|c] (lower, 24 each), y_A[a], v_A[a]
def iC(A,k,c):return 24*A+6*c+k
def Cs(A,a,b,c):
    if a==b:return None
    return (iC(A,P.index((a,b)),c),1) if a<b else (iC(A,P.index((b,a)),c),-1)
Y=lambda A,a:48+4*A+a; V=lambda A,a:56+4*A+a
N=64
def lin(d):
    v={}
    for i,c in d:
        v[i]=v.get(i,0)+c
    return v
def tr(A,a): # C_{ab}^b
    return lin([(Cs(A,a,b,b)[0],Cs(A,a,b,b)[1]*eta[b]) for b in R if b!=a])
def ax(A,d): # eps^{abcd}C_{abc}, index d up -> lower
    return lin([(Cs(A,a,b,c)[0],Cs(A,a,b,c)[1]*s*eta[d]) for (a,b,c,dd),s in eps.items() if dd==d])
vecs=[[f(A,a) for a in R] for f in(tr,ax,lambda A,a:{Y(A,a):1},lambda A,a:{V(A,a):1}) for A in(0,1)]
forms=[]
def add(pairs): # sum coeff*l1*l2 -> symmetric dict
    q={}
    for c,l1,l2 in pairs:
        for i,x in l1.items():
            for j,z in l2.items():
                q[i,j]=q.get((i,j),0)+c*x*z; q[j,i]=q.get((j,i),0)+c*x*z
    forms.append(q)
for i in range(8):
    for j in range(i,8): add([(eta[a],vecs[i][a],vecs[j][a]) for a in R])
one=lambda t:{t[0]:t[1]}
for A,B in((0,0),(0,1),(1,1)):
    add([(eta[a]*eta[b]*eta[c],one(Cs(A,a,b,c)),one(Cs(B,a,b,c))) for a in R for b in R for c in R if a!=b])
    add([(eta[a]*eta[b]*eta[c],one(Cs(A,a,b,c)),one(Cs(B,a,c,b))) for a in R for b in R for c in R if a!=b and a!=c])
    add([(s*eta[e],one(Cs(A,a,b,e)),one(Cs(B,c,d,e))) for (a,b,c,d),s in eps.items() for e in R])
print('invariant forms:',len(forms))
def run(seed):
    random.seed(seed); M=[[0]*N for _ in range(N)]
    for q in forms:
        c=random.randint(-9,9)
        for (i,j),x in q.items(): M[i][j]+=c*x
    D=lambda r,c:DomainMatrix([[QQ(M[i][j]) for j in c] for i in r],(len(r),len(c)),QQ)
    X=range(56);W=range(56,64)
    S=D(X,X).lu_solve(D(X,W)); red=(D(W,W)-D(W,X)*S).to_Matrix()
    k=[[red[4*A,4*B] for B in(0,1)] for A in(0,1)]
    ok=all(red[4*A+a,4*B+b]==(k[A][B]*eta[a] if a==b else 0) for A in(0,1) for B in(0,1) for a in R for b in R)
    return ok,k
for s in range(6): ok,k=run(s); print('seed',s,'only dPhi_A.dPhi_B left:',ok,' k =',[[round(float(x),3) for x in r] for r in k])
