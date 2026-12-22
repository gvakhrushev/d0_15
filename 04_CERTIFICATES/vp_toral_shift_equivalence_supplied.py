#!/usr/bin/env python3
"""Integral identities for the toral map and a separate symbolic equivalence.

T is the inverse of the symmetric Fibonacci matrix. It is integrally
similar to -N_tau. The nonnegative R,S give an elementary strong shift
equivalence between N_tau^2 and S R. No partition follows from these
identities. The raw torus and the golden shift have different fixed counts.
"""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

FAIL = 0
def check(tag, cond, detail=""):
    global FAIL
    if not cond:
        FAIL += 1
    print(f"{'PASS' if cond else 'FAIL'}_{tag}  {detail}")
    return cond

def mm(A, B):
    return [[A[0][0]*B[0][0]+A[0][1]*B[1][0], A[0][0]*B[0][1]+A[0][1]*B[1][1]],
            [A[1][0]*B[0][0]+A[1][1]*B[1][0], A[1][0]*B[0][1]+A[1][1]*B[1][1]]]
def scal(A, c): return [[c*A[0][0], c*A[0][1]], [c*A[1][0], c*A[1][1]]]
def det(A): return A[0][0]*A[1][1]-A[0][1]*A[1][0]
def tr(A):  return A[0][0]+A[1][1]
def eq(A, B): return A == B

T    = [[0, 1], [1, -1]]
Ntau = [[0, 1], [1, 1]]

# structural facts
check("T_DET_TRACE", det(T) == -1 and tr(T) == -1, f"det(T)={det(T)}, tr(T)={tr(T)} (hyperbolic, eigs phi^-1,-phi)")
check("NTAU_DET_TRACE", det(Ntau) == -1 and tr(Ntau) == 1, f"det(N_tau)={det(Ntau)}, tr(N_tau)={tr(Ntau)} (eigs phi,-phi^-1)")

# (1) unimodular conjugacy T ~ -N_tau
P = [[0, -1], [1, 1]]
negN = scal(Ntau, -1)
check("P_UNIMODULAR", det(P) == 1, f"det(P)={det(P)} (unimodular)")
check("CONJUGACY_T_negN", eq(mm(T, P), mm(P, negN)), "T P = P (-N_tau): integral similarity to a signed matrix")
# spectrum sign-flip: char polys T: l^2+l-1 ; N_tau: l^2-l-1 ; so spec(T) = -spec(N_tau)
check("SPECTRA_SIGN_FLIPPED", (tr(T) == -tr(Ntau)) and (det(T) == det(Ntau)),
      "trace flips sign, det equal => spec(T) = -spec(N_tau)")

# (2) elementary strong shift equivalence at phi^2 level
A = mm(Ntau, Ntau)          # N_tau^2 = [[1,1],[1,2]]
check("A_IS_NTAU2_NONNEG", A == [[1, 1], [1, 2]] and all(A[i][j] >= 0 for i in range(2) for j in range(2)),
      f"A=N_tau^2={A} nonnegative SFT matrix, spectrum {{phi^2,phi^-2}} (tr={tr(A)}=3, det={det(A)}=1)")
R = [[1, 0], [1, 1]]
S = [[1, 1], [0, 1]]
check("FACTOR_A_EQ_RS", eq(mm(R, S), A), f"R S = {mm(R,S)} == A")
B = mm(S, R)
check("SSE_PARTNER_B", B == [[2, 1], [1, 1]], f"B = S R = {B} (nonneg SFT, same spectrum)")
check("SAME_SPECTRUM_AB", tr(A) == tr(B) and det(A) == det(B), f"tr {tr(A)}={tr(B)}, det {det(A)}={det(B)} (SE necessary cond)")
check("SSE_LAG1_AR_RB", eq(mm(A, R), mm(R, B)), "A R = R B (Williams lag-1)")
check("SSE_LAG1_SA_BS", eq(mm(S, A), mm(B, S)), "S A = B S (Williams lag-1)")
check("RS_NONNEG", all(R[i][j] >= 0 and S[i][j] >= 0 for i in range(2) for j in range(2)),
      "R,S nonnegative integer (valid SSE data)")

# Integral similarity of B and T^2.
T2 = mm(T, T)                       # [[1,-1],[-1,2]]
Ucon = [[-1, 0], [1, 1]]            # det -1
check("B_CONJ_T2", eq(mm(Ucon, T2), mm(B, Ucon)) and det(Ucon) in (1, -1),
      f"U T^2 = B U with U={Ucon} (det={det(Ucon)}): the SSE partner B is GL(2,Z)-conjugate to T^2 "
      f"(T2={T2}), tying the elementary SSE to the toral map's square")

# Odd and even offsets also occur for the inverse torus map.
def matsub(A, C): return [[A[0][0]-C[0][0], A[0][1]-C[0][1]], [A[1][0]-C[1][0], A[1][1]-C[1][1]]]
def matpow(A, n):
    R = [[1, 0], [0, 1]]
    for _ in range(n):
        R = mm(R, A)
    return R
I2 = [[1, 0], [0, 1]]
def lucas(n):
    a, b = 2, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b
fixT = [abs(det(matsub(matpow(T, n), I2))) for n in range(1, 9)]     # |Fix(T^n)|
trN  = [tr(matpow(Ntau, n)) for n in range(1, 9)]                     # tr(N_tau^n) = Lucas(n)
offsets = [trN[i] - fixT[i] for i in range(8)]
check("PERIODIC_ODD_AGREE", all(offsets[n - 1] == 0 for n in range(1, 9) if n % 2 == 1),
      f"|Fix(T^n)| = tr(N_tau^n) at ODD n (offsets {[offsets[n-1] for n in range(1,9) if n%2==1]})")
check("PERIODIC_EVEN_SPLIT", offsets[1::2] == [2]*4, f"offsets={offsets}")
check("LUCAS_IS_TRACE", trN == [lucas(n) for n in range(1, 9)])
inverse = [[1, 1], [1, 0]]
check("INVERSE_T", mm(T, inverse) == I2)
fix_inverse = [abs(det(matsub(matpow(inverse, n), I2))) for n in range(1, 9)]
check("INVERSE_SAME_COUNTS", fix_inverse == fixT)
check("RAW_SPACE_OBSTRUCTION", fixT[1] == 1 and trN[1] == 3,
      "period two distinguishes the toral system from the raw shift")

if FAIL:
    sys.exit(1)
print("PASS_TORAL_SHIFT_EQUIVALENCE_SUPPLIED  symbolic SSE of A and B, integral similarity of B and T^2")
