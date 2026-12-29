"""D3. Two-sided register, neutral and non-neutral exchanges, exact old price."""
from fractions import Fraction as F
from itertools import product, combinations
from collections import Counter

# 0=1,1=i,2=j,3=k with a separate sign; optional cyclic spectator.
def mul(x,y,n):
    a,s,h=x
    b,t,k=y
    c=a^b
    neg = a!=0 and b!=0 and (a==b or (a,b) not in {(1,2),(2,3),(3,1)})
    return c,s^t^int(neg),(h+k)%n


def neg(x):
    i,t,h=x
    return i,1-t,h


def inv(x,n):
    i,t,h=x
    return i,t^int(i!=0),(-h)%n


def audit(n,types=None,abelian=False):
    axes=[(i,0,h) for h in range(n) for i in range(2 if abelian else 4)]
    G=axes+list(map(neg,axes))
    O=G[0]
    assert all(mul(x,inv(x,n),n)==O for x in G)
    assert all(mul(x,mul(y,z,n),n)==mul(mul(x,y,n),z,n) for x,y,z in product(G,repeat=3))
    modes=types or ['swap']*len(axes)
    states=list(product((0,1),G))
    def flip(s):
        return s[0],neg(s[1])
    def U(r,s):
        side,x=s
        q=axes[r]
        if modes[r]=='keep':
            return side,mul(neg(q) if side else q,x,n)
        return 1-side,mul(neg(inv(q,n)) if side else q,x,n)
    def right(s,h):
        return s[0],mul(s[1],h,n)
    R=range(len(axes))
    for i in R:
        assert len(set(U(i,s) for s in states))==len(states)
        assert U(i,(0,O))[1]==axes[i]
        for s in states:
            assert U(i,U(i,s))==flip(s)
            assert U(i,flip(s))==flip(U(i,s))
            for h in G:
                assert U(i,right(s,h))==right(U(i,s),h)
    opposite=set()
    changed=set()
    for i,j in combinations(R,2):
        if all(U(i,U(j,s))==flip(U(j,U(i,s))) for s in states):
            opposite.add((i,j))
        if all(U(i,U(j,s))!=U(j,U(i,s)) for s in states):
            changed.add((i,j))
    good={j for i,j in opposite if i==0}
    different={j for i,j in changed if i==0}
    assert all(mul(axes[i],axes[i],n)==neg(O) for i in good)
    paired=all(any(i in p and 0 not in p for p in opposite) for i in list(R)[1:])
    return G,F(len(good),len(axes)-1),F(len(different),len(axes)-1),paired,U,states


def receipt():
    for types in product(('swap','keep'),repeat=3):
        G,good,_,paired,U,states=audit(1,['swap',*types])
        assert good==1 and paired==(len(set(types))==1)
        if paired:
            for r,t,i in product(range(4),repeat=3):
                for p in states:
                    a=U(r,U(t,U(i,p)))
                    b=U(i,U(r,U(t,p)))
                    if r!=t and i in (r,t):
                        assert a==(b[0],neg(b[1]))
                        q=U(t if i==r else r,p)
                        assert a==(q if i==r else (q[0],neg(q[1])))
                    else:
                        assert a==b
    print('Q8: 8 schedules, 2 pass, Sk19 for 2x64x16 triples of positive calls OK')
    signed=Counter()
    for A,C,D,B in product(G,repeat=4):
        a=mul(mul(C,inv(A,1),1),D,1)
        b=mul(mul(D,inv(A,1),1),C,1)
        assert a in (b,neg(b))
        raw=0 if a==b else int(B==a)-int(neg(B)==a)
        indices=[q[0] for q in (A,C,D,B)]
        det=int(len(set(indices))==4)*(-1)**(
            sum(q[1] for q in (A,C,D,B))+sum(i>j for i,j in combinations(indices,2)))
        assert raw==det
        signed[raw]+=1
    assert signed=={0:3712,-1:192,1:192}
    print('Sk20 and signed determinant, all 4096 tuples:',dict(sorted(signed.items())))
    # Independent full thresholds. Each axis has 4 positions. Orientation of
    # each threshold is fixed, and the four old numbers vary independently.
    columns=[[0,1,2,3],[3,0,1,4],[3,2,4,0],[1,4,3,2]]
    entries=[[(i,int(k>=row[i]),0) for i in range(4) for k in range(4)] for row in columns]
    matches=absent=0
    for A,C,D,B in product(*entries):
        a=mul(mul(C,inv(A,1),1),D,1)
        b=mul(mul(D,inv(A,1),1),C,1)
        matches+=a!=b and B==a
        absent+=a==b
    from itertools import permutations
    from math import prod
    det=sum((-1)**sum(i>j for i,j in combinations(p,2))*prod(2*row[i]-4 for i,row in zip(p,columns))
            for p in permutations(range(4)))
    assert det and matches==12*4**4+det//2 and absent==160*4**4
    print('independent thresholds: determinant',det,'active matches',matches,'zero matches',absent)


def many_holders():
    # A wider register. Every exchange is opposite; there are eight axes.
    n=2
    Q=[(i,0,h) for h in range(n) for i in range(4)]
    N=1<<len(Q)
    def p(a):
        return Q[a.bit_length()-1] if bin(a).count('1')==1 else Q[0]
    def U(i,a,x):
        b=a^(1<<i)
        q=mul(p(b),inv(p(a),n),n)
        if bin(a&((2<<i)-1)).count('1')%2:
            q=neg(q)
        return b,mul(q,x,n)
    for a in range(N):
        for i in range(8):
            assert U(i,*U(i,a,Q[0]))==(a,neg(Q[0]))
            assert U(i,0,Q[0])[1]==Q[i]
            for j in range(i):
                b,x=U(i,*U(j,a,Q[0]))
                assert U(j,*U(i,a,Q[0]))==(b,neg(x))
    print(N,'holders, 8 axes: all 28 exchanges opposite; full reachability by toggles')


def main():
    receipt()
    for n,ab in [(1,True),(2,False),(3,False)]:
        G,p,d,partner,_,_=audit(n,abelian=ab)
        print('signed names',len(G),'neutral opposite',p,'different',d,'partners',partner)
        if ab:
            assert p==1 and not partner
        elif n==2:
            assert p==F(6,7) and partner
        else:
            assert d==1 and p<F(6,7) and partner
    many_holders()
    print('D3 register checks OK')


if __name__=='__main__':
    main()
