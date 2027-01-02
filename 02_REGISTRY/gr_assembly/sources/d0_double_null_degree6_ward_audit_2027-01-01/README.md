# Degree-6 Crossed-Null Ward Obstruction Audit (`[a^4 b^2]`, `[a^3 b^3]`, `[a^2 b^4]`)

Date: 2027-01-01 / 2027-01-02  
Base witness: `../d0_double_null_degree5_cubic_rescue_2027-01-01/degree5_exact_witness.json`  
Arithmetic: Exact modular linear algebra over $\mathbb{F}_p$ ($p = 1000003$), with `invOmega` expanded to full order $\min(\text{max\_a}, \text{max\_b})$.

## 1. Exact Residual Structure of the Degree-5 Witness at $a + b \le 6$

Evaluating all 40 original six-plaquette Euler rows on generic grid points:
- Every order with $a + b \le 5$ vanishes identically.
- Pure/near-pure orders `(6,0)`, `(5,1)`, `(1,5)`, `(0,6)` vanish identically.
- Nonzero residual orders at degree 6:
  - `(4, 2)`: **17** nonzero Euler rows, max spatial degree **4**
  - `(3, 3)`: **40** nonzero Euler rows, max spatial degree **5**
  - `(2, 4)`: **17** nonzero Euler rows, max spatial degree **3**

## 2. Direct Linearized Solvability (`L_d`, `d = 6..9`)

| Spatial degree `d` | Matrix dim | `rank(L_d)` | `(4, 2)` | `(3, 3)` | `(2, 4)` |
| --- | ---: | ---: | --- | --- | --- |
| 6 | 1120 | 782 (coker 338) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |
| 7 | 1440 | 1014 (coker 426) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |
| 8 | 1800 | 1276 (coker 524) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |
| 9 | 2200 | 1568 (coker 632) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |

Combined obstruction dimension on `(4, 2), (3, 3), (2, 4)`: **`rank([L_7 | B_7]) - rank(L_7) = 2`**.

## 3. Homogeneous-Mode Screening (`ker L_d` Across Degrees 5, 4, and 3)

### 3.1 Degree-5 kernel modes at `(3,2)` and `(2,3)` (strictly linear, zero deg-$\le 5$ side effect)
- `ker(L_1)` (`dim = 48`) and `ker(L_2)` (`dim = 86`): `dw = [0, 0, 0]`.
- `ker(L_3)` (`dim = 134`, 48 genuine deg-3 modes): saturates at combined rank **6/8** (`rank 2` per order). Cannot kill `(4, 2)` or `(3, 3)`.
- `ker(L_4)` (`dim = 192`, 58 genuine deg-4 modes) at `(3,2)`: still saturated at **`rank 2`** on `(4, 2)`. Cannot kill `(4, 2)`.

### 3.2 Degree-4 kernel modes at `(3,1)`, `(2,2)`, `(1,3)` with exact degree-5 back-substitution
Because `4 + 4 = 8 > 6`, the entire map $\delta_4 \mapsto (\delta_5(\delta_4), \text{Ward}_6(\delta_4, \delta_5(\delta_4)))$ is **strictly linear**:
- **`ker(L_1)` at `(3,1), (2,2), (1,3)`**: automatically satisfies `Ward_5 = 0` (`w5_nnz = [0, 0]`). After exact degree-5 back-substitution `L_5(delta_5) = -dRHS_5`, `(2,2)` undergoes exact Bianchi cancellation (`dw6_nnz = [0, 0, 0]`), while `(3,1)` moves `(4,2)` (`rk = 4`, `False`) and `(1,3)` moves `(2,4)`.
- **`ker(L_2)` at `(3,1), (2,2), (1,3)`**: automatically satisfies `Ward_5 = 0` (`ok0 = ok1 = True` for all modes). After exact degree-5 back-substitution:
  - **`(4, 2)` IS KILLED (`SOLVABLE = True`, `rank = 6`)** by `(3,1) + (2,2)`.
  - **`(2, 4)`** remains `SOLVABLE = True`.
  - **`(3, 3)`** saturates at `rank = 4` (`SOLVABLE = False`).
- **`ker(L_3) ∩ ker(Ward_5)` at `(2,2)`**: sampling 24 genuine deg-3 modes at `(2,2)` yields `rank(W5) = 4`, `dim(ker W5) = 20`. Every mode in `ker(L_3) ∩ ker(Ward_5)` at `(2,2)` acts **purely on `(3, 3)`** (`dw6_nnz = [0, 147, 0]`, zero spillover to `(4,2)` or `(2,4)`), saturating at `rank = 8` on `(3, 3)`.
- **Combined degree-4 linear span** (`ker(L_2)@(3,1),(2,2)` + `ker(L_3) ∩ ker(Ward_5)@(2,2)`):
  - `(4, 2)`: **SOLVABLE (`True`)**
  - `(2, 4)`: **SOLVABLE (`True`)**
  - `(3, 3)`: combined rank **`10`** (combined all-3 rank **`18`**), still **`SOLVABLE = False`**.

### 3.3 Degree-3 cubic modes at `(2,1)` with exact degree-4 & degree-5 back-substitution
Because `(2,1) + (2,1) = (4,2) ≠ (3,3)`, varying `(2,1)` alone (with `(1,2)` fixed) acts **strictly linearly** on `(3, 3)`:
- **`ker(L_1)` at `(2,1)`**: automatically preserves both degree-4 and degree-5 solvability (`deg-4 OK`, `deg-5 OK`), moves `(3,3)` (`dw33 nnz = 105`), and saturates at **`rank = 2`** on `(3, 3)` (`SOLVABLE = False`).
- **`ker(L_2) ∩ ker(Ward_5)` at `(2,1)`**: sampling 14 genuine deg-2 modes at `(2,1)` (out of 38) preserves degree-4 automatically and gives `rank(W5) = 5`, `dim(ker W5) = 9`; on `(3, 3)` these 9 modes saturate at **`rank = 6`** (`SOLVABLE = False`).

## 4. Structural Conclusion

This establishes a sharp split inside degree 6:
1. The asymmetric degree-6 channels **`(4, 2)`** and **`(2, 4)`** are **completely resolved** over $\mathbb{F}_p$ by degree-4 `ker(L_2)` free modes with exact degree-5 back-substitution.
2. The symmetric balanced channel **`(3, 3)` (`[a^3 b^3]`)** resists every tested strictly-linear channel:
   - degree-5 `ker(L_1..4)` (saturated at `rk = 2`),
   - degree-4 `ker(L_2) + (ker(L_3) ∩ ker(W5))` (saturated at `rk = 10`),
   - degree-3 `ker(L_1)` (`rk = 2`) and `ker(L_2) ∩ ker(W5)` at `(2,1)` (`rk = 6`).
   Remaining candidate channels for `[a^3 b^3]` are the coupled bilinear `(2,1) × (1,2)` quadratic interaction, `ker(L_3) ∩ ker(W5)` at `(2,1)/(1,2)`, or the lower-order `(1,1)`/`(2,0)`/`(0,2)` sector.

Status: **EXACT $\mathbb{F}_p$ ($p = 1000003$) SPLIT ESTABLISHED: `(4,2)` and `(2,4)` rescued; `(3,3)` isolated past deg-5, deg-4, and linear deg-3 `ker(L_2) ∩ ker(W5)` channels.** (`GR_closed=false`, `0/16` external acceptances.)
