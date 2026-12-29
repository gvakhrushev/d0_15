"""Д19. Пассивное ребро и два локальных следствия центрального ротора."""
from fractions import Fraction as Q
from itertools import combinations, product

import sympy as S


def check_symbol():
    # SYMBOL, §1. Пространственный блок метрики произвольный.
    u, v, w, a, b, c0 = S.symbols('u v w a b coff')
    B = S.Matrix([[u, a, b], [a, v, c0], [b, c0, w]])
    beta = S.Matrix(S.symbols('b:3'))
    g = B.row_join(beta).col_join(beta.T.row_join(S.ones(1)))
    i3, i4 = range(3), range(4)
    E = S.eye(4)
    c = S.Matrix(S.symbols('c:3'))
    C = S.Matrix(S.symbols('C:3'))
    s = S.Matrix(S.symbols('s:3'))
    d = -S.diag(*C)*c/2
    D = S.ones(3, 1)-C
    z, cos = c.col_join(S.zeros(1,1)), (2*C-S.ones(3,1)).col_join(S.ones(1))
    p, q, r = S.symbols('p q r')
    Om = S.Matrix([[0,p,q],[-p,0,r],[-q,-r,0]])
    X = Om.row_join(d).col_join((-d.T).row_join(S.zeros(1)))
    t = S.Matrix(S.symbols('t:3'))
    for i,j in product(i3, repeat=2):
        H = E[:,j]*E[:,3].T-E[:,3]*E[:,j].T
        Hg = H*g
        direct = 2*(H*g*X-X*g*H)[i,3]
        direct += sum(cos[l]*(Hg[i,l]*z[l]-Hg[l,l]*z[i]) for l in i4)
        direct -= t[i]/2*sum(s[l]*(Hg[i,i]*z[l]-Hg[l,i]*z[i]) for l in i3)
        claimed = (-2*(Om*B)[i,j] - int(i==j)*beta.dot(S.diag(*D)*c)
                   + (C[i]+2*D[j])*c[i]*beta[j] + t[i]*beta[i]*c[i]*s[j]/2)
        assert S.expand(direct - claimed + t[i]*Hg[i,i]*s.dot(c)/2) == 0
        if i==j:
            val = S.expand(claimed.subs({u:-1,v:-1,w:-1,a:0,b:0,c0:0}))
            val = val.subs(t[i],2*D[i]/s[i])
            assert S.expand(val + beta.dot(S.diag(*D)*c)
                            - (1+2*D[i])*beta[i]*c[i]) == 0

    # Верхние 16 строк до подстановки d, z из уравнений репера.
    D0 = S.Matrix(S.symbols('d:3'))
    Z = c.col_join(S.Matrix([S.Symbol('z')]))
    X = Om.row_join(D0).col_join((-D0.T).row_join(S.zeros(1)))
    s4, C4 = s.col_join(S.zeros(1)), C.col_join(S.ones(1))
    rhs = (s*(2*D0+S.diag(*C)*c).T-2*S.eye(3)*s.dot(D0))
    rhs = rhs.row_join(s*Z[3]).col_join((2*s.T*Om).row_join(S.zeros(1)))
    rhs -= S.diag(*C4)*s.dot(c)
    for i,j in product(i4, repeat=2):
        A = E[:,i]*E[:,j].T
        U = S.trace(A)*s4 - A.T*s4
        blk = U*E[:,3].T - s4*A[3,:]
        row = -2*sum((blk[k,l]-blk[l,k])*X[k,l]
                     for k,l in combinations(i4, 2))
        row += sum(C4[k]*(A.T*s4)[k]*Z[k] for k in i4)
        row -= sum(C4[k]*A[k,k] for k in i4)*s4.dot(Z)
        assert S.expand(row - rhs[i,j]) == 0
    print('symbol: 16 frame rows, 9 active boosts, 3 diagonal reductions')


def add(A,B,k=1):
    M = A.copy()
    for x,v in B.items():
        M[x] = M.get(x,Q()) + k*v
        if M[x]==0:
            del M[x]
    return M


def unit(i):
    return {(0,0,0,i):Q(1)}


def shift_vec(A,a,b,c):
    return {(x+a,y+b,z+c,i):v for (x,y,z,i),v in A.items()}


def shift(A,axis,n):
    return shift_vec(A,*(n*int(i==axis) for i in range(3)))


def diff(A,i,h):
    return add(shift(A,i,h),shift(A,i,-h),-1)


def mixed(A):
    for i in (0,1):
        A = add(shift(A,i,4),A,-1)
    return A


def diag(h):
    assert h%2==0
    r = h//2
    A = add(unit(0),unit(1),-1)
    return add(shift_vec(A,r,r,0),shift_vec(A,-r,-r,0),-1)


def targets():
    yield mixed(add(diag(4),diag(2),-1))
    for r in range(3):
        A = add(shift(unit(r),0,4),shift(unit(r),0,-4))
        A = add(A,shift(unit(r),1,4),-1)
        A = add(A,shift(unit(r),1,-4),-1)
        yield mixed(add(A,diff(diag(4),r,4),-Q(1,2)))


def curl(center,step,i,j):
    C = add(diff(unit(j),i,step),diff(unit(i),j,step),-1)
    return shift_vec(C,*center)


def prove(A,dim=2):
    # Все сдвиги в единицах h/4. Числа на трёх сетках
    # в общем адресе представлены одной переменной.
    basis = {}
    terms = {}

    def reduce(v,w):
        while v:
            lead = min(v)
            if lead not in basis:
                break
            factor = v[lead]/basis[lead][lead]
            v = add(v,basis[lead],-factor)
            w = add(w,terms[lead],-factor)
        return v,w

    for step in (4,2,1):
        if step==1 and dim==3:
            break
        I = range(-8, 13, step)
        for center in product(I,I,I if dim==3 else (0,)):
            for i,j in combinations(range(dim),2):
                tag = (center,step,i,j)
                v,w = reduce(curl(*tag),{tag:Q(1)})
                if v:
                    lead = min(v)
                    basis[lead], terms[lead] = v,w
        check,coeff = reduce(A,{})
        if not check:
            recon = {}
            for tag,weight in coeff.items():
                recon = add(recon,curl(*tag),-weight)
            assert recon==A and coeff
            return len(coeff), sum(map(abs,coeff.values()))
    raise AssertionError('missing row')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    check_symbol()
    for i,row in enumerate(targets()):
        n,m = prove(row,3 if i==3 else 2)
        print('row',i,'rotors =',n,'sum of absolute coefficients =',m)
    print('power at p=6:',Q(1,2*7**5))
