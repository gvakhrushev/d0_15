"""Две независимые матрицы для проверки замены M на N, четыре активные фазы.
Сравниваем 48 слов Ск21 с Д8 RESONANCE (6) без реперного аргумента.
Базовые углы отнесены к началу каждого положительного ребра.
"""
from collections import defaultdict
from math import isqrt
from itertools import combinations, permutations, product

AX = range(4)
IJ = tuple(combinations(AX, 2))
E = tuple(tuple(int(i == j) for i in AX) for j in AX)
O = (0,) * 4

def dot(v, w):
    return sum(a*b for a,b in zip(v,w))

def matrices():
    diag = [[(1 if i == 0 else -1) * E[i][j] for j in AX] for i in AX]
    null = [[0,1,0,0], [1,0,0,0], [0,0,-1,0], [0,0,0,-1]]
    U = [[1,2,-1,2], [0,1,2,3], [0,0,1,-1], [0,0,0,1]]
    dense = [[sum(U[i][a]*null[i][j]*U[j][b] for i in AX for j in AX)
              for b in AX] for a in AX]
    return diag, null, dense

def words(G):
    # Два аргумента гессиана стоят на b и a, фаза t^(b-a).
    P = defaultdict(int)
    def term(a,p,b,q,c):
        if not c: return
        P[a,b,tuple(y-x for x,y in zip(p,q))] += c
        P[b,a,tuple(x-y for x,y in zip(p,q))] += c
    for i,j in permutations(AX, 2):
        for s,r in product((-1,1),repeat=2):
            earlier = []
            x = O
            for d,h in [(i,s),(j,r),(i,-s),(j,-r)]:
                y = tuple(m+h*n for m,n in zip(x,E[d]))
                mid2 = tuple(m+n for m,n in zip(x,y))
                start = x if h == 1 else y
                for u,v,f in [(i,j,s*r),(j,i,-s*r)]:
                    # При K=0 сдвиг равен сумме двух концевых
                    # логарифмических вариаций на каждом ребре, со знаком.
                    if u == d:
                        for p in (x,y):
                            term(25+v,O,24,p,f*h)
                    for m,(a,b) in enumerate(IJ):
                        for l,q,c in [(a,b,h),(b,a,-h)]:
                            if l == u:
                                term(25+v,O,6*d+m,start,-f*c*dot(G[q],mid2))
                            if q == v:
                                for idx,pos,first,last,h0 in earlier:
                                    if first == u:
                                        term(idx,pos,6*d+m,start,2*f*h0*c*G[last][l])
                for m,(a,b) in enumerate(IJ):
                    earlier.extend([(6*d+m,start,a,b,h),(6*d+m,start,b,a,-h)])
                x = y
            assert x == O
    return [(i,j,x,v) for (i,j,x),v in P.items() if v]

def full_symbol(G):
    """Снимаем оба множителя фазы из (6) и умножаем на 16.
    Полиномы Лорана имеют целые коэффициенты.
    """
    H = defaultdict(int)
    def add(i,j,L,R,n,reflect=True):
        if n == 0: return
        for u in L:
            for v in R:
                b = [0]*4
                for d,r in (u,v):
                    if d is not None:
                        b[d] += r
                shift = tuple(b)
                H[i,j,shift] += n
                if reflect:
                    H[j,i,tuple(-x for x in shift)] += n
    unit = (None,0)
    for j in AX:
        jp, jm = (j,1),(j,-1)
        for l in AX:
            lp, lm = (l,1),(l,-1)
            if j != l:
                for e in (jp,jm):
                    add(24,25+j,[e],[unit,unit,lp,lm],2*e[1])
            for h,(a,b) in enumerate(IJ):
                k = 6*j+h
                L = [tuple(E[a][m]*v-E[b][m]*w for v,w in zip(G[b],G[a]))
                     for m in AX]
                add(k,25+l,[unit,jp],[lp,lm],4*L[j][l])
                add(k,25+j,[unit,jp],[lp,lm],-4*L[l][l])
                for u,v in [(jp,1),(unit,-1)]:
                    for e in (lp,lm):
                        add(k,25+j,[u],[e],-2*v*e[1]*L[l][j])
                        add(k,25+l,[u],[e],2*v*e[1]*L[j][j])
                for m,(u,w) in enumerate(IJ):
                    B = (L[j][u]*E[w][l] - L[j][w]*E[u][l]
                         -L[l][u]*E[w][j] + L[l][w]*E[u][j])
                    add(k,6*l+m,[unit,jp],[unit,lm],8*B,False)
    return {key:v for key,v in H.items() if v}

def check_identity():
    # Матрицы аффинны по G. Достаточно нулевой матрицы и базиса Sym_4.
    total = 0
    for k in [None, *((i,j) for j in AX for i in range(j+1))]:
        g = [[int(k in ((i,j),(j,i))) for i in AX] for j in AX]
        U = {(i,j,x):v for i,j,x,v in words(g)}
        V = full_symbol(g)
        assert U == V, (k,list(set(U.items())^set(V.items()))[:5])
        total += 1
    print("48 loops vs. (6): exact Laurent identity, 4 independent phases,",total,"metric inputs")

def polar(P,t,p,I):
    A = [[0]*29 for _ in range(29)]
    phases = {}
    for i,j,shift,n in P:
        if shift not in phases:
            f = 1
            for m,a in zip(t,shift):
                f = f*pow(m,a,p)%p
            phases[shift] = f
        A[i][j] += n*phases[shift]
    # Нормировка X = (1+t^-1) X^b /2, исходное δΦ=i ψ.
    x = [2*pow(1+pow(a,-1,p),-1,p)%p for a in t for _ in range(6)]
    y = [2*pow(1+a,-1,p)%p for a in t for _ in range(6)]
    x.extend([I,1,1,1,1])
    y.extend([-I,1,1,1,1])
    return [[v*x[j]*y[i]*pow(16,-1,p)%p for j,v in enumerate(row)]
            for i,row in enumerate(A)]

def predicted(G,t,p,I):
    c = [(a+pow(a,-1,p))*pow(2,-1,p)%p for a in t]
    s = [(a-pow(a,-1,p))*pow(2*I,-1,p)%p for a in t]
    d = [(1+a)*pow(2,-1,p)%p for a in c]
    H = [[0]*29 for _ in range(29)]
    for j in AX:
        H[24][25+j] = H[25+j][24] = s[j]*(sum(d)-d[j])%p
        for h,(a,b) in enumerate(IJ):
            k = 6*j+h
            L = [tuple(E[a][m]*v-E[b][m]*w for v,w in zip(G[b],G[a])) for m in AX]
            v = s[j]*pow(4*d[j],-1,p)%p
            for l in AX:
                trace = sum(c[m]*L[m][m] for m in AX)
                B = c[l]*L[j][l]-E[j][l]*trace
                B += v*(E[j][l]*sum(s[m]*L[m][j] for m in AX)-s[l]*L[j][j])
                H[k][25+l] = H[25+l][k] = B%p
                for m,(u,w) in enumerate(IJ):
                    B = (L[j][u]*E[w][l] - L[j][w]*E[u][l]
                         -L[l][u]*E[w][j] + L[l][w]*E[u][j])
                    H[k][6*l+m] = 2*B%p
    return H

def rank(H, cols, p, rows=None):
    A = [[H[i][j] for j in cols] for i in (range(len(H)) if rows is None else rows)]
    r = 0
    for c in range(len(cols)):
        k = next((i for i in range(r,len(A)) if A[i][c]),None)
        if k is None: continue
        A[k],A[r] = A[r],A[k]
        d = pow(A[r][c],-1,p)
        for k in range(r+1,len(A)):
            b = A[k][c]*d%p
            if b:
                A[k] = [(z-b*w)%p for z,w in zip(A[k],A[r])]
        r += 1
    return r

def frequencies():
    for k in ((1,0,0,0), (1,-1,0,0), (1,2,0,0), (1,1,-2,0), (1,-2,3,-4)):
        yield 7, k


def run():
    check_identity()
    tests = [0]*5
    bad = []
    for g in matrices():
        P = words(g)
        for n,k in frequencies():
            m = sum(a%n != 0 for a in k)
            tests[m] += 1
            for p,gen in [(2521,17),(7561,13)]:
                assert not any(p%r==0 for r in range(2,int(p**.5)+1))
                assert (p-1)%n == (p-1)%4 == 0
                I = pow(gen,(p-1)//4,p)
                assert I*I%p == p-1
                omega = pow(gen,(p-1)//n,p)
                assert len({pow(omega,j,p) for j in range(n)}) == n
                t = [pow(omega,a,p) for a in k]
                H = polar(P,t,p,I)
                D = predicted(g,t,p,I)
                dif = [(i,j,v,D[i][j]) for i,row in enumerate(H)
                       for j,v in enumerate(row) if v != D[i][j]]
                assert not dif, (g,n,k,dif[:5])
                cols = [i for i in range(29) if i >= 24 or t[i//6] == 1]
                assert len(cols) == 6*(4-m)+5
                if rank(H,cols,p) == len(cols):
                    if m == 4:
                        assert rank(H,cols,p,rows=cols) == 2
                    break
            else:
                bad.append((g,n,k))
    assert not bad, bad
    print("48 loops vs. (6), full column rank with scalar and all origins")
    print("1, 2, 3, 4 active axes:", *tests[1:], "total",sum(tests))
    print("omitting active angular equations at m=4: rank 2 of 5")

def scalar_rows():
    """Exact coefficients of (4) and of the complete contracted linear term of (3)."""
    import sympy as sp
    eye = sp.eye(4)
    t = [sp.symbols(f"t{i}", nonzero=True) for i in AX]
    P = [sp.Matrix(4, 4, sp.symbols(f"p{i}_0:16")) for i in AX]
    g = sp.Matrix(sp.symbols("v0:4"))
    scalar = sp.zeros(4, 1)
    linear = sp.zeros(4, 1)
    for i, j in permutations(AX, 2):
        H = eye[:, j]*eye[:, i].T-eye[:, i]*eye[:, j].T
        for s, v in product((-1, 1), repeat=2):
            A, x, t0 = sp.zeros(4), sp.zeros(4, 1), 1
            for k, z in ((i, s), (j, v), (i, -s), (j, -v)):
                a = z*eye[:, k]
                B, y, t1 = A+z*P[k], x+a, t0*t[k]**z
                scalar -= s*v*H*a*(t0+t1)/16
                linear -= s*v*H*(A+B+eye*g.dot(x+y))*a/16
                x, A, t0 = y, B, t1
            assert x == sp.zeros(4, 1) and A == sp.zeros(4) and t0 == 1
    for i in AX:
        b = sum((2+t[j]+1/t[j])/4 for j in AX if i != j)
        assert sp.expand(scalar[i]-(t[i]-1/t[i])*b/2) == 0
        d = sum(P[i][j, j]-P[j][j, i] for j in AX if j != i)
        assert sp.expand(linear[i]-(3*g[i]+d)) == 0
    print("scalar shift symbol, all 64 matrix entries, four gradients: identities (4), (9)")


def null_recovery(n):
    """Only frames and rotations enter the two estimates on the genuine null record."""
    import sympy as sp
    from check_null_front import family, SLOPES, R, ORIGIN
    from check_gain import eta, basis
    read = family(n, 0)
    M = n**6
    E0 = sp.Matrix(4, 4, read(ORIGIN)[:16])/M
    G = E0.T*eta*E0
    assert G.inv()[0, 0] == 0
    stress = sp.zeros(4)
    error = 0
    for a, slope in enumerate(SLOPES):
        P = []
        for i in AX:
            E1 = sp.Matrix(4, 4, read(tuple(2*w for w in E[i]))[:16])/M
            k = 16+24*a+6*i
            K = sum((b*read(ORIGIN)[k+l] for l, b in enumerate(basis)), sp.zeros(4))/M
            N = E0.inv()*(2*sp.eye(4)-K).inv()*(2*sp.eye(4)+K)*E1
            assert N.T*G*N == E1.T*eta*E1
            P.append(N-sp.eye(4))
        u = sp.Matrix([-n*sum(P[i][j, j]-P[j][j, i] for j in AX if j != i)/3 for i in AX])
        error = max(error, *map(abs, u-slope*sp.eye(4)[:, 0]))
        stress += 3*(u*u.T-G*(u.T*G.inv()*u)[0]/2)
    residual = max(map(abs, stress-R*sp.diag(1, 0, 0, 0)))
    assert n*max(error, residual) < 1
    print("null n", n, "ceil(10^8 * max error), gradients and stress",
          sp.ceiling(error*10**8), sp.ceiling(residual*10**8))
    return max(error, residual)


def relaxed(n):
    from check_anti import I
    from check_twins import experiment
    from fractions import Fraction as Q
    j = (n.bit_length()-1)//2
    assert 4**j == n
    M = n**6
    delta = M >> (5*j//2)
    prefix = tuple(map(int, I*M))+(0,)*48+(M,)
    for sign in (-1, 1):
        def read(x):
            return prefix+(M+sign*(-1)**((x[0]//2) % 2)*delta,)+(0,)*8
        rows, _, fails, _ = experiment(n, read)
        assert not fails
        assert all(list(q) == [0, 0] for pair in rows for q in pair)
        a = read(O)[65]
        test = Q(read((2, 2, 0, 0))[65]+read((-2, -2, 0, 0))[65], a)-2
        assert test == Q(-4*sign*delta, a)
        assert abs(test)*n*isqrt(n) > 2*isqrt(isqrt(n))
    print("relaxed storage, n", n, "both parities, 148 exact zeros, N=I, S exceeds scale")


if __name__ == "__main__":
    run()
    scalar_rows()
    assert null_recovery(64) > 3*null_recovery(256)
    relaxed(64)
    relaxed(256)
