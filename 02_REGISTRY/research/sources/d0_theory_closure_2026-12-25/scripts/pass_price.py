"""Price of one pass on the accepted code: births (lengths a+1,a+2) and permutations.
coefficient^2 of a transition = r^2/(s u), r=p^c, s=p^I, u=p^I'. Early receipt gives Z>=1, code gives f<=1."""
import math, random
p=(math.sqrt(5)-1)/2; random.seed(2)
def trial(m,extra):
    """names: (integer length). returns masses mu_x and total coefficients f_x^2; extra(stage,parent,child)=surcharge in cost"""
    S=[(2,1.0,'')]                       # b has mass p^2
    for t in range(m):
        N=[]
        for a,f,n in S:
            if t%3==2: ch=[(0,'')]       # permutation stage
            else: ch=[(1,'A'),(2,'B')]
            for d,l in ch:
                c=a+d+extra(t,n,l); num=p**(2*c)/(p**a*p**(a+d))      # r^2/(s u)
                N.append((a+d,f*num/p**d,n+l))                       # over the mass ratio
        S=N
    return [(p**(a-2),f) for a,f,_ in S]
Z=lambda T:sum(m*f for m,f in T)
T=trial(9,lambda *a:0);print('names',len(T),'sum of masses',round(sum(m for m,_ in T),12),'Z',round(Z(T),12),'f all one',all(abs(f-1)<1e-9 for _,f in T))
for name,ex in(('one step dearer by 1',lambda t,n,l:int(t==4 and n=='AAA' and l=='A')),
               ('all steps of one stage dearer by 0.01',lambda t,n,l:.01*(t==4)),
               ('random surcharges <=0.02',lambda t,n,l:.02*random.random())):
    T=trial(9,ex);z=Z(T);share=p/(p+p*p*z)
    eta=share-p;kap=eta/p**3
    print(f'{name}: Z={z:.6f}, early share exceeds p by {eta:.6f}; mean loss {1-z:.6f} <= bound {1-(p*p-eta)/(p*(p+eta)):.6f} (linear {kap:.6f})')
