"""К FOUR_MARGIN_RU.md. Наибольшее усиление обхода около (pi, 0, pi, pi): три уровня, подъём к наибольшему, затем четыре уровня в той же точке. Около трёх минут."""
from four_chain import *
A=Lin(REP[0]()); rg=np.random.default_rng(3); c=np.array([PI,0,PI,PI]); r=np.logspace(-1,-3.5,16); np.set_printoptions(linewidth=170,suppress=True)
d=rg.normal(size=(24,4)); d/=np.linalg.norm(d,axis=1)[:,None]
g=np.array([A.gain(c+x*d,2,0,'H') for x in r]); print('наиб по 24 напр.',g.max(1).round(0)); print('медиана',np.median(g,1).round(0))
j=np.unravel_index(g.argmax(),g.shape); D=d[j[1]]; f=lambda D,x:A.gain((c+x*D)[None],2,0,'H')[0]; x=r[j[0]]; b=g.max(); st=.3
for _ in range(400):
    D2=D+st*rg.normal(size=4)*.3; D2/=np.linalg.norm(D2); x2=x*np.exp(st*rg.normal()); 
    v=f(D2,x2) if x2<.3 else 0
    if v>b: b,D,x=v,D2,x2
    else: st=max(st*.985,1e-3)
print('подъём',b,'r',x,'направление',D.round(3),'на четырёх уровнях',A.gain((c+x*D)[None],3,0,'H'))
