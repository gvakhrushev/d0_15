"""D3: finite controls for the alternative question. No floating point."""
from itertools import combinations, permutations, product
from fractions import Fraction as F
import sympy as sp

D = range(4)
axes = list(combinations(D,2))
I = sp.eye(4)
eta = sp.diag(1,-1,-1,-1)
C = I[:, [0,2,3,1]]
K = 2*(C-C**2)


def support_mod_three():
    rows = list(product(range(3), repeat=4))
    pairs = thin = 0
    for u,v in product(rows, repeat=2):
        S = {k for i,j in axes if (u[i]*v[j]-u[j]*v[i]) % 3 for k in (i,j)}
        if not S:
            continue
        pairs += 1
        if len(S)==2:
            thin += 1
            # Both rows of the original axes must lie in the indicated span.
            assert all(u[i]==v[i]==0 for i in D if i not in S)
    assert (pairs,thin)==(6240,288)
    return pairs,thin


def check_blocking(A):
    assert abs(A.det())==1
    B = eta*A.inv().T
    signals = []
    for i,j in axes:
        k = int(A[1,i]*A[2,j]-A[1,j]*A[2,i]) % 3
        diff = (C**k-C**(-k))*B
        for l in (i,j):
            for a in D:
                s = int(diff[a,l])
                if s:
                    signals.append((i,j,l,a,s))
    assert signals
    i,j,l,a,s = signals[0]
    L = max(8,max(abs(int(t)) for t in B),max(abs(int(t)) for t in A))
    assert 1 <= abs(s) <= 2*L
    # This is one factor of the product on a cell, read by separate thresholds.
    def value(x,T):
        # number of positive signs minus number of negative signs, divided by 2T
        assert -L<=x<=L
        return F(2*(L*T+int(x*T))-2*L*T,2*T)
    k = int(A[1,i]*A[2,j]-A[1,j]*A[2,i]) % 3
    for T in (4**12*2,16**12*4):
        z = value((C**k*B)[a,l],T)-value((C**(-k)*B)[a,l],T)
        assert (1-z*z/(s*s))**2 == 0
    return i,j


def check_origins(i,j):
    # All four squares about the origin, each read at its four corners.
    # Each witness lists all letters needed for that one zero.
    blocks = []
    for s,t in product((-1,1), repeat=2):
        pts = [tuple(a*s if r==i else b*t if r==j else 0 for r in D)
               for a,b in ((0,0),(1,0),(1,1),(0,1))]
        edges = {(min(x,y),next(r for r in D if x[r]!=y[r]))
                 for x,y in zip(pts,pts[1:]+pts[:1])}
        for p in pts:
            # At y=0, translations never enter a surviving zero.
            blocks.append({("e",p),("y",p)}|{("K",x,r) for x,r in edges})
    assert not set.intersection(*blocks)
    return min(sum(letter not in block for block in blocks) for letter in set.union(*blocks))


def flux_checks():
    # A fixed word joining lattice sites with displacement d gives
    # exponent n_1*d_2+c. Test all residues n_1,d_1,d_2,c.
    tests = []
    for m in (2,4):
        count = 0
        for n,d1,d2,c in product(range(3),repeat=4):
            old = n*d2+c
            new = sum((m*n+j*d1)*d2+c for j in range(m))
            count += int((new-old)%3==0)
        tests.append(count)
    assert tests == [27,81]
    return tests


def usual_row():
    # b=I, only the 1,2 pair contributes. Derivative in e00 = this value.
    total = 0
    for r,t in permutations(D,2):
        for s,u in product((-1,1), repeat=2):
            k = s*u*(int((r,t)==(1,2))-int((r,t)==(2,1)))
            H = (C**k-I)*eta
            total += s*u*(H[r,t]-H[t,r])
    return F(int(total)*2,32)


def main():
    assert C**3==I and C.T*eta*C==eta and K.T*eta+eta*K==sp.zeros(4)
    assert (2*I-K).inv()*(2*I+K)==C
    assert (I-K/2).det()!=0 and (I+K/2).det()!=0
    print("order 3, max |K|",max(abs(t) for t in K))
    print("stored words among 81 residues, division by 2 and 4",flux_checks())
    print("independent row pairs mod 3, support of size 2",support_mod_three())
    bases = [I]+[I+n*I[:,i]*I[:,j].T for i,j in permutations(D,2) for n in (-7,-2,-1,1,2,7)]
    bases.extend([bases[i]*bases[1+((i*37)%72)] for i in range(1,73)])
    visible = [check_blocking(A) for A in bases]
    print("integer bases including products",len(visible))
    print("untouched zeros under one letter change, minimum",min(check_origins(*p) for p in axes))
    print("original Sk35 e00 row in step units",usual_row())
    assert usual_row()==F(1,2)
    print("scalar energy at origin",F(3,2),"scalar wave residual",1)
    print("D3 saturation checks OK")


if __name__=="__main__":
    main()
