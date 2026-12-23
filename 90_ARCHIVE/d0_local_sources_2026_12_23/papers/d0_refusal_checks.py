#!/usr/bin/env python3
"""D0, ревизия 364fb78. Независимость, ожидание, право на ответ.
Python 3.10+ без пакетов. Проверяются утверждения о конечных регистрах
и доступе, не весь оплачиваемый процесс, не физический вывод ОТО.
"""
from fractions import Fraction
from itertools import product, permutations

def check(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def compare(line, catalogue, x, y):
    # The line and catalogue can vary, but the observation is fixed.
    return int(x != y)


def pair_bit(a):
    # One two-letter pair is written in binary with A=0 and B=1.
    return {1:0, 2:1}[a]


def digits(x):
    return tuple((x >> (2*i)) & 3 for i in range(4))


def pack(t):
    return sum((1+bit) << (2*i) for i,bit in enumerate(t))


def unpack(x):
    return tuple(map(pair_bit,digits(x)))


def weight_grade(x):
    # Weight is p^grade, with weights p and p^2 on A and B.
    return 8 + x.bit_count()


def gate(x):
    if not all(a in (1,2) for a in digits(x)):
        return x
    r,b,s,z=unpack(x)
    return pack((r,b^(r&s),s,z^s))


def forward(w):
    a,b,c=w
    return (gate(c),a,b)


def reverse(w):
    a,b,c=w
    return (b,c,gate(a))


def protocol():
    E=range(256)
    for line,cat,x,y in product(range(2),range(2),E,E):
        check(compare(line,cat,gate(x),gate(y))==int(x!=y),'correct')
    valid=[]
    for x in E:
        check(gate(gate(x))==x and weight_grade(x)==weight_grade(gate(x)),'involution and mass')
        if all(a in (1,2) for a in digits(x)):
            valid.append(x)
            r,b,s,z=unpack(x)
            R,Q,S,Z=unpack(gate(x))
            t=int(not (s and r))
            check((r,s)==(R,S) and Q==int(b==t) and (z==Z)==(s==0),'version or Sc18')
            check(Q^(R&S)==b,'old measure on full word')
        else:
            check(gate(x)==x,'unusable format')
    check(len(valid)==16,'alphabet')
    # A closed subalphabet: all valid symbols plus the fully occupied AA...AA.
    W=list(product(valid+[0],repeat=3))
    ix={w:i for i,w in enumerate(W)}
    a1=[ix[forward(x)] for x in W]
    a2=[a1[i] for i in a1]
    a3=[a1[i] for i in a2]
    n=len(W)
    check(all(len(set(p))==n for p in (a1,a2,a3)),'words permutation')
    both=single=delayed=0
    for i,w in enumerate(W):
        w1,w2,w3=[W[p[i]] for p in (a1,a2,a3)]
        check((reverse(w3),reverse(w2),reverse(w1))==(w2,w1,w),'reverse')
        check(w3==tuple(map(gate,w)),'full opening')
        # Both selectors are checked mathematically by equality of all 24 bits.
        u,v=a1[i],a2[i]
        check(W[u]==w1 and W[v]==w2,'agreement of all bits on contact')
        # Loop over every Y; at the two interior stages the reverse flags
        # are the forward flags in reverse order.
        for j,y in enumerate(W):
            f=(j==u)
            g=(j==v)
            if f or g:
                check((f,g)==(y==w1,y==w2),'matching flags')
                if f:
                    check(reverse(y)==w,'recover X from prior joint answer')
                if g:
                    check(reverse(reverse(y))==w,'recover X from second contact')
                if f and g:
                    both+=1
                else:
                    single+=1
            else:
                check(y!=w1 and y!=w2,'two refusals')
                delayed+=1
    check(single+2*both==2*n and both+single+delayed==n*n,'all branches')
    print('Alphabet: 256 symbols, 16 valid. Comparison tests:',4*256*256)
    print('Closed subalphabet:',n,'words,',n*n,'pairs. Two hits, one, none:',both,single,delayed)
    # Three rows in the report. At time 1 choose Y so that the comparison
    # really happens. At time 2 the same Y is rejected in each of the rows.
    trials=[(1,0,0,0),(1,1,1,0),(0,0,1,0)]
    reads=[]
    for r,b,s,z in trials:
        x=(pack((r,b,s,z)),0,0)
        y=forward(x)
        w2=forward(y)
        w3=forward(w2)
        q=unpack(w3[0])[1]
        m=unpack(y[1])[1]
        check(y!=w2 and m==b and unpack(w3[0])[1]==q,'earlier answer then refusal')
        check((0,0,0) not in (y,w2),'common refusal alternative')
        check(unpack(reverse(reverse(reverse(w3)))[0])[1]==m,'restore')
        reads.append((m,q))
    check(reads==[(0,0),(1,0),(0,0)],'counterexample')
    check(not any(all(d[q]==m for m,q in reads[:2]) for d in product((0,1),repeat=2)),
          'single decoder at fixed r')
    print('Old fact / restricted bit after success then refusal:',reads)


def connected_if_many():
    # k=2, all permutations of n elements for 5 <= n <= 7.
    trials=word_count=0
    for n in (5,6,7):
        for p in permutations(range(n)):
            excluded=[{p[x],p[p[x]]} for x in range(n)]
            # Every pair X,X' shares an all-refusal Y. Every Y has a neighbour.
            check(all(len(a|b)<n for a in excluded for b in excluded),'left connected')
            for y in range(n):
                check(sum(y in a for a in excluded)<=2,'fixed y')
                word_count+=1
            trials+=1
    # n=2k can fail. The two 2-cycles give two components in the refusal graph.
    p=(1,0,3,2)
    check(all((y not in (p[x],p[p[x]])) == (x//2 != y//2)
              for x,y in product(range(4),repeat=2)),'sharp size')
    for n in range(2,9):
        # Delta after conditioning on one refusal for a uniform product.
        delta=sum((Fraction(int(i!=j),n*(n-1))-Fraction(1,n*n))**2
                  for i,j in product(range(n),repeat=2))
        check(delta==Fraction(1,n*n*(n-1)),'independence defect')
    print('All-refusal graph, permutations:',trials,'fixed words:',word_count)


def coverage_tests():
    # Four inputs per group: (m,s)=(0,0),(0,1),(1,0),(1,1).
    # D can be any binary decoder. An obligation survives if at least
    # one auxiliary word calls for the old answer from this very bit.
    trials=admissible=complete=0
    maxima={}
    for b in product((0,1),repeat=2):
        for q in product((0,1),repeat=4):
            flips=(q[0]!=q[1])+(q[2]!=q[3])
            kept=[sum(q[2*m+s]==b[m] for m in (0,1)) for s in (0,1)]
            for d in product((0,1),repeat=2):
                for covered in product((0,1),repeat=4):
                    trials+=1
                    if any(covered[i] and d[q[i]]!=i//2 for i in range(4)):
                        continue
                    admissible+=1
                    missing=4-sum(covered)
                    check(abs(kept[0]-kept[1])<=flips<=missing,'coverage theorem')
                    maxima[missing]=max(maxima.get(missing,0),abs(kept[0]-kept[1]))
                    if not missing:
                        complete+=1
                        check(d[0]!=d[1] and flips==0,'full coverage')
    check([maxima[j] for j in range(5)]==[0,1,2,2,2],'sharp local bound')
    print('Coverage configurations:',trials,'admissible:',admissible,
          'complete:',complete,'maximal count differences:',[maxima[j] for j in range(5)])


def failure_data():
    # A common nonconstant value on failures need not exist even though
    # pre-selection X and Y are independent. Compare all local binary functions.
    trials=good=0
    for n in (2,3,4,5):
        bits=list(product((0,1),repeat=n))
        for p in permutations(range(n)):
            for a,b in product(bits,repeat=2):
                trials+=1
                if all(a[i]==b[j] for i,j in product(range(n),repeat=2) if j!=p[i]):
                    good+=1
                    if n>=3:
                        check(len(set(a+b))==1,'common answer constant')
    print('Functions on one refusal, configurations:',trials,'compatible:',good)


if __name__=='__main__':
    protocol()
    connected_if_many()
    failure_data()
    coverage_tests()
