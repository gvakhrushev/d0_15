"""Д19. Линейная часть критерия трёх пространственных обходов."""
from itertools import combinations, product

import sympy as S


def assert_zero(M):
    assert all(S.expand(x)==0 for x in M)


def check_active():
    i3, i4 = range(3), range(4)
    E = S.eye(4)
    b = S.Matrix(S.symbols('b:3'))
    G = S.Symbol('G')
    a, h, l, u, w, r = S.symbols('a h l u w r')
    B = S.Matrix([[a,u,w],[u,h,r],[w,r,l]])
    g = G*B.row_join(b).col_join(b.T.row_join(S.ones(1)))
    J = [E[:,i]*E[:,3].T-E[:,3]*E[:,i].T for i in i3]
    v = S.Matrix(S.symbols('v:3'))
    T = sum((v[i]*J[i] for i in i3),S.zeros(4))
    s = S.Matrix(S.symbols('s:3'))
    s4 = s.col_join(S.zeros(1,1))
    # Блок W,W до выбора фона, активные W_i=s_i T.
    for i,j in product(i3,repeat=2):
        M = J[j]*g*T - T*g*J[j]
        lhs = sum(2*s[q]*M[i,q] for q in i3)
        rhs = 2*G*(v[i]*s[j]-int(i==j)*s.dot(v))
        assert S.expand(lhs - rhs)==0

    # Вклад активного градиента в 16 строк репера.
    for i,j in product(i4,repeat=2):
        A = E[:,i]*E[:,j].T
        U = S.trace(A)*s4-A.T*s4
        ans = 0
        for q in i3:
            F = U*E[:,q].T-s4*A[q,:]
            ans -= 2*s[q]*sum(T[k,l]*(F[k,l]-F[l,k])
                              for k,l in combinations(i4,2))
        assert S.expand(ans)==0
    # Прямой ротор и переход к W в фазе начала.
    x = S.Matrix(S.symbols('x:3'))
    for i,j in combinations(i3,2):
        d = [q-1 for q in x]
        assert_zero(d[i]*(d[j]*T)-d[j]*(d[i]*T))
    for xi in x:
        assert S.expand((1+1/xi)*(xi-1)-(xi-1/xi))==0
    print('active gradient: 9 boost entries, 16 frame entries, 3 curls')


def check_projection():
    I = S.eye(3)
    s = S.Matrix(S.symbols('s:3'))
    c = S.Matrix(S.symbols('c:3'))
    v = S.Matrix(S.symbols('v:3'))
    t = S.Matrix(S.symbols('t:3'))
    D = S.diag(*S.symbols('D:3'))
    C = I-D
    P = s.dot(s)*I-s*s.T
    om = S.Matrix(S.symbols('r:9')).reshape(3,3)
    om = om-om.T
    assert_zero(P*s)
    assert_zero(P*P-s.dot(s)*P)
    for l in range(3):
        b = I[:,l]
        M = (2*om - (b.dot(D*c))*I + C*c*b.T + 2*c*b.T*D
             + S.diag(*t)*S.diag(*b)*c*s.T/2 + 2*(v*s.T-s.dot(v)*I))
        R = P*M*P-P*(C+2*D[l,l]*I)*c*b.T*P
        R = R+P**2*(b.dot(D*c)+2*s.dot(v))
        assert_zero(R+R.T)
    # Модуль квадратичной нормы бесследной части в плоскости.
    x,y,a,b = S.symbols('x y a b')
    U = S.Matrix([x,y])*S.Matrix([[a,b]])
    W = U+U.T-S.trace(U)*S.eye(2)
    assert S.expand(S.trace(W*W.T)-2*(x*x+y*y)*(a*a+b*b))==0
    print('projection: 3 specializations, traceless norm identity')


def check_passive():
    i3, i4 = range(3), range(4)
    E = S.eye(4)
    s = S.Matrix(S.symbols('s:3')+(0,))
    C = S.Matrix(S.symbols('C:3')+(1,))
    z = S.Matrix(S.symbols('z:4'))
    W = []
    for j in i4:
        A = S.Matrix(S.symbols(f'B{j}_:16')).reshape(4,4)
        W.append(A-A.T)
    L = sum(
        (W[j][:,j] for j in i4), S.zeros(4,1))
    l0 = s.dot(L)
    d0 = s.dot(z)
    f0 = sum((C[i]-sum(C))*s[i]*z[i] for i in i4)
    N = S.Matrix(4,4,lambda r,a:
            2*(-E[r,a]*l0+s[r]*L[a]+s.dot(W[r][:,a]))
            +s[r]*C[a]*z[a]-E[r,a]*C[r]*d0)
    assert S.expand(S.trace(N)+4*l0-f0)==0
    assert_zero(N*s-s*f0-S.Matrix([q*(sum(C)-r)*d0 for q,r in zip(s,C)]))
    assert_zero(N[3,:]-2*s.T*W[3]+(2*l0+d0)*E[3,:])

    # В повернутых трёх индексах s=e0 проверяем оставшиеся пространственные блоки.
    t = S.eye(3)[:,0]
    P = [A[:3,:3] for A in W[:3]]
    H = S.Matrix(3,3,lambda r,a:
        t[r]*sum(P[j][a,j] for j in i3)+t.dot(P[r][:,a]))
    assert_zero(H.subs({x:0 for x in H.free_symbols if not str(x).startswith('B0_')}))
    assert H.reshape(9,1).jacobian(sorted(H.free_symbols,key=str)).rank()==6

    # Прямой блок C2 после удаления пространственного градиента.
    G = S.Symbol('G')
    g = S.Matrix(S.symbols('g:16')).reshape(4,4)
    g = (g+g.T)/2
    g[3,3] = G
    M = S.Matrix(S.symbols('m:9')).reshape(3,3)
    J = [E[:,i]*E[:,3].T-E[:,3]*E[:,i].T for i in i3]
    U = [sum((M[l,i]*J[l] for l in i3),S.zeros(4)) for i in i3]
    for i,j in product(i3,repeat=2):
        lhs = sum(2*(J[j]*g*U[q]-U[q]*g*J[j])[i,q] for q in i3)
        lhs += z[3]*(J[j]*g)[i,3]
        rhs = G*(2*(M[i,j]-E[i,j]*S.trace(M))+z[3]*E[i,j])
        assert S.expand(lhs-rhs)==0
    assert S.expand(sum((U[q]*g)[q,3] for q in i3)-G*S.trace(M))==0

    u = S.Symbol('u')
    v = S.Matrix([1,u,u**2])
    Jv = S.Matrix([[-u,1,0],[-u**2,0,1]])
    assert_zero(Jv*v)
    assert S.expand(Jv.col_join(s[:3,:].T).det()-s[:3,:].dot(v))==0
    print('passive: 17 contractions, rank 6, 10 internal entries, 5 projections')


def check_lines():
    a,b,c,x = S.symbols("a b c x")
    M = S.Matrix([[2*(b-c),b,-c],[-a,2*(c-a),c],[a,-b,2*(a-b)]])
    assert S.expand(M.det()+6*(a-b)*(a-c)*(b-c))==0
    D = 1-x*x
    assert S.expand(x*(1-x)/2-(x-(1-D))/2)==0

    # Все 13 прямых, свободный D, сдвиг и поляризации c,d.
    I, E = S.eye(3), S.eye(4)
    B = S.Matrix([[-3,1,1],[1,-4,2],[1,2,-5]])
    beta = S.Matrix(S.symbols("b:3"))
    g = B.row_join(beta).col_join(beta.T.row_join(S.ones(1)))
    def skew(A,w):
        return A.row_join(w).col_join((-w.T).row_join(S.zeros(1)))
    i3, i4 = range(3), range(4)
    D = S.Symbol('D')
    e = S.ones(3,1)
    n=0
    for line in product([-1,0,1],repeat=3):
        if next((x for x in line if x),0)!=1:
            continue
        ell = S.Matrix(line)
        n+=1
        c = ell.cross(S.Matrix(S.symbols('c:3')))
        d = ell.cross(S.Matrix(S.symbols('d:3')))
        Dm = D*S.diag(*(z*z for z in ell))
        C = I-Dm
        m = -8*beta.dot(Dm*d)/3
        z = c.col_join(S.Matrix([m-beta.dot(C*c)]))
        U = d*beta.T-c*beta.T*Dm+(m/4+beta.dot(Dm*c)/2)*I
        U -= D*S.diag(*ell)*S.diag(*beta)*c*ell.T/2
        W=[]
        h = d+C*c/2
        for i in i3:
            P = I[:,i]*h.T-h*I[:,i].T
            W.append(skew(P,U[:,i]-P*beta))
            if not ell[i]:
                continue
            for j in i3:
                if j!=i:
                    T = -c[j]*beta[i]-ell[i]*ell[j]*beta[j]*c[j]/2
                    assert S.expand(U[j,i]-d[j]*beta[i]-D*T)==0
        W.append(skew(S.zeros(3),d))
        # Временная y и девять активных бустов по C2.
        cos = ((2*C-I)*e).col_join(S.ones(1))
        assert_zero([sum((W[i]*g)[i,3]-cos[i]*(W[3]*g)[i,i] for i in i4)])
        for i,j in product(i3,repeat=2):
            H = skew(S.zeros(3),I[:,j])
            Hg = H*g
            direct = 2*sum((Hg*W[q]-W[q]*g*H)[i,q] for q in i4)
            direct += sum(cos[q]*(Hg[i,q]*z[q]-Hg[q,q]*z[i]) for q in i4)
            direct -= D*ell[i]*sum(ell[q]*(Hg[i,i]*z[q]-Hg[q,i]*z[i]) for q in i3)
            assert S.expand(direct)==0
    assert n==13
    print('node transfer: 13 line directions, 130 internal rows, determinant and moment')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    check_active()
    check_projection()
    check_passive()
    check_lines()
