import PooledMean

/-!
Only the combined charge is tested. First resolve the total and all
word discrepancies. The two physical order floors then forbid a
transfer of positive mean excess to the other account.
-/
noncomputable section
namespace D0.Origin.Pool
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω : Type} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {p r k : ℝ} {N K w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}
variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}
variable [IsProbabilityMeasure μ]

theorem rigid_extra {extra : ℕ} (h : Scale p r k) {b : ℝ} (low : 0 ≤ b)
    (reach : ∀ m : ℕ, ∃ d > m, (Calendar.width d:ℝ)*b +
      2*d*μ.real (OneReader.reduced (H.frame d) z d) ≤ 79/5 + extra) :
    b = 0 ∧ H.Fair := by
  have zero : b = 0 := by
    by_contra! diff
    have pos := lt_of_le_of_ne low (Ne.symm diff)
    obtain ⟨m,big⟩ := exists_nat_gt (((79:ℝ)/5+extra)/b)
    obtain ⟨j,large,fee⟩ := reach m
    have late : m < Calendar.width j := large.trans_le (blocks (by omega) (by omega))
    have more := (div_lt_iff₀ pos).mp (big.trans (Nat.cast_lt.mpr late))
    linarith [mul_nonneg (by positivity : 0 ≤ 2*(j:ℝ))
      (measureReal_nonneg (μ:=μ) (s:=OneReader.reduced (H.frame j) z j))]
  refine ⟨zero,?_⟩
  intro n u v eq
  by_contra differ
  let a := |H.value (n+2) u - H.value (n+2) v|
  have pos : 0 < a := abs_pos.mpr (sub_ne_zero.mpr differ)
  obtain ⟨m,big⟩ := exists_nat_gt ((79/10+(extra:ℝ)/2+2*((↑(n+2:ℕ):ℝ)+1))/a)
  obtain ⟨j,large,fee⟩ := reach (m+(n+2))
  have inside : n+2 < j := by omega
  have hd : 0 < j := by omega
  have shape : OneReader.width j (n+2) = n+2 := if_neg (by omega)
  have pair (i : ℕ) (e : OneReader.width j (n+2) = i) (s t : Orders i z)
      (last : arriving i z s = arriving i z t) :
      (j:ℝ)*|H.value i s-H.value i t| ≤ 79/10+(extra:ℝ)/2+2*((↑(n+2:ℕ):ℝ)+1) := by
    subst i
    rw [zero,mul_zero] at fee
    linarith [OneReader.cost_of_imbalance h H inside hd last]
  have above := (div_lt_iff₀ pos).mp (big.trans (Nat.cast_lt.mpr (show m < j by omega)))
  exact above.not_ge (pair _ shape u v eq)

theorem rigid (h : Scale p r k) {b : ℝ} (low : 0 ≤ b)
    (reach : ∀ m : ℕ, ∃ d > m, (Calendar.width d:ℝ)*b +
      2*d*μ.real (OneReader.reduced (H.frame d) z d) ≤ 79/5) :
    b = 0 ∧ H.Fair := by
  apply rigid_extra (extra:=0) h low
  simpa using reach

theorem force (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H T) (two : Instrument y H T)
    (small : Calendar.scales C W) (live : series x y H P C W F) :
    Calendar.conclusion x H T k ∧ Calendar.conclusion y H T k := by
  have reach (m : ℕ) :
      ∃ d > m, Integrable (starting x) μ ∧ Integrable (starting y) μ ∧
        k ≤ (∫ v, starting x v ∂μ) ∧ k ≤ (∫ v, starting y v ∂μ) ∧
        (Calendar.width d:ℝ)*((∫ v, starting x v ∂μ)+(∫ v, starting y v ∂μ)-2*k) +
          2*d*μ.real (OneReader.reduced (H.frame d) z d) ≤ 79/5 := by
    obtain ⟨n,_,mem,big⟩ := Calendar.expands small F m
    have pos := Nat.zero_lt_of_lt big
    exact ⟨_,big,loss h V one two pos (Calendar.chosen _ _ _ pos) (live n mem pos)⟩
  obtain ⟨_,_,ix,iy,l,r,_⟩ := reach 0
  obtain ⟨eq,fair⟩ := rigid h (H:=H)
    (show 0 ≤ (∫ v, starting x v ∂μ)+(∫ v, starting y v ∂μ)-2*k by linarith)
    (fun m => by obtain ⟨_,big,_,_,_,_,fee⟩ := reach m; exact ⟨_,big,fee⟩)
  have left := Debit.clock_of_mean h one.signal ix (by linarith)
  have right := Debit.clock_of_mean h two.signal iy (by linarith)
  exact ⟨⟨fun _ _ _ => exhausted_at h one.signal left,fair,left,least_at h one.signal left⟩,
    ⟨fun _ _ _ => exhausted_at h two.signal right,fair,right,least_at h two.signal right⟩⟩

theorem continuation (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H T) (two : Instrument y H U)
    (small : Calendar.scales C W) (live : series x y H P C W F)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.conclusion x H T k ∧ Calendar.conclusion y H U k ∧
    (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone z → Sequence.history one two p r k a) ∧
    (∃ a, a ∈ (H.frame 0).atZone z ∧ Sequence.history one two p r k a) := by
  have eq := common one two
  subst U
  obtain ⟨l,r⟩ := force h V one two small live
  exact ⟨l,r,Sequence.by_accounts h one two l.2.1 l.2.2.1 r.2.2.1 active⟩

theorem boundary (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (pool : Scope.available h H T) (F : ℕ → ℕ) (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.scales C W ↔
      ∀ x y : Run D0.Meter.device Ω, ∀ (one : Instrument x H T) (two : Instrument y H T),
        series x y H P C W F →
        Calendar.conclusion x H T k ∧ Calendar.conclusion y H T k ∧
        (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone z → Sequence.history one two p r k a) ∧
        (∃ a, a ∈ (H.frame 0).atZone z ∧ Sequence.history one two p r k a) := by
  constructor
  · exact fun low _ _ one two use => continuation h V one two low use active
  intro every
  by_contra high
  obtain ⟨x,⟨one⟩,live,contra⟩ := Calendar.runs h V thin high pool
  exact contra (every x x one one (duplicate (live F))).1.1

#print axioms D0.Origin.Pool.rigid_extra
#print axioms D0.Origin.Pool.rigid
#print axioms D0.Origin.Pool.force
#print axioms D0.Origin.Pool.continuation
#print axioms D0.Origin.Pool.boundary
end D0.Origin.Pool
