"""Книга 06 §06.42: нижняя граница C_k при ширине не больше w. Случайные частичные порядки, N до 14."""
import numpy as np
from math import comb
from itertools import product
R=np.random.default_rng(5)
def width(A):  # N - наибольшее паросочетание (Дилворт)
    n=len(A); m=[-1]*n
    def t(u,s):
        for v in range(n):
            if A[u,v] and not s[v]:
                s[v]=1
                if m[v]<0 or t(m[v],s): m[v]=u; return 1
        return 0
    return n-sum(t(u,[0]*n) for u in range(n))
bad=cnt=0; tight=1e9
for _ in range(6000):
    n=int(R.integers(5,15)); c=int(R.integers(1,5)); A=np.zeros((n,n),int); lab=R.integers(0,c,n); p=R.uniform(0,.35)
    for i in range(n):
        for j in range(i+1,n): A[i,j]=lab[i]==lab[j] or R.random()<p
    for k in range(n): A|=np.outer(A[:,k],A[k])
    w0=width(A); C2=A.sum(); C3=(A@A*0+A.dot(A)).sum(); C3=int((A.dot(A)).sum()); C4=int(A.dot(A).dot(A).sum())
    for w in range(w0,min(n,w0+2)+1):
        q,s=divmod(n,w); M=lambda k:(w-s)*comb(q,k)+s*comb(q+1,k); W=w*(w-1)
        for k,C in ((3,C3),(4,C4)):
            for r in range(0,(q-1)//2+1 if q else 1):
                b=M(k)+W*(k-1)*comb(r+1,k)+comb(r,k-2)*(C2-M(2)-W*comb(r+1,2)); cnt+=1; bad+=C<b; tight=min(tight,C-b)
print('проверок',cnt,'нарушений',bad,'наименьший запас',tight)
N=10**6;
for w,r,k,f in ((24,N//100,3,1/2100),(25,N//100,3,1/2100),(35,3*N//400,4,1/705600),(36,3*N//400,4,1/705600)):
    q,s=divmod(N,w); M=lambda k:(w-s)*comb(q,k)+s*comb(q+1,k); W=w*(w-1); C2=N*(N-1)//20
    b=M(k)+W*(k-1)*comb(r+1,k)+comb(r,k-2)*(C2-M(2)-W*comb(r+1,2)); d=1
    for i in range(k): d*=N-i
    print('w',w,'k',k,'граница f_k',b/d,'плоское значение',f)
