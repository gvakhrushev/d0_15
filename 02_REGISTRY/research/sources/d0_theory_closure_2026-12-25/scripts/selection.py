"""Selection step. (1) weight of a mark: extremum of R(w)+y.t at constant e, dPhi=v.
(2) weights only rescale the marks. (3) invariants by weight. Exact arithmetic."""
import itertools, sympy as sp
eta=sp.diag(1,-1,-1,-1)
v=sp.symbols('v0:4'); pairs=list(itertools.combinations(range(4),2))
def reduced():
    W=[[sp.Symbol(f'w{a}{b}_{m}') for m in range(4)] for a,b in pairs]
    y=sp.symbols('y0:4')
    low=lambda a,b,m:0 if a==b else (W[pairs.index((a,b))][m] if a<b else -W[pairs.index((b,a))][m])
    w=lambda i,j,m:eta[i,i]*low(i,j,m)              # w^i_{j m}, e = 1
    # R = eta^{jn}( w^i_{k i} w^k_{j n} - w^i_{k n} w^k_{j i} )
    R=sum(eta[j,j]*(w(i,k,i)*w(k,j,j)-w(i,k,j)*w(k,j,i)) for i in range(4) for j in range(4) for k in range(4))
    T=lambda i,m,n:w(i,n,m)-w(i,m,n)+v[m]*int(i==n)-v[n]*int(i==m)
    t=[sum(T(i,i,n) for i in range(4)) for n in range(4)]
    L=sp.expand(R+sum(eta[n,n]*y[n]*t[n] for n in range(4)))
    X=[z for r in W for z in r]+list(y)
    s=sp.solve([sp.diff(L,x) for x in X],X,dict=True)[0]
    free=set().union(*[sp.sympify(q).free_symbols for q in s.values()])-set(v)
    val=sp.factor(L.subs(s)); return val,[s[q] for q in y],free
val,ys,free=reduced(); n=sum(eta[i,i]*v[i]**2 for i in range(4))
print('reduced value / |v|^2 =',sp.simplify(val/n),' y =',ys,' free:',free)
a,b=sp.symbols('a b',positive=True)
p,q=sp.symbols('p q')  # any quadratic form in the two gradients
c=-sp.simplify(val/n)
print('G = sum c_A (2 dF dF - g|dF|^2), c_A =',[sp.simplify(c*x/(2*(a+b))) for x in(a,b)],'equal weights:',(c*a/(2*(a+b))).subs(b,a))
k=sp.Matrix([[3,1],[1,2]]);M=k.cholesky();print('matrix',k.tolist(),'= M M^T:',sp.simplify(M*M.T)==k)
# weights: building blocks (weight, indices): nabla^m Riem -> (m+2,m+4), nabla^m Phi -> (m,m)
def blocks(N):return [(m+2,m+4,f'D{m}R') for m in range(N-1)]+[(m,m,f'D{m}F') for m in range(1,N+1)]
for N in range(1,5):
    B=blocks(N);out=[]
    for r in range(1,N+1):
        for cmb in itertools.combinations_with_replacement(B,r):
            if sum(x[0] for x in cmb)==N: out.append(('*'.join(x[2] for x in cmb),sum(x[1] for x in cmb)))
    print('weight',N,[o for o in out if o[1]%2==0] or 'no scalar (odd number of indices)')
