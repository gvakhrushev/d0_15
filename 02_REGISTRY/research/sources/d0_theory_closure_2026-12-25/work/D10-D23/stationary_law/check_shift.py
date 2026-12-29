"""Exact algebra checks for SHIFT_RU.md, using SymPy."""
from itertools import product
from sympy import Matrix, Rational as Q, diag, expand, eye, symbols, zeros

J = range(3)
A = range(4)
unit = eye(4)
e = [unit[:, j] for j in A]


def wedge(x, y):
    return x*y.T-y*x.T


def zero(x):
    return all(expand(v) == 0 for v in x) if isinstance(x, Matrix) else expand(x) == 0


def omega(x):
    a, b, c = x
    return Matrix([[0, c, -b], [-c, 0, a], [b, -a, 0]])


def skew(P, q):
    X = zeros(4)
    X[:3, :3] = P
    X[:3, 3] = q
    X[3, :3] = -q.T
    return X


def active():
    B = Matrix(3, 3, lambda i, j: symbols(f"B{min(i,j)}{max(i,j)}"))
    beta = Matrix(symbols("b0:3"))
    g = B.row_join(beta).col_join(beta.T.row_join(Matrix([[1]])))
    R = Matrix(symbols("r0:3"))
    s = Matrix(symbols("s0:3"))
    t = Matrix(symbols("t0:3"))
    z = Matrix(symbols("z0:4"))
    c = z[:3, :]
    rho = list(R)+[1]
    X = skew(omega(symbols("a0:3")), Matrix(symbols("d0:3")))
    W = [skew(omega(symbols(f"p{j}_0:3")), Matrix(symbols(f"v{j}_0:3")))
         for j in J]+[X]
    U = Matrix.hstack(*[(W[j]*g)[:3, 3] for j in J])
    T = (X*g)[:3, :3]
    b = U.trace()-T.trace()-(z[3]+beta.dot(diag(*R)*c))/2
    formula = T+b*eye(3)-c*(beta-diag(*R)*beta).T/2-diag(*t)*diag(*beta)*c*s.T/4
    for i, m in product(J, repeat=2):
        F = wedge(e[m], e[3])
        D = F*g
        raw = sum(2*(F*g*W[j]-W[j]*g*F)[i,j]+rho[j]*(D[i,j]*z[j]-D[j,j]*z[i])
                  for j in A)
        raw -= t[i]*sum(s[j]*(D[i,i]*z[j]-D[j,i]*z[i]) for j in J)/2
        raw += t[i]*D[i,i]*s.dot(c)/2  # zero by (8)
        assert zero(raw-2*(U-formula)[i,m])
    alpha = z[3]/4+sum((3-R[j])*beta[j]*c[j] for j in J)/8
    want = T.trace()+Q(3,4)*(z[3]+sum((1+R[j])*beta[j]*c[j]/2 for j in J))
    assert zero((b-alpha)-(U.trace()-want))
    residual = expand((U-formula).trace()).subs({t[j]*s[j]: 1-R[j] for j in J})
    assert zero(residual+2*(U.trace()-want))
    print("nine active rows and trace")


def form(W, V, z, D, s, r):
    return expand(sum((W[i]*D*W[j]-W[j]*D*W[i])[i,j]
                      +r[j]*((W[i]*D)[i,j]*z[j]-(W[i]*D)[j,j]*z[i])
                      -s[j]*((V[i]*D)[i,i]*z[j]-(V[i]*D)[j,i]*z[i])/2
                      for i,j in product(A, repeat=2)))


def gauge():
    def sample(j):
        return skew(omega([j+1, j**2+2, 3-j]), Matrix([j, 5-j, j*j-1]))
    W = [sample(i) for i in A]
    V = [sample(2*i+1) for i in A]
    L = sample(9)
    r = [Q(3,5), -1, Q(5,13), 1]
    s = [Q(4,5), 0, Q(12,13), 0]
    z = Matrix([s[2], 3, -s[0], 2])
    D = Matrix(4, 4, lambda i,j: symbols(f"d{min(i,j)}{max(i,j)}"))
    N = Matrix(4, 4, lambda i,a:
               2*sum(s[i]*W[l][a,l]+s[l]*W[i][l,a] for l in A)
               +s[i]*(1+r[a])*z[a]/2)
    newW = [W[i]+s[i]*L for i in A]
    newV = [V[i]+(1-r[i])*L for i in A]
    diff = form(newW,newV,z,D,s,r)-form(W,V,z,D,s,r)
    assert zero(diff-sum((L*D)[i,j]*N[i,j] for i,j in product(A, repeat=2)))
    print("gauge variation of the full shifted form")


def light():
    a, b, c, f, g = symbols('a b c f g')
    H = b*b+c*c-2*b*b*c*c
    m = 0
    for i, j in product((-1,1),repeat=2):
        child = ((1+a*b*i+a*c*j)*f+i*j*g)/2
        m += (1-i*j*b*c)*child*child/2
    assert zero(2*m-(1-b*b*c*c+a*a*H)*f*f-(g-b*c*f)**2)
    assert zero(1-b*b*c*c-H-(1-b*b)*(1-c*c))
    assert zero((1+a*a)**2-4*a*a-(1-a*a)**2)
    print("one or two null axes: strict weighted square")


def regular():
    beta = Matrix(symbols("b0:3"))
    B = Matrix(3,3, lambda i,j: symbols(f"B{min(i,j)}{max(i,j)}"))
    x, y, theta = symbols("x y theta")
    hi, ti, h, t = Q(3,5), Q(4,5), Q(5,13), Q(12,13)
    R = 2*h*h-1
    w = symbols("w")
    v = Matrix([0,1,-1])
    c = v*w

    def mixed(c, r, s):
        d = -diag(*[(1+j)/4 for j in r])*c
        tan = diag(*[s[i]/(1+r[i]) for i in J])
        return d*beta.T-c*(beta-diag(*r)*beta).T/2-tan*diag(*beta)*c*s.T/4

    s = Matrix([2*hi*ti,2*h*t,2*h*t])
    residual = mixed(c,[2*hi**2-1,R,R],s)
    free = symbols("a b")
    for i,j in product((-1,1),repeat=2):
        wq = ((1+j*R/h)*w+i*free[0]+i*j*free[1])/4
        r = [i*hi,j*h,j*h]
        sq = Matrix([i*ti,j*t,j*t])
        residual -= mixed(v*wq,r,sq)*diag(*r)
    kappa = (1-R)*w/8
    assert zero(residual[0,1:])
    assert zero(residual[1:,1:]+kappa*Matrix([
        [10*beta[1],7*beta[2]+3*beta[1]],[-7*beta[1]-3*beta[2],-10*beta[2]]]))
    assert zero((residual[1,0]+residual[2,0])*s[1]/s[0]+3*kappa*(beta[1]-beta[2]))
    delta = omega((x,y,y))*B+theta*eye(3)+residual
    assert zero(delta[0,1:]-y*v[1:,:].T*B[1:,1:])
    diagdiff = delta[1,2]+delta[2,1]
    assert zero(diagdiff-y*(B[0,1]-B[0,2])-x*(B[2,2]-B[1,1])
                -4*kappa*(beta[1]-beta[2]))
    # Equal triple, independent transverse components.
    a, b = symbols("u v")
    c = Matrix([a,b,-a-b])
    p = Matrix([1,1,1])
    residual = mixed(c,[R]*3,2*h*t*p)
    for j in (-1,1):
        residual -= j*h*mixed((1+j*R/h)*c/2,[j*h]*3,j*t*p)
    assert zero(residual+(1-R)*(7*c*beta.T+3*diag(*beta)*c*p.T)/8)
    assert zero(p.T*residual+3*(1-R)*beta.dot(c)*p.T/8)
    assert zero(residual.trace()+10*(1-R)*beta.dot(c)/8)
    print("regular pair: coefficients 3 and 4; triple: coefficients 9 and 10")


def plane():
    b, c, f, g = symbols("b c f g")
    S, R = 2-b*b-c*c, (1-b*b)*(1-c*c)
    massS = massR = 0
    for i, j in product((-1,1),repeat=2):
        child = ((1+i*b+j*c)*f+i*j*g)/2
        massS += (2-i*b-j*c)*child**2/2
        massR += (1-i*b)*(1-j*c)*child**2/4
    correction = (g-b*c*f)**2
    assert zero(massS-(1-b*b*c*c)*f*f-correction)
    assert zero(4*massR-R*f*f-correction)
    assert zero(3*massS-4*massR-(3*S-4*R)*f*f-2*correction)
    # Transfer of (1-R)h and the two trace equations.
    r, h = symbols("r h")
    k = 2*r*r-1
    hh = [(1+j*k/r)*h/2 for j in (-1,1)]
    diff = (1-k)*h-sum(j*r*(1-j*r)*v for j,v in zip((-1,1),hh))
    assert zero(2*diff-3*(1-k)*h)
    assert zero(diff/8-3*(1-k)*h/16)
    beta = symbols("a0:3")
    z = f*(e[0]-beta[0]*e[3])
    E = wedge(e[0],e[3])
    D = Matrix(4,4, lambda i,j: symbols(f"d{min(i,j)}{max(i,j)}"))
    for r1, r2 in ((-1,-1), (-1,Q(3,5)), (Q(5,13),Q(3,5))):
        r = [1,r1,r2,1]
        s = [0,0 if r1==-1 else Q(12,13),0 if r2==-1 else Q(4,5),0]
        W = [zeros(4) if r[j]==-1 else (r[j]-2)*beta[j]*f*E/2 for j in J]+[-f*E/2]
        V = [E if r[j]==-1 else (s[j]/(1+r[j]))*W[j] for j in J]+[zeros(4)]
        assert zero(2*form(W,V,z,D,s,r)-(z.T*D*z)[0])
    print("plane: both weighted squares, 3/8 versus 3/16, and full Q")


def plane_moment():
    b, d, e, h, J = symbols("b d e h J")
    s = sum((1-i*b)*((1+i*d+j*e)*h+i*j*J)**2/4
            for i,j in product((-1,1),repeat=2))
    assert zero(s-(1-2*b*d+d*d)*h*h-(1-b*b)*e*e*h*h-(J-b*e*h)**2)
    d = (3-b*b)/(2*b)
    assert zero(4*b*b*(1-2*b*d+d*d+(1-b*b)*d*d)
                -8*(1-b*b)-(1-b*b)**2*(10-b*b))
    print("strict plane moment for nonzero tangential shifts")


if __name__ == "__main__":
    active()
    gauge()
    light()
    regular()
    plane()
    plane_moment()
