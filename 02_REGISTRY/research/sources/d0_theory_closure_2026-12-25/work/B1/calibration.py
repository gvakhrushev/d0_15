"""Exact identification of a Lorentz-invariant quadratic form by linear responses.
No computer algebra dependency. Coordinates: two bivector-valued one-forms
(all three indices raised), two internal vectors and two scalar gradients.
"""
from fractions import Fraction as Q
from itertools import combinations, product

eta=(1,-1,-1,-1)
pairs=tuple(combinations(range(4),2))
tensor=tuple((i,j,k) for k in range(4) for i,j in pairs)
size=64
metric_system=[[3,Q(-1,2),Q(-1,2),0],
               [-3,Q(-1,2),Q(-1,2),0],
               [-3,Q(-1,2),Q(1,2),0],
               [0,0,0,-1]]
variables=tuple((i,j) for i in range(size) for j in range(i,size))
columns={pair:i for i,pair in enumerate(variables)}


def accumulate(row,col,count):
    q=row.get(col,0)+count
    if q:
        row[col]=q
    else:
        row.pop(col,None)


def generator(a,b):
    # L e_a=e_b, L e_b= -eta_a eta_b e_a.
    vector={a:(b,1),b:(a,-eta[a]*eta[b])}
    A=[{} for _ in range(size)]
    for offset in (0,24):
        for v,abc in enumerate(tensor):
            for p,t in enumerate(abc):
                if t not in vector:
                    continue
                xyz=list(abc)
                xyz[p],sign=vector[t]
                i,j,k=xyz
                if i==j:
                    continue
                if i>j:
                    i,j=j,i
                    sign=-sign
                accumulate(A[offset+v],offset+tensor.index((i,j,k)),sign)
    for offset in (48,52,56,60):
        for i,(j,sign) in vector.items():
            A[offset+i][offset+j]=sign
    return A


generators=tuple(generator(a,b) for a,b in pairs)


class Echelon:
    """Incremental exact echelon, with unit leading entries."""
    def __init__(self):
        self.pivots={}

    def add(self,row):
        row=dict(row)
        while row:
            k=min(row)
            v=row.pop(k)
            old=self.pivots.get(k)
            if old is None:
                self.pivots[k]={i:Q(z,v) for i,z in row.items()}
                return True
            for i,z in old.items():
                accumulate(row,i,-v*z)
        return False

    def rank(self):
        return len(self.pivots)

    def nullspace(self,n):
        free=sorted(set(range(n))-self.pivots.keys())
        # Compressed evaluation of each original coordinate in free variables.
        basis=[{} for _ in range(n)]
        for t,i in enumerate(free):
            basis[i]={t:Q(1)}
        for i in sorted(self.pivots,reverse=True):
            for k,weight in self.pivots[i].items():
                for t,z in basis[k].items():
                    accumulate(basis[i],t,-weight*z)
        return basis,free


def ij(i,j):
    return columns[(min(i,j),max(i,j))]


def constraints():
    # B(L e_i,e_j)+B(e_i,L e_j)=0 on symmetric matrices B.
    for A in generators:
        for i,j in variables:
            row={}
            for k,s in A[i].items():
                accumulate(row,ij(k,j),s)
            for k,s in A[j].items():
                accumulate(row,ij(i,k),s)
            if row:
                yield row


def family():
    E=Echelon()
    for row in constraints():
        E.add(row)
    B,free=E.nullspace(len(variables))
    for row in constraints():
        test={}
        for j,w in row.items():
            for k,t in B[j].items():
                accumulate(test,k,t*w)
        assert not test
    return B,free


def apply(A,x):
    y=[0]*len(x)
    for i,v in enumerate(x):
        for j,z in A[i].items():
            y[j]+=v*z
    return tuple(y)


def orbit(vectors):
    E=Echelon()
    queue=[]
    def insert(x):
        if E.add({i:v for i,v in enumerate(x) if v}):
            queue.append(x)
    for x in vectors:
        insert(x)
    i=0
    while i<len(queue):
        for A in generators:
            insert(apply(A,queue[i]))
        i+=1
    return len(queue)


def probes(B,values,count=56):
    # Determine the exact coefficients of each measured derivative.
    E=Echelon()
    selected=[]
    for j,x in enumerate(values):
        for i in range(count):
            row={}
            for t,q in enumerate(x):
                if q:
                    for a,b in B[ij(i,t)].items():
                        accumulate(row,a,b*q)
            if E.add(row):
                selected.append((j,i,row))
    return selected


def vec(indices):
    return tuple(int(i in indices) for i in range(size))


def rawindex(i):
    if i<48:
        return 16+i
    if i<56:
        return 66+i-48
    raise ValueError('not an independent internal variable')


def settings():
    # Unit vectors in the two gradient slots at A, zero gradients at B.
    return vec((0,1,2,25,27,28,50,55,56,61)),vec((5,8,10,29,32,36,48,53))


def reference(x):
    # In an orthonormal frame C^{ij,k} are the distortion coordinates.
    # Q0 = sum_a (Q(B_a)/2 - v^i T_i(B_a) + 3 v^i w_i).
    total=Q(0)
    for a in (0,1):
        C=[[[0]*4 for _ in range(4)] for _ in range(4)]
        for index,(i,j,k) in enumerate(tensor):
            z=x[24*a+index]
            C[k][i][j]=eta[j]*eta[k]*z
            C[k][j][i]=-eta[i]*eta[k]*z
        v=x[48+4*a:52+4*a]
        w=x[56+4*a:60+4*a]
        trace=[sum(C[i][i][j] for i in range(4)) for j in range(4)]
        qq=sum(eta[j]*(C[i][i][k]*C[j][k][j]-C[j][i][k]*C[i][k][j])
               for i,j in pairs for k in range(4))
        total+=Q(qq,2)+sum(v[i]*(3*eta[i]*w[i]-trace[i]) for i in range(4))
    return total


def derivative(x,idx):
    def val(sign):
        v=list(x)
        v[idx]+=sign
        return reference(v)
    return (val(1)-val(-1))/2


def check_section():
    # U=Lw in orthonormal coordinates, including all 56 equations.
    def section(w):
        x=[]
        for q in (w[:4],w[4:]):
            x.extend(eta[k]*(int(i==k)*q[j]-int(j==k)*q[i]) for i,j,k in tensor)
        return tuple(x+[-u for u in w]+list(w))
    for i in range(8):
        x=section(vec((i,))[:8])
        assert all(derivative(x,j)==0 for j in range(56))
        assert reference(x)==-Q(3,2)*eta[i%4]
    both=vec((56,61))
    assert orbit([both])==8
    E=Echelon()
    for i in range(56):
        v=vec((i,))
        E.add({j:z for j in range(56) if (z:=derivative(v,j))})
    assert E.rank()==56
    print('HX10: gradient-pair orbit 8; reference internal rank 56; U=Lw checked')


def inverse(a):
    n=len(a)
    b=[list(map(Q,row))+[Q(i==j) for j in range(n)] for i,row in enumerate(a)]
    for col in range(n):
        pivot=next(i for i in range(col,n) if b[i][col])
        b[col],b[pivot]=b[pivot],b[col]
        p=b[col][col]
        b[col]=[q/p for q in b[col]]
        for i in range(n):
            q=b[i][col]
            if i!=col and q:
                b[i]=[v-q*w for v,w in zip(b[i],b[col])]
    assert all(b[i][j]==int(i==j) for i,j in product(range(n),repeat=2))
    return [v[n:] for v in b]


def multiply(M,y):
    return [sum(q*t for q,t in zip(row,y)) for row in M]


def certificate():
    check_section()
    B,free=family()
    settings2=settings()
    assert len(free)==42
    assert orbit(settings2)==size
    print('symmetric entries',len(variables),'free after Lorentz generators',len(free))
    print('linear span of generator images including inputs: A',orbit(settings2[:1]),
          'A,B',size)
    cols=[j for j,k in enumerate(free) if variables[k][0]<56]
    assert len(cols)==39
    selected=probes(B,settings2)
    assert len(selected)==39
    for setting in (0,1):
        print('indices',('A','B')[setting],[rawindex(i) for e,i,row in selected if e==setting])
    M=[[row.get(t,0) for t in cols] for e,i,row in selected]
    inv=inverse(M)
    norm=max(sum(abs(q) for q in row) for row in inv)
    # Independent polarization of the reference polynomial in these coordinates.
    units=[vec((j,)) for j in range(size)]
    params=[derivative(units[i],j) for i,j in (variables[k] for k in free)]
    assert all(sum(params[t]*c for t,c in row.items())==derivative(units[i],j)
               for row,(i,j) in zip(B,variables))
    rhs=[derivative(settings2[e],i) for e,i,row in selected]
    assert multiply(inv,rhs)==[params[c] for c in cols]
    assert not any(params[c] for c in range(len(free)) if c not in cols)
    # Change every parameter except the three pure w terms; reconstruct all.
    blind=[Q((13*i+7)%23-11,17) for i in range(39)]
    assert multiply(inv,multiply(M,blind))==blind
    # Four metric rows after subtraction of all terms containing U.
    # Coefficients: alpha, K00, K11, K01, with raised gradient u=e0, w=e1.
    metric=metric_system
    inverse(metric)
    print('internal coefficients',len(cols),'norm of inverse on scaled data',norm,
          'additional metric rank',len(metric),'total',len(cols)+len(metric))
    # After one on-shell calibration the missing matrix is on the 56 U variables only.
    sub=[t for t,k in enumerate(free) if variables[k][1]<56]
    compressed=[{t:s for t,s in row.items() if t in sub} for row in B]
    restricted=probes(compressed,settings2)
    assert len(restricted)==len(sub)==27
    inverse([[row.get(t,0) for t in sub] for e,i,row in restricted])
    print('after fixed stationary section and measured metric coupling:',len(restricted))
    for setting in (0,1):
        print('reduced indices',('A','B')[setting],
              [rawindex(i) for e,i,row in restricted if e==setting])
    return inv,selected,cols,params


if __name__=='__main__':
    certificate()
