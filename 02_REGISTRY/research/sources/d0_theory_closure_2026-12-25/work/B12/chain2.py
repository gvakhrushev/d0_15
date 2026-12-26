from chain import *
pi=np.pi
def phys(k0,q):
    """размерность q по модулю нулевой энергии: ранг связи сверх рамки"""
    k0=np.array(k0,float); G=np.vstack([2j*np.sin(x/2)*np.eye(6) for x in k0]); u,s,_=np.linalg.svd(G,full_matrices=False); u=u[:,s>1e-9]; O=q[17:]; return int((np.linalg.svd(O-u@(u.conj().T@O),compute_uv=0)>1e-6).sum())
if __name__=="__main__":
  for k0 in ((1,1,0,0),(1,1,pi,0),(1,1,pi,pi),(2,2,pi,0),(2,2,pi,pi),(2,2,pi/2,0),(2,2,pi/2,pi/2),(2,2,pi/2,-pi/2),(2,2,pi/2,pi),(2,2,1.5,-1.5),(2,2,.6,.6),(2,2,2,2),(2,2,2,0),(2*pi/3,)*2+(2*pi/3,0)):
      r=[]
      for L in (0,1,2,3): q=kset(k0,L,B); r.append((phys(k0,q),en(k0,q)))
      print(np.round(k0,2),r,flush=True)
