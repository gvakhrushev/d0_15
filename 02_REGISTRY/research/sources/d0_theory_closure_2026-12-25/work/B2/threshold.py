"""First-receipt thresholds in LIMIT_RU.md. No dependencies beyond Python."""
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from itertools import product, combinations
from functools import lru_cache
from math import comb

getcontext().prec = 100
p = (D(5).sqrt()-1)/2
z = D(2)**-20


# A+B*p, with p^2 = 1-p. All finite losses and their comparisons are exact.
def add(x,y):
    return x[0]+y[0],x[1]+y[1]


def minus(x,y):
    return x[0]-y[0],x[1]-y[1]


def sign(x):
    u,v = 2*x[0]-x[1],x[1]
    if v==0:
        return (u>0)-(u<0)
    if v<0:
        return -sign((-x[0],-x[1]))
    if u>=0:
        return 1
    return 1 if 5*v*v>u*u else -1


def number(x):
    return D(x[0])+D(x[1])*p


@lru_cache(None)
def power(k):
    a,b=1,0
    for _ in range(k):
        a,b=b,a-b
    return a,b


def best(candidates):
    it=iter(candidates)
    lowest=next(it)
    count=1
    for value in it:
        c=sign(minus(value,lowest))
        if c<0:
            lowest,count=value,1
        elif c==0:
            count+=1
    return lowest,count


def worst(values):
    return tuple(-v for v in best(tuple(-z for z in x) for x in values)[0])


def physical_words(flip):
    # d=1, l=3; AB and BA are the two correct words. A full turn inverts
    # the active array by the return arm. The second V then repeats it.
    words=list(product(range(4),repeat=3))
    exp=(2,3,3,4)
    stats=Counter()
    def gate(x):
        return 3-x if flip and x in (1,2) else x
    def forward(A):
        return A[2],gate(A[0]),A[1]
    def backward(A):
        return gate(A[1]),A[2],A[0]
    for A,B in product(words,repeat=2):
        weight=2+sum(exp[x] for x in A+B)
        route=[]
        C=A
        for direction in (forward,backward)*2:
            arm=[1]
            for i in range(3):
                C=direction(C)
                arm.append(int(i==2 or C==B))
            route.append(tuple(arm))
        assert C==A
        # Equal full costs on each P-to-P segment are checked below.
        stats[B[0],tuple(route),weight]+=1
    assert sum(stats.values())==64**2
    total=(0,0)
    for (_,_,k),mult in stats.items():
        a,b=power(k)
        total=add(total,(a*mult,b*mult))
    assert total==power(2)
    return stats


tables=list(product((0,1),repeat=4))
# aP,aQ,bP,bQ are the binary departure/arrival increments.


def completed(g):
    aP,aQ,bP,bQ=g
    # All consecutive intervals between active contacts, by length.
    return tuple(aP+bP+(k-1)*(aQ+bQ) for k in range(1,4))


def one_ledger(stats,r):
    data=Counter()
    event=Counter()
    for (word,route,k),mult in stats.items():
        if word!=r:
            continue
        L=sum(sum(arm[1:-1]) for arm in route)
        assert sum(sum(arm[:-1]) for arm in route)==4+L
        data[L,k]+=mult
        # An extra fee just for departure at the first inner stage of one arm.
        event[route[0][1],k]+=mult
    def loss(entries,fee):
        total=(0,0)
        for (L,k),mult in entries.items():
            a,b=minus(power(k),power(k+2*fee(L)))
            total=add(total,(mult*a,mult*b))
        return total
    lengths=set()
    # Direct counts on each route, before aggregation.
    for word,route,k in stats:
        if word!=r:
            continue
        for g in tables:
            aP,aQ,bP,bQ=g
            for arm in route:
                pos=[i for i,y in enumerate(arm) if y]
                for i,j in zip(pos,pos[1:]):
                    lengths.add(j-i)
                    actual=sum((aP if x else aQ)+(bP if y else bQ)
                               for x,y in zip(arm[i:j],arm[i+1:j+1]))
                    assert actual==completed(g)[j-i-1]
    assert lengths=={1,2,3}
    ledger={g:loss(data,lambda L:(4+L)*(g[0]+g[2])+(8-L)*(g[1]+g[3]))
            for g in tables}
    visible=loss(event,lambda i:i)
    # Loss = (1-p^2) p^2 p^6 (p^2+p^4)^4 for a single internal departure.
    theory=(0,0)
    for i in range(5):
        a,b=power(17+2*i)
        theory=add(theory,(comb(4,i)*a,comb(4,i)*b))
    assert visible==theory
    return ledger,visible


def exact_small():
    full=list(product(tables,repeat=2))
    match=defaultdict(list)
    for law in full:
        match[tuple(map(completed,law))].append(law)
    def weights(law):
        return tuple(g[0]+g[3] for g in law)
    def unequal(law):
        a,b=weights(law)
        return a!=b
    pairs=[(x,y) for group in match.values() for x,y in combinations(group,2)
           if weights(x)!=weights(y) and sorted(weights(x))==sorted(weights(y))]
    assert len(full)==256 and pairs
    data=[physical_words(flip) for flip in (False,True)]
    costs={law:[] for law in full}
    unit_loss=[]
    stage=[]
    for stats in data:
        rows=[one_ledger(stats,r) for r in (1,2)]
        unit_loss.append([x[(1,0,0,0)] for x,v in rows])
        stage.append([v for x,v in rows])
        for law in full:
            costs[law].append(add(rows[0][0][law[0]],rows[1][0][law[1]]))
        for x,y in pairs:
            assert costs[x]==costs[y]
    single=best(worst(costs[law]) for law in full if unequal(law))
    twin=best(worst(costs[x]) for x,y in pairs)
    assert single[0]==best(worst(values) for values in zip(*unit_loss))[0]
    assert twin[0]==worst(add(*v) for v in unit_loss)
    # Each of the two orderings of this law realizes the minimax pair.
    x=((1,0,0,0),(0,0,1,0))
    assert (x,x[::-1]) in pairs or (x[::-1],x) in pairs
    assert worst(costs[x])==twin[0] and twin[1]==1
    assert sign(minus(worst(v[0] for v in stage),single[0]))<0
    prob=p**2*p**6*(p**2+p**4)**4
    assert all(abs(number(v)-(1-p**2)*prob)<D('1e-72') for row in stage for v in row)
    print('d=1 l=3: 2 settings x 4096 pairs, 256 fees,',len(pairs),'indistinguishable pairs with reversed prices')
    for label,(value,num) in zip(('single','paired'),(single,twin)):
        print(label,'minimax 1-Z = %.14f' % float(number(value)),'attaining',num)
    print('one charged joint departure 1-Z = %.14f' % float(number(stage[0][0])))


def limits():
    J=lambda t: -(1-z*t).ln()
    assert J(1)>2*J(p**2)>0
    H,L=J(1),J(p**2)
    ratio=(H+L)/(2*H)
    delta=(H-L)/(H+L)
    print('unit / pair early limits per u: %.12f %.12f' %
          (p**3*(1-p**8)/2,p**3*(1-p**8)))
    print('unit / pair common limits per u: %.12f %.12f' %
          (p*(1-p**4)**2/2,p*(1-p**4)**2))
    print('gain %.12f, delta %.12f, signed e00 at t=1.21 +/-%.12f' %
          (ratio,delta,8*delta/(25*D('1.21'))))
    assert delta>1/D(5).sqrt()
    for n,d in ((16,102),(64,152),(256,202)):
        u=p**2*(2*p**3)**d
        a=u*(1-p**8)
        pair=p**3*a/(1-p**2*a)
        # For l>=3 the indicated bound decreases with l at these widths.
        e=8*p**(6*d)
        assert (1-e)*(1-p**16)>1-p**8+e*p**8
        print('n=%d d=%d: u %.8g, pair early lower %.8g, e<=%.6E' %
              (n,d,u,pair,e))


if __name__=='__main__':
    exact_small()
    limits()
