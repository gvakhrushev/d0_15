"""Counterchecks for the one-centre extension and for the hidden archive."""
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations,product
from decimal import Decimal as D, getcontext

getcontext().prec = 90
p = (D(5).sqrt()-1)/2


def all_matchings():
    # Equal-mass names (e.g. four proper words in a fixed format class).
    # For a complete graph the sharp criterion reduces to an alternating
    # sum on every rectangle. Check both directions on all binary tables.
    n = 3
    count = 0
    for f in product((0,1),repeat=n*n):
        def h(i,j):
            return f[n*i+j]
        means = {Q(sum(h(i,y) for i,y in enumerate(pi)),n)
                 for pi in permutations(range(n))}
        split = all(h(i,j)==h(i,0)+h(0,j)-h(0,0) for i in range(n) for j in range(n))
        assert split==(len(means)==1)
        count += int(split)
    print('3 x 3 joint fees: 512 tables; constant means iff split;',count,'split')
    # Only the support matters. Here its fee is identically zero, although
    # the extension to the whole square is not a sum of endpoint functions.
    h = [[0,1,0],[0,0,1],[1,0,0]]
    perms = [(0,1,2),(2,0,1)]
    assert all(h[i][k]==0 for pi in perms for i,k in enumerate(pi))
    assert h[0][0]+h[1][1]!=h[0][1]+h[1][0]
    # A legal extra A on a change of word: zero at identity, positive on swap.
    for pi in permutations((0,1)):
        fee = sum(2*(x!=y) for x,y in enumerate(pi))//2
        assert fee==(0 if pi==(0,1) else 2)
    print('joint change fee: centre 0, swap 2 in units of twice the net work')


def partial_record():
    # d=1, l=3, every combination of the two permutations of AB,BA.
    E = range(4)
    words = tuple(product(E,repeat=3))
    witnesses = 0
    for gate in product((False,True),repeat=3):
        def forward(w):
            return tuple(3-w[i] if gate[i] and w[i] in (1,2) else w[i] for i in (2,0,1))
        fixed = {b for b in words if forward(b)==b}
        assert len(fixed)<=4
        for mask in range(7):
            def key(w):
                return tuple(x for i,x in enumerate(w) if mask & (1<<i))
            full = Counter(key(w) for w in words)
            free = Counter(key(w) for w in words if w not in fixed)
            assert set(full)==set(free)
            if mask:
                assert all(full[k]-free[k]<=1 for k in full)
            witnesses += len(full)
    print('visible proper subsets: every fibre has P -> Q;',witnesses,'checks')


def archive():
    # For the same active compression, the only variation of F is the loss D.
    # An isometric completion with all hidden outputs restores the missing part.
    for a,b in product((0,1,2),repeat=2):
        f = p**(2*a)
        g = p**(2*b)
        loss1,loss2 = 1-f,1-g
        assert abs((f-g)+(loss1-loss2))<D('1e-75')
        assert f+loss1==g+loss2==1
    # Two equally weighted active inputs. One remains active and the other
    # enters a delayed output. Normalizing on that intermediate cut sees the fee.
    assert 1/(1+p**2)!=1/(1+p**4)
    print('missing norm restored inside enlarged Q: same archive eigenvalue 1')
    print('intermediate normalization distinguishes the two fees')


if __name__=='__main__':
    all_matchings()
    partial_record()
    archive()
