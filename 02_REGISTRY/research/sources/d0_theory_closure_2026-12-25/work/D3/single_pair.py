"""D3. Finite yes/no one-pair experiment. No measured derivative is an input."""
from itertools import permutations, product
from sympy import Rational as F, Matrix, eye, zeros
from zero import table as signed_table, nearest

n=1024
M,T=n**6,n**12*32
cap=F(9,256)
assert F(9,8*32)==cap
assert 512*F(n,M)+16*F(n*n*M,T)<F(1,2**20)<F(1,20)-cap


def s3(two):
    # G = S3 x C2. Representatives with positive sign. Two three-cycles
    # are exchanged by B. The two noncommuting orders need not be opposite.
    a=list(permutations(range(3)))
    n=len(a)
    def mul(x,y):
        return a.index(tuple(a[x][i] for i in a[y]))
    inv=[next(j for j in range(n) if mul(i,j)==0) for i in range(n)]
    eta=Matrix(n,n,lambda i,j:int(mul(i,j)==0))
    tab=[]
    for A,C,D in product(range(n),repeat=3):
        p=mul(mul(C,inv[A]),D)
        r=mul(mul(D,inv[A]),C)
        if p==r:
            continue
        assert len({A,C,D,p})==len({A,C,D,r})==4
        tab.append((A,C,D,p,F(1,2) if two else 1))
        if two:
            tab.append((A,C,D,r,-F(1,2)))
    assert eta**2==eye(n)
    return eta,tab,a


def cayley(eta,f):
    d=eta.rows
    unit=eye(d)
    y=unit[:,f]
    v=eta.inv()*y
    o=unit[:,0]
    J=v*(eta*o).T-o*y.T
    assert J.T*eta+eta*J==zeros(d)
    L=(unit+J/3)*(unit-J/3).inv()
    b=eta[f,f]
    u=F(6,9+b)
    assert L*y==y-u*(o+v/3)
    assert L.T*eta*L==eta and L.det()==1
    assert all(L[:,i]==unit[:,i] for i in range(1,d) if i!=f)
    for V in (L,L.inv()):
        assert V.norm(1)<=2 and V.T.norm(1)<=2
    return L


def response(E,support):
    # The four participants are B,A,C,D. Loss B reads A,C,D.
    # The involution B<->A also exchanges C,D. Common sign immaterial.
    d=E.rows
    F2=zeros(2,d)
    for i,(j,k,l) in enumerate(((1,2,3),(0,3,2))):
        for a,b,c,q,v in support:
            F2[i,q]+=v*E[a,j]*E[b,k]*E[c,l]
    return F2


def row(E,q,support):
    g=response(E,support)*q
    D=zeros(E.rows,1)
    D[0],D[1]=-g[1],g[0]
    return E.inv().T*D/4


def trial(E,q,eta,support):
    d=E.rows
    h=F(1,n)
    exact=row(E,q,support)
    store=lambda x:(M*x).applyfunc(nearest)/M
    U=store(E)
    assert U.det()>0 and U.norm(1)<3
    R=U.inv()
    R0=eta.inv()*R.T
    assert R.norm(1)<3 and R.T.norm(1)<3
    grid=lambda a:(T*a).applyfunc(nearest)
    origin=grid(R0)
    C=response(U,support)
    # Only e_t changes, only in direction r. Every other square has
    # exactly zero displacement, even after rounding the stored letters.
    answers=[]
    for j,sign in product(range(d),(-1,1)):
        count=0
        for b,c,order in product((-1,1),repeat=3):
            at=store(E[:,1]+b*h*q)
            walk=c*h*(at-U[:,1])
            V=R0+sign*order*walk*R[:,j].T/M
            assert max(map(abs,V))<8
            slots=C*(grid(V)-origin)
            count+=b*c*order*(slots[0,1]-slots[1,0])
        slope=F(sign*n*n*M,32*T)*count
        assert abs(slope-exact[j])<F(1,2**20)
        # Equivalent exact integer count for the four-place threshold
        # comparison, including when both orders have weight one half.
        threshold_count=16*T**3*count
        assert threshold_count.is_Integer
        limit=16*192*3*(16*T)**3*(n//16)**4
        ok=abs(threshold_count)<=limit
        assert ok==(abs(slope)<=cap)
        answers.append(ok)
    return all(answers),answers.count(False),max(map(abs,exact))


def prepared(eta,support,order,where,before,after):
    d=eta.rows
    order=list(order)+[i for i in range(d) if i not in order]
    assert sorted(order)==list(range(d))
    E=eye(d)[:,order]
    if E.det()<0:
        E[:,3]=-E[:,3]
    f=order[where]
    assert f!=0
    L=cayley(eta,f)
    q=E[:,where]
    x=trial(E,q,eta,support)
    y=trial(L*E,L*q,eta,support)
    assert x[0]==before and y[0]==after
    if before and not after:
        assert y[2]>=F(1,20)
    print('slot',where,'axis',f,'Bff',eta[f,f],'(yes, signed failures, maximum limit):',x,'->',y)


def main():
    print('n',n,'threshold',cap,'rounding bound',512*F(n,M)+16*F(n*n*M,T))
    for group in ('Q8','D8','Q8x2'):
        B,C=signed_table(group)
        d=B.rows
        if d==4:
            prepared(B,C,(0,2,1,3),2,True,group=='Q8')
            prepared(B,C,(1,2,0,3),0,False,False)
        else:
            prepared(B,C,(4,3,1,2),0,True,False)
        # In d=4 all assigned signed permutations reduce to unsigned
        # ones by multilinearity and reversal of a position sign.
        if d==4:
            pos=0
            count=[0,0]
            for perm in permutations(range(d)):
                E=eye(d)[:,list(perm)]
                for loc in (0,2):
                    f=perm[loc]
                    if not f:
                        continue
                    L=cayley(B,f)
                    old=row(E,E[:,loc],C)
                    new=row(L*E,L*E[:,loc],C)
                    assert (old==zeros(d,1))==(loc==2)
                    if old==zeros(d,1) and new!=zeros(d,1):
                        count[loc//2]+=1
                    pos+=1
            print(group,'one-way mismatches among',pos,'permutations/slots',count)
            assert not count[0] and (count[1]>0)==(group=='D8')
        if d==8:
            # Full alternation despite wrong dimension. This survives
            # every common-slot test, so the lost-slot trial is needed.
            T4={r[:4]:r[4] for r in C}
            for t,v in T4.items():
                for i in range(3):
                    w=list(t)
                    w[i],w[3]=w[3],w[i]
                    assert T4[tuple(w)]==-v
            print('Q8x2 alternates in all four arguments: common slot alone misses it')
    for two in (False,True):
        B,C,axes=s3(two)
        # Search a hard trial using a null f. In the second variant
        # require even the earlier and later comparison together.
        seen=False
        for f in range(1,len(axes)):
            if B[f,f]:
                continue
            for a,c,d,q,v in C:
                if q!=0 or v<0 or f in (a,c,d):
                    continue
                if any((a,c,d,f)==u[:4] for u in C):
                    continue
                print('S3 x C2, both orders',two)
                prepared(B,C,(f,a,c,d),0,True,False)
                seen=True
                break
            if seen:
                break
        assert seen or two
        if not seen:
            a,c,d,q,v=next(t for t in C if t[3]==0 and t[4]>0)
            f=next(i for i in range(1,6) if i not in (a,c,d)
                   and not any((a,c,d,i)==u[:4] for u in C))
            print('S3 x C2, both orders',two)
            prepared(B,C,(f,a,c,d),0,True,False)
    print('D3 one pair OK')


if __name__=='__main__':
    main()
