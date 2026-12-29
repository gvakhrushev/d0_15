"""Independent checks for Books 08–09. All rational except logarithms and echo delays.
No catalog, detector or experimental calibration is assumed."""
from fractions import Fraction as Q
import math,json
if not __debug__:raise RuntimeError('No -O')
def tilt(u,q,zero):
 # integer u gives heat time u log(2)
 m={20:12,22:10,24:8,33:2}
 if zero:m[0]=1
 w={x:Q(y,2**(x*u)) for x,y in m.items()}
 return -2*q*sum(y/(x+q)**2 for x,y in w.items())/sum(y/(x+q) for x,y in w.items())
heat={}
for z in [False,True]:
 slopes=[tilt(u,20,z) for u in range(5)]
 assert all(-2<b<a<0 for a,b in zip(slopes,slopes[1:]))
 heat['full' if z else 'positive']=[float(x) for x in slopes]
assert round(heat['positive'][1],7)==-.9895693 and round(heat['positive'][2],7)==-.99755
assert heat['positive'][1]>-1>heat['full'][1]
def gap(m):
 n=3*m+6
 d=[n-j for j in (m,m+2,m+4)]
 edges=m*(m+2)+m*(m+4)+(m+2)*(m+4)
 product=Q(2*n*edges,math.prod(d))
 g=9-4*product
 assert g==Q(3,(m+1)*(m+3))
 return str(g)
disc={m:gap(m) for m in [1,5,9,29,1000]}
assert disc[9]=='1/40' and disc[5]=='1/16' and disc[29]=='1/320'
r1,r2=Q(9,25)+Q(25,169),Q(16,25)+Q(25,169)
assert (r2-r1)/(r2+r1)==Q(1183,5475)
def echo(x):
 return 2*((3-x)+2*math.log(1/(x-2)))
assert echo(3)==0 and round(echo(Q(8,3)),6)==2.288527
def ebound(a,b,n):
 # Largest number of increments of b below a**n from a common origin.
 q=0
 while b**(q+1)<=a**n:q+=1
 return q,Q(q-n,q+n)
a,b=Q('3.38'),Q('1.60')
bounds=[]
for n in [1,2,5,20,100]:
 q,bound=ebound(a,b,n)
 assert b**q<=a**n<b**(q+1)
 bounds.append([n,q,str(bound)])
assert bounds[0][2]=='1/3' and bounds[1][2]=='3/7'
logA,logB=math.log(a),math.log(b)
err=(logA-logB)/(logA+logB)
assert all(float(Q(x[-1]))<=err for x in bounds)
for v in [logA,logB]:assert abs(abs(2*v/(logA+logB)-1)-err)<1.e-14
print(json.dumps(dict(gap_squared=disc,heat_q20=heat,echo_8_3=echo(Q(8,3)),
                      echo_slope_8_3=-8,window_sign=str((r2-r1)/(r2+r1)),
                      common_scale_lower=bounds,common_scale_infinite_error=err),indent=2))
