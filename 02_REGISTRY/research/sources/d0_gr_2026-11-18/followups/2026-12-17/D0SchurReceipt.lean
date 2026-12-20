import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

/-! One coherent return, no observations during the archive excursion.
A field is specified by its linear equation, which avoids introducing
a total inverse on singular matrices. All active and archive columns
belong to the same transfer. -/

namespace D0SchurReceipt
open Matrix
open scoped ComplexOrder

section
variable {n k : Type*} [Fintype n] [DecidableEq n]

/-- Columnwise stationary field. -/
def Standing (P U : Matrix n n ℂ) (x y : Matrix n k ℂ) : Prop :=
  y = x+(1-P)*(U*y)

theorem active (P U : Matrix n n ℂ) (x y : Matrix n k ℂ)
    (sq : P*P = P) (px : P*x = x) (stat : Standing P U x y) :
    P*y = x := by
  calc
    P*y = P*(x+(1-P)*(U*y)) := congrArg (fun w => P*w) stat
    _ = x := by
      rw [Matrix.mul_add, px, ← Matrix.mul_assoc, Matrix.mul_sub, Matrix.mul_one, sq,
        sub_self, Matrix.zero_mul, add_zero]

omit [DecidableEq n] in
theorem split_norm (P : Matrix n n ℂ) (z : Matrix n k ℂ)
    (sq : P*P = P) (sym : Pᴴ = P) :
    (P*z)ᴴ*(P*z) = zᴴ*(P*z) := by
  rw [conjTranspose_mul, sym, Matrix.mul_assoc, ← Matrix.mul_assoc P P, sq]

theorem isometric (P U : Matrix n n ℂ) (x y : Matrix n k ℂ)
    (sq : P*P = P) (sym : Pᴴ = P) (unit : Uᴴ*U = 1)
    (px : P*x = x) (stat : Standing P U x y) :
    (P*(U*y))ᴴ*(P*(U*y)) = xᴴ*x := by
  have p := active P U x y sq px stat
  have orth : (1-P)*(1-P) = 1-P := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul, sq, sub_self, sub_zero]
  have sy : (1-P)ᴴ = 1-P := by rw [conjTranspose_sub, sym, conjTranspose_one]
  have q : (1-P)*(U*y) = (1-P)*y := by
    rw [Matrix.sub_mul (1 : Matrix n n ℂ) P y, Matrix.one_mul, p]
    exact (sub_eq_of_eq_add' stat).symm
  have eq := congrArg (fun a => aᴴ*a) q
  dsimp only at eq
  rw [split_norm _ _ orth sy, split_norm _ _ orth sy, Matrix.sub_mul, Matrix.one_mul,
    Matrix.mul_sub, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub] at eq
  have uu : (U*y)ᴴ*(U*y) = yᴴ*y := by
    rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Uᴴ, unit, Matrix.one_mul]
  rw [uu] at eq
  rw [split_norm _ _ sq sym, ← p, split_norm _ _ sq sym]
  exact sub_right_inj.mp eq

omit [DecidableEq n] in
/-- The equality case of the observed total squared norm. -/
theorem no_unreported [Fintype k] (E : Matrix n n ℂ) (y : Matrix n k ℂ)
    (sq : E*E = E) (sym : Eᴴ = E)
    (full : (E*y)ᴴ*(E*y) = yᴴ*y) : E*y = y := by
  rw [split_norm _ _ sq sym] at full
  have h : (E*y)ᴴ*y = yᴴ*y := by rw [conjTranspose_mul, sym, Matrix.mul_assoc, full]
  apply sub_eq_zero.mp
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
    split_norm _ _ sq sym, h, full, sub_self, trace_zero]

/-- Difference of standing fields. -/
theorem difference (P E U : Matrix n n ℂ) (x u v : Matrix n k ℂ)
    (small : Standing E U x u) (large : Standing P U x v) :
    (1-(1-E)*U)*(u-v) = (P-E)*(U*v) := by
  have shift := congrArg₂ (fun a b => a-b) small large
  dsimp only at shift
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc, Matrix.mul_sub, shift,
    Matrix.sub_mul P E]
  simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub]
  abel

/-- Recognition of old responses forces the actual field to coincide
with the reference one. The converse uses the other uniqueness. -/
theorem exact_test (P E U : Matrix n n ℂ) (x u v : Matrix n k ℂ)
    (sp : P*P = P) (se : E*E = E) (ep : E*P = E) (pe0 : P*E = E)
    (px : P*x = x) (ex : E*x = x)
    (small : Standing E U x u) (large : Standing P U x v)
    (ue : ∀ w, Standing E U x w → w = u)
    (up : ∀ w, Standing P U x w → w = v) :
    E*(P*(U*v)) = P*(U*v) ↔ (P-E)*u = 0 := by
  have eu := active E U x u se ex small
  have pv := active P U x v sp px large
  rw [← Matrix.mul_assoc E P, ep]
  constructor
  · intro h
    have alt : Standing E U x v := by
      unfold Standing at large ⊢
      rw [Matrix.sub_mul, Matrix.one_mul, h]
      rwa [Matrix.sub_mul, Matrix.one_mul] at large
    rw [Matrix.sub_mul, eu, ← ue _ alt, pv, sub_self]
  · intro h
    rw [Matrix.sub_mul, eu] at h
    have pu := sub_eq_zero.mp h
    have c : P*(U*u) = E*(U*u) := by
      have a := congrArg (fun b => P*b) small
      dsimp only at a
      have pe : P*E*(U*u) = E*(U*u) := by rw [pe0]
      rw [pu, Matrix.mul_add, px, ← Matrix.mul_assoc P (1-E), Matrix.mul_sub, Matrix.mul_one,
        Matrix.sub_mul, pe] at a
      exact sub_eq_zero.mp (add_left_cancel (a.symm.trans (add_zero x).symm))
    have alt : Standing P U x u := by
      unfold Standing at small ⊢
      rw [Matrix.sub_mul, Matrix.one_mul, c]
      rwa [Matrix.sub_mul, Matrix.one_mul] at small
    rw [← up _ alt, c]

/-- E and the parts of the old fields in individual labelled
positions suffice. No assumption of one identical projector on
different positions of the mark is used here. -/
theorem selected {b : Type*} [Fintype b] [Fintype k]
    (P E U : Matrix n n ℂ) (x u v : Matrix n k ℂ)
    (sp : P*P = P) (se : E*E = E) (ep : E*P = E) (pe : P*E = E)
    (px : P*x = x) (ex : E*x = x)
    (small : Standing E U x u) (large : Standing P U x v)
    (ue : ∀ w, Standing E U x w → w = u)
    (up : ∀ w, Standing P U x w → w = v)
    (receipt : E*(P*(U*v)) = P*(U*v))
    (Z : b → Matrix n n ℂ) (A : Matrix n n ℂ) (R : b → Matrix k n ℂ)
    (positions : ∀ i, (P-E)*Z i = Z i*(P-E))
    (cover : E*A+(∑ i, Z i*u*R i) = 1) : P = E := by
  have silent := (exact_test P E U x u v sp se ep pe px ex small large ue up).mp receipt
  have hit : ∀ i, (P-E)*(Z i*u*R i) = 0 := by
    intro i
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, positions, Matrix.mul_assoc (Z i),
      silent, Matrix.mul_zero, Matrix.zero_mul]
  have h := congrArg (fun z => (P-E)*z) cover
  dsimp only at h
  rw [Matrix.mul_one, Matrix.mul_add, ← Matrix.mul_assoc _ E, Matrix.sub_mul, pe, se,
    sub_self, Matrix.zero_mul, zero_add, Matrix.mul_sum] at h
  apply sub_eq_zero.mp
  simpa only [hit, Finset.sum_const_zero] using h.symm

/-- After all other mark positions have returned no active
component, the reduced turn acts separately on the work subspace.
The input is already there. Even a singular complementary equation
cannot create a hidden output. -/
theorem blank_output [Fintype k] (P W U : Matrix n n ℂ) (x y : Matrix n k ℂ)
    (sp : P*P = P) (ps : Pᴴ = P) (sw : W*W = W) (ws : Wᴴ = W)
    (pu : Uᴴ*U = 1) (px : P*x = x) (wx : W*x = x)
    (cp : W*P = P*W) (cu : W*U = U*W) (stat : Standing P U x y) :
    W*(P*(U*y)) = P*(U*y) := by
  have eq (z : Matrix n k ℂ) : W*(P*(U*z)) = P*(U*(W*z)) := by
    rw [← Matrix.mul_assoc W P, cp, Matrix.mul_assoc, ← Matrix.mul_assoc W U, cu,
      Matrix.mul_assoc]
  have projected : Standing P U x (W*y) := by
    unfold Standing
    calc
      W*y = W*(x+(1-P)*(U*y)) := congrArg (fun v => W*v) stat
      _ = _ := by
        rw [Matrix.mul_add, wx, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, eq,
          ← Matrix.mul_assoc W U, cu, Matrix.mul_assoc, Matrix.sub_mul, Matrix.one_mul]
  apply no_unreported _ _ sw ws
  rw [eq, isometric _ _ _ _ sp ps pu px projected, isometric _ _ _ _ sp ps pu px stat]

theorem energy_identity (P T : Matrix n n ℂ) (x y : Matrix n k ℂ)
    (sp : P*P = P) (ps : Pᴴ = P) (px : P*x = x) (standing : Standing P T x y) :
    xᴴ*x-(P*(T*y))ᴴ*(P*(T*y)) = yᴴ*(1-Tᴴ*T)*y := by
  have v := active P T x y sp px standing
  have q : (1-P)*(T*y) = (1-P)*y := by
    rw [Matrix.sub_mul (1 : Matrix n n ℂ) P y, Matrix.one_mul, v]
    exact (sub_eq_of_eq_add' standing).symm
  have eq := congrArg (fun a => aᴴ*a) q
  dsimp only at eq
  have sq : (1-P)*(1-P) = 1-P := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul, sp, sub_self, sub_zero]
  have sy : (1-P)ᴴ = 1-P := by rw [conjTranspose_sub, ps, conjTranspose_one]
  rw [split_norm _ _ sq sy, split_norm _ _ sq sy, Matrix.sub_mul, Matrix.one_mul,
    Matrix.mul_sub, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub,
    ← split_norm _ _ sp ps, ← split_norm P y sp ps, v] at eq
  rw [Matrix.mul_assoc yᴴ, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub,
      Matrix.mul_assoc Tᴴ T, ← Matrix.mul_assoc yᴴ Tᴴ, ← conjTranspose_mul]
  linear_combination (norm := abel) eq

theorem contractive_field (P T : Matrix n n ℂ) (x y : Matrix n k ℂ)
    (sp : P*P = P) (ps : Pᴴ = P) (px : P*x = x)
    (cap : PosSemidef (1-Tᴴ*T)) (standing : Standing P T x y)
    (received : (P*(T*y))ᴴ*(P*(T*y)) = xᴴ*x) :
    (1-Tᴴ*T)*y = 0 := by
  have zero := (energy_identity P T x y sp ps px standing).symm
  rw [received, sub_self, Matrix.mul_assoc] at zero
  ext i j
  have h := congrFun (congrFun zero j) j
  have aux := (cap.dotProduct_mulVec_zero_iff (y.col j)).mp h
  exact congrFun aux i

/-- One scalar total, before conditioning on any return. -/
theorem from_mass [Fintype k] (P E T : Matrix n n ℂ) (x y : Matrix n k ℂ)
    (sp : P*P = P) (ps : Pᴴ = P) (px : P*x = x)
    (se : E*E = E) (es : Eᴴ = E)
    (cap : PosSemidef (1-Tᴴ*T)) (standing : Standing P T x y)
    (mass : trace ((E*(P*(T*y)))ᴴ*(E*(P*(T*y)))) = trace (xᴴ*x)) :
    (P*(T*y))ᴴ*(P*(T*y)) = xᴴ*x ∧ E*(P*(T*y)) = P*(T*y) := by
  let a := P*(T*y)
  have charge : PosSemidef (xᴴ*x-aᴴ*a) := by
    unfold a
    rw [energy_identity _ _ _ _ sp ps px standing]
    exact cap.conjTranspose_mul_mul_same _
  have rest : PosSemidef (aᴴ*a-(E*a)ᴴ*(E*a)) := by
    have eq : aᴴ*a-(E*a)ᴴ*(E*a) = (a-E*a)ᴴ*(a-E*a) := by
      rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
          split_norm _ _ se es, conjTranspose_mul E a, es, Matrix.mul_assoc]
      abel
    rw [eq]
    exact posSemidef_conjTranspose_mul_self _
  have zero : trace (xᴴ*x-aᴴ*a) + trace (aᴴ*a-(E*a)ᴴ*(E*a)) = 0 := by
    rw [← trace_add, sub_add_sub_cancel, trace_sub, mass, sub_self]
  have z := (add_eq_zero_iff_of_nonneg charge.trace_nonneg rest.trace_nonneg).mp zero
  exact ⟨(sub_eq_zero.mp (charge.trace_eq_zero_iff.mp z.1)).symm,
    no_unreported _ _ se es (sub_eq_zero.mp (rest.trace_eq_zero_iff.mp z.2)).symm⟩

theorem symmetric_scale (S R T U : Matrix n n ℂ) (y : Matrix n k ℂ)
    (raw : T = S*U*S) (sym : Sᴴ = S) (inverse : R*S = 1)
    (unit : U*Uᴴ = 1) (sat : (1-Tᴴ*T)*y = 0) :
    (S+R)*(T*y) = U*((S+R)*y) := by
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc, sub_eq_zero] at sat
  have lo : R*(T*y) = U*(S*y) := by
    rw [raw, ← Matrix.mul_assoc, ← Matrix.mul_assoc, ← Matrix.mul_assoc, inverse,
      Matrix.one_mul, Matrix.mul_assoc]
  have hi : R*y = Uᴴ*(S*(T*y)) := by
    have eq := congrArg (fun x => R*x) sat
    dsimp only at eq
    have tr : R*Tᴴ = Uᴴ*S := by
      rw [raw, conjTranspose_mul, conjTranspose_mul, sym, ← Matrix.mul_assoc, inverse,
         Matrix.one_mul]
    rwa [← Matrix.mul_assoc R Tᴴ, tr, Matrix.mul_assoc] at eq
  rw [Matrix.add_mul, Matrix.add_mul S R y, Matrix.mul_add, lo, hi, ← Matrix.mul_assoc U Uᴴ,
    unit, Matrix.one_mul, add_comm]

/-- An explicit completion of a basis in the kernel of K.
R is a right inverse on the complementary output space.
No commutation between E and the diagonal scale is required. -/
theorem lift_kernel (E D L K R y : Matrix n n ℂ) (z : Matrix n k ℂ)
    (ey : E*y = E) (inv : L*D = 1)
    (right : K*R = 1-E) (off : R*E = 0) (free : K*(D*y) = 0)
    (given : K*z = 0) : z = D*y*(E*(L*z)) := by
  have p : (E*L)*(D*y) = E := by
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc L, inv, Matrix.one_mul, ey]
  have q : R*(K*R) = R := by
    rw [right, Matrix.mul_sub, Matrix.mul_one, off, sub_zero]
  have one : (K+(E*L)-(E*L)*(R*K))*(D*y+R) = 1 := by
    rw [Matrix.sub_mul, Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, free, p,
        zero_add, Matrix.mul_assoc (E*L) (R*K), Matrix.mul_add (R*K),
        Matrix.mul_assoc R K, free, Matrix.mul_zero, zero_add, Matrix.mul_assoc R K,
        q, right]
    abel
  have h := congrArg (fun X => X*z) (mul_eq_one_comm.mp one)
  dsimp only at h
  rw [Matrix.one_mul, Matrix.mul_assoc, Matrix.sub_mul, Matrix.add_mul K, given,
      Matrix.mul_assoc (E*L) (R*K), Matrix.mul_assoc R K, given, Matrix.mul_zero,
      Matrix.mul_zero, zero_add, sub_zero, Matrix.mul_assoc E L, Matrix.add_mul,
      ← Matrix.mul_assoc R E, off, Matrix.zero_mul, add_zero] at h
  exact h.symm

/-- A fixed inverse on the last two reference inputs provides both
a right inverse and the desired solution of the homogeneous constraint. -/
theorem last_inputs (F E D L U G : Matrix n n ℂ)
    (se : E*E = E) (inv : L*D = 1)
    (ports : (1-E)*(L*F) = 0) (green : (1-(1-F)*U)*G = 1) :
    let K := (1-E)*L*(1-U)
    let R := G*D*(1-E)
    K*R = 1-E ∧ R*E = 0 ∧ K*(G*F) = 0 ∧ Standing F U F (G*F) := by
  dsimp only
  have eq : (1-E)*L*(1-U)*G = (1-E)*L := by
    have h := congrArg (fun a => (1-E)*L*a) green
    dsimp only at h
    have hF : (1-E)*L*(1-F) = (1-E)*L := by
      rw [Matrix.mul_sub, Matrix.mul_one, Matrix.mul_assoc (1-E) L F, ports, sub_zero]
    rw [← Matrix.mul_assoc, Matrix.mul_sub, Matrix.mul_one, ← Matrix.mul_assoc _ (1-F) U,
         hF] at h
    rw [Matrix.mul_sub _ (1 : Matrix n n ℂ), Matrix.mul_one]
    exact h
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, eq, Matrix.mul_assoc (1-E) L D, inv,
        Matrix.mul_one, Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul,
        se, sub_self, sub_zero]
  · rw [Matrix.mul_assoc, Matrix.sub_mul (1 : Matrix n n ℂ) E, Matrix.one_mul, se,
        sub_self, Matrix.mul_zero]
  · rw [← Matrix.mul_assoc, eq, Matrix.mul_assoc, ports]
  · unfold Standing
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc, sub_eq_iff_eq_add] at green
    calc
      G*F = (1+(1-F)*(U*G))*F := congrArg (fun a => a*F) green
      _ = _ := by rw [Matrix.add_mul, Matrix.one_mul, Matrix.mul_assoc, Matrix.mul_assoc]

theorem local_coverage {b : Type*} [Fintype b] [Fintype k]
    (H D L : Matrix n n ℂ) (y : Matrix n k ℂ)
    (Z : b → Matrix n n ℂ) (A : b → Matrix k n ℂ)
    (inv : L*D = 1) (blocks : ∀ i, L*Z i = Z i*L)
    (positions : ∀ i, H*Z i = Z i*H)
    (cover : (∑ i, Z i*(D*y)*A i) = 1) (quiet : H*y = 0) : H = 0 := by
  have test : ∀ i, H*(L*(Z i*(D*y)*A i)) = 0 := by
    intro i
    rw [← Matrix.mul_assoc L, ← Matrix.mul_assoc L, blocks, Matrix.mul_assoc (Z i),
        ← Matrix.mul_assoc L D, inv, Matrix.one_mul, ← Matrix.mul_assoc H,
        ← Matrix.mul_assoc H, positions, Matrix.mul_assoc (Z i), quiet, Matrix.mul_zero,
        Matrix.zero_mul]
  have z := congrArg (fun x => H*(L*x)) cover
  dsimp only at z
  simp only [Matrix.mul_sum, Matrix.mul_one, test, Finset.sum_const_zero] at z
  have h := congrArg (fun x => x*D) z.symm
  dsimp only at h
  rwa [Matrix.mul_assoc, inv, Matrix.mul_one, Matrix.zero_mul] at h

/-- The observations enter as one scalar mass. Only the auxiliary
last inputs F of the reference problem are needed for the rank test.
For finer blocks this gives the isometry even when the true cut
does not respect the subdivision. -/
theorem step_and_cut {b : Type*} [Fintype b]
    (P E F S R T U L G y : Matrix n n ℂ)
    (sp : P*P = P) (ps : Pᴴ = P) (pe : P*E = E) (ep : E*P = E)
    (se : E*E = E) (es : Eᴴ = E)
    (raw : T = S*U*S) (sym : Sᴴ = S) (inverse : R*S = 1)
    (unit : U*Uᴴ = 1) (cap : PosSemidef (1-Tᴴ*T))
    (standing : Standing P T E y)
    (mass : trace ((E*(P*(T*y)))ᴴ*(E*(P*(T*y)))) = trace (Eᴴ*E))
    (inv : L*(S+R) = 1) (ports : (1-E)*(L*F) = 0)
    (green : (1-(1-F)*U)*G = 1)
    (Z A : b → Matrix n n ℂ)
    (blocks : ∀ i, L*Z i = Z i*L)
    (posT : ∀ i, (1-Tᴴ*T)*Z i = Z i*(1-Tᴴ*T))
    (cover : (∑ i, Z i*(G*F)*A i) = 1) :
    Tᴴ*T = 1 ∧ ((∀ i, (P-E)*Z i = Z i*(P-E)) → P = E) := by
  obtain ⟨received, same⟩ := from_mass P E T E y sp ps pe se es cap standing mass
  have sat := contractive_field P T E y sp ps pe cap standing received
  have step := symmetric_scale S R T U y raw sym inverse unit sat
  have py := active _ _ _ _ sp pe standing
  have ey : E*y = E := by rw [← ep, Matrix.mul_assoc, py, se, ep]
  have quiet : (P-E)*y = 0 := by rw [Matrix.sub_mul, py, ey, sub_self]
  have h : (1-E)*L*(1-U)*((S+R)*y) = 0 := by
    rw [Matrix.mul_assoc, Matrix.sub_mul (1 : Matrix n n ℂ) U, Matrix.one_mul, ← step,
        ← Matrix.mul_sub, Matrix.mul_assoc, ← Matrix.mul_assoc L, inv, Matrix.one_mul]
    have move : y-T*y = E-P*(T*y) := by
      unfold Standing at standing
      rw [Matrix.sub_mul, Matrix.one_mul] at standing
      linear_combination (norm := abel) standing
    rw [move, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, se, same, sub_self]
  obtain ⟨right, off, zero, _⟩ := last_inputs F E (S+R) L U G se inv ports green
  have span := lift_kernel E (S+R) L _ _ y (G*F) ey inv right off h zero
  have test : (∑ i, Z i*((S+R)*y)*(E*(L*(G*F))*A i)) = 1 := by
    rw [← cover]
    apply Finset.sum_congr rfl
    intro i _
    rw [← Matrix.mul_assoc, Matrix.mul_assoc (Z i) ((S+R)*y), ← span]
  have iso := local_coverage _ _ _ _ _ _ inv blocks posT test sat
  exact ⟨(sub_eq_zero.mp iso).symm, fun posP =>
    sub_eq_zero.mp (local_coverage _ _ _ _ _ _ inv blocks posP test quiet)⟩

/-- A positive diagonal rescaling of the same signed matrix cannot
yield a different unitary step. Diagonal factors themselves may differ. -/
theorem same_step (S R T U : Matrix n n ℂ) (s : n → ℝ)
    (positive : ∀ i, 0 < s i) (diag : S = diagonal (fun i => (s i : ℂ)))
    (raw : T = S*U*S) (sym : Sᴴ = S) (inverse : R*S = 1)
    (unit : U*Uᴴ = 1) (isom : Tᴴ*T = 1) : T = U := by
  have other := mul_eq_one_comm.mp inverse
  have left : (R*U*R)*Tᴴ = 1 := by
    have tr : Tᴴ = S*(Uᴴ*S) := by rw [raw, conjTranspose_mul, conjTranspose_mul, sym]
    rw [tr, ← Matrix.mul_assoc, Matrix.mul_assoc (R*U) R S, inverse, Matrix.mul_one,
        ← Matrix.mul_assoc, Matrix.mul_assoc R U Uᴴ, unit, Matrix.mul_one, inverse]
  have alt : U = S*T*S := by
    have t : R*U*R = T := by
      rw [← Matrix.one_mul T, ← left, Matrix.mul_assoc _ Tᴴ T, isom, Matrix.mul_one]
    rw [← t, ← Matrix.mul_assoc, ← Matrix.mul_assoc, other, Matrix.one_mul,
        Matrix.mul_assoc, inverse, Matrix.mul_one]
  ext i j
  have a := congrFun (congrFun raw i) j
  have b := congrFun (congrFun alt i) j
  rw [diag, mul_diagonal, diagonal_mul] at a b
  have h : (1 : ℂ) + (s i : ℂ) * (s j : ℂ) ≠ 0 := by
    exact_mod_cast (show (1 : ℝ) + s i * s j ≠ 0 by
      have := positive i
      have := positive j
      positivity)
  apply sub_eq_zero.mp
  apply (mul_eq_zero.mp (show ((1 : ℂ) + (s i : ℂ) * (s j : ℂ)) * (T i j - U i j) = 0 from
    by linear_combination a - b)).resolve_left h

end

section
variable {R K α : Type*} [CommRing R] [Field K] [CharP K 2] [Fintype α]

/-- A real integral hidden column with nonzero norm modulo two
is incompatible with annihilating a flat residue. -/
theorem flat_excludes (f : R →+* K) (z h : α → R)
    (flat : ∀ i, f (z i) = 1) (silent : ∑ i, h i*z i = 0)
    (regular : f (∑ i, (h i)^2) ≠ 0) : False := by
  have t := congrArg f silent
  simp only [map_sum, map_mul, flat, mul_one, map_zero] at t
  have s := congrArg (frobenius K 2) t
  rw [map_zero, map_sum] at s
  apply regular
  simpa only [map_sum, map_pow, frobenius_def] using s

end

theorem armed_error (p d : ℝ) (hp : 0 < p) (gold : p+p^2 = 1)
    (lo : 0 ≤ d) (hi : d ≤ 1) :
    let e := 8*p^3*(p^2*d)*(1-p^2*d)
    8*p^6*d ≤ e ∧ (e = 0 ↔ d = 0) := by
  dsimp only
  have bound : 8*p^6*d ≤ 8*p^3*(p^2*d)*(1-p^2*d) := by
    calc
      _ = 8*p^5*d*(1-p^2) := by rw [show 1-p^2 = p by linarith]; ring
      _ ≤ _ := by
        rw [show 8*p^3*(p^2*d) = 8*p^5*d by ring]
        exact mul_le_mul_of_nonneg_left (sub_le_sub_left
          (mul_le_of_le_one_right (sq_nonneg p) hi) 1) (by positivity)
  refine ⟨bound, ?_⟩
  constructor
  · intro h
    by_contra n
    have hd : 0 < d := lt_of_le_of_ne lo (Ne.symm n)
    have pos : 0 < 8*p^6*d := by positivity
    linarith
  · intro h
    rw [h]
    ring

/-- All observable errors on the possible starting marks are summed.
For a hypothetical unit hidden direction, u i is its norm in each
old level. The conclusion is independent of all label probabilities. -/
theorem receipt_gap {ι : Type*} [Fintype ι] (v err : ι → ℝ)
    (sigma bound : ℝ)
    (unit : ∑ i, (v i)^2 = 1)
    (part : ∀ i, sigma^2 * (v i)^2 ≤ bound * err i) :
    sigma^2 ≤ bound * ∑ i, err i := by
  have h := Finset.sum_le_sum (s := Finset.univ) (fun i _ => part i)
  rw [← Finset.mul_sum, unit, mul_one, ← Finset.mul_sum] at h
  exact h

/-- Single initial name. x,y are the two square roots of the observed
errors after three and four effective returns. -/
theorem two_stops (a b x y k : ℝ) (nonneg : 0 ≤ a*b)
    (bound : a*b ≤ y+k*x) :
    a^2*b^2 ≤ (1+k^2)*(x^2+y^2) := by
  have h := pow_le_pow_left₀ nonneg bound 2
  rw [mul_pow] at h
  nlinarith [sq_nonneg (x-k*y)]

/-- Rational lower bounds for the eight-level example. -/
theorem constants (s c k e d p : ℝ)
    (hs : 345/1000 ≤ s) (lo : 0 ≤ c) (hi : c ≤ 139/10)
    (hk : 0 ≤ k) (hK : k ≤ 103)
    (he : 0 ≤ e) (hd : 0 ≤ d) (hp : 618/1000 ≤ p)
    (sum : s^2 ≤ 88*c^2*e)
    (stops : e*(4*p^3) ≤ (4*p^3+1+k^2)*d) :
    69/10000000 < e ∧ 6/10000000000 < d := by
  have s2 : (345/1000 : ℝ)^2 ≤ s^2 := pow_le_pow_left₀ (by norm_num) hs 2
  have c2 := pow_le_pow_left₀ lo hi 2
  have k2 := pow_le_pow_left₀ hk hK 2
  have p3 := pow_le_pow_left₀ (by norm_num : (0 : ℝ) ≤ 618/1000) hp 3
  have eff : 69/10000000 < e := by
    linarith [mul_le_mul_of_nonneg_right c2 he]
  refine ⟨eff, ?_⟩
  by_contra! small
  have pos : 0 ≤ e-d := by linarith
  linarith [mul_le_mul_of_nonneg_right p3 pos, mul_le_mul_of_nonneg_right k2 hd]

end D0SchurReceipt
