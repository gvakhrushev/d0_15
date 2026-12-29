"""D3. Joint y verdicts from the old signed matches. Integer threshold rounding."""
from itertools import product, combinations
from math import isqrt
import sympy as s
from neutral import mul, neg, inv

Q = s.Rational


def op(x, y, model):
    if model == 'D8':
        # X^2=Y^2=1, YX=-XY, k=XY.
        i, a, _ = x
        j, b, _ = y
        return i ^ j, a ^ b ^ ((i >> 1) & j), 0
    return mul(x, y, 1 if model == 'Q8' else 2)


def table(model):
    d = 8 if model == 'Q8x2' else 4
    axes = [(i % 4, 0, i//4) for i in range(d)]
    G = axes + list(map(neg, axes))
    one = axes[0]
    dot = lambda x, y: op(x, y, model)
    inverse = {x: next(y for y in G if dot(x,y)==one) for x in G}
    assert all(dot(dot(x,y),z)==dot(x,dot(y,z)) for x,y,z in product(G,repeat=3))
    assert all(inverse[x] == inv(x, d//4) for x in G) or model == 'D8'
    eta = s.diag(*[1 if dot(x,x)==one else -1 for x in axes])
    assert all(dot(x,x) in [one,neg(one)] for x in axes)
    assert all(dot(x,y) not in [one,neg(one)] for x,y in combinations(axes,2))
    vals = {}
    for A,C,D in product(G,repeat=3):
        a = dot(dot(C,inverse[A]),D)
        b = dot(dot(D,inverse[A]),C)
        for B in G:
            match = (a!=b)*(int(a==B)-int(a==neg(B)))
            key = tuple(i+4*k for i,j,k in (A,C,D,B))
            if len(set(key))<4:
                assert not match
            sign = (-1)**sum(j for i,j,k in (A,C,D,B))
            if key in vals:
                assert sign*match == vals[key]
            vals[key] = sign*match
    support = [(a,c,e,q,m) for (a,c,e,q),m in vals.items() if m]
    print(model, 'signed tuples', len(G)**4, 'unsigned nonzero entries', len(support))
    return eta, support


def channels(E, support):
    d = E.rows
    f = s.zeros(d,d)
    # Orientation from moving the lost position to the last argument.
    for i in range(d):
        j,k,l = [v for v in range(d) if v != i][:3]
        if d==8 and i in (2,3):
            j,k,l = 0,4,5-i
        for a,c,e,q,m in support:
            f[i,q] += (-1)**(3-i if i<4 else 0)*m*E[a,j]*E[c,k]*E[e,l]
    return f


def nearest(y):
    # Use floor, including ties at negative half-integers.
    a,b = s.fraction(y)
    return (2*a+b)//(2*b)


def trial(E, slopes, eta, support, expected):
    d = E.rows
    derivatives = channels(E,support)
    D = s.zeros(d,1)
    for (r,t),q in slopes.items():
        assert r<t
        D[t] += (derivatives*q)[r]
        D[r] -= (derivatives*q)[t]
    limit = E.inv().T*D/4
    assert limit == expected, (limit, expected)
    levels = []
    for n in (256,1024,4096):
        M,T = n**6,n**12*isqrt(n)
        cut = Q(9,8*isqrt(n))
        stored = (M*E).applyfunc(nearest)/M
        assert stored.det()>0 and max(map(abs,stored))<8
        b = stored.inv()
        f = channels(stored,support)
        z = eta.inv()*b.T
        base = (T*z).applyfunc(nearest)
        actual = []
        for u,delta in product(range(d),(-1,1)):
            count = 0
            for (r,t),q in slopes.items():
                # All other pairs have identically vanishing translations.
                # Only e_t has derivative q along r. Both endpoints of the
                # displaced t-edge receive the same rounded increment.
                for a,c in product((-1,1),repeat=2):
                    def changed(i):
                        off = s.zeros(d,1)
                        for (p,j),g in slopes.items():
                            if j==i:
                                off += g*((a if p==r else c if p==t else 0))
                        return (M*(E[:,i]+off/n)).applyfunc(nearest)/M
                    walk = (c*(changed(t)-stored[:,t])-a*(changed(r)-stored[:,r]))/n
                    for reverse in (1,-1):
                        moved = z + delta*reverse*walk*b[:,u].T/M
                        assert max(map(abs,moved))<8
                        V = (T*moved).applyfunc(nearest)-base
                        count += a*c*reverse*((f*V)[r,t]-(f*V)[t,r])
            slope = Q(delta*n*n*M,32*T)*count
            assert abs(slope-limit[u]) < Q(1,n**3)
            if d==4:
                dk = 16*T**3*count
                cap = 16*192*3*(16*T)**3*(n//16)**4
                assert dk.is_Integer and (abs(dk)<=cap)==(abs(slope)<=cut)
            actual.append(abs(slope)<=cut)
        assert all(actual) == (limit==s.zeros(d,1))
        levels.append(actual.count(False))
    print('density', tuple(limit), 'signed refusals at n=256,1024,4096:', *levels)


def main():
    for model in ('Q8','D8','Q8x2'):
        eta, support = table(model)
        d = eta.rows
        E = s.eye(d)
        unit = [E[:,j] for j in range(d)]
        L = s.eye(d)
        if model == 'D8':
            E[0,1] = Q(7,24)
            L[:2,:2] = s.Matrix([[3,-4],[4,3]])/5
        else:
            p = 4 if model == 'Q8x2' else 0
            L[p,p]=L[1,1]=Q(5,4)
            L[p,1]=L[1,p]=Q(3,4)
        assert L.T*eta*L==eta and L.det()==1
        for rotate in (False,True):
            H = L if rotate else s.eye(d)
            if model == 'Q8':
                # Nonzero terms cancel only after summing the two pairs.
                trial(H*E,{(1,2):H*unit[1],(2,3):H*unit[3]},eta,support,0*unit[2])
                amplitude = -Q(1,4)
            elif model == 'D8':
                amplitude = 0 if rotate else -Q(1,4)
            else:
                amplitude = -Q(3,16) if rotate else 0
            trial(H*E,{(2,3):H*unit[3]},eta,support,amplitude*unit[2])
    print('D3 joint y verdicts OK')


if __name__=='__main__':
    main()
