"""D4. Contract both signs of the four sides before identifying the limit.
The inputs are integer jets, the outputs 64 times the integrand. Needs numpy.
"""
import itertools
import random
import numpy as np

R = range(4)
I = np.eye(4, dtype=np.int64)
E = np.diag([1,-1,-1,-1]).astype(np.int64)
eps = np.zeros((4,)*4, dtype=np.int64)
for p in itertools.permutations(R):
    eps[p] = (-1)**sum(p[i] > p[j] for i, j in itertools.combinations(R, 2))


def mixed(m, n):
    return np.einsum("rtuv,abcd,cu,dv->rtab", eps, eps, m, n, optimize=True)


def val(m, n):
    return int(np.sum(m*n))


def data(seed):
    rng = random.Random(seed)
    def draw(shape):
        n = int(np.prod(shape))
        return np.array([rng.randint(-3,3) for _ in range(n)], dtype=np.int64).reshape(shape)
    # b = I at the point. The arbitrary symmetric part includes coordinate gauge.
    a, c = draw((4,4,4)), draw((4,4,4))
    v = (a-a.transpose(0,2,1))@E
    db = -v+c+c.transpose(2,1,0)
    q, dq = draw((4,4)), draw((4,4,4))
    w, dpsi = draw((2,4)), draw((2,4))
    return v, db, q, dq, w, dpsi


def reduced(v, db, q, dq, w, dpsi):
    dbq = mixed(q,I)
    ddbq = np.array([mixed(v[r],q)-mixed(dq[r],I) for r in R])
    out = 0
    for r,t in itertools.permutations(R,2):
        out += 16*val(dbq[r,t],(v[r]@v[t]-v[t]@v[r])@E)
        out += 32*val(ddbq[r,r,t],v[t]@E)
    dG = np.trace(q)*E-q@E-E@q.T
    out -= 96*sum(int(z@dG@z) for z in w)
    scalar = [-192*int(s@E@z) for s,z in zip(dpsi,w)]
    return out, *scalar


def loop(v, db, q, dq, w, dpsi, drop=None):
    B2 = mixed(I,I)
    Bq = mixed(q,I)
    grad = np.array([mixed(db[r],q)+mixed(dq[r],I) for r in R])
    out, ph = 0, []
    for z,psi in zip(w,dpsi):
        y = 4*E@z
        u = np.array([v[r]+np.outer(I[:,r],z)-np.outer(E@z,E[r]) for r in R])
        scalar = 0
        for r,t in itertools.permutations(R,2):
            for s,l in itertools.product([-1,1],repeat=2):
                off = np.zeros(4,dtype=np.int64)
                prefix = np.zeros_like(I)
                second2 = np.zeros_like(I)
                tau2, var2, phi2 = (np.zeros_like(off) for _ in range(3))
                for k,(d,sign) in enumerate(((r,s),(t,l),(r,-s),(t,-l))):
                    # Linear rotation after moving the sum to the positive edge.
                    start = off if sign==1 else off-I[d]
                    coef = -np.tensordot(start,grad[:,r,t],axes=1)
                    out += 2*s*l*sign*val(coef,u[d]@E)
                    du = sign*u[d]
                    second2 += du@du+2*prefix@du
                    for end in (0,1):
                        if (k, end)==drop:
                            continue
                        j = off+end*sign*I[d]
                        P = prefix+end*du
                        tau2 += sign*(np.tensordot(j,db[:,:,d],axes=1)
                                      +(P+int(z@j)*I)@I[:,d])
                        var2 += sign*(np.tensordot(j,dq[:,:,d],axes=1)
                                      +(P+int(z@j)*I)@q[:,d])
                        phi2 += sign*int(psi@j)*I[:,d]
                    off += sign*I[d]
                    prefix += du
                assert not prefix.any() and not off.any()
                out += s*l*val(Bq[r,t],second2@E+np.outer(tau2,y))
                assert not np.any(B2[r,t]%2)
                out += s*l*val(B2[r,t]//2,np.outer(var2,y))
                scalar += s*l*val(B2[r,t]//2,np.outer(phi2,y))
        ph.append(scalar)
    return out,*ph


def main():
    bad = 0
    for seed in range(8):
        jet = data(seed)
        old = loop(*jet)
        target = reduced(*jet)
        assert old == target, (seed,old,target)
        # The terminal visit to the origin has zero first jet.
        assert loop(*jet,drop=(3,1)) == old
        disrupted = loop(*jet,drop=(1,1))
        bad += disrupted != target
        print("jet",seed,"64*(e,phi0,phi15)",old,"omitting endpoint",disrupted[0]-target[0])
    assert bad == 8
    print("agreement",8,"omitted endpoint detected",bad)


if __name__=="__main__":
    main()
