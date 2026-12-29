"""Check the contact/work identities in TRANSFER_RU.md on literal permutations.
A reduced carrier tests the identities. It is not a second realization of all 74 fields.
"""
from collections import Counter
from itertools import product

# The four ordered pairs AA, AB, BA, BB have paid lengths 2, 3, 3, 4.
lengths=(2,3,3,4)


def check(l,exchange):
    words=list(product(range(4),repeat=l))
    N=len(words)
    addr={x:i for i,x in enumerate(words)}
    weight=[sum(lengths[i] for i in x) for x in words]
    g=(0,2,1,3) if exchange else (0,1,2,3)
    step=[addr[(g[x[-1]],)+x[:-1]] for x in words]
    assert sorted(step)==list(range(N))
    backward=[None]*N
    for x,y in enumerate(step):
        backward[y]=x
        assert weight[x]==weight[y]
    K=sum(i==j for i,j in enumerate(step))
    assert K==(2 if exchange else 4)
    # Work is counted once per actual old input. Summands are disjoint;
    # the occupancies and the waiting intervals are independent checks.
    tab=[Counter() for _ in range(2*l)]
    strata=Counter()
    accounts=Counter()
    by_length=Counter()
    late_hist=Counter()
    for start,b in product(range(N),repeat=2):
        w=4+weight[start]+weight[b]
        a=start
        old=True
        last=before=0
        for j in range(1,2*l+1):
            a=(step if j<=l else backward)[a]
            new=(j%l==0 or a==b)
            tab[j-1][old,new]+=1
            strata[j-1,w,old,new]+=1
            accounts['full']+=w
            accounts['occupied']+=w*int(not new)
            accounts['fresh']+=int(old and not new)
            accounts['continues']+=int(not old and not new)
            accounts['paid_fresh']+=w*int(old and not new)
            if old and not new:
                by_length[w]+=1
            if new:
                duration=j-last
                prefix='late' if duration>1 else 'direct'
                accounts[prefix]+=duration*w
                accounts[prefix+'_count']+=duration
                if duration>1:
                    late_hist[duration]+=1
                before+=duration
                last=j
            old=new
        assert a==start and last==before==2*l
    for j,c in enumerate(tab):
        if j%l==0:
            expected=(N,N*N-N,0,0)
        elif j%l==l-1:
            expected=(N,0,N*N-N,0)
        else:
            expected=(K,N-K,N-K,N*N-2*N+K)
        assert tuple(c[i,j] for i,j in product((True,False),repeat=2))==expected
    assert accounts['fresh']==2*(N*N-N)+(2*l-4)*(N-K)
    assert accounts['fresh']==sum(late_hist.values())
    assert accounts['fresh']+accounts['continues']==2*(l-1)*(N*N-N)
    assert accounts['late']==accounts['occupied']+accounts['paid_fresh']
    assert accounts['full']==accounts['late']+accounts['direct']
    assert sum(w*q for w,q in by_length.items())==accounts['paid_fresh']
    return accounts,by_length,strata


def main():
    for l in (3,4):
        old,hist,s0=check(l,False)
        new,hist1,s1=check(l,True)
        hist1.subtract(hist)
        # (O2) at every stage, length and status pair, including AA/BB.
        s1.subtract(s0)
        nonzero={key:v for key,v in s1.items() if v}
        assert nonzero=={(t,4+6*l,i,j):(-2 if i==j else 2)
                         for t in range(2*l) if 0<t%l<l-1
                         for i,j in product((False,True),repeat=2)}
        # A tariff depending separately on both names' statuses cancels.
        assert sum(v*((t+1)*w*i+w**2*j) for (t,w,i,j),v in s1.items())==0
        # A genuine interaction survives with its mixed difference.
        assert sum(v*(t+1)*w*i*j for (t,w,i,j),v in s1.items())==(
            -2*(4+6*l)*sum(t+1 for t in range(2*l) if 0<t%l<l-1))
        delta={k:new[k]-old[k] for k in new.keys()|old.keys()}
        entries=(2*l-4)*2
        assert delta['fresh']==delta['late_count']==entries
        assert delta['continues']==-entries
        assert delta['full']==delta['occupied']==0
        assert +hist1==Counter({4+6*l:entries}) and not -hist1
        assert delta['late']==(4+6*l)*entries==-delta['direct']
        print(f'l={l} all {16**l} input pairs; K 4 -> 2; one V')
        print('fresh %+d, continuing %+d; transitions in delayed returns %+d' %
              (entries,delta['continues'],delta['late_count']))
        print('work full %+d, waiting visits %+d, late %+d, direct %+d' %
              (delta['full'],delta['occupied'],delta['late'],delta['direct']))


if __name__=='__main__':
    main()
