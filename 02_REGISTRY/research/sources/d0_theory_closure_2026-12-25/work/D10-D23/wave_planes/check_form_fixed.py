"""Д19. Проверка FORM_FIXED."""
from fractions import Fraction as F

def cross(x, y):
    return tuple(x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3))

def dot(x, y):
    return sum(a*b for a, b in zip(x, y))

def scale(x, y):
    return tuple(a*b for a, b in zip(x, y))

sa, ca, sb, cb = F(4,5), F(3,5), F(12,13), F(5,13)
s = sa, sb, -(sa*cb+ca*sb)
c = ca, cb, ca*cb-sa*sb
C = tuple((1+x)/2 for x in c)
w = cross(s, scale(C,s))
assert sum(s) == F(56,65) and min(C)>0
assert cross(s,s)==(0,0,0) and dot(w, scale(C,s))==0
n = (1,0,0)
v = tuple(-F(x,2) for x in n)
l = scale(C,n)
assert all(2*v[i]+n[i]==0 for i in range(3))
assert dot(w,l)==dot(w,scale(C,n))
assert cross(s,v)!=(0,0,0) and dot(w,l)!=0
print(sum(s), cross(s,v)[1], dot(w,l))
