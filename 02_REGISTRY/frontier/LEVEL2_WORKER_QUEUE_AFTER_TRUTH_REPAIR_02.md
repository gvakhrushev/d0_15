# Level-II Worker Queue after Truth Repair #2 (Wave 3 Queue)

Date: 2026-09-20
Base audited: main @ aefc450

All tasks from Worker Queue #1 (W-A1, W-B1, W-B2, W-C1, W-D1..W-D4, W-A0b, W-I1) are successfully completed,
verified by literal Lean exported theorems, and merged into `main`.

This document establishes the executable queue for Level-II Wave 3.

---

## W3-C1 — Common Carrier Canonical Injection U : ker(B_+) -> ker(B_-)

**Branch:** `research/l2-w3-c1-common-carrier`
**Target module:** `D0.Geometry.CommonCarrierEmbedding`

**Research source:**
- `02_REGISTRY/frontier/RESEARCH_BRIEF_C1_COMMON_CARRIER.md`

**Mathematical Context:**
- $V = V_9 \sqcup V_{11} \sqcup V_{13}$ on $K(9,11,13)$, $|V| = 33$, $|E| = 359$.
- Unsigned gravity divergence $B_+$ has $\operatorname{rank}(B_+) = 33$, $\dim \ker(B_+) = 326$.
- Signed Hodge boundary $B_-$ has $\operatorname{rank}(B_-) = 32$, $\dim \ker(B_-) = 327$.
- Automorphism group $H = S_9 \times S_{11} \times S_{13}$.
- Blockwise double-centered subspace $K_0 = \operatorname{im}(P_{9,11}) \oplus \operatorname{im}(P_{9,13}) \oplus \operatorname{im}(P_{11,13})$:
  - $\dim K_0 = 8 \cdot 10 + 8 \cdot 12 + 10 \cdot 12 = 80 + 96 + 120 = 296$.
  - $K_0 \subseteq \ker(B_+) \cap \ker(B_-)$.
- On the $A_{11}$ sector (dim 10), the overlap angle satisfies $\cos \theta_{11} = (13 - 9)/(13 + 9) = 2/11 \neq 0$.
- On $A_9$ (dim 8) and $A_{13}$ (dim 12), unsigned and signed kernel lines coincide.

**Tasks:**
1. Define the canonical double-centering projector $P_{ab}$ on block matrices.
2. Formalize $K_0$ and prove $K_0 \subseteq \ker(B_+) \cap \ker(B_-)$ with $\dim K_0 = 296$.
3. Prove that the orthogonal projection $P_-$ restricted to $\ker(B_+)$ is injective (singular values $1$ on 316 dims, $2/11$ on 10 dims).
4. Prove that the image complement in $\ker(B_-)$ is the 1-dimensional zone-level oriented triangle circulation $(13, -11, 9)$.

**Acceptance criteria:**
- Claim `D0-HODGE-LINKS-001` or successor upgraded with literal exported theorem proving injectivity of $U$ and exact overlap numbers $(296, 10, 8, 12, 1)$.

---

## W3-D1b — CAR Dirac Zero-Mode and Parity Spectrum

**Branch:** `research/l2-w3-d1b-car-dirac-spectral`
**Target module:** `D0.Geometry.ArchiveCARDiracSpectral`

**Dependency:** W-D1 (`D0.Geometry.ArchiveCARDirac`)

**Tasks:**
1. Construct the $\mathbb{Z}_2$-grading operator $\Gamma$ on the CAR Fock space.
2. Prove anticommutation $\{\Gamma, D_L\} = 0$ using CAR anticommutation relations.
3. Prove that the spectrum of $D_L$ is symmetric about zero: $\lambda \in \operatorname{spec}(D_L) \iff -\lambda \in \operatorname{spec}(D_L)$.
4. Characterize the zero-mode subspace $\ker(D_L)$ as the tensor product of zero modes of $\Delta_L^{(4)}$ with the Fock ground state.

**Acceptance criteria:**
- Promotes `D0-ARCHIVE-CAR-ZERO-MODE-OWNER-001` and `D0-ARCHIVE-CAR-PARITY-SPECTRUM-001` to `CORE-FORMALIZED / LEAN_PROVED`.

---

## W3-G1 — Coupling and Conservation on Common Carrier

**Branch:** `research/l2-w3-g1-carrier-coupling`
**Target module:** `D0.Gravity.CarrierSourceCoupling`

**Dependencies:** W-A1 (`D0.Gravity.A2CompensatorNoether`), W3-C1

**Tasks:**
1. Formulate the coupled system $G_{\text{phys}} = \kappa T$ on $\ker(B_+)$.
2. Transport the matter stress-energy tensor $T_{\text{matter}}$ from $\ker(B_-)$ to $\ker(B_+)$ via the canonical adjoint $U^*$.
3. Prove that $B_+ G_{\text{phys}} = 0$ is preserved under this coupling.

---

## Merge Sequence

1. **W3-C1** (Common Carrier) and **W3-D1b** (CAR Dirac Spectral) can run in parallel.
2. **W3-G1** (Carrier Coupling) depends on W3-C1 and W-A1.
