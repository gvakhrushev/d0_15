# Degree-6 Crossed-Null Ward Obstruction Audit (`[a^4 b^2]`, `[a^3 b^3]`, `[a^2 b^4]`)

Date: 2027-01-01  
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

## 2. Direct Linearized Solvability (`L_d`, `d = 7, 8, 9`)

| Spatial degree `d` | Matrix dim | `rank(L_d)` | `(4, 2)` | `(3, 3)` | `(2, 4)` |
| --- | ---: | ---: | --- | --- | --- |
| 6 | 1120 | 782 (coker 338) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |
| 7 | 1440 | 1014 (coker 426) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |
| 8 | 1800 | 1276 (coker 524) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |
| 9 | 2200 | 1568 (coker 632) | OBSTRUCTED (dim 1) | OBSTRUCTED (dim 1) | SOLVABLE (dim 0) |

Combined obstruction dimension on `(4, 2), (3, 3), (2, 4)`: **`rank([L_7 | B_7]) - rank(L_7) = 2`**.

## 3. Homogeneous-Mode Screening (`ker L_d` at `(3,2)/(2,3)` vs. Lower Orders)

Because perturbations in `ker L_d` at `(3,2)` and `(2,3)` preserve all orders $\le 5$ identically and act strictly linearly on degree-6 orders, we screened their cokernel image `dw = C_6 (B - B_0)` (`w0 nnz = [42, 147, 0]`):

- `ker(L_1)` (`dim = 48`) at `(3,2)` / `(2,3)`: `dw nnz = [0, 0, 0]`
- `ker(L_2)` (`dim = 86`) at `(3,2)` / `(2,3)`: `dw nnz = [0, 0, 0]`
- `ker(L_3)` (`dim = 134`, 48 genuine deg-3 modes) at `(3,2)` / `(2,3)`:
  - `(3,2)`: `dw nnz = [63, 63, 0]`
  - `(2,3)`: `dw nnz = [0, 63, 63]`
  - Combined rank saturates at **6/8** (`rank 2` per order). **Cannot** kill `(4, 2)` or `(3, 3)`.
- `ker(L_4)` (`dim = 192`, 58 genuine deg-4 modes) at `(3,2)`:
  - Still saturated at **`rank 2`** on `(4, 2)` (`dw nnz = [63, 63, 0]`). **Cannot** kill `(4, 2)`.
- Lower-order homogeneous modes (`ker(L_2)`):
  - `(3,1)`: `dw nnz = [252, 42, 0]`
  - `(1,3)`: `dw nnz = [0, 42, 252]`
  - `(2,2)`: `dw nnz = [42, 252, 42]`
  - `(3,0)`: `dw nnz = [252, 0, 0]`
  - `(0,3)`: `dw nnz = [0, 0, 252]`

## 4. Structural Conclusion & Next Step

This reproduces the exact hierarchical Ward mechanism discovered at degree 5:
- **Degree-5 kernel modes alone cannot cancel the degree-6 Ward obstruction** at `(4, 2)` and `(3, 3)` (they saturate at `rank 2` per order in `coker L_6`, mirroring how degree-4 kernel modes could not cancel degree-5 Ward sources).
- The active rescue channel for degree 6 lies in **lower-order free homogeneous modes** (degree-4 `(3,1), (1,3), (2,2)` and/or previously zeroed pure-cubic `(3,0), (0,3)` modes), coupled with updating the degree-5 branch consistently.

Status: **DIAGNOSED (exact $\mathbb{F}_p$, $p = 1000003$); degree-6 exact-$\mathbb{Q}$ witness NOT yet constructed.** (`GR_closed=false`, `0/16` external acceptances.)
