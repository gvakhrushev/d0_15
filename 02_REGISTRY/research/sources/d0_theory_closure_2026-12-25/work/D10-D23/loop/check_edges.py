"""Д18. Восстановление углов по одному выданному столбцу на вершину."""
from itertools import product
from math import isqrt
from sympy import Matrix, Rational as Q, diag, eye, zeros

from check_loop import I, axis, gen, planes, norm, cayley, eta


gens = [gen(i, j) for i, j in planes]
positions = ((0,1,1), (1,3,1), (3,2,-1), (2,0,-1))


def matrix(v):
    return sum((v[i]*a for i, a in enumerate(gens)), zeros(4))


def inf(a):
    return max(sum(map(abs, row)) for row in a.tolist())


def least(w, sigma, dt):
    # (I-sigma*(K+dt*L)/2) w_L = sigma L b
    A, rhs = [], []
    for L, col in zip(gens, w):
        A.append(Matrix.hstack(*(sigma*G*col/2 for G in gens), sigma*L))
        rhs.append((I-sigma*dt*L/2)*col)
    A = Matrix.vstack(*A)
    rhs = Matrix.vstack(*rhs)
    if A.rank() < 10:
        return None
    normal = A.T*A
    H = normal.inv(method="DM")*A.T
    assert H*A == eye(10)
    return H[:6, :]*rhs, inf(H[:6, :])


def decode(out, n):
    """Декодер видит только 25 выданных векторов и ширину."""
    M, T = n**6, n**12*isqrt(n)
    assert len(out) == 25
    prefix = I
    answer, margins = [], []
    for edge, (_, _, sigma) in enumerate(positions):
        inv = prefix.inv()
        w = [M*inv*(a-out[0]) for a in out[1+6*edge:7+6*edge]]
        fit = least(w, sigma, Q(1,M))
        if not fit:
            return None
        k, gain = fit
        gamma = gain*inf(inv)*M/T
        if 3*gamma >= 2:
            return None
        error = gamma*(1+(3*norm(k)+Q(1,M))/2)/(1-3*gamma/2)
        if 2*M*error >= 1:
            return None
        margins.append(2*M*error)
        rounded = k.applyfunc(lambda x: Q((M*x+Q(1,2))//1, M))
        assert norm(k-rounded) <= error
        K = matrix(rounded)
        answer.append(K)
        prefix = prefix*cayley(tuple(K), sigma)
    return answer, max(margins)


def encode(E, K, L, y, i, j, n, col=None):
    """Буквальный ход по четырём сторонам, до порогов на одном месте."""
    if col is None:
        col = j
    M, T = n**6, n**12*isqrt(n)
    assert isqrt(n)**2 == n
    assert all((M*x).is_integer for a in E+K+[y, Matrix(L)] for x in a)
    z = eta.col_join(y.T)*E[0].inv().T[:, col]
    def read(pos, delta):
        H = eye(5)
        for r, ((a, b, s), k) in enumerate(zip(positions, (i,j,i,j))):
            A = K[r] + delta/M if r == pos else K[r]
            B = L[b]/L[a]*cayley(tuple(A), s)
            t = Q(s,2*n)*(E[a][:,k]+B*E[b][:,k])
            H = H*B.row_join(t).col_join(eye(5)[4,:])
        v = (H*z)[:4,:]
        assert norm(v) < 8
        return v.applyfunc(lambda x: Q((T*x+Q(1,2))//1,T))
    return [read(-1, zeros(4))]+[read(r,b) for r in axis for b in gens]


def cover():
    # На торе любой чётной ширины от 4. Приращения поля меняют одну букву.
    n = 4
    edges = set()
    for p in product(range(n), repeat=4):
        def shift(i):
            return tuple((b+(a == i)) % n for a,b in enumerate(p))
        i, j = (0,1) if sum(p)%2 == 0 else (2,3)
        block = {(p,i), (shift(i),j), (shift(j),i), (p,j)}
        assert len(block) == 4 and not (block & edges)
        edges.update(block)
    assert len(edges) == 4*n**4
    print("256 oriented faces, 1024 distinct positive edges, multiplicity 1")


def data(n):
    E = [I+Matrix(4,4,lambda i,j: Q((1+i+2*j+7*b)%9-4,64)) for b in axis]
    L = [1+Q(i,16) for i in axis]
    K = [matrix([Q((5*i+7*j)%9-4,64) for j in range(6)]) for i in axis]
    yield "generic", (E, K, L, Matrix([2,-1,3,-4])/4, 0, 1)
    # D^{-t} r_1 is lightlike. vanishing central shift is allowed.
    E = I.copy()
    E[1,0] = 1
    v = eta*E.inv().T[:,1]
    assert (v.T*eta*v)[0] == 0
    yield "null", ([E]*4, [zeros(4)]*4, [Q(1)]*4, zeros(4,1), 0, 1)
    # Плоская метрика с двумя нетривиальными полями из path_contact.
    h, M = Q(1,n), n**6
    C = I[:, [0,2,3,1]]
    R = [I]
    for p in range(1,4):
        D = diag(1, *(2*(i == p)-1 for i in (1,2,3)))
        R.append(D*C*D)
        assert (R[p]+R[p].T-2*I)[p,p] == -2
    for i,j in [(0,1), (2,3)]:
        f = [1+h*(int(i>0)*a+b)/4 for a,b in ((0,0),(1,0),(0,1),(1,1))]
        L = [Q((M*(1/x**2+7*(h/4)**2/x**4))//1, M) for x in f]
        E = [diag(x,1,1,1)/4 for x in f]
        K = [2*(R[q]-R[q].T) for q in (i,j,i,j)]
        yield "wrong-law-"+str(i)+str(j), (E,K,L,zeros(4,1),i,j)


def finite():
    n = 4096
    for label, inp in data(n):
        out = encode(*inp,n)
        result = decode(out,n)
        assert result, label
        ans, bound = result
        assert ans == inp[1] and bound < 1
        print(label, "n", n, "all four exact, 100 scalar readings,",
              "ceil(1000*2*M*error)", (1000*bound).ceiling())
    # Постоянные команды при утрате одной версии не признаём подтверждением.
    assert decode([I[:,1]]*25, n) is None
    print("Rank failure on 25 identical readings: rejected")


def large_y():
    # Последнее отрицательное ребро j. Его правый аргумент обращается в нуль.
    n = 4096
    args = [[I]*4, [zeros(4)]*4, [Q(1)]*4, -2*n*I[:,1], 0, 1, n]
    first = encode(*args)
    assert len({tuple(v) for v in [first[0]]+first[-6:]}) == 1
    assert decode(first,n) is None
    assert decode(encode(*args, col=0),n)[0] == args[1]
    print("hy=-2 r1: last six variations disappear, other delivered column works")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("checks require assertions")
    cover()
    finite()
    large_y()
