"""Д19. После границы энергии при шестом моменте без поточечной степени. Точная проверка §9."""
from fractions import Fraction as F
from itertools import permutations
def dot(x,y):
    return sum(a*b for a,b in zip(x,y))
def mult(A,v):
    return [dot(a,v) for a in A]
def cross(v,w):
    return [v[i-2]*w[i-1]-v[i-1]*w[i-2] for i in range(3)]
c=[[2,1,-1],[0,3,1],[1,1,2]]
u=cross(*c[:2])
det=dot(u,c[2])
assert u != [0,0,0] and mult(c,u)==[0,0,det] and det
Y=[2,-1,3]
D=[[2,5,-1],[0,1,2],[-3,7,4]]
J=[[0,Y[2],-Y[1]],[-Y[2],0,Y[0]],[Y[1],-Y[0],0]]
v=sum(dot(a,b) for a,b in zip(J,D))
assert v==dot(Y,[D[i-2][i-1]-D[i-1][i-2] for i in range(3)])!=0
w=mult(c,Y)
assert [sum(w[i]*cross(c[i-2],c[i-1])[j] for i in range(3))
        for j in range(3)]==[det*y for y in Y]
R=[[F(3,5),-F(4,5),0,0],[F(4,5),F(3,5),0,0],
   [0,0,1,0],[0,0,0,1]]
E=[r+[0] for r in c]+[[3,-2,5,2]]
x=mult(E,[1,2,3,4])
y=mult(E,[-2,1,0,3])
p,q=mult(R,x),mult(R,y)
for i,j in permutations(range(4),2):
    a=sum(R[i][k]*x[k]*R[j][l]*y[l] for k in range(4) for l in range(4))
    b=sum(R[i][k]*y[k]*R[j][l]*x[l] for k in range(4) for l in range(4))
    assert a+b==p[i]*q[j]+p[j]*q[i]
assert p[0]*q[3]+p[3]*q[0]!=x[0]*y[3]+x[3]*y[0]
print(det,u,v,p[0]*q[3]+p[3]*q[0])
