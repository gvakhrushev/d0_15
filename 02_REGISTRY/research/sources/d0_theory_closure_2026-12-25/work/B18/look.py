from tower3 import *
def go(a):
    fr,c,seed=a; shape=(1,1,4,4); rng=np.random.default_rng([seed,fr,int(100*c)]); e=I4.copy() if fr==0 else random_e(np.random.default_rng(100+fr),.25)
    s=Sys(shape,e,c,2); v=np.concatenate([.1*rng.normal(size=4*s.N),.5*c*rng.normal(size=24*s.N)/2]); v,f=solve(s,v,150)
    J=s.jac(v); sv=np.linalg.svd(J,compute_uv=False); y=v[:4*s.N].reshape(4,4,4); w=v[4*s.N:].reshape(4,4,4,6); 
    K=np.einsum('xyrp,pab->xyrab',w,GEN)
    # инвариант: норма K и det, след K^2 в каждой точке
    tr=np.einsum('xyrab,xyrba->xyr',K,K); z=coarse(s.tor(shape,1).X,s.tor(shape,1).nb,shape,y.reshape(1,16,4),w.reshape(1,16,4,6))
    return a,np.sqrt(f),(sv<1e-7).sum(),y,w,tr,z
if __name__=='__main__':
    np.set_printoptions(precision=3,suppress=True,linewidth=170)
    with ProcessPoolExecutor(6) as ex:
        for a,f,nul,y,w,tr,z in ex.map(go,[(1,.3,1),(1,1.,2),(0,1.,1),(1,1.,3)]):
            print('=====',a,f,'ядро',nul,'max y',abs(y).max())
            for r in range(4): print('r',r,'tr K^2\n',tr[:,:,r],'\n rms',np.sqrt((w[:,:,r]**2).sum(-1)).round(3).tolist())
            print('старые K, r=0..3\n',z[2][0].reshape(2,2,4,6)[:,:,:2].reshape(8,6),'\nK_2,K_3',abs(z[2][0].reshape(4,4,6)[:,2:]).max(),'Y',z[1][0])
