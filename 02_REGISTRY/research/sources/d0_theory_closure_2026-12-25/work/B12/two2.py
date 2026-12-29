import two; from two import *
def ynorm(k,p):
    """множитель, при котором физическая волна имеет Y0 = 1 (e = 1)"""
    N=F.ker(np.array(k,float)); V=N@np.linalg.lstsq(N[IX],p,rcond=1e-9)[0]; return V[17:21,0]
if __name__=='__main__':
    np.set_printoptions(precision=5,suppress=True,linewidth=170)
    for a,b in ((2,1.5),(1,.7),(2.8,2.),(.3,1.1),(2,.2)):
        k0=np.array((a,a,b,b),float); X,n1,E1,E0,l=rel(k0,1); ks=[k0/2+np.pi*np.array(x[0]) for x in l if x[1]]
        sc=[ynorm(k,split(k,1)[0]) for k in ks]+[ynorm(k0,split(k0,1)[0])]; 
        if a==2 and b==1.5: print('Y профиль',sc)
        U=np.array([X[i]*sc[i][0] for i in range(len(sc))]) # амплитуды Y0
        # видимое решение U4=1 минимальное и невидимое
        inv=U@np.linalg.svd(U[-1:])[2][1:].conj().T; inv=inv/inv[0]; vis=np.linalg.lstsq(U[-1:],np.ones((1,1)),rcond=None)[0]; vis=(U@vis)[:,0]; vis=vis-inv[:,0]*vis[0]
        print((a,b),[tuple(x[0]) [::2] for x in l if x[1]],'невидимое',inv[:,0],'видимое (первое=0)',vis); ea=[ (Ef(k,split(k,1)[0])[0,0]/abs(s[0])**2).real for k,s in zip(ks+[k0],sc)]; print('   энергия на |Y0|^2',ea, [np.cos(k[0]/2)**2*(7*np.cos(k[0]/2)**2-4)/8 for k in ks+[k0]],flush=True)
