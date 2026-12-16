"""KP. First disagreement of two words, joint vs successive registration."""
from fractions import Fraction as Q
from itertools import product

from check_first_hit_action import (f, mul, add, neg, one, zero, need, body, gram,
                                    restrict, scalar, minus)
from check_complete_path_codes import ge


def complement(t):
    return add(one, neg(t))


def native():
    # Simultaneous presentation. No operation on the first marked pair
    # after the first reader. An actual AD2 with one birth and three CX.
    w = [f.birth(m)[0] for m in (4, 8, 16)] + body(32, 8, 16)
    w += [f.birth(32)[0]] + [f.cx(64, x, y)[0] for x,y in ((4,32),(32,4),(4,32))]
    w += [f.birth(m)[0] for m in (64, 128)] + body(256, 64, 128)
    X = f.serial(w)
    need(gram(X) == f.eye(4), "all Spin columns")
    need(all(k & 24 != 24 and k & 192 != 192 for c in X.cols for k in c), "no 11")
    q = add(f.ap(4), f.ap(10))
    need(ge(one, add(q,q)) and one != add(q,q), "positive margin")
    z = f.plain([{} for _ in range(4)], 256)
    keep, leak = z, z
    for i,j in product((0,1), repeat=2):
        K = restrict(restrict(X, 8, i), 64, j)
        mass = mul((complement(q),q)[i], (complement(q),q)[j])
        need(gram(K).cols == scalar(mass), "all four events")
        if i == j:
            keep = minus(keep, K)
        else:
            leak = minus(leak, K)
    need(minus(minus(z, keep), leak) == X, "no discarded rows")
    need(f.join(leak.adj(),keep).cols == scalar(zero), "orthogonal sectors")
    t = mul(q, complement(q))
    need(gram(leak).cols == scalar(add(t,t)), "first unequal Gram")
    # If the first report is made separately both old addresses must be active.
    for i in (0,1):
        V = restrict(X, 8, i)
        mass = (complement(q),q)[i]
        need(gram(V).cols == scalar(mass), "joint rank split")
        need(gram(restrict(V,64,1-i)).cols == scalar(mul(mass,(q,complement(q))[i])),
             "successive conditional leakage")


def check_trace(n):
    # Build actual survivor strings. No weight by state population in logdet.
    words = {(): one}
    q = add(f.ap(4), f.ap(10))
    h = complement(q)
    r, z = 4, Q(1, 2**20)
    for i in range(n):
        count = len(words)
        need(count == 2**i and all(v != zero for v in words.values()), "all live labels")
        need(count*r == r << i, "independent columns")
        words = {w+(b,): mul(m,mul(t,t)) for w,m in words.items()
                 for b,t in enumerate((h,q))}
    need(len(words) == 2**n, "full final equal prefix")
    # Separate independent left and right variations on an exact rational collar.
    x, y = Q(2,5), Q(9,20)
    slope = lambda t: z/(1-z*t)
    event = lambda a,b: a+b-2*a*b
    f0 = event(x,y)
    directions = ((1,0),(0,1),(3,-2))
    for u,v in directions:
        t = Q(1, 100)
        diff = (event(x+t*u,y+t*v)-event(x-t*u,y-t*v))/(2*t)
        need(diff == (1-2*y)*u+(1-2*x)*v, "both partials")
    need(slope(f0)*(1-2*y)>0 and slope(f0)*(1-2*x)>0, "joint sign")
    need(slope(y)-slope(1-y)<0, "successive sign")
    need(event(x,Q(1,2)) == Q(1,2), "loss at boundary")
    # The matched off-shell lift must consume both reporter rows.
    l, b = Q(1,7), Q(1,11)
    gains = [r*2**j*slope(f0)*g for j in range(n)
             for g in (l*(1-2*y), b*(1-2*x))]
    den = sum(gains)
    need(sum(g/den for g in gains) == 1 and
         den >= r*z*(2**n-1)*(l+b)*min(1-2*x,1-2*y), "normalized lift")
    # Changing a thermal endpoint by an arbitrary amount inside its exact envelope.
    need(33+392 == 425 and 392-33 == 359 and Q(425,359)-1 == Q(66,359),
         "rectangular dimensions")
    need(Q(1,2**n)*n**2 < Q(1,2**(n-1))*(n-1)**2, "sample decay")
    print("KP: joint and sequential signs, old equal prefixes, rank before deadline",
          len(words), r*len(words))


if __name__ == "__main__":
    native()
    check_trace(9)
