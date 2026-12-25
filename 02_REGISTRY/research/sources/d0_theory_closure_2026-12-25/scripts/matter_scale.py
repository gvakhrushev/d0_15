"""Which couplings need a recorded length. g->L^2 g, X->L^w X; every term must scale as R sqrt(g): L^2.
sqrt g:4, inverse metric:-2 each, inverse frame:-1 each. Solve for the weights w."""
import sympy as sp
c,p,A,M=sp.symbols('chi psi A Phi')
T={'R':(2,{}),'|dchi|^2':(2,{c:2}),'psi d psi':(3,{p:2}),'F^2':(0,{A:2}),'|dPhi|^2':(2,{M:2}),
 'mark units: Phi->Phi+c':(2,{M:1}),
 'charged scalar':(2,{c:2,A:1}),'charged spinor':(3,{p:2,A:1}),'A^3 (non-abelian)':(0,{A:3}),'A^4 (non-abelian)':(0,{A:4}),
 'chi mass':(4,{c:2}),'psi mass':(4,{p:2}),'chi^4':(4,{c:4}),'Yukawa':(4,{c:1,p:2}),'Lambda':(4,{}),
 'chi F^2 (any f(chi))':(0,{A:2,c:1}),'magnetic moment':(2,{p:2,A:1}),'chi^2 R':(2,{c:2})}
kin=['|dchi|^2','psi d psi','F^2']
w=sp.solve([T[k][0]+sum(n*x for x,n in T[k][1].items())-2 for k in kin],[c,p,A]);w[M]=0
print('weights',w)
for k,(b,d) in T.items():
    s=b+sum(n*w[x] for x,n in d.items()); print(f'{k:26s} scales as L^{s}', 'ok' if s==2 else 'needs a length^%s'%(s-2))
