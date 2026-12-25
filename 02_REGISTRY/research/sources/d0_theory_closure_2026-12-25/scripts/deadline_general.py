"""General deadline theorem: exact integer checks (no gravity).
1 one count -> symmetric mixed steps, and back; friction breaks it
2 mechanics: solution passes, saw-tooth is refused; non-injective momentum lets it pass
3 two-dimensional counterexample with exactly zero responses
4 fixed background: product p.Du passes to the limit; moving background does not"""
from fractions import Fraction as F
import itertools, math, random
random.seed(1)
# 1
def sym(R,n,box):
    bad=0
    for Y in itertools.product(range(box),repeat=n):
        for i in range(n):
            for j in range(i):
                Yi=list(Y);Yi[i]+=1;Yj=list(Y);Yj[j]+=1
                bad+= R(i,tuple(Yj))-R(i,Y)!=R(j,tuple(Yi))-R(j,Y)
    return bad
K={Y:random.randrange(10**6) for Y in itertools.product(range(6),repeat=3)}
R=lambda i,Y:K[tuple(y+(k==i) for k,y in enumerate(Y))]-K[Y]
print('1 random count, asymmetric pairs:',sym(R,3,4))
def back(R,Y):
    s=0;P=[0]*len(Y)
    for i in range(len(Y)):
        while P[i]<Y[i]: s+=R(i,tuple(P));P[i]+=1
    return s
print('  recovered from steps:',all(back(R,Y)==K[Y]-K[0,0,0] for Y in itertools.product(range(5),repeat=3)))
for g in (0,1):
    # chain q0..q2, response = second difference + g*(q_{k+1}-q_k)
    q=lambda Y,k:Y[k] if 0<=k<3 else 0
    Rf=lambda k,Y:q(Y,k+1)-2*q(Y,k)+q(Y,k-1)-1+g*(q(Y,k+1)-q(Y,k))
    print('  friction',g,'asymmetric pairs:',sym(Rf,3,3))
# 2 mechanics, L=v^2/2-q^4/4 on [0,1]; delta=h^3, Z=16, G=Z/(h*delta*eps), eps=4h
def mech(n,kind):
    h=F(1,n);d=F(1,n**3);Z=16;G=Z*n**5//4 # eps=4h: letters are rounded, delta/h^2=h
    N=2000*max(1,64//n); dt=1/(n*N); x,v=0.7,0.4; Y=[]
    for k in range(n+1):
        Y.append(round(x*n**3))
        for _ in range(N):
            v+=-x**3*dt/2; x+=v*dt; v+=-x**3*dt/2
    if kind=='saw': Y=[y+(k%2)*n**2//4 for k,y in enumerate(Y)]
    def S(a,b): # local part of the action around site
        return h*(((b-a)*d/h)**2/2-(a*d)**4/4)
    worst=0
    for k in range(1,n):
        c=lambda y:round(G*(S(Y[k-1],y)+S(y,Y[k+1])))
        worst=max(worst,*(abs(c(Y[k]+s)-c(Y[k])) for s in(1,-1)))
    return worst,Z
for n in(16,64,256): print('2 n',n,'solution',mech(n,'sol'),'saw',mech(n,'saw'))
# (1+q)(v^2-1)^2 with q=0,h,0,h...
for n in(16,256):
    h=F(1,n);L=lambda q,v:(1+q)*(v*v-1)**2
    Lv=lambda q,v:4*v*(v*v-1)*(1+q);Lq=lambda q,v:(v*v-1)**2
    q=[h*(k%2) for k in range(n+1)];v=[(q[k+1]-q[k])/h for k in range(n)]
    r=max(abs(Lq(q[k],v[k])-(Lv(q[k],v[k])-Lv(q[k-1],v[k-1]))/h) for k in range(1,n))
    print('  two wells n',n,'residual on record',r,'residual of the limit q=0:',Lq(0,0))
# 3 S=sum h^2[Du f Dv f + Du c Dv k + k (Du f)^2]
def two(n,moving=True):
    h=F(1,n);d=F(1,n**3);Z=16;G=Z*n**6
    f={};c={};k={}
    R=range(-1,6)
    for i in R:
        for j in R:
            f[i,j]=(i%2)*n**2; c[i,j]=i*j*n; k[i,j]=0
    def dens(i,j):
        a=(f[i+1,j]-f[i,j])*d/h;b=(f[i,j+1]-f[i,j])*d/h
        return a*b+(c[i+1,j]-c[i,j])*d/h*(k[i,j+1]-k[i,j])*d/h+k[i,j]*d*a*a
    w={}
    for name,T in(('f',f),('c',c),('k',k)):
        m=0
        for i in range(1,4):
            for j in range(1,4):
                loc=lambda:round(G*h*h*(dens(i,j)+dens(i-1,j)+dens(i,j-1)))
                b=loc()
                for s in(1,-1):
                    T[i,j]+=s;m=max(m,abs(loc()-b));T[i,j]-=s
        w[name]=m
    lim=(c[3,3]-c[2,3]-c[3,2]+c[2,2])*d/h/h
    return w,Z,'limit c_uv =',lim,'limit (f_u)^2 = 0'
for n in(8,64,1024):print('3 n',n,*two(n))
# 4
for m in(8,64,512):
    N=16*m;A=[2*math.pi*(i+.5)/16 for i in range(16)] # exact average over one period, 16 points per period
    a=sum((math.sin(x)*math.cos(t))**2-(math.cos(x)*math.sin(t))**2 for x in A for t in A)/256
    b=sum((math.sin(x)*math.cos(t)+math.cos(x)*math.sin(t))**2 for x in A for t in A)/256
    print('4 waves',m,'mean of eta^{mn}f_m f_n',abs(round(a,12)),'mean of (f_t+f_x)^2',round(b,12));break
