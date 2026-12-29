"""Power, time and work of copies of the old experiment. Standard Python."""
from decimal import Decimal as D, ROUND_CEILING, localcontext, getcontext
from itertools import product

getcontext().prec = 155
p = (D(5).sqrt()-1)/2
one = D(1)


def up(x):
    return int(x.to_integral_value(rounding=ROUND_CEILING))


def readings(mu,f,gamma=one,nu=p**2):
    # nu is the weight of the still travelling input. No renormalization
    # before the early comparison. Include coherent refusals in rho.
    q = sum(m*x for m,x in zip(mu,f))
    z = sum(m*x*x for m,x in zip(mu,f))
    assert abs(sum(mu)-1)<D('1e-135')
    early = (1-nu)/(1-nu+nu*z)
    total = (1-nu)*gamma**2 + nu*z
    wrong = nu*(1-nu)*(q-gamma)**2
    reject = nu*(z-q*q)
    rho = (wrong+reject)/total
    assert abs(rho-(one-((1-nu)*gamma+nu*q)**2/total)) < D('1e-132')
    return early,rho,z


def prefix():
    # Irreversible expenditure on a positive prefix. Refinement cannot
    # repair a lost first payment on the literal code.
    mu, f = [p,p*p],[one,p]
    excess = []
    for k in range(8):
        early,rho,z = readings(mu,f)
        eta = early-p
        assert abs(1-z-eta/(p*p*(p+eta))) < D('1e-130')
        assert rho > 0
        excess.append(eta)
        f = [v*(p if j==1 and i==0 and k==2 else 1)
             for i,v in enumerate(f) for j in (0,1)]
        mu = [x*y for x in mu for y in (p,p*p)]
    assert all(b>=a-D('1e-130') for a,b in zip(excess,excess[1:]))
    early,rho,_ = readings([one],[p],p)
    assert abs(rho)<D('1e-130') and early>p
    print('common factor p: early=%.9f coherent error=0' % early)
    print('old loss, early excess at 8 depths:', ' '.join('%.6f'%e for e in excess))

    # The prefix log bound alone is weaker than conditional contraction.
    # At phase j only the cylinder A^j carries unrecovered cost 2^j.
    assert abs(p*p+(1-p)/p-1)<D('1e-130')
    for j in range(9):
        u = p**j
        for k in range(2**j+1):
            a,b = 2**j+k,2**j-k
            ee,rr,zz = readings([1-u,u*p,u*p*p],[one,p**a,p**b])
            assert 1-zz <= u+D('1e-130') and rr<=u
        assert b==0 and a==2**(j+1)
        assert abs(1-zz-p**(j+1)*(1-p**(2*a)))<D('1e-130')
    print('prefix-only control: residual mass after phase 8 = %.8f, original cost persists' % (1-zz))


def samples(n,precision):
    with localcontext() as ctx:
        ctx.prec = precision
        golden = (D(5).sqrt()-1)/2
        diff = one/n**8
        lo = (D(343)/19).ln()/(one+diff*diff/golden**3).ln()
        hi = 2*D(20).ln()/(diff*diff)
        return up(lo),up(hi)


def literal_work(ms,passes,letters):
    """Full gross path from input 0 through BB up to and including g.
    ms gives birth counts, passes is the actual number of transitions per V.
    Each letter costs 1 or 2. The full inherited address is charged again.
    """
    code,total,clock = 4,3+4,2
    assert len(ms)==len(passes)==len(letters)
    for m,l,w in zip(ms,passes,letters):
        assert len(w)==m and all(x in (1,2) for x in w)
        for x in w:
            code += x
            total += code
            clock += 1
        total += (2*l+2)*code
        clock += 2*l+2
    return clock,total


def closure(ms,passes,d):
    # d=weight per fresh letter, either 1, 2 or the conditional expectation.
    assert len(ms)==len(passes)
    prior,total,clock = 4,7,2
    for m,l in zip(ms,passes):
        total += m*prior+d*(m*(m+1)//2)
        prior += d*m
        total += (2*l+2)*prior
        clock += m+2*l+2
    return clock,total


def workload():
    # m births, a complete handoff, two V passes and the final g.
    assert literal_work([12],[15],[[1]*12])[0]-2==44
    print("reference clock m=12, ell=15: L=44, stop=46, coherent=47")
    ms,passes = (2,3),(7,9)
    avg=0
    for word in product((1,2),repeat=sum(ms)):
        tim,cost = literal_work(ms,passes,(word[:2],word[2:]))
        avg += p**sum(word)*cost
        assert tim==closure(ms,passes,1)[0]
        # Birth positions are 1,2,19,20,21 in a 41-tick word.
        # Every fresh letter is transmitted from its birth through tick 41.
        assert tim==43 and cost==171+sum(a*b for a,b in zip(word,(41,40,23,22,21)))
    assert abs(avg-closure(ms,passes,1+p*p)[1]) < D('1e-129')
    print('literal gross cost: 32 two-release words, exact endpoints and expectation checked')
    print('n | min d | min m | min stop ticks | min coherent ticks | min worst BB gross | min expected stopped gross')
    records = []
    for n in (16,64,256):
        lo,hi = samples(n,140)
        assert (lo,hi)==samples(n,190)
        d = 2+25*(n.bit_length()-1)
        assert 4**d==16*n**50
        m = 12*d  # lower bound, l' >= 3
        tim,worst = literal_work([m],[6],[[2]*m])
        assert (tim,worst)==closure([m],[6],2)
        t,avg = closure([m],[6],1+p*p)
        expected = 2*p+p**3*(6+3*(t-2))+p**4*avg
        assert tim==t==m+16
        print('%d | %d | %d | %d | %d | %d | %.3f' %
              (n,d,m,tim,tim+1,worst,expected))
        records.append((n,lo,hi,tim,worst))
    print('n | Bernoulli lower | sufficient independent early trials | serial ticks floor at lower | worst gross floor at lower')
    for n,lo,hi,tim,worst in records:
        print(n,lo,hi,lo*tim,lo*worst,sep=' | ')
    print('n | n^-8 | upper u | upper early error | upper coherent error | log10 upper rarest full mass')
    for n,lo,hi,tim,worst in records:
        d = 2+25*(n.bit_length()-1)
        u = p*p*(2*p**3)**d
        # Both inputs, arbitrary 0 < tau <= 1. These two conservative
        # bounds allow every actual pass length, including larger widths.
        bound1,bound2 = p**3*u/(1-p*u),p*u/(1-p*u)
        assert max(bound1,bound2) < u < one/n**8
        for nu in (p,p*p):
            for tau in (p**12,p**80):
                early,rho,z = readings([1-u,u],[one,tau],one,nu)
                assert abs(early-1+nu-p**3*u*(1-tau*tau)/(1-nu*u*(1-tau*tau)))<D('1e-130')
                assert 0<early-1+nu<=bound1 and 0<rho<=bound2
        rare = (4+2*12*d)*p.log10()
        print('%d | %.5e | %.5e | %.5e | %.5e | %.2f' % (n,one/n**8,u,bound1,bound2,rare))


if __name__=='__main__':
    prefix()
    workload()
