"""Насколько выделены два окна Книги 08 §08.48 среди пар с теми же ширинами и амплитудами.
Данные DESI DR2 из manifest репозитория. Центры zc<zr случайны, остальное как в книге; также выключаем вычитание в нуле и берём другой Omega_m."""
import sys,math,io,json,numpy as np
sys.path.insert(0,sys.argv[1]+'/04_CERTIFICATES')
import vp_desi_bao_sde_real_data as v
from cert_runtime import pinned_input
d=json.loads(v.MANIFEST.read_text())
m,c=(pinned_input(d[k+"_local_path"],d[k+"_sha256"],d[k+"_url"],fetch=True) for k in ("mean","covariance"))
y=np.array([float(l.split()[1]) for l in m.read_text().splitlines() if l.strip() and not l.lstrip().startswith('#')]); C=np.loadtxt(io.StringIO(c.read_text()))
L=np.linalg.cholesky(C)
zz=np.linspace(0,2.4,4801); dz=zz[1]-zz[0]
def chi(th,om=v.OMEGA_M):
    h=np.exp(-th)/np.sqrt(1+om*((1+zz)**3-1)); M=np.concatenate([[0],np.cumsum((h[1:]+h[:-1])/2)*dz])
    g=[]
    for z,k in v.ORDER:
        a,b=np.interp(z,zz,h),np.interp(z,zz,M); g.append(a if k[:2]=='DH' else b if k[:2]=='DM' else (z*b*b*a)**(1/3))
    s,t=np.linalg.solve(L,np.column_stack((y,g))).T; u=t/np.linalg.norm(t); r=s-u*(u@s); return r@r
D,P=v.DELTA,v.PHI
def pair(zc,zr,ar=v.ROOTS[1]-1,A=D/math.sqrt(5)):
    w=lambda t,c,s:np.exp(-.5*((np.log1p(t)-math.log1p(c))/s)**2)
    p=A*(w(zz,zc,D)-ar*w(zz,zr,D/math.sqrt(P))); return p-p[0]*np.exp(-(zz/P**-5)**2)
zc,zr=(P*(r-1) for r in v.ROOTS); b=chi(pair(zc,zr)); f=chi(0*zz)
print('книга: zc,zr',round(zc,4),round(zr,4),'chi2',round(b,3),'плоская',round(f,3))
g=min((chi(0*zz,o),o) for o in np.linspace(.26,.36,101)); print('плоская с подобранной Omega_m: chi2 %.3f при %.3f'%g, '| пара при ней', round(chi(pair(zc,zr),g[1]),3))
R=np.random.default_rng(1); N=20000
q=np.sort(R.uniform(.1,2.3,(N,2)),1); x=np.array([chi(pair(*t)) for t in q]); print('случайные zc<zr в 0.1..2.3: доля не хуже книги %.4f, лучше плоской %.3f, лучшая %.2f при'%((x<=b).mean(),(x<f).mean(),x.min()),q[x.argmin()].round(3))
q=np.c_[R.uniform(.5,1.1,N),R.uniform(.5,1.1,N)]; q.sort(1); x=np.array([chi(pair(*t)) for t in q]); print('оба центра в 0.5..1.1: доля не хуже %.4f'%((x<=b).mean()))
# одна горка с той же шириной и амплитудой
x=np.array([chi(pair(z,1.,0.)) for z in np.linspace(.1,2.3,221)]); print('одно окно вместо двух: лучший chi2 %.2f при z=%.2f'%(x.min(),np.linspace(.1,2.3,221)[x.argmin()]))
# что предсказывают два окна при будущих измерениях: отличие формы от плоской с её лучшей Omega_m
def dist(th,om):
    h=np.exp(-th)/np.sqrt(1+om*((1+zz)**3-1)); M=np.concatenate([[0],np.cumsum((h[1:]+h[:-1])/2)*dz]);
    g=[np.interp(z,zz,h) if k[:2]=='DH' else np.interp(z,zz,M) if k[:2]=='DM' else (z*np.interp(z,zz,M)**2*np.interp(z,zz,h))**(1/3) for z,k in v.ORDER]
    s,t=np.linalg.solve(L,np.column_stack((y,g))).T; a=(s@t)/(t@t); return a*h,a*M
A=dist(pair(zc,zr),v.OMEGA_M); B=dist(0*zz,g[1])
print('z    DH окна/плоская  DM окна/плоская')
for z in (.3,.4,.5,.6,.68,.75,.85,.94,1.05,1.2,1.5): i=int(round(z/dz)); print(z,round(A[0][i]/B[0][i]-1,4),round(A[1][i]/B[1][i]-1,4))
i=int(round(.851/dz)); print('DM/rd при .851: окна',A[1][i],'плоская',B[1][i])
