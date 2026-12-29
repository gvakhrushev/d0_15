"""28 строк по (omega_a,y_a) при e=I: форма невырождена, решение omega=omega(e)+C_e(dPhi), y=4 e g^-1 dPhi. Точные дроби."""
import sympy as sp, itertools, random
eta=sp.diag(1,-1,-1,-1); PAIRS=list(itertools.combinations(range(4),2)); D=range(4)
W=[[sp.Symbol(f'w{r}{m}') for m in range(6)] for r in D]; Y=sp.Matrix(sp.symbols('y0:4'))
def g(v):
    X=sp.zeros(4)
    for m,(i,j) in enumerate(PAIRS): X[i,j]=v[m]; X[j,i]=-eta[i,i]*eta[j,j]*v[m]
    return X
w=[g(v) for v in W]; de=[[[sp.Symbol(f'd{r}_{i}{j}') for j in D] for i in D] for r in D]   # de[r][i][t]=d_r e^i_t
f=list(sp.symbols('f0:4'))
# S=1/4 sum_{r,t}[ (d_r w_t - d_t w_r+[w_r,w_t]) eta ]_{rt} + (T_rt)_r y_t, член с производной связи перенесён по частям на c=det e b^r..b^t
def dc(X,k,r,t):      # d_k (det e (b X eta b^T)_{rt}) при e=I
    E=sp.Matrix(4,4,lambda i,j:de[k][i][j]); return (E.trace()*X*eta-E*X*eta-X*eta*E.T)[r,t]
S=0
for r,t in itertools.permutations(D,2):
    S+=((w[r]*w[t]-w[t]*w[r])*eta)[r,t]-dc(w[t],r,r,t)+dc(w[r],t,r,t)
    T=[de[r][i][t]-de[t][i][r]+w[r][i,t]-w[t][i,r]+f[r]*int(i==t)-f[t]*int(i==r) for i in D]; S+=T[r]*Y[t]
S=sp.expand(S/4); X=[z for v in W for z in v]+list(Y); H=sp.hessian(S,X); print('ранг',H.rank(),'определитель',H.det(),flush=True)
v0=-H.inv()*sp.Matrix([sp.diff(S,z).subs({q:0 for q in X}) for z in X]); sol=dict(zip(X,v0)); y=[sol[z] for z in Y]; ff=[4*eta[i,i]*f[i] for i in D]; print('y=4 e g^-1 dPhi:',all(sp.simplify(p-q)==0 for p,q in zip(y,ff)))
# omega(e): без кручения, плюс C_e(dPhi): проверка (d+omega) e + dPhi e = 0
ww=[m.subs(sol) for m in w]; bad=[sp.simplify(de[r][i][t]-de[t][i][r]+ww[r][i,t]-ww[t][i,r]+f[r]*int(i==t)-f[t]*int(i==r)) for i in D for r in D for t in D]; print('кручение с dPhi равно нулю:',all(b==0 for b in bad))
