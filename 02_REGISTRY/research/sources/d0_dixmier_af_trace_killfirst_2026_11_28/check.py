#!/usr/bin/env python3
"""Exact finite controls for the proposed AF trace / Dixmier synthesis.

Nothing in this script constructs a D0 AF inductive limit, a D0 Feshbach
operator, or a Dixmier trace. It checks rational algebra in explicit toy models.
"""
from fractions import Fraction as Q


def mul_phi(x, y):
    """(a+b phi)(c+d phi), using phi^2=phi+1."""
    a,b=x; c,d=y
    return a*c+b*d, a*d+b*c+b*d


def matmul(a,b):
    return [[sum((a[i][k]*b[k][j] for k in range(len(b))), Q(0))
             for j in range(len(b[0]))] for i in range(len(a))]


def transpose(a):
    return [list(row) for row in zip(*a)]


def harmonic(n):
    return sum((Q(1,k) for k in range(1,n+1)), Q(0))


def main():
    one=(Q(1),Q(0)); phi=(Q(0),Q(1))
    phi_sq=mul_phi(phi,phi)
    phi_inv_sq=(Q(2),Q(-1))
    r=(Q(-3),Q(2))  # phi^-3 = 2 phi - 3 = sqrt(5)-2
    phi_cubed=mul_phi(phi_sq,phi)
    if mul_phi(r,phi_cubed)!=one or mul_phi(phi_sq,phi_inv_sq)!=one:
        raise ValueError("golden inverse identity failed")
    pi0=(Q(6,5),Q(6,5))  # (6/5) phi^2
    mu2=mul_phi((Q(2**11),Q(0)),mul_phi(pi0,phi_inv_sq))
    if mu2!=(Q(12288,5),Q(0)):
        raise ValueError("finite moment identity failed")
    c=mu2[0]

    # On K_3, L=3I-J and L^+=(I-J/3)/3. The latter is rank 2.
    identity=[[Q(int(i==j)) for j in range(3)] for i in range(3)]
    lap=[[Q(3*int(i==j)-1) for j in range(3)] for i in range(3)]
    pinv=[[(identity[i][j]-Q(1,3))/3 for j in range(3)] for i in range(3)]
    if matmul(matmul(lap,pinv),lap)!=lap or matmul(matmul(pinv,lap),pinv)!=pinv:
        raise ValueError("Moore-Penrose algebraic identities failed")
    if transpose(matmul(lap,pinv))!=matmul(lap,pinv):
        raise ValueError("projection symmetry failed")
    if transpose(matmul(pinv,lap))!=matmul(pinv,lap):
        raise ValueError("dual projection symmetry failed")
    if sum(pinv[i][i] for i in range(3))!=Q(2,3):
        raise ValueError("pseudoinverse trace failed")
    w=[[c*identity[i][j] for j in range(3)] for i in range(3)]
    normalized_trace=sum(w[i][i] for i in range(3))/3
    weighted_pinv=matmul(w,pinv)
    weighted_trace=sum(weighted_pinv[i][i] for i in range(3))
    if normalized_trace!=c or weighted_trace!=2*c/3 or c<=0:
        raise ValueError("normalized trace / finite-rank counterexample failed")

    # Positivity and upper bound of r=sqrt(5)-2 hold exactly by squaring.
    if not (Q(4)<Q(5)<Q(81,16)):
        raise ValueError("sqrt(5) bound failed")
    # Hence 0 < r < 1/4 and Fibonacci multiplicity F_(n+1) <= 2^n.
    a,b=1,1
    for n in range(256):
        if a > 2**n:
            raise ValueError("Fibonacci majorant failed")
        a,b=b,a+b

    # FibonacciAFTower's declared path counts (a,b) give dim A_n=a^2+b^2.
    # Verify the closed Fibonacci form at 128 levels using an independent list.
    fib=[0,1]
    for _ in range(260):
        fib.append(fib[-1]+fib[-2])
    a,b=1,1
    for n in range(128):
        if a*a+b*b != fib[2*n+3]:
            raise ValueError("AF dimension Fibonacci identity failed")
        a,b=a+b,a

    # Finite truncation F_(N,K) has numerator H_min(N,K); no logarithm is
    # used in an assertion. For K>=N, numerator is exactly fixed at H_N.
    for n in (1,2,3,8,16,64):
        fixed=harmonic(n)
        for k in (n,n+1,2*n,4*n):
            if harmonic(min(n,k))!=fixed:
                raise ValueError("finite harmonic truncation failed")
    if not harmonic(8)>harmonic(3)>0:
        raise ValueError("harmonic growth control failed")

    print('PASS: mu2 = 2^11 * (6/5) phi^2 * phi^-2 =', c)
    print('PASS: normalized trace of cI is c; explicit finite W L^+ has finite trace', weighted_trace)
    print('PASS: 0 < phi^-3 < 1/4 and F_(n+1) <= 2^n (256 exact checks)')
    print('PASS: declared AF dimensions are F_(2n+3) at 128 exact levels')
    print('PASS: finite harmonic numerator freezes at fixed truncation depth')
    print('SCOPE: no AF limit, Dixmier trace, spectral-residue identification or physical D0 source is constructed')


if __name__=='__main__':
    main()
